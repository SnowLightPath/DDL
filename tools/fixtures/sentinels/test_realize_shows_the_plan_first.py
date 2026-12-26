"""The person sees the plan with /realize."""
import unittest

import walk

PLAN = "計画: 絞り込みの処理と一覧の画面を直し、月を 3 つ選んで動かして確認します。これで作りますか"


class RealizeShowsThePlanFirstTest(unittest.TestCase):

    def test_in_aria_the_plan_is_a_few_lines_and_a_plain_question(self):
        """In Aria, /realize shows a plan of a few lines and asks plainly; in either host no gate text appears and
        nothing is written."""
        project = walk.Project(runs_as="aria")
        self.addCleanup(project.close)
        record = project.transcript(walk.command("realize"), walk.wrote(PLAN))
        asked = {"questions": [{"question": "これで作りますか", "header": "計画", "multiSelect": False, "options": [
            {"label": "いいね", "description": "作る"}, {"label": "修正", "description": "計画を直す"}]}]}
        for event, call, tool, fields in (("user-prompt-submit", None, "Bash", {"prompt": "/realize"}),
                                          ("pre-tool-use", {"file_path": str(project.root / "design.md")}, "Read", {}),
                                          ("pre-tool-use", asked, "AskUserQuestion", {}),
                                          ("stop", None, "Bash", {"last_assistant_message": PLAN})):
            self.assertEqual(project.heard(event, call, record, tool, **fields), [(0, "", "")] * 2, event)
        self.assertFalse((project.root / ".ddl").exists() or (project.root / ".git").exists())

    def test_in_sonata_nothing_is_built_before_the_answer_and_no_pull_request_is_planned(self):
        """In Sonata, the plan asks for its mandate in one question; until the answer no file is changed, and a plan
        that would open a Card or a pull request cannot be asked at all, as there is no GitHub repository."""
        project = walk.Project(runs_as="sonata")
        self.addCleanup(project.close)
        for classes in (["test", "pr"], ["test", "card"]):
            with self.assertRaisesRegex(AssertionError, "no ## GitHub"):
                project.prepare(kind="plan", grant=walk.mandate(["src/**", "design.md"], classes))
        out = project.prepare(kind="plan", grant=walk.mandate(["src/**", "design.md"], ["test"]),
                              decision="この計画で作るか", recommendation="作る", consequence="ファイル 3 つ、コミット 1 つ")
        choices = [option["label"] for option in out["nativeRequest"]["questions"][0]["options"]]
        self.assertEqual(choices, ["いいね", "修正"])  # the page's words, with no options given
        waiting =project.transcript(walk.command("realize"), walk.prepared(out), walk.asked(out))
        edit = {"file_path": str(project.root / "src" / "app.py"), "old_string": "app", "new_string": "App"}
        found = project.hook("pre-tool-use", edit, waiting, tool="Edit")
        self.assertEqual(found[0], "deny", found)
        self.assertIn(out["reportId"], found[1])
        self.assertEqual(project.gh_calls(), [])


if __name__ == "__main__":
    unittest.main()
