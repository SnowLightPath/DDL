"""An approval stands when main moves: the pull request brings main in and merges without asking again, also when
main holds part of what the principal saw in it."""
import subprocess
import unittest

import walk

MERGE = "gh pr merge 13 --repo owner/repo --match-head-commit {} --merge"


class MergeAnswerStandsTest(unittest.TestCase):

    def test_main_brought_in_with_a_resolved_conflict_merges_once_another_model_cleared_it(self):
        """A Stage's pull request is approved; main then takes another pull request that changes the same file.
        The Stage brings main in and resolves the conflict, which changes its own change; until another model's
        review clears the new head the merge waits, saying so in one line, and then it goes through on the answer
        already given, with a line in the ledger saying the answer was carried."""
        project = walk.Project()
        self.addCleanup(project.close)
        out = project.prepare(kind="plan", card=project.proposed("card/12-idea", "The idea works."),
                              grant=walk.mandate(["src/**", *walk.NOTES], ["test", "commit", "pr"]))
        record = project.principal_answers(out, "進める")
        run = project.lead_run(out["reportId"], record)
        answered = project.commit_on("card/12-idea", {"src/app.py": "print('Idea')\n"}, "Build the idea")
        project.git("checkout", "-q", "main")
        project.gh_answer("pr", "list", [{"number": 13, "headRefName": "card/12-idea", "baseRefName": "main",
                                          "isDraft": False}])
        record = project.principal_answers(project.prepare(pr={"number": 13, "head": answered, "pitch": "build"}),
                                           "承認する", before=walk.said("ピッチを見せて"))
        project.commit_on("card/11-load", {"src/app.py": "print('Loaded')\n"}, "Load the list")
        project.git("checkout", "-q", "main")
        project.git("merge", "-q", "--no-ff", "-m", "Merge pull request #10 from owner/card/11-load", "card/11-load")
        project.git("push", "-q", "origin", "main")
        project.git("checkout", "-q", "card/12-idea")
        brought = subprocess.run(["git", "-C", str(project.root), "merge", "-q", "--no-commit", "--no-ff",
                                  "origin/main"], capture_output=True, env=project.env)
        self.assertEqual(brought.returncode, 1, "main should conflict in src/app.py")
        project.write("src/app.py", "print('Idea, loaded')\n")
        project.git("add", "src/app.py")
        project.git("commit", "-q", "-m", "Bring main in")
        head = project.git("rev-parse", "HEAD")
        waits = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(waits[0], "deny", waits)
        self.assertIn("does not carry to {} yet: no other model's review cleared {}".format(head[:7], head[:7]),
                      waits[1])
        project.turn(run, "version", "1", "I1", *walk.served("The idea works."))
        reviewed = project.turn(run, "review", "1")
        self.assertTrue(reviewed.get("verified"), reviewed)
        project.git("checkout", "-q", "main")
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn("carried from {}".format(answered[:7]), found[1])
        self.assertEqual([(line["number"], line["from"], line["to"]) for line in project.ledger()
                          if line["kind"] == "merge-carried"], [(13, answered, head)])

    def test_an_answer_stands_when_main_took_the_same_line_first(self):
        """#12 and #13 word one line of a scene alike, and #13 adds a sentence to another scene; the principal
        approves both. #12 goes in, and the lead brings main into #13, whose change is smaller now: its notebook is the one
        the principal saw, so #13 merges on the answer given once another model's review clears the new head. Where the
        added sentence is worded otherwise in a later resolution, the refusal names it, and the principal is asked."""
        project = walk.Project()
        self.addCleanup(project.close)
        scenes = "\n### A\n\n- The list opens on today.\n\n### B\n\n- A pitch is one line.\n"
        text = (project.root / "design.md").read_text(encoding="utf-8").replace("\n## GitHub", scenes + "\n## GitHub", 1)
        project.commit_on("main", {"design.md": text}, "Write the scenes")
        project.git("push", "-q", "origin", "main")
        alike = text.replace("opens on today", "opens on today's first errand")
        project.commit_on("card/11-list", {"design.md": alike}, "Word the list")
        project.git("checkout", "-q", "main")
        second = alike.replace("is one line.\n", "is one line.\n- Its page opens beside it.\n")
        answered = project.commit_on("card/12-idea", {"design.md": second}, "Word the list and the pitch")
        project.git("checkout", "-q", "main")
        project.gh_answer("pr", "list", [{"number": 13, "headRefName": "card/12-idea", "baseRefName": "main",
                                          "isDraft": False}])
        out = project.prepare(kind="plan", grant=walk.mandate(["src/**", *walk.NOTES], ["test", "commit", "pr"]))
        run = project.lead_run(out["reportId"], project.principal_answers(out, walk.labels(out)[0]))
        record = project.principal_answers(project.prepare(pr={"number": 13, "head": answered, "pitch": "build"}),
                                           "承認する", before=walk.said("ピッチを見せて"))
        project.git("merge", "-q", "--no-ff", "-m", "Merge pull request #12 from owner/card/11-list", "card/11-list")
        project.git("push", "-q", "origin", "main")
        project.git("checkout", "-q", "card/12-idea")
        project.git("merge", "-q", "--no-edit", "origin/main")
        head = project.git("rev-parse", "HEAD")
        self.assertEqual((project.root / "design.md").read_text(encoding="utf-8"), second)  # what the principal saw
        waits = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(waits[0], "deny", waits)
        self.assertIn("does not carry to {} yet: no other model's review cleared {}".format(head[:7], head[:7]),
                      waits[1])
        project.turn(run, "version", "1", "I1", *walk.served("Its page opens beside it."))
        self.assertTrue(project.turn(run, "review", "1").get("verified"))
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn("carried from {}".format(answered[:7]), found[1])

        project.write("design.md", second.replace("opens beside it", "opens before it"))
        project.git("add", "design.md")
        project.git("commit", "-q", "--amend", "-m", "Bring main in")
        other = project.git("rev-parse", "HEAD")
        refused = project.hook("pre-tool-use", MERGE.format(other), record)
        self.assertEqual(refused[0], "deny", refused)
        self.assertIn("Experience changed: it now puts in “- Its page opens before it.”; pitch it again", refused[1])


if __name__ == "__main__":
    unittest.main()
