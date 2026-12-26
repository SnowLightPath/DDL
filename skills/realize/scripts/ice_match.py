"""Compare a confirmed local version with one OSV advisory, without I/O."""

import re


def canonical(ecosystem, name):
    """Keep package identity within its registry, including npm scopes."""
    if not isinstance(name, str) or not name.isascii():
        return ""
    if ecosystem == "npm":
        return name  # Legacy names can differ only in case.
    name = name.lower()
    if ecosystem == "PyPI":
        return re.sub(r"[-_.]+", "-", name)
    if ecosystem == "Python" and name == "python":
        return "cpython"
    return name


_PYTHON = re.compile(
    r"v?(?:(\d+)!)?(\d+(?:\.\d+)*)"
    r"(?:[-_.]?(a|alpha|b|beta|c|rc|pre|preview)[-_.]?(\d*))?"
    r"(?:(?:-(\d+))|(?:[-_.]?(?:post|rev|r)[-_.]?(\d*)))?"
    r"(?:[-_.]?dev[-_.]?(\d*))?", re.ASCII | re.IGNORECASE)


def _python(value):
    # PEP 440 public releases. A local build may carry a different patch.
    parsed = _PYTHON.fullmatch(value)
    if not parsed:
        raise ValueError("Unsupported Python release or local build")
    epoch, release, pre, number, short_post, post, dev = parsed.groups()
    parts = [int(n) for n in release.split(".")]
    while parts and parts[-1] == 0:
        parts.pop()
    if short_post is not None:
        post = short_post
    if pre:
        stage = {"a": 0, "alpha": 0, "b": 1, "beta": 1}.get(pre.lower(), 2)
    else:
        # 1.dev1 precedes 1a1, but 1.post1.dev1 follows 1.
        stage = -1 if dev is not None and post is None else 3
    return (int(epoch or 0), tuple(parts), stage, int(number or 0),
            -1 if post is None else int(post or 0),
            float("inf") if dev is None else int(dev or 0))


def _semver(value):
    # SemVer build metadata does not participate in precedence.
    parsed = re.fullmatch(
        r"(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)"
        r"(?:-([a-z0-9-]+(?:\.[a-z0-9-]+)*))?(?:\+[a-z0-9-]+(?:\.[a-z0-9-]+)*)?",
        value, re.ASCII | re.IGNORECASE)
    if not parsed:
        raise ValueError("Unsupported semantic version")
    major, minor, patch, pre = parsed.groups()
    identifiers = []
    if pre:
        for part in pre.split("."):
            if part.isdigit() and len(part) > 1 and part.startswith("0"):
                raise ValueError("Invalid numeric prerelease identifier")
            identifiers.append((0, int(part)) if part.isdigit() else (1, part))
    return int(major), int(minor), int(patch), pre is None, tuple(identifiers)


def _version(value, parse):
    if not isinstance(value, str) or not 0 < len(value) <= 256:
        raise ValueError("Missing or invalid release number")
    return parse(value)


def _range(version, events, parse):
    """Return membership and the fix closing the installed version's interval."""
    if not isinstance(events, list) or not events:
        raise ValueError("Missing OSV range events")
    ordered = []
    for event in events:
        if not isinstance(event, dict) or len(event) != 1:
            raise ValueError("Invalid OSV range event")
        action, value = next(iter(event.items()))
        if action not in ("introduced", "fixed", "last_affected", "limit"):
            raise ValueError("Unsupported OSV range event")
        start = action == "introduced"
        key = () if start and value == "0" else _version(value, parse)
        ordered.append((key, not start, action, value))

    # Events can arrive out of order. Validate the whole sequence before
    # reporting a fix, including later reintroductions of the same problem.
    current = _version(version, parse)
    lower = None
    found, fix = False, None
    for key, closing, action, value in sorted(ordered):
        if not closing:
            if lower is not None:
                raise ValueError("Overlapping OSV introductions")
            lower = key
            continue
        if lower is None or (lower == key and action != "last_affected"):
            raise ValueError("Inconsistent OSV range boundaries")
        if lower <= current and (current < key or (action == "last_affected" and current == key)):
            found = True
            if action == "fixed":
                fix = value
        lower = None
    return found or (lower is not None and lower <= current), fix


def _evidence(version, entries, parse):
    current = _version(version, parse)
    affected = False
    commit_fixed = False
    fixes = set()
    for entry in entries:
        versions = entry.get("versions", [])
        ranges = entry.get("ranges", [])
        if not isinstance(versions, list) or not isinstance(ranges, list):
            raise ValueError("Malformed OSV version data")
        comparable = False
        listed = False
        git = any(isinstance(r, dict) and r.get("type") == "GIT" for r in ranges)
        for value in versions:
            if not isinstance(value, str) or not value:
                raise ValueError("Malformed OSV release list")
            try:
                key = _version(value, parse)
            except ValueError:
                # Git lists can also include tags unrelated to a release.
                if git:
                    continue
                raise
            comparable = True
            if key == current:
                affected = True
                listed = True
        for interval in ranges:
            kind = interval.get("type") if isinstance(interval, dict) else None
            if kind == "GIT":
                # Only enumerated release tags can link commits to versions.
                events = interval.get("events")
                if listed and isinstance(events, list):
                    commit_fixed |= any(
                        isinstance(event, dict) and isinstance(event.get("fixed"), str)
                        and re.fullmatch(r"[a-fA-F0-9]{40}(?:[a-fA-F0-9]{24})?", event["fixed"])
                        for event in events)
                continue
            if kind not in ("SEMVER", "ECOSYSTEM"):
                raise ValueError("Unsupported OSV range type")
            found, fix = _range(version, interval.get("events"),
                                _semver if kind == "SEMVER" else parse)
            comparable = True
            affected |= found
            if fix:
                fixes.add(fix)
        if not comparable:
            raise ValueError("No comparable OSV release tags or version ranges")
    return affected, fixes, commit_fixed


def match(ecosystem, name, version, record):
    """Return an advisory result for this package, or None outside its scope."""
    withdrawn = None
    try:
        entries = record.get("affected") if isinstance(record, dict) else None
        if not isinstance(entries, list) or not entries:
            raise ValueError("Missing OSV affected packages")
        target = canonical(ecosystem, name)
        if not target:
            raise ValueError("Missing package name")
        relevant = []
        missing_identity = False
        for entry in entries:
            package = entry.get("package") if isinstance(entry, dict) else None
            if not isinstance(package, dict) or not package.get("ecosystem") or not package.get("name"):
                missing_identity = True
            elif (package["ecosystem"] == ecosystem
                  and canonical(ecosystem, package["name"]) == target):
                relevant.append(entry)
        if not relevant:
            if missing_identity:
                raise ValueError("Missing OSV package identity")
            return None
        if record.get("withdrawn") is not None:
            withdrawn = {"status": "withdrawn", "fixed": None, "reason": "Advisory withdrawn"}
        if ecosystem not in ("Python", "PyPI", "npm"):
            raise ValueError("Unsupported package ecosystem")
        parse = _semver if ecosystem == "npm" else _python
        affected, fixes, commit_fixed = _evidence(version, relevant, parse)
        if not affected:
            return None
        if withdrawn:
            return withdrawn
        if len(fixes) > 1:
            raise ValueError("Conflicting fixes for this release")
        fixed = next(iter(fixes), None)
        if fixed and _evidence(fixed, relevant, parse)[0]:
            raise ValueError("Proposed fix also listed as affected")
        reason = "Published fix" if fixed else "No known fixed release"
        if commit_fixed and not fixed:
            reason = "Fix commit published, fixed release not identified"
        return {"status": "affected", "fixed": fixed, "reason": reason}
    except ValueError as error:
        return withdrawn or {"status": "unconfirmed", "fixed": None, "reason": str(error)}
