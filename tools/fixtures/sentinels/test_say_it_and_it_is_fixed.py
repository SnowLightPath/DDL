"""The person says what bothers them, and it is fixed."""
import json
import unittest

import walk

SAID = "月の並びを新しい順にして。あと件数も出して"
AGREED = "一覧の上で月を選ぶと、その月の注文だけが表示される。"
AFTER = AGREED + "月は新しい順に並び、月の横に注文の件数が表示される。"
CHANGED = "体験の文が変わります。\n前: {}\n後: {}\n消える文: なし。".format(AGREED, AFTER)
DONE = "直しました。3つの月で動かし、月が新しい順に並んで件数が出ることを見ました。"
# The steps of a correction, by the words with which the realize command tells them.
STEPS = {"return the sentences that change": "sentence", "wait for the yes": "yes",
         "write them in the notebook": "notebook", "fix what was built": "built"}
COMMIT = "git commit --cleanup=verbatim -m 注文一覧を月ごとに絞り込めるようにする"


class SayItAndItIsFixedTest(unittest.TestCase):

    def test_in_aria_the_words_are_fixed_in_the_same_conversation_in_silence(self):
        """In Aria, the principal just says it. The lead, step by step as the realize command tells it, returns the
        sentence that changes, before and after, and waits. The principal says "OK". Then it writes the sentence in the
        design with a line for what stays unfixed, fixes what was built, and only then reports: at each edit the
        principal has said yes to the sentence already, and the page changes under a design that says it. In either host the gate says nothing at any call."""
        project = walk.Project(runs_as="aria")
        self.addCleanup(project.close)
        design, page = project.root / "design.md", project.root / "src" / "app.py"
        project.write("design.md", design.read_text(encoding="utf-8") + "\n- " + AGREED + "\n")
        project.write("src/app.py", "print('Months')\n")
        told = (walk.TOOLS.parent / "skills/realize/SKILL.md").read_text(encoding="utf-8")
        told = told[told.index("In Aria, the Outcome shows"):].partition("\n")[0]
        steps = [STEPS[words] for words in sorted(STEPS, key=told.index)]
        self.assertEqual(steps, ["sentence", "yes", "notebook", "built"])
        edits = {"notebook": ("Edit", design, AGREED, AFTER + "\n\nLeft: 件数の色"),
                 "built": ("Edit", page, "'Months'", "'Months, newest first'")}
        entries, seen, agreed = [walk.said(SAID)], [], False

        def silent(event, call=None, tool="Bash", **fields):
            self.assertEqual(project.heard(event, call, project.transcript(*entries), tool, **fields),
                             [(0, "", "")] * 2, event)

        silent("user-prompt-submit", prompt=SAID)
        for step in steps:
            if step == "sentence":
                entries.append(walk.wrote(CHANGED))
                silent("stop", last_assistant_message=CHANGED)
            elif step == "yes":
                entries.append(walk.said("OK"))
                agreed = True
                silent("user-prompt-submit", prompt="OK")
            else:
                tool, path, old, new = edits[step]
                silent("pre-tool-use", {"file_path": str(path), "old_string": old, "new_string": new}, tool)
                path.write_text(path.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
            # what the principal has read, whether they said yes, what the design says and what is built, after this step
            read = json.dumps(entries, ensure_ascii=False)
            seen.append(("前: " + AGREED in read and "後: " + AFTER in read, agreed,
                         AFTER in design.read_text(encoding="utf-8"),
                         "newest first" in page.read_text(encoding="utf-8")))
        self.assertEqual(seen, [(True, False, False, False), (True, True, False, False), (True, True, True, False),
                                (True, True, True, True)])
        entries.append(walk.wrote(DONE))
        silent("stop", last_assistant_message=DONE)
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
        old = project.transcript(walk.git_reviewed(before, walk.labels(before)[0]))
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
            walk.git_reviewed(again, walk.labels(again)[0])))
        self.assertEqual(found[0], "allow", found)


if __name__ == "__main__":
    unittest.main()
