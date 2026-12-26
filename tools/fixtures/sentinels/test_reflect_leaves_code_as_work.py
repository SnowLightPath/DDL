"""Code that left the experience is not rewritten by /reflect: it stays as the next work."""
import json
import unittest

import walk

TITLE = "注文一覧を月で絞れない"
BODY = "デザインの文: 一覧の上で月を選ぶと、その月の注文だけが出る。\n離れた所: src/app.pyの一覧に月を選ぶ所が無い。\n"
QUEUE = "python3 \"$HOME/.claude/hooks/ddl_gate.py\" queue --title '{}' --body-file card.md --language ja".format(TITLE)


class ReflectLeavesCodeAsWorkTest(unittest.TestCase):

    def project(self, **fields):
        project = walk.Project(**fields)
        self.addCleanup(project.close)
        project.write("card.md", BODY)
        return project, project.kept(project.root, walk.SESSION, walk.command("reflect"))

    def test_code_that_left_the_experience_becomes_a_queued_card_with_no_question(self):
        """In a project that keeps its Cards on GitHub, with a Turn contract or without one, a typed /reflect puts a place
        where the code has left the experience on a Card labeled Queued; the gate asks nothing, and a commit of the code
        is no part of it."""
        for turn, label in ((False, "Queued"), (True, "todo")):
            with self.subTest(turn=turn):
                project, record = self.project(turn=turn)
                found = project.hook("pre-tool-use", QUEUE, record)
                self.assertEqual(found[0], "allow", found)
                project.gh_answer("issue", "create", 47)
                code, out, err = project.gate("queue", "--title", TITLE, "--body-file", "card.md", "--language", "ja",
                                              session=walk.SESSION)
                self.assertEqual((code, err), (0, ""), out)
                made = json.loads(out)
                self.assertEqual((made["card"], made["repo"]), (47, "owner/repo"))
                self.assertIn("issue create --repo owner/repo --title {} --body-file card.md --label {}".format(
                    TITLE, label), project.gh_calls())
                project.write("src/app.py", "print('months')\n")
                project.git("add", "src/app.py")
                self.assertEqual(project.hook("pre-tool-use", "git commit -m 'Add the months'", record)[0], "deny")

    def test_where_no_card_is_kept_none_is_made(self):
        """In Sonata, which keeps no Card, the gate lets no Card through and makes none: the report says the place."""
        project, record = self.project(runs_as="sonata")
        for left in ("", "\n## GitHub\n\n- Repository: owner/repo\n"):  # one a project keeps from its days as Symphony
            with self.subTest(left=left):
                notebook = project.root / "design.md"
                notebook.write_text(notebook.read_text(encoding="utf-8") + left, encoding="utf-8")
                self.assertEqual(project.hook("pre-tool-use", QUEUE, record), (None, None))
                code, out, err = project.gate("queue", "--title", TITLE, "--body-file", "card.md",
                                              session=walk.SESSION)
                self.assertEqual((code, out), (2, ""))
                self.assertIn("runs as Sonata, which keeps no Card", err)
                self.assertEqual(project.gh_calls(), [])


if __name__ == "__main__":
    unittest.main()
