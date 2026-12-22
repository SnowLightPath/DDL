"""The person sees what was built."""
import json
import pathlib
import unittest

import walk

DONE = "できました。3 つの月で動かしました。使って、気になることを言ってください。OK で Close します。"
MESSAGE = "注文一覧を月ごとに絞り込めるようにする"


class DoneShowsWhatWasBuiltTest(unittest.TestCase):

    def test_in_aria_the_result_is_told_with_nothing_from_the_gate(self):
        """In Aria, the lead says what was built in the experience's words and ends its turn: in either host the gate
        adds nothing and writes nothing."""
        project = walk.Project(runs_as="aria")
        self.addCleanup(project.close)
        project.write("src/app.py", "print('App')\n")
        record = project.transcript(walk.command("realize"), walk.wrote(DONE))
        self.assertEqual(project.heard("stop", None, record, last_assistant_message=DONE), [(0, "", "")] * 2)
        self.assertFalse((project.root / ".ddl").exists() or (project.root / ".git").exists())

    def test_in_sonata_the_result_comes_with_the_diff_and_message_to_commit(self):
        """In Sonata, what was built is shown with the prepared review: every changed file and the exact message.
        Until the person answers it, nothing is committed."""
        project = walk.Project(runs_as="sonata")
        self.addCleanup(project.close)
        plan = project.prepare(kind="plan", grant=walk.mandate(["src/**", "design.md"], ["test"]))
        record = project.principal_answers(plan, walk.labels(plan)[0], before=walk.command("realize"))
        project.write("src/app.py", "print('App')\n")
        project.write("design.md", (project.root / "design.md").read_text(encoding="utf-8") + "\n- 月を選ぶ。\n")
        project.git("add", "-A")
        commit = "git commit --cleanup=verbatim -m " + MESSAGE
        review = project.git_review(json.dumps({"language": "ja", "operations": [
            {"cwd": str(project.root), "command": commit}]}))
        shown = pathlib.Path(review["report"]).read_text(encoding="utf-8")
        for part in (MESSAGE, '"design.md"', '"src/app.py"'):
            self.assertIn(part, shown)
        found = project.hook("pre-tool-use", commit, record)
        self.assertEqual(found[0], "deny", found)
        self.assertEqual(project.git("rev-list", "--count", "main"), "1")


if __name__ == "__main__":
    unittest.main()
