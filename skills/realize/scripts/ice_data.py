"""Fetch public OSV snapshots. Package selection happens only in the local index."""

from collections import namedtuple
from contextlib import closing
from datetime import datetime, timezone
import errno
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import struct
import tempfile
import time
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener
import zipfile
import zlib

from ice_match import canonical


_FEEDS = {"Python": "GIT", "PyPI": "PyPI", "npm": "npm"}
_CPYTHON = "https://github.com/python/cpython"
_CLOSED = (errno.EPERM, errno.EACCES, errno.EROFS)
_MIB = 1024 * 1024
_DOWNLOAD = 320 * _MIB
_EXPANDED = 2048 * _MIB
_ENTRY = 8 * _MIB
_ENTRIES = 400_000
_SECONDS = 90
FRESH = 3600  # seconds what DDL's gate fetched counts as checked now: a plan reads several package roots
_Snapshot = namedtuple("_Snapshot", "db checked etag skipped")


class _Incomplete(Exception):
    """A safe, local explanation for a missing or incomplete snapshot."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def _check_time(deadline):
    if time.monotonic() >= deadline:
        raise _Incomplete("OSV time limit reached")


def _now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _download(source, etag, target, deadline):
    headers = {"Cache-Control": "no-cache"}
    if etag:
        headers["If-None-Match"] = etag
    opener = build_opener(ProxyHandler({}), _NoRedirect())
    try:
        response = opener.open(Request(source, headers=headers), timeout=10)
    except HTTPError as error:
        with error:
            if error.code == 304 and etag:
                return None
            raise _Incomplete(f"OSV returned HTTP {error.code}") from None
    with response:
        if response.status != 200:
            raise _Incomplete("OSV did not return a complete snapshot")
        length = int(response.headers.get("Content-Length", "0"))
        if not 0 <= length <= _DOWNLOAD:
            raise _Incomplete("OSV download exceeds the byte limit")
        while True:
            _check_time(deadline)
            chunk = response.read1(256 * 1024)
            if not chunk:
                break
            if target.tell() + len(chunk) > _DOWNLOAD:
                raise _Incomplete("OSV download exceeds the byte limit")
            target.write(chunk)
        if length and length != target.tell():
            raise _Incomplete("OSV download interrupted")
        return response.headers.get("ETag", "")


def _packages(ecosystem, record):
    """Keep CPython release tags. A Git fix commit is not a release number."""
    if not isinstance(record, dict) or not isinstance(record.get("id"), str) or not record["id"]:
        raise ValueError
    affected = record.get("affected", [])
    if not isinstance(affected, list) or (not affected and not record.get("withdrawn")):
        raise ValueError
    selected = []
    names = set()
    for item in affected:
        if not isinstance(item, dict):
            raise ValueError
        if ecosystem == "Python":
            if not any(isinstance(r, dict) and r.get("type") == "GIT" and
                       r.get("repo") in (_CPYTHON, _CPYTHON + ".git")
                       for r in item.get("ranges", [])):
                continue
            item["package"] = {"ecosystem": ecosystem, "name": "CPython"}
        package = item.get("package")
        if not isinstance(package, dict) or package.get("ecosystem") != ecosystem:
            continue
        name = package.get("name")
        if not isinstance(name, str) or not name:
            raise ValueError
        names.add(canonical(ecosystem, name))
        selected.append(item)
    record["affected"] = selected
    return names


def _index(db, target, ecosystem, deadline):
    db.executescript("""
        CREATE TABLE records(body BLOB);
        CREATE TABLE packages(name TEXT, record INTEGER);
        CREATE TABLE snapshot(checked TEXT, etag TEXT, incomplete INTEGER);
    """)
    skipped = total = count = 0
    with zipfile.ZipFile(target) as archive:
        if len(archive.infolist()) > _ENTRIES:
            raise _Incomplete("OSV snapshot exceeds the entry limit")
        for entry in archive.infolist():
            _check_time(deadline)
            if entry.is_dir():
                continue
            total += entry.file_size
            if total > _EXPANDED:
                raise _Incomplete("OSV snapshot exceeds the expanded byte limit")
            if (not entry.filename.endswith(".json") or entry.file_size > _ENTRY or
                    entry.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED)):
                skipped += 1
                continue
            raw = archive.read(entry)
            try:
                record = json.loads(raw)
                names = _packages(ecosystem, record)
                if not names:
                    continue
                if ecosystem == "Python":
                    raw = json.dumps(record, separators=(",", ":")).encode()
                rid = db.execute("INSERT INTO records VALUES (?)",
                                 (zlib.compress(raw, 1),)).lastrowid
                db.executemany("INSERT INTO packages VALUES (?, ?)",
                               ((name, rid) for name in names))
                count += 1
            except (TypeError, ValueError, RecursionError):
                skipped += 1
    if not count:
        raise _Incomplete("OSV snapshot contains no usable records")
    db.execute("CREATE INDEX by_package ON packages(name, record)")
    _check_time(deadline)
    return skipped


def _private_cache(root, ecosystem, make=True):
    if not callable(getattr(os, "getuid", None)):
        raise _Incomplete("Cannot verify private OSV cache ownership on this platform")
    if not isinstance(root, Path) or not root.is_absolute() or root != root.resolve():
        raise _Incomplete("OSV cache must be an absolute path without symlinks")
    if make:
        root.mkdir(mode=0o700, parents=True, exist_ok=True)
    info = root.lstat()
    if (not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or
            info.st_mode & 0o077):
        raise _Incomplete("OSV cache must be a private directory")
    path = root / ("npm-v2.sqlite" if ecosystem == "npm" else f"{ecosystem}.sqlite")
    try:
        info = path.lstat()
    except FileNotFoundError:
        return path
    if (not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or
            info.st_nlink != 1 or info.st_mode & 0o077):
        raise _Incomplete("OSV cache file is unsafe")
    return path


def _read(db, names, feed):
    """The caller reads status after iteration, including any late I/O failure."""
    deadline = time.monotonic() + _SECONDS
    with closing(db):
        try:
            db.set_progress_handler(lambda: time.monotonic() >= deadline, 10_000)
            query = "SELECT body FROM records"
            if names is not None:
                db.execute("CREATE TEMP TABLE wanted(name TEXT PRIMARY KEY)")
                db.executemany("INSERT OR IGNORE INTO wanted VALUES (?)", ((n,) for n in names))
                query += """ WHERE rowid IN (
                    SELECT record FROM wanted CROSS JOIN packages USING(name)
                )"""
            for (body,) in db.execute(query):
                _check_time(deadline)
                inflater = zlib.decompressobj()
                raw = inflater.decompress(body, _ENTRY + 1)
                if len(raw) > _ENTRY or not inflater.eof or inflater.unused_data:
                    raise ValueError
                record = json.loads(raw)
                if not isinstance(record, dict) or not record.get("id"):
                    raise ValueError
                yield record
            _check_time(deadline)
        except (sqlite3.Error, zlib.error, TypeError, ValueError, RecursionError, _Incomplete):
            reason = (feed["reason"] + " OSV cache scan incomplete").strip()
            feed.update(status="partial", reason=reason)


def _cached(path):
    if not path.exists():
        return None
    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    try:
        db.execute("PRAGMA trusted_schema=OFF")
        checked, etag, skipped = db.execute("SELECT * FROM snapshot").fetchone()
        if not re.fullmatch(r'(?:"[a-f0-9]{32}")?', etag):
            etag = ""
        datetime.strptime(checked, "%Y-%m-%dT%H:%M:%SZ")
        if checked > _now() or not isinstance(skipped, int) or not 0 <= skipped <= _ENTRIES:
            raise ValueError
        if not db.execute("SELECT 1 FROM records LIMIT 1").fetchone():
            raise ValueError
        return _Snapshot(db, checked, etag, skipped)
    except (sqlite3.Error, ValueError, TypeError):
        db.close()
        return None


def _refresh(path, source, ecosystem, cached):
    deadline = time.monotonic() + _SECONDS
    with tempfile.TemporaryFile(dir=path.parent) as target:
        etag = _download(source, cached.etag if cached else "", target, deadline)
        _check_time(deadline)
        if etag is None:
            with closing(sqlite3.connect(path)) as db, db:
                changed = db.execute("UPDATE snapshot SET checked=? WHERE etag=?", (_now(), cached.etag))
                if changed.rowcount != 1:
                    raise _Incomplete("OSV cache changed during verification")
            return _cached(path)
        with tempfile.TemporaryDirectory(dir=path.parent) as temp:
            replacement = Path(temp) / path.name
            replacement.touch(mode=0o600)
            with closing(sqlite3.connect(replacement)) as db, db:
                skipped = _index(db, target, ecosystem, deadline)
                db.execute("INSERT INTO snapshot VALUES (?,?,?)", (_now(), etag, skipped))
            if skipped and cached and not cached.skipped:
                # The open reader survives POSIX unlink. Keep the complete file for offline use.
                return _cached(replacement)
            replacement.replace(path)
            return _cached(path)


def gate_folder():
    """Where DDL's gate keeps what it fetched outside the host's sandbox (`ddl_gate.py ice --feeds`), which nothing in one
    writes: a folder of the gate's own store."""
    store = os.environ.get("DDL_GATE_GRANT_DIR") or os.path.join(
        os.environ.get("XDG_STATE_HOME") or os.path.expanduser("~/.local/state"), "ddl-gate")
    return Path(os.path.realpath(store)) / "osv"


def _given(folder, ecosystem):
    """The gate's snapshot, or None: there is none, or it is not this person's own private file."""
    try:
        return _cached(_private_cache(folder, ecosystem, make=False)) if folder else None
    except (_Incomplete, OSError):
        return None


def moment(shown):
    """The seconds of a moment as a snapshot keeps it (`_now`)."""
    return datetime.strptime(shown, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc).timestamp()


def _age(snapshot):
    return moment(_now()) - moment(snapshot.checked)


def fetch(ecosystem, cache_dir, *, offline=False, names=None, given=None):
    """Check an allowlisted public snapshot. Iterate records once before reading final status. What the gate fetched into
    `given` (gate_folder) within FRESH stands for a check of its own, and an older one where OSV is not reached and it is
    the newer of the two. `reached` is False when nothing answered: a host's sandbox lets no program out to OSV, or
    closes the cache (_CLOSED), so that nothing was asked. `offline` wanted nothing asked."""
    feed = dict(status="unavailable", as_of=None, source="", reason="", records=(), reached=True)
    if not isinstance(ecosystem, str) or ecosystem not in _FEEDS:
        feed["reason"] = "No supported OSV feed"
        return feed
    source = f"https://osv-vulnerabilities.storage.googleapis.com/{_FEEDS[ecosystem]}/all.zip"
    feed["source"] = source
    cached, kept = None, _given(given, ecosystem)
    try:
        if not kept or offline or _age(kept) > FRESH:
            path = _private_cache(cache_dir, ecosystem)
            cached = _cached(path)
            if offline:
                raise _Incomplete("Offline, OSV feed not checked")
            refreshed = _refresh(path, source, ecosystem, cached)
            if not refreshed:
                raise _Incomplete("Cannot read the refreshed OSV cache")
            if cached:
                cached.db.close()
            cached = refreshed
    except _Incomplete as error:
        feed["reason"] = str(error)
    except (OSError, HTTPException, sqlite3.Error, zipfile.BadZipFile, zlib.error, struct.error,
            RuntimeError, EOFError, ValueError) as error:
        feed["reason"] = "Could not retrieve, verify or store the OSV snapshot"
        feed["reached"] = offline or not isinstance(error, URLError) and getattr(error, "errno", None) not in _CLOSED
    if kept and (not cached or kept.checked > cached.checked):
        cached, kept = kept, cached
    if kept:
        kept.db.close()
    if cached:
        db, checked, _, skipped = cached
        feed.update(as_of=checked, status="stale" if feed["reason"] else "current",
                    records=_read(db, names, feed))
        if skipped:
            feed.update(status="partial", reason=(feed["reason"] + " " +
                        f"{skipped} invalid or oversized OSV entries").strip())
    return feed
