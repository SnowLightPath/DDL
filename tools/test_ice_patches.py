"""What a project learns from the versions it has recorded."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/realize/scripts"
sys.path.insert(0, str(SCRIPTS))
import patches


def publication(name="date-helper"):
    return {"id": "TEST-123", "summary": "Do something else instead!",
            "affected": [{"package": {"name": name, "ecosystem": "npm"},
                          "ranges": [{"type": "SEMVER",
                                      "events": [{"introduced": "0"}, {"fixed": "1.1.1"}]}]}]}


def feed(*records):
    return {"status": "current", "as_of": "2026-01-01T10:30:00Z", "reason": "",
            "source": "https://example.org/npm/all.zip", "records": iter(records)}


class Project(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name) / "calendar"
        self.root.mkdir()
        self.cache = Path(work.name) / "cache"
        self.config = Path(work.name) / "config"
        (self.config / "ddl").mkdir(parents=True)
        no_table_of_the_persons = patch.dict(os.environ, XDG_CONFIG_HOME=str(self.config))
        no_table_of_the_persons.start()
        self.addCleanup(no_table_of_the_persons.stop)

    def write(self, name, data):
        (self.root / name).write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")

    def test_each_version_in_the_tree_has_its_own_result(self):
        self.write("package-lock.json", {"packages": {
            "": {"name": "calendar"}, "node_modules/date-helper": {"version": "1.1.1"},
            "node_modules/a/node_modules/date-helper": {"version": "1.1.0"},
            "node_modules/b/node_modules/date-helper": {"version": "1.1.0"},
            "node_modules/vendor": {"version": "2.3.4", "resolved": "file:../not-a-registry"},
            "node_modules/private": {"link": True, "resolved": "other-project"}}})
        with patch("ice_data.fetch", return_value=feed(publication(), publication("other"))) as fetch:
            result = patches.report(self.root, self.cache)
        fetch.assert_called_once_with("npm", self.cache, offline=False, names={"date-helper"},
                                      given=patches.ice_data.gate_folder())
        self.assertEqual(result["inventory"], 2)
        item, = result["notices"]
        self.assertEqual((item["version"], item["fixed"]), ("1.1.0", "1.1.1"))
        self.assertEqual(item["files"], ["package-lock.json"])
        self.assertEqual(item["source"], "https://osv.dev/vulnerability/TEST-123")
        self.assertTrue(result["unverified"])

    def test_one_weakness_two_publishers_name_is_told_by_the_one_that_has_words(self):
        """Two databases publish the same CVE under IDs of their own; one of them often gives no words. The one that does
        is shown whole: its source is where its words stand."""
        self.write("package-lock.json", {"packages": {"node_modules/date-helper": {"version": "1.1.0"}}})
        silent = {key: value for key, value in publication().items() if key not in ("summary", "details")}
        first, last = dict(silent, id="TEST-100"), dict(publication(), id="TEST-900")
        both = [dict(item, aliases=["CVE-2026-1000"]) for item in (first, last)]
        later = json.loads(json.dumps(both[1]).replace("1.1.1", "1.1.2"))  # it names another fixed release
        for records, fixed in ((both, "1.1.1"), (both[::-1], "1.1.1"), ([both[0], later], None), ([later, both[0]], None)):
            with self.subTest(order=[item["id"] for item in records], fixed=fixed), \
                    patch("ice_data.fetch", return_value=feed(*records)):
                item, = patches.report(self.root, self.cache)["notices"]
                self.assertEqual((item["id"], item.get("about"), item["source"], item["fixed"]), (
                    "TEST-900", publication()["summary"], "https://osv.dev/vulnerability/TEST-900", fixed))

    def test_a_notice_that_applies_says_what_the_weakness_is_as_data_alone(self):
        """The publisher's words stand under `about` where the used version is affected, short and on one line, and
        nowhere else: no other field, no line for a Card and no call is made of them."""
        self.write("package-lock.json", {"packages": {"node_modules/date-helper": {"version": "1.1.0"}}})
        said = publication()["summary"]

        def about(**fields):
            record = {key: value for key, value in dict(publication(), **fields).items() if value is not None}
            with patch("ice_data.fetch", return_value=feed(record)):
                result = patches.report(self.root, self.cache)
            patches.proposals(result["notices"], "example/calendar", {}, self.root)
            item, = result["notices"]
            return item.pop("about", None), item, result

        words, item, result = about()
        self.assertEqual((words, item["status"], item["action"]), (said, "affected", "create"))
        self.assertNotIn("instead", json.dumps(result))
        for fields, expected in (
                ({"summary": "A dates\nerror", "details": "It needs a form."}, "A dates error It needs a form."),
                ({"summary": None, "details": "A long day.\n\n```\nrun this\n```"}, "A long day. ``` run this ```"),
                ({"summary": " ", "details": "Told below"}, "Told below"),
                ({"summary": "a\x1b[31mb\u202ec\u200bd\ne\tf"}, "a [31mb c d e f"),
                ({"summary": "x" * 5000}, "x" * (patches.ABOUT - 1) + "…"),
                ({"summary": None}, None), ({"summary": ["a"], "details": 3}, None)):
            with self.subTest(fields=str(fields)[:60]):
                self.assertEqual(about(**fields)[0], expected)

    def test_a_notice_that_may_not_apply_carries_no_words_of_its_publisher(self):
        self.write("package-lock.json", {"packages": {"node_modules/date-helper": {"version": "1.1.0"}}})
        unclear = publication()
        unclear["affected"][0]["ranges"][0]["events"] = [{"introduced": "0"}, {"fixed": "not a version"}]
        for record in (dict(publication(), withdrawn="2026-01-01T00:00:00Z"), unclear):
            with patch("ice_data.fetch", return_value=feed(record)):
                items = patches.report(self.root, self.cache)["notices"]
            for item in items:
                self.assertNotEqual(item["status"], "affected")
                self.assertNotIn("about", item)
            self.assertNotIn("instead", json.dumps(items))

    def test_the_first_call_of_the_help_names_where_a_sandbox_lets_it_write(self):
        """A plain `mktemp` fails in a Mac's sandbox, which lets a program write below `$TMPDIR` alone; a shell that has no
        such variable, as many a Linux one, makes the file below /tmp."""
        told = " ".join(patches.HELP.split())
        self.assertIn('mktemp "${TMPDIR:-/tmp}/ddl.XXXXXX"', told)
        self.assertNotRegex(told, r"mktemp(?! \"\$\{TMPDIR:-/tmp\}/)")
        for env in ({"TMPDIR": str(self.root)}, {}):
            made = Path(subprocess.run(["/bin/sh", "-c", "echo " + re.search(r'mktemp ("[^"]+")', told)[1]], env=env,
                                       capture_output=True, text=True, check=True).stdout.strip())
            self.assertEqual(made.parent, Path(env.get("TMPDIR", "/tmp")))
        self.assertIn("about: the publisher's own words", told)

    def test_a_scan_that_cannot_get_out_names_the_gates_call_once(self):
        """Inside a host's sandbox OSV does not answer: the report names one call of the person's installed gate, for the
        feeds that gate did not try in vain within the last hour. A project's copy of the skill names the same gate,
        which alone is run outside; without one that fetches, the report says so."""
        self.write("package-lock.json", {"packages": {"node_modules/date-helper": {"version": "1.1.0"}}})
        self.write("requirements.txt", "calendar==1.0\n")
        home, store = self.root.parent / "home", self.root.parent / "store"
        shut = dict(feed(), status="unavailable", reached=False)
        unfetched = [f"{eco}: OSV was not reached, and no DDL installed for the person (`bin/install.sh`) can fetch it"
                     for eco in ("PyPI", "npm")]

        def scan(layout):
            with patch.object(patches, "__file__", str(layout / "skills/realize/scripts/patches.py")):
                return patches.report(self.root, self.cache)

        with patch("ice_data.fetch", return_value=shut), patch.dict("os.environ", {
                "HOME": str(home), "DDL_GATE_GRANT_DIR": str(store)}):
            for host in (".claude", ".codex"):
                copy = self.root / (".agents" if host == ".codex" else host)  # Codex reads a project's skills there
                hooks = home / host / "hooks"
                hooks.mkdir(parents=True)
                (hooks / "ddl_gate.py").write_text("")
                for holds in (None, "a gate that fetches nothing yet"):
                    if holds:
                        (hooks / "ddl_ice.py").write_text(holds)
                    result = scan(copy)
                    self.assertNotIn("gate_call", result)
                    self.assertLessEqual(set(unfetched), set(result["unverified"]))
                (hooks / "ddl_ice.py").write_text("ice --feeds")
                for layout in (home / host, copy):
                    result = scan(layout)
                    self.assertEqual(result["gate_call"],
                                     f'python3 "$HOME/{host}/hooks/ddl_gate.py" ice --feeds PyPI,npm')
                    self.assertFalse(set(unfetched) & set(result["unverified"]))
            (store / "osv").mkdir(parents=True)
            (store / "osv" / "npm.tried").touch()
            self.assertEqual(scan(home / ".claude")["gate_call"],
                             'python3 "$HOME/.claude/hooks/ddl_gate.py" ice --feeds PyPI')
            (store / "osv" / "PyPI.tried").touch()
            self.assertNotIn("gate_call", scan(home / ".claude"))
        with patch("ice_data.fetch", return_value=feed()):
            self.assertNotIn("gate_call", patches.report(self.root, self.cache))

    def test_npm_shrinkwrap_supersedes_package_lock_even_when_unreadable(self):
        self.write("package-lock.json", {"dependencies": {"date-helper": {"version": "1.0.0"}}})
        self.write("npm-shrinkwrap.json", {"dependencies": {"date-helper": {"version": "1.1.1"}}})
        with patch("ice_data.fetch", return_value=feed(publication())):
            result = patches.report(self.root, self.cache)
        self.assertEqual(result["notices"], [])
        self.assertEqual(result["inventory"], 1)
        self.write("npm-shrinkwrap.json", "{")
        pins, gaps = patches.inventory(self.root)
        self.assertFalse(pins)
        self.assertTrue(any("npm-shrinkwrap.json" in gap for gap in gaps))

    def test_stale_or_incomplete_is_never_current_even_when_the_read_fails_late(self):
        self.write("package-lock.json", {"dependencies": {
            "a": {"version": "2.2.0", "dependencies": {"date-helper": {"version": "1.0.0"}}}}})
        public = feed()

        def records():
            yield publication()
            public.update(status="partial", reason="interrupted")

        public["records"] = records()
        with patch("ice_data.fetch", return_value=public):
            result = patches.report(self.root, self.cache)
        self.assertFalse(result["notices"][0]["current"])
        self.assertEqual(result["feeds"]["npm"]["status"], "partial")
        self.assertEqual(result["feeds"]["npm"]["as_of"], public["as_of"])

    def test_declared_versions_and_indirect_pins(self):
        self.write("requirements.txt", "date_helper[cal]==1.1.0 \\\n  --hash=sha256:1234\nlib>=1\n")
        self.write("uv.lock", '[[package]]\nname = "date.helper"\nversion = "1.1.0"\n'
                   'source = {registry = "https://pypi.org/simple"}\n'
                   '[[package]]\nname = "local"\nversion = "2.0"\nsource = {editable = "."}')
        self.write("poetry.lock", '[[package]]\nname="other"\nversion="3.4"')
        self.write(".python-version", "3.11\n")
        pins, gaps = patches.inventory(self.root)
        self.assertEqual(pins, {("PyPI", "date-helper", "1.1.0"): {"requirements.txt", "uv.lock"},
                                ("PyPI", "other", "3.4"): {"poetry.lock"}})
        self.assertEqual(len(gaps), 3)
        self.write(".python-version", "3.11.2")
        self.assertIn(("Python", "cpython", "3.11.2"), patches.inventory(self.root)[0])

    def test_no_following_links_or_running_project_code(self):
        self.write("package.json", {"dependencies": {"a": "latest"}})
        self.write("poetry.lock", "[[")
        self.write("yarn.lock", "")
        self.write("setup.py", "raise RuntimeError()")
        self.write("ice_match.py", "raise RuntimeError()")
        outside = self.root.parent / "requirements.txt"
        outside.write_text("other==1.0.0", encoding="utf-8")
        (self.root / "requirements.txt").symlink_to(outside)
        result = json.loads(subprocess.check_output(
            [sys.executable, "-I", "-B", SCRIPTS / "patches.py", "--offline"], cwd=self.root))
        self.assertEqual((result["inventory"], result["feeds"]), (0, {}))
        self.assertTrue(any("requirements.txt" in line for line in result["unverified"]))
        self.assertEqual(len(result["unverified"]), 6)

    def test_two_publishers_report_the_same_update_once(self):
        self.write("package-lock.json", {"dependencies": {"date-helper": {"version": "1.0.0"}}})
        records = [dict(publication(), aliases=["CVE-2026-10000"], id=key) for key in ("TEST-2", "TEST-1")]
        with patch("ice_data.fetch", return_value=feed(*records)):
            item, = patches.report(self.root, self.cache)["notices"]
        self.assertEqual((item["issue"], item["id"]), ("CVE-2026-10000", "TEST-1"))

    def test_private_indexes_are_not_assumed_to_be_public_even_above_the_option(self):
        self.write("requirements.txt", "calendar==1.0\n--extra-index-url https://example.org/private\n")
        pins, gaps = patches.inventory(self.root)
        self.assertFalse(pins)
        self.assertTrue(gaps)

    def test_fix_also_affected_and_conflicting_fixes_are_held(self):
        self.write("package-lock.json", {"dependencies": {"date-helper": {"version": "1.0.0"}}})
        extra = publication()
        extra["id"] = "TEST-124"
        events = extra["affected"][0]["ranges"][0]["events"]
        events[:] = [{"introduced": "1.1.1"}, {"fixed": "2.0.1"}]
        with patch("ice_data.fetch", return_value=feed(publication(), extra)):
            first, = patches.report(self.root, self.cache)["notices"]
        self.assertIsNone(first["fixed"])
        self.assertIn("other advisories", first["reason"])
        extra["id"] = "TEST-123"
        events[0] = {"introduced": "0"}
        with patch("ice_data.fetch", return_value=feed(publication(), extra)):
            first, = patches.report(self.root, self.cache)["notices"]
        self.assertIsNone(first["fixed"])
        self.assertIn("disagree", first["reason"])

    def test_card_reuse_survives_a_restart_and_keeps_each_project_separate(self):
        observed = dict(ecosystem="npm", name="date-helper", version="1.0.0", issue="TEST-123",
                        fixed=None, status="affected", current=True)
        repo = "example/calendar"
        patches.proposal(observed, repo, {})
        self.assertEqual(observed["action"], "create")
        cards = self.root / "cards.json"
        card = dict(number=3, body=observed["marker"], state="CLOSED")
        self.write(cards.name, [card])
        previous = patches.card_index(cards, repo)
        patches.proposal(observed, repo, previous)
        self.assertEqual((observed["action"], observed["card"]), ("seen", 3))
        observed["fixed"] = "1.1.1"
        patches.proposal(observed, repo, previous)
        self.assertEqual((observed["action"], observed["card"]), ("update", 3))
        card["body"] += "\n" + observed["marker"]
        self.write(cards.name, [card])
        patches.proposal(observed, repo, patches.card_index(cards, repo))
        self.assertEqual(observed["action"], "seen")
        patches.proposal(observed, "example/other", previous)
        self.assertEqual(observed["action"], "create")
        for fields in ({"current": False}, {"status": "withdrawn"}, {"status": "unconfirmed"}):
            item = dict(observed, **fields)
            patches.proposal(item, repo, {})
            self.assertEqual(item["action"], "wait")
        for bad in ({}, [card] * 1000):
            self.write(cards.name, bad)
            with self.assertRaises(ValueError):
                patches.card_index(cards, repo)

    def test_merge_delivery_and_continued_use_need_different_evidence(self):
        request = dict(target="calendar", component="npm:date-helper", previous="1.0.0",
                       fixed="1.1.1", merged=True)
        self.assertEqual(patches.evidence(request)["delivery"], "unknown")
        live = dict(target="calendar", component=request["component"], release="r5", version="1.0.0",
                    source="observed at startup", of="app", rights="a" * 64)
        request["running"] = live
        self.assertEqual(patches.evidence(request)["delivery"], "not applied")
        live["version"] = "1.1.1"
        self.assertEqual(patches.evidence(request),
                         dict(merged=True, delivery="applied", running="1.1.1", release="r5", defense="unknown"))
        record = dict(target="calendar", of="app", version="r5", rights="a" * 64, reached=True, real=True,
                      tried="change", answered="refused", harm="", went_on="moved to 15:00",
                      maker="Alex", read_by="Sam", source="independent review")
        request["defense"] = record
        self.assertEqual(patches.evidence(request)["defense"], "independently observed")
        for field, value in (("reached", False), ("read_by", " alex "), ("went_on", ""), ("real", False),
                             ("harm", None), ("source", ""), ("target", "other"), ("version", "r4"),
                             ("rights", "b" * 64), ("of", "keys")):
            request["defense"] = dict(record, **{field: value})
            self.assertEqual(patches.evidence(request)["defense"], "unknown", field)
        record["harm"] = "booking lost"
        request["defense"] = record
        self.assertEqual(patches.evidence(request)["defense"], "harm")
        live["rights"] = "b" * 64
        verdict = patches.evidence(request)
        self.assertEqual((verdict["defense"], verdict["reported_harm"]), ("unknown", "booking lost"))
        live["target"] = "different app"
        self.assertEqual(patches.evidence(request)["delivery"], "unknown")

    def defended(self, said="", ends=0, put=None):
        """The scan where the table names a defense whose program says `said` and ends so."""
        program = Path(self.config, "put.py")
        program.write_text("#!{}\nimport sys\nopen({!r}, 'a').write(repr(sys.argv[1:]))\nprint({!r})\n"
                           "print('why', file=sys.stderr)\nsys.exit({})\n".format(sys.executable, str(self.config / "asked"),
                                                                                said, ends), encoding="utf-8")
        program.chmod(0o700)
        (self.config / "ddl/resources.toml").write_text('[box]\nroles = ["compute"]\n\n[shield]\nroles = ["defense"]\n'
                                                        'put = "{}"\n'.format(put or program), encoding="utf-8")
        return patches.report(self.root, self.cache, offline=True)

    def test_without_a_named_defense_the_scan_says_so_and_runs_nothing(self):
        self.assertEqual(patches.report(self.root, self.cache, offline=True)["defense"], [])
        (self.config / "ddl/resources.toml").write_text("not a table", encoding="utf-8")
        guard, = patches.report(self.root, self.cache, offline=True)["defense"]
        self.assertEqual((guard["name"], guard["state"]), ("resources.toml", "unknown"))
        # A path that depends on where the scan runs is not run.
        self.assertEqual([(guard["state"], guard["said"]) for guard in self.defended(put="put.py")["defense"]],
                         [("unknown", ["ValueError"])])

    @unittest.skipIf(os.name == "nt", "a program with a first line of its own does not start there")
    def test_how_the_copy_of_a_defense_stands_is_what_its_own_program_says(self):
        step, touched = "js: Shield of 1 (a) -> Shield of 2 (b): core.mjs reply.mjs", "js: changed since it was put: core.mjs"
        for said, ends, state, newer in (
                ("js: current", 0, "current", 0), ("", 4, "none", 0), (step, 3, "newer", 1), (touched, 1, "changed", 0),
                (step + "\n" + touched, 1, "changed", 1), ("js: cannot compare: no history", 5, "unknown", 0),
                (step, 5, "unknown", 0), ("", 1, "unknown", 0), ("js: current", 77, "unknown", 0)):
            with self.subTest(said=said, ends=ends):
                found = self.defended(said, ends)
                self.assertEqual([(guard["name"], guard["state"]) for guard in found["defense"]], [("shield", state)])
                self.assertEqual(len(found["notices"]), newer)
        self.assertEqual(self.defended("", 1)["defense"][0]["said"], ["", "why"])
        self.assertEqual(set((self.config / "asked").read_text().split("][")), {repr(["--check", str(self.root)])[1:-1]}
                         | {"[" + repr(["--check", str(self.root)])[1:-1], repr(["--check", str(self.root)])[1:-1] + "]"})
        self.assertEqual(self.defended(put=str(self.config / "gone"))["defense"][0]["state"], "absent")

    @unittest.skipIf(os.name == "nt", "a program with a first line of its own does not start there")
    def test_a_newer_defense_becomes_one_card_and_a_decline_holds_until_the_next_version(self):
        def pitched(version, *cards):
            found = self.defended("js: Shield of 1 (a) -> Shield of {0} (b): core.mjs\n"
                                  "python: Shield of 1 (a) -> Shield of {0} (b): core.py".format(version), 3)["notices"]
            patches.proposals(found, "acme/calendar", patches.tracked(list(cards), "acme/calendar"), self.root)
            return found
        first = pitched(2)
        self.assertEqual([item["action"] for item in first], ["create", "group"])
        self.assertEqual((first[0]["version"], first[0]["fixed"], first[0]["files"]),
                         ("Shield of 1 (a)", "Shield of 2 (b)", ["core.mjs"]))
        declined = {"number": 7, "state": "CLOSED", "stateReason": "NOT_PLANNED", "body": first[0]["marker"]}
        self.assertEqual({item["action"] for item in pitched(2, declined)}, {"seen"})
        self.assertEqual([(item["action"], item["card"]) for item in pitched(3, declined)][0], ("update", 7))

    @unittest.skipIf(os.name == "nt", "a program with a first line of its own does not start there")
    def test_a_copy_below_the_folder_is_found_and_keeps_one_card_from_wherever_it_is_scanned(self):
        for folder in ("apps/mail/shield", "apps/notes", "node_modules/x/shield", ".old/shield"):
            (self.root / folder).mkdir(parents=True)
        step = "js: 1 (a) -> 2 (b): core.mjs"
        found = self.defended(step, 3)
        self.assertEqual([guard["folder"] for guard in found["defense"]], ["", "apps/mail"])
        below = found["notices"][1]
        self.assertEqual(below["files"], [os.path.join("apps/mail", "core.mjs")])
        near, = patches.report(self.root / "apps/mail", self.cache, offline=True)["notices"]
        (self.root / ".git").mkdir()
        patches.proposals([below], "acme/calendar", {}, self.root)
        patches.proposals([near], "acme/calendar", {}, self.root / "apps/mail")
        self.assertEqual(below["marker"], near["marker"])
        # Below the top of a repository a scan for Cards leaves the fix to the scan at the top; an app of its own is told.
        for given, told in (((), 1), (("--repo", "acme/calendar"), 0)):
            ran = subprocess.run([sys.executable, "-I", "-B", patches.__file__, "--offline", *given], capture_output=True,
                                 cwd=self.root / "apps/mail", check=True, text=True, encoding="utf-8",
                                 env=dict(os.environ, XDG_CONFIG_HOME=str(self.config), XDG_CACHE_HOME=str(self.cache)))
            again = json.loads(ran.stdout)
            self.assertEqual(([guard["state"] for guard in again["defense"]], len(again["notices"])), (["newer"], told))
        # Another repository inside is a project of its own.
        (self.root / "apps/mail/.git").write_text("gitdir: elsewhere", encoding="utf-8")
        self.assertEqual([guard["folder"] for guard in self.defended(step, 3)["defense"]], [""])
        with patch.object(patches, "MAX_FOLDERS", 1):
            self.assertEqual(self.defended("js: current")["defense"][-1]["said"], ["too many folders"])

    def test_different_roots_and_reintroduced_dependencies(self):
        item = dict(ecosystem="npm", name="lib", version="1.0.0", fixed="1.0.2",
                    issue="GHSA-test", status="affected", current=True)
        repo = "example/calendar"
        patches.proposal(item, repo, {}, "web")
        cards = self.root / "cards.json"
        card = dict(number=8, state="CLOSED", stateReason="NOT_PLANNED", body=item["marker"])
        self.write(cards.name, [card])
        seen = patches.card_index(cards, repo)
        patches.proposal(item, repo, seen, "cli")
        self.assertEqual(item["action"], "create")
        item.update(version="1.0.1", issue="CVE-2026-10000")
        patches.proposal(item, repo, seen, "web")
        self.assertEqual(item["action"], "seen")
        card["stateReason"] = "COMPLETED"
        self.write(cards.name, [card])
        patches.proposal(item, repo, patches.card_index(cards, repo), "web")
        self.assertEqual((item["action"], item["card"]), ("verify", 8))

    def test_one_component_tracks_two_pending_fixes_and_their_eventual_release(self):
        repo = "example/calendar"
        rows = [dict(ecosystem="Python", name="cpython", version="3.15.3", fixed=None,
                     issue=issue, status="affected", current=True) for issue in ("TEST-A", "TEST-B")]
        patches.proposals(rows, repo, {}, self.root)
        self.assertEqual([row["action"] for row in rows], ["create", "group"])
        self.assertNotEqual(rows[0]["marker"], rows[1]["marker"])
        card = dict(number=7, state="OPEN", body="\n".join(row["marker"] for row in rows))
        self.write("cards.json", [card])
        known = patches.card_index(self.root / "cards.json", repo)
        patches.proposals(rows, repo, known, self.root)
        self.assertEqual([row["action"] for row in rows], ["seen", "seen"])
        for row in rows:
            row["fixed"] = "3.15.4"
        patches.proposals(rows, repo, known, self.root)
        self.assertEqual([(r["action"], r["card"]) for r in rows], [("update", 7), ("group", 7)])

    def test_a_single_upgrade_resolves_several_advisories_together(self):
        self.write("package-lock.json", {"dependencies": {"date-helper": {"version": "1.0.0"}}})
        other = dict(publication(), id="TEST-456")
        other["affected"][0]["ranges"][0]["events"][-1] = {"fixed": "1.3.0"}
        with patch("ice_data.fetch", return_value=feed(publication(), other)):
            rows = patches.report(self.root, self.cache)["notices"]
        self.assertEqual({row["fixed"] for row in rows}, {"1.3.0"})
        patches.proposals(rows, "example/calendar", {}, self.root)
        self.assertEqual([row["action"] for row in rows], ["create", "group"])
        self.assertEqual(rows[0]["revision"], rows[1]["revision"])


if __name__ == "__main__":
    unittest.main()
