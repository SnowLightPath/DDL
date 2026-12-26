"""Exercise local OSV matching against release and package boundaries."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "realize" / "scripts"))
from ice_match import canonical, match


def package(ecosystem="PyPI", name="date-helper", **data):
    return {"package": {"ecosystem": ecosystem, "name": name}, **data}


def interval(*events, kind="ECOSYSTEM"):
    return {"type": kind, "events": list(events)}


def lookup(version, *entries, ecosystem="PyPI", name="date-helper", **fields):
    return match(ecosystem, name, version, {"affected": list(entries), **fields})


class MatchingTests(unittest.TestCase):
    def assert_result(self, result, status, fixed=None):
        self.assertEqual(result["status"], status)
        self.assertEqual(result["fixed"], fixed)
        self.assertTrue(result["reason"])

    def test_only_the_calendar_dependency_in_its_registry(self):
        dates = package(versions=["1.2.0"])
        self.assert_result(lookup("1.2", dates, name="Date._Helper"), "affected")
        self.assertIsNone(lookup("1.2.0", dates, ecosystem="npm"))
        self.assertIsNone(lookup("1.2.0", dates, name="date-helpers"))
        scoped = package("npm", "@team/date-helper", versions=["1.2.0"])
        self.assertIsNone(lookup("1.2.0", scoped, ecosystem="npm"))
        self.assert_result(lookup("1.2.0", scoped, ecosystem="npm", name="@team/date-helper"),
                           "affected")
        self.assertNotEqual(canonical("npm", "date_helper"), canonical("npm", "date-helper"))
        self.assertNotEqual(canonical("PyPI", "python"), canonical("PyPI", "CPython"))

    def test_legacy_npm_packages_are_case_sensitive(self):
        legacy = package("npm", "JSONStream", versions=["1.2.0"])
        self.assertIsNone(lookup("1.2.0", legacy, ecosystem="npm", name="jsonstream"))
        self.assert_result(lookup("1.2.0", legacy, ecosystem="npm", name="JSONStream"), "affected")

    def test_reintroduced_issue_selects_the_right_branch(self):
        dates = package(ranges=[interval(
            {"introduced": "2.0"}, {"fixed": "2.1.10"},
            {"introduced": "0"}, {"fixed": "1.4.1"})])
        self.assert_result(lookup("1.4", dates), "affected", "1.4.1")
        self.assertIsNone(lookup("1.4.1", dates))
        self.assertIsNone(lookup("1.5", dates))
        self.assert_result(lookup("2", dates), "affected", "2.1.10")
        self.assert_result(lookup("2.1.9", dates), "affected", "2.1.10")
        self.assertIsNone(lookup("2.1.10", dates))

    def test_no_fix_in_the_current_branch(self):
        old = package(ranges=[interval({"introduced": "0"}, {"fixed": "1.4.1"})])
        new = package(ranges=[interval({"introduced": "2"})])
        other = package(name="calendar", ranges=[interval({"introduced": "0"}, {"fixed": "3"})])
        self.assert_result(lookup("2.1", old, new, other), "affected")

    def test_end_of_range_does_not_imply_a_fix(self):
        last = package(ranges=[interval({"introduced": "1"}, {"last_affected": "2"})])
        limit = package(ranges=[interval({"introduced": "1"}, {"limit": "2"})])
        self.assert_result(lookup("2", last), "affected")
        self.assertIsNone(lookup("2.0.1", last))
        self.assertIsNone(lookup("2", limit))
        self.assert_result(lookup("1.9", limit), "affected")
        self.assertIsNone(lookup("0.9", limit))

    def test_python_release_order(self):
        versions = ["1.dev1", "1a1", "1.0b1", "1.0rc1.dev2", "1rc1",
                    "1.0", "1.0.post1.dev1", "1.post1", "1!0"]
        for before, after in zip(versions, versions[1:]):
            with self.subTest(before=before, after=after):
                dates = package(ranges=[interval({"introduced": "0"}, {"fixed": after})])
                self.assert_result(lookup(before, dates), "affected", after)
                self.assertIsNone(lookup(after, dates))

    def test_semver_precedence_and_build_metadata(self):
        dates = package("npm", ranges=[interval({"introduced": "1.0.0-alpha.2"},
                                                {"fixed": "1.0.0"}, kind="SEMVER")])
        for version in ("1.0.0-alpha.2", "1.0.0-alpha.10", "1.0.0-rc.1+build"):
            self.assert_result(lookup(version, dates, ecosystem="npm"), "affected", "1.0.0")
        for version in ("1.0.0-alpha.1", "1.0.0+build"):
            self.assertIsNone(lookup(version, dates, ecosystem="npm"))
        for version in ("1.0.0-alpha.01", "01.0.0", "1.0", "^1.0.0"):
            self.assert_result(lookup(version, dates, ecosystem="npm"), "unconfirmed")

    def test_git_release_tags_do_not_turn_commits_into_releases(self):
        git = interval({"introduced": "0"}, {"fixed": "b" * 40}, kind="GIT")
        python = package("Python", "CPython", ranges=[git],
                         versions=["branch", "v3.12.5", "v3.13.0rc1"])
        result = lookup("3.12.5", python, ecosystem="Python", name="Python")
        self.assert_result(result, "affected")
        self.assertEqual(result["reason"], "Fix commit published, fixed release not identified")
        self.assert_result(lookup("3.13.0rc1", python, ecosystem="Python", name="cpython"),
                           "affected")
        self.assertIsNone(lookup("3.12.6", python, ecosystem="Python", name="CPython"))
        self.assert_result(lookup("3.12.5", package("Python", "CPython", ranges=[git]),
                                  ecosystem="Python", name="Python"), "unconfirmed")

    def test_withdrawn_advisory_never_proposes_an_update(self):
        dates = package(ranges=[interval({"introduced": "0"}, {"fixed": "3.0"})])
        when = "2026-01-02T00:00:00Z"
        self.assert_result(lookup("2", dates, withdrawn=when), "withdrawn")
        self.assert_result(lookup("2", package(), withdrawn=when), "withdrawn")
        self.assertIsNone(lookup("3", dates, withdrawn=when))
        self.assertIsNone(lookup("3", package(versions=["1", "2"]), withdrawn=when))

    def test_conflicting_evidence_never_proposes_an_update(self):
        dates = package(ranges=[interval({"introduced": "0"}, {"fixed": "3.0"})])
        conflicting = package(ranges=[interval({"introduced": "1"}, {"fixed": "2.5"})])
        self.assert_result(lookup("2", dates, conflicting), "unconfirmed")
        self.assert_result(lookup("2", dates, package(versions=["3"])), "unconfirmed")

    def test_missing_or_unsupported_evidence_is_visible(self):
        for entry in (
            None, {"package": {"ecosystem": "PyPI"}},
            package(), package(versions="1.0"), package(versions=["unknown"]),
            package(versions=["0.9", None]), package(versions=["0.9", "1.*"]),
            package(ranges=[interval({"introduced": "0"}, kind="other")]),
            package(ranges=[interval({"fixed": "2"})]),
            package(ranges=[interval({"introduced": "0"}, {"introduced": "1"})]),
            package(ranges=[interval({"introduced": "0"}, {"fixed": "2; run me"})]),
            package(ranges=[interval(None)]), package(ranges=[None]),
        ):
            with self.subTest(entry=entry):
                self.assert_result(lookup("1", entry), "unconfirmed")
        for version in (None, "1.*", "1+local", "1" * 8000):
            self.assert_result(lookup(version, package(versions=["1"])), "unconfirmed")


if __name__ == "__main__":
    unittest.main()
