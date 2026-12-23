"""A project's Watch reads the records of use and its own conversations and writes Cards only to its own private source."""
import json
import re
import shlex
import unittest

import walk

TITLE = "The same check failed three times in a row"
BODY = "The same check failed three times in a row after the last delivery.\n"


class ProjectWatchOwnCardsTest(unittest.TestCase):

    def test_a_watch_raises_cards_in_its_own_repository_and_nowhere_else(self):
        """A project's Watch may raise a Card in the repository its design doc names, and a Card it would raise in
        another repository is refused."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        watch = project.watch_opened(project.root)
        found = project.hook("pre-tool-use", project.card_call("owner/repo", TITLE, BODY), watch)
        self.assertEqual(found[0], "allow", found)
        found = project.hook("pre-tool-use", project.card_call("owner/ddl", TITLE, BODY), watch)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("`--repo owner/ddl` is no Card call", found[1])
        self.assertIn("`--repo owner/repo`", found[1])

    def test_a_new_record_of_use_becomes_a_card_of_the_project(self):
        """A record the product's real use left is listed by the Watch's reading, by its name and never its text, and
        the Card the Watch raises for what it read there is kept as the project's own; the next reading does not list
        that record again."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        watch = project.watch_opened(project.root)
        record = project.tmp / "home" / "Documents" / "App" / "runs" / "export.log"
        record.parent.mkdir(parents=True)
        record.write_text("The export of a person's letter stopped halfway.\n", encoding="utf-8")

        def read():
            code, out, err = project.gate("watch", "scan", session=walk.SESSION)
            self.assertEqual((code, err), (0, ""), out)
            return out
        out = read()
        self.assertIn("Records of use: 1 new (", out)
        self.assertIn("/runs/export.log", out)
        self.assertNotIn("letter", out)
        mark = "<!-- ddl-watch key=field-export-stops project={} -->".format(
            re.search(r"project=([0-9a-f]{16})\)", out)[1])
        card = project.card_call("owner/repo", "The export stops halfway", "In 1 of 1 new records the export stopped "
                                                                           "in src/app.py.\n\n" + mark + "\n")
        found = project.hook("pre-tool-use", card, watch)
        self.assertEqual(found[0], "allow", found)
        project.gh_answer("issue", "create", 46)
        printed = project.gh(*shlex.split(card)[1:])
        project.hook("post-tool-use", card, watch,
                     tool_response={"stdout": printed, "stderr": "", "interrupted": False, "isImage": False})
        rows = [json.loads(line) for line in
                (project.tmp / "grants" / "watch" / "cards.jsonl").read_text(encoding="utf-8").splitlines()]
        self.assertEqual([(row["card"], row["repo"], row["project"], row["key"]) for row in rows],
                         [(46, "owner/repo", str(project.root), "field-export-stops")])
        self.assertIn("Records of use: none new", read())


if __name__ == "__main__":
    unittest.main()
