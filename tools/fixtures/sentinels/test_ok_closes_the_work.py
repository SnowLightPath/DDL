"""The person says OK, and the work closes."""
import json
import unittest

import walk

MESSAGE = "注文一覧を月ごとに絞り込めるようにする"
COMMIT = "git commit --cleanup=verbatim -m " + MESSAGE


class OkClosesTheWorkTest(unittest.TestCase):

    def test_in_aria_ok_leaves_the_design_doc_as_the_only_record(self):
        """In Aria, OK closes the work: in either host the gate says nothing, and the folder ends with the design doc
        as its only record, no history and no Git."""
        project = walk.Project(runs_as="aria")
        self.addCleanup(project.close)
        record = project.transcript(walk.said("OK"))
        closed = "Close しました。design.md がいまの形です。Git は触っていません。"
        for event, fields in (("user-prompt-submit", {"prompt": "OK"}), ("stop", {"last_assistant_message": closed})):
            self.assertEqual(project.heard(event, None, record, **fields), [(0, "", "")] * 2, event)
        self.assertEqual(sorted(path.name for path in project.root.iterdir()),
                         [".claude", "AGENTS.md", "design.md", "src"])
        self.assertEqual([path.name for path in (project.tmp / "state").iterdir()], [walk.SESSION + ".project"])

    def test_in_sonata_ok_commits_exactly_what_was_shown_and_pushes_nothing(self):
        """In Sonata, OK to the review is the commit: exactly the shown files with the shown message become one commit
        on main. A push still needs its own review, and nothing goes to GitHub."""
        project = walk.Project(runs_as="sonata")
        self.addCleanup(project.close)
        plan = project.prepare(kind="plan", grant=walk.mandate(["src/**", "design.md"], ["test"]), options=[
            {"label": "いいね", "description": "このまま作ります。"},
            {"label": "修正", "description": "作らずに、直してほしいことを言います。"}])
        project.principal_answers(plan, "いいね", before=walk.command("realize"))
        project.write("src/app.py", "print('App')\n")
        project.git("add", "-A")
        review = project.git_review(json.dumps({"language": "ja", "operations": [
            {"cwd": str(project.root), "command": COMMIT}]}))
        self.assertEqual(review["question"]["options"][0], "OK")
        record = project.transcript(walk.said("見せて"), walk.git_reviewed(review, "OK"))
        found = project.hook("pre-tool-use", COMMIT, record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn(review["reviewId"], found[1])
        project.git("commit", "-q", "--cleanup=verbatim", "-m", MESSAGE)
        self.assertEqual(project.git("log", "--format=%s", "main"), MESSAGE + "\nStart the app")
        self.assertEqual(project.git("show", "--name-only", "--format=", "HEAD"), "src/app.py")
        found = project.hook("pre-tool-use", "git push origin main", record)
        self.assertEqual(found[0], "deny", found)
        self.assertEqual(project.gh_calls(), [])


if __name__ == "__main__":
    unittest.main()
