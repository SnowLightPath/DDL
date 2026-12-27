"""Exercise the public feed boundary without network access."""

import errno
from io import BytesIO
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/realize/scripts"))
import ice_data


def archive(*records):
    data = BytesIO()
    with zipfile.ZipFile(data, "w", zipfile.ZIP_DEFLATED) as target:
        for i, record in enumerate(records):
            raw = record if isinstance(record, bytes) else json.dumps(record)
            target.writestr(f"{i}.json", raw)
    return data.getvalue()


def package(name="calendar", ecosystem="npm"):
    return {"package": {"ecosystem": ecosystem, "name": name},
            "versions": ["1.2.3"]}


def advisory(*items):
    return {"id": "OSV-1", "affected": list(items) or [package()]}


def response(raw, etag='"0123456789abcdef0123456789abcdef"'):
    result = BytesIO(raw)
    result.status = 200
    result.headers = {"Content-Length": str(len(raw)), "ETag": etag}
    return result


class FeedTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cache = Path(temp.name).resolve() / "cache"
        network = patch("urllib.request.OpenerDirector.open")
        self.open = network.start()
        self.addCleanup(network.stop)
        self.open.return_value = response(archive(advisory()))

    def fetch(self, ecosystem="npm", **options):
        feed = ice_data.fetch(ecosystem, self.cache, **options)
        feed["records"] = list(feed["records"])
        return feed

    def test_local_selection_and_revalidation(self):
        record = advisory(package("Private_App", "PyPI"), package("other", "PyPI"))
        self.open.return_value = response(archive(record, advisory(package("skip", "PyPI"))))
        first = self.fetch("PyPI", names={"private-app", "other"})
        self.assertEqual(first["status"], "current")
        self.assertEqual(first["records"], [record])
        self.assertEqual(self.cache.stat().st_mode & 0o777, 0o700)
        request = self.open.call_args.args[0]
        self.assertEqual(request.full_url, "https://osv-vulnerabilities.storage.googleapis.com/PyPI/all.zip")
        self.assertEqual(request.full_url, first["source"])
        self.assertEqual(request.get_method(), "GET")
        self.assertIsNone(request.data)
        self.assertEqual(request.header_items(), [("Cache-control", "no-cache")])
        self.open.side_effect = HTTPError(first["source"], 304, "", {}, BytesIO())
        with patch.object(ice_data, "_now", return_value="2099-01-02T03:04:05Z"):
            again = self.fetch("PyPI", names={"skip"})
        self.assertEqual(again["status"], "current")
        self.assertEqual(again["records"], [advisory(package("skip", "PyPI"))])
        self.assertEqual(again["as_of"], "2099-01-02T03:04:05Z")
        request = self.open.call_args.args[0]
        self.assertEqual(request.get_header("If-none-match"), '"0123456789abcdef0123456789abcdef"')

    def test_what_the_gate_fetched_stands_for_a_check_where_the_sandbox_lets_nothing_out(self):
        given = self.cache.parent / "store" / "osv"
        self.assertEqual(self.fetch(given=given)["status"], "current")  # the gate fetched nothing yet: as before
        ice_data._cached(self.cache / "npm-v2.sqlite").db.close()
        (self.cache / "npm-v2.sqlite").unlink()
        self.open.return_value = response(archive(advisory()))
        with patch.object(ice_data, "_now", return_value="2026-12-27T00:00:00Z"):
            self.assertEqual(ice_data.fetch("npm", given)["status"], "current")
        self.open.side_effect = URLError("not allowed")
        for now, status in (("2026-12-27T00:59:00Z", "current"), ("2026-12-27T01:01:00Z", "stale")):
            with patch.object(ice_data, "_now", return_value=now):
                feed = self.fetch(given=given)
            self.assertEqual((feed["status"], feed["as_of"]), (status, "2026-12-27T00:00:00Z"))
            self.assertEqual(feed["records"], [advisory()])
            self.assertEqual(feed["reached"], status == "current")
        given.chmod(0o755)  # not the folder the gate made
        with patch.object(ice_data, "_now", return_value="2026-12-27T00:30:00Z"):
            self.assertNotEqual(self.fetch(given=given)["as_of"], "2026-12-27T00:00:00Z")

    def test_a_cache_the_sandbox_closes_leaves_the_feed_to_the_gate(self):
        """Nothing was asked of OSV where the snapshot has no place to be kept, so the gate can still fetch it; what it
        fetched is then read, with the cache as closed as before."""
        self.cache.mkdir(mode=0o500)
        self.addCleanup(self.cache.chmod, 0o700)
        self.assertEqual(self.fetch()["reached"], False)
        self.open.assert_not_called()
        for number in (errno.EPERM, errno.EACCES, errno.EROFS):  # Seatbelt, a mode, a read-only mount
            with patch.object(ice_data.Path, "mkdir", side_effect=OSError(number, "closed")):
                self.assertEqual(self.fetch()["reached"], False)
                self.assertEqual(self.fetch(offline=True)["reached"], True)  # nobody wanted it fetched
        with patch.object(ice_data.Path, "mkdir", side_effect=OSError(errno.ENOSPC, "full")):
            self.assertEqual(self.fetch()["reached"], True)
        given = self.cache.parent / "store" / "osv"
        self.assertEqual(ice_data.fetch("npm", given)["status"], "current")
        feed = self.fetch(given=given)
        self.assertEqual((feed["status"], feed["reached"], feed["records"]), ("current", True, [advisory()]))

    def test_cpython_release_tags_only_from_upstream(self):
        def git(repo):
            return {"versions": ["v3.12.5"], "ranges": [
                {"type": "GIT", "repo": repo, "events": [{"introduced": "0"}]}]}
        python = git("https://github.com/python/cpython")
        other = git("https://github.com/other/cpython")
        self.open.return_value = response(archive(advisory(other), advisory(python, other)))
        feed = self.fetch("Python", names={"cpython"})
        self.assertEqual(feed["source"], "https://osv-vulnerabilities.storage.googleapis.com/GIT/all.zip")
        python["package"] = {"name": "CPython", "ecosystem": "Python"}
        self.assertEqual(feed["records"], [advisory(python)])
        self.assertEqual(feed["status"], "current")

    def test_no_project_url_or_redirect(self):
        self.assertEqual(self.fetch("../private")["status"], "unavailable")
        self.open.assert_not_called()
        self.assertIsNone(ice_data._NoRedirect().redirect_request(None, None, 302, "", {}, "https://other/"))
        self.open.side_effect = HTTPError("https://other/", 302, "private", {}, BytesIO())
        feed = self.fetch()
        self.assertEqual(feed["status"], "unavailable")
        self.assertNotIn("private", feed["reason"])
        self.assertEqual(self.open.call_count, 1)

    def test_untrusted_etag_never_leaves_cache(self):
        self.open.return_value = response(archive(advisory()), "bad\r\nX-Extra: hidden")
        self.fetch()
        self.open.return_value = response(archive(advisory()))
        self.fetch()
        self.assertIsNone(self.open.call_args.args[0].get_header("If-none-match"))

    def test_offline_and_interrupted_updates_keep_last_verified_then_catch_up(self):
        self.assertEqual(self.fetch(offline=True)["status"], "unavailable")
        self.open.assert_not_called()
        first = self.fetch()
        offline = self.fetch(offline=True)
        self.assertEqual(self.open.call_count, 1)
        self.assertEqual(offline["status"], "stale")
        self.assertEqual(offline["as_of"], first["as_of"])
        self.assertEqual(offline["records"], first["records"])
        truncated = response(archive(advisory()))
        truncated.headers["Content-Length"] = "10000"
        update = dict(advisory(), withdrawn="2024-10-03T00:00:00Z")
        self.open.side_effect = [TimeoutError("private"), truncated, response(b"broken"),
                                 response(archive(update))]
        for _ in range(3):
            failed = self.fetch()
            self.assertEqual(failed["status"], "stale")
            self.assertEqual(failed["as_of"], first["as_of"])
            self.assertEqual(failed["records"], first["records"])
            self.assertNotIn("private", failed["reason"])
        current = self.fetch()
        self.assertEqual(current["status"], "current")
        self.assertEqual(current["records"], [update])

    def test_new_partial_notices_preserve_last_complete_until_catch_up(self):
        first = self.fetch()
        new = dict(advisory(), id="OSV-2")
        self.open.return_value = response(archive(new, b"{"))
        partial = self.fetch(names={"calendar"})
        self.assertEqual(partial["status"], "partial")
        self.assertEqual(partial["records"], [new])
        offline = self.fetch(offline=True)
        self.assertEqual(offline["status"], "stale")
        self.assertEqual(offline["records"], first["records"])
        self.open.return_value = response(archive(new))
        self.assertEqual(self.fetch()["status"], "current")
        self.assertEqual(self.fetch(offline=True)["records"], [new])

    def test_unverifiable_ownership(self):
        with patch.object(ice_data.os, "getuid", None, create=True):
            result = self.fetch()
        self.open.assert_not_called()
        self.assertEqual(result["status"], "unavailable")
        self.assertIn("ownership", result["reason"])

    def test_limits_apply_to_wire_archive_and_processing(self):
        for setting in ("_DOWNLOAD", "_EXPANDED", "_ENTRY", "_ENTRIES", "_SECONDS"):
            with self.subTest(setting=setting), patch.object(ice_data, setting, 0):
                self.open.return_value = response(archive(advisory()))
                feed = self.fetch()
                self.assertEqual(feed["status"], "unavailable")
                self.assertTrue(feed["reason"])
                self.assertEqual(feed["records"], [])
        unannounced = response(archive(advisory()))
        del unannounced.headers["Content-Length"]
        self.open.return_value = unannounced
        with patch.object(ice_data, "_DOWNLOAD", 1):
            self.assertEqual(self.fetch()["status"], "unavailable")

    def test_malformed_entries_cannot_mean_complete(self):
        self.open.return_value = response(archive(advisory(), b"{}", b"bad", ["unknown"]))
        result = self.fetch()
        self.assertEqual(result["status"], "partial")
        self.assertEqual(result["records"], [advisory()])
        self.assertEqual(self.fetch(offline=True)["status"], "partial")
        self.open.return_value = response(archive())
        self.assertEqual(self.fetch()["status"], "partial")

    def test_unsafe_cache_refused_and_corrupt_private_cache_replaced(self):
        other = self.cache.parent / "other"
        other.mkdir(mode=0o700)
        self.cache.symlink_to(other, target_is_directory=True)
        self.assertEqual(self.fetch()["status"], "unavailable")
        self.cache.unlink()
        self.cache.mkdir(mode=0o700)
        path = self.cache / "npm-v2.sqlite"
        path.symlink_to(other / "secret")
        self.assertEqual(self.fetch()["status"], "unavailable")
        self.open.assert_not_called()
        self.assertEqual(list(other.iterdir()), [])
        path.unlink()
        path.touch(mode=0o600)
        path.write_bytes(b"not a database")
        self.assertEqual(self.fetch(offline=True)["status"], "unavailable")
        self.assertEqual(self.fetch()["status"], "current")
        db = sqlite3.connect(path)
        with db:
            db.execute("UPDATE records SET body=?", (b"invalid",))
        db.close()
        self.assertEqual(self.fetch(offline=True)["status"], "partial")


if __name__ == "__main__":
    unittest.main()
