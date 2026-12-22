"""The person says what bothers them, and it is fixed."""
import json
import unittest

import walk

SAID = "月の並びを新しい順にして。あと件数も出して"
COMMIT = "git commit --cleanup=verbatim -m 注文一覧を月ごとに絞り込めるようにする"


class SayItAndItIsFixedTest(unittest.TestCase):

    def test_in_aria_the_words_are_fixed_in_the_same_conversation_in_silence(self):
        """In Aria, the person just says it; the lead fixes it, brings the design doc in line and leaves a line for
        what stays unfixed: in either host the gate says nothing at any call."""
        project = walk.Project(runs_as="aria")
        self.addCleanup(project.close)
        record = project.transcript(walk.said(SAID))
        fixed = {"file_path": str(project.root / "src" / "app.py"), "content": "print('Months, newest first')\n"}
        notebook = {"file_path": str(project.root / "design.md"), "old_string": "each pitch in it.\n",
                    "new_string": "each pitch in it.\n- 月は新しい順。\n\nLeft: 件数の色\n"}
        for event, call, tool, fields in (
                ("user-prompt-submit", None, "Bash", {"prompt": SAID}),
                ("pre-tool-use", fixed, "Write", {}), ("pre-tool-use", notebook, "Edit", {}),
                ("stop", None, "Bash", {"last_assistant_message": "直しました: 月は新しい順、件数を月の横に出す。"})):
            self.assertEqual(project.heard(event, call, record, tool, **fields), [(0, "", "")] * 2, event)
        self.assertFalse((project.root / ".ddl").exists() or (project.root / ".git").exists())

    def test_in_sonata_each_fix_needs_the_review_shown_again(self):
        """In Sonata, a fix after the review changes what would be committed: an OK to the review shown before the fix
        commits nothing, and the review shown again, with the fix in it, is the one that counts."""
        project = walk.Project(runs_as="sonata")
        self.addCleanup(project.close)
        plan = project.prepare(kind="plan", grant=walk.mandate(["src/**", "design.md"], ["test"]))
        record = project.principal_answers(plan, walk.labels(plan)[0], before=walk.command("realize"))
        project.write("src/app.py", "print('App')\n")
        project.git("add", "-A")
        operations = json.dumps({"language": "ja", "operations": [{"cwd": str(project.root), "command": COMMIT}]})
        before = project.git_review(operations)
        old = project.transcript(walk.git_reviewed(before, before["question"]["options"][0]))
        self.assertEqual(project.hook("user-prompt-submit", None, project.transcript(walk.said(SAID)), prompt=SAID)[0],
                         None)
        edit = {"file_path": str(project.root / "src" / "app.py"), "old_string": "App", "new_string": "Months"}
        self.assertEqual(project.hook("pre-tool-use", edit, record, tool="Edit")[0], "allow")
        project.write("src/app.py", "print('Months')\n")
        project.git("add", "-A")
        found = project.hook("pre-tool-use", COMMIT, old)
        self.assertEqual(found[0], "deny", found)
        again = project.git_review(operations)
        self.assertNotEqual(again["reviewId"], before["reviewId"])
        found = project.hook("pre-tool-use", COMMIT, project.transcript(
            walk.git_reviewed(again, again["question"]["options"][0])))
        self.assertEqual(found[0], "allow", found)


if __name__ == "__main__":
    unittest.main()
