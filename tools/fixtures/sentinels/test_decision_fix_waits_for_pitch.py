"""A fix that needs a decision waits for the next morning's build pitch."""
import unittest

import walk

MERGE = "gh pr merge 31 --repo owner/repo --match-head-commit {} --merge"
COUNT = "A count of the open things stands above the list."
COUNT_JA = "開いているものの数が一覧の上に立つ。"
COUNTED = {"src/app.py": "print('App')\nprint('3 open')\n"}


class DecisionFixWaitsForPitchTest(unittest.TestCase):

    def test_a_fix_that_changes_the_design_doc_waits_for_the_build_pitch(self):
        """A fix the principal said in the Turn that also changes the design is not merged without asking, even after
        another model's Impact review cleared it: it waits for the build pitch."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        run, record = project.turn_begun()
        notebook = (project.root / "design.md").read_text(encoding="utf-8").replace(
            "decides each pitch in it.\n", "decides each pitch in it.\n- The principal hears the app start.\n")
        head = project.fix_reviewed(run, 12, 31, {"src/app.py": "print('App')\n", "design.md": notebook})
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("waits for the build pitch: it changes the design or its history", found[1])

    def test_a_visible_change_no_sentence_says_is_pitched_with_its_sentence_first(self):
        """A fix the principal said in the Turn also puts a count above the list, which no Experience sentence says.
        Another model's Impact review names it, so the fix is not merged without asking, and the refusal says what was
        seen. The lead writes the sentence in the design on the same branch. The build pitch is refused while the pull
        request's body does not hold that sentence, naming it, and while the question, in the principal's language, opens
        with a sentence in the design's; with its translation below it in the body and first in the question, the
        principal is asked, and their approval lets that head in."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        run, record = project.turn_begun()
        seen = {"place": "src/app.py:2", "seen": "a count stands above the list", "sentence": None}
        head = project.fix_reviewed(run, 12, 31, COUNTED, serves=(), unwritten=[seen])
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("a count stands above the list", found[1])
        self.assertIn("then pitch the build", found[1])

        notebook = (project.root / "design.md").read_text(encoding="utf-8").replace(
            "decides each pitch in it.\n", "decides each pitch in it.\n\n1. **{}**\n".format(COUNT))
        head = project.commit_on("card/12-fix", {"design.md": notebook}, "Write the sentence of the count")
        built = "Built: the app prints the count. Try it: `python3 src/app.py`.\n"
        pull = {"number": 31, "headRefOid": head, "headRefName": "card/12-fix", "baseRefName": "main", "state": "OPEN",
                "isDraft": False, "body": built,
                "files": [{"path": path, "additions": 1, "deletions": 0} for path in (*COUNTED, "design.md")]}
        project.gh_answer("pr", 31, pull)
        question = {"language": "ja", "decision": "このピッチをどうするか", "recommendation": "承認する",
                    "consequence": "答えのとおりに進む", "detail": "## Pitch\n\nWhat the pull request holds.\n",
                    "pr": {"number": 31, "head": head, "pitch": "build"}}
        code, out, err = project.gate("prepare-report", "--runtime", "claude", stdin=question)
        self.assertEqual(code, 2, out)
        self.assertIn(COUNT, err)

        project.gh_answer("pr", 31, dict(pull, body="Added:\n\n- {}\n\n{}".format(COUNT, built)))
        code, out, err = project.gate("prepare-report", "--runtime", "claude", stdin=question)
        self.assertEqual(code, 2, out)  # the question itself does not show the sentence yet
        self.assertIn(COUNT, err)

        question["decision"] = "「{}」を今の体験にする。card/12-fix → main、2ファイル".format(COUNT)
        code, out, err = project.gate("prepare-report", "--runtime", "claude", stdin=question)
        self.assertEqual(code, 2, out)  # the design's sentence is English, and the principal is asked in Japanese
        self.assertIn("（訳）", err)

        project.gh_answer("pr", 31, dict(pull, body="Added:\n\n> {}\n\n訳: {}\n\n{}".format(COUNT, COUNT_JA, built)))
        question["decision"] = "{}（訳）を今の体験にする。card/12-fix → main、2ファイル".format(COUNT_JA)
        question["detail"] = "## Pitch\n\n{}\n".format(COUNT)
        record = project.principal_answers(project.prepare(**question), "承認する", before=walk.said("ピッチを見せて"))
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "allow", found)


if __name__ == "__main__":
    unittest.main()
