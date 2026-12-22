"""A Merge answer stands when main moves: the pull request brings main in and merges without asking again."""
import subprocess
import unittest

import walk

MERGE = "gh pr merge 13 --repo owner/repo --match-head-commit {} --merge"


class MergeAnswerStandsTest(unittest.TestCase):

    def test_main_brought_in_with_a_resolved_conflict_merges_once_another_model_cleared_it(self):
        """A Stage's pull request is answered Merge; main then takes another pull request that changes the same file.
        The Stage brings main in and resolves the conflict, which changes its own change; until another model's
        review clears the new head the merge waits, saying so in one line, and then it goes through on the answer
        already given, with a line in the ledger saying the answer was carried."""
        project = walk.Project()
        self.addCleanup(project.close)
        proposal = project.commit_on("card/12-idea", {
            "design.md": (project.root / "design.md").read_text(encoding="utf-8") + "\n- The idea works.\n",
            "design-history.md": "# History\n\n- Why the idea.\n"}, "Write the proposal")
        out = project.prepare(kind="plan", pr={"number": 13, "head": proposal, "pitch": "proposal"},
                              grant=walk.mandate(["src/**"], ["test", "commit", "pr"]))
        record = project.principal_answers(out, "進める")
        run = project.lead_run(out["reportId"], record)
        answered = project.commit_on("card/12-idea", {"src/app.py": "print('Idea')\n"}, "Build the idea")
        project.git("checkout", "-q", "main")
        project.gh_answer("pr", "list", [{"number": 13, "headRefName": "card/12-idea", "baseRefName": "main",
                                          "isDraft": False}])
        record = project.principal_answers(project.prepare(pr={"number": 13, "head": answered, "pitch": "build"}),
                                           "マージ", before=walk.said("ピッチを見せて"))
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
        project.turn(run, "version", "1", "I1")
        reviewed = project.turn(run, "review", "1")
        self.assertTrue(reviewed.get("verified"), reviewed)
        project.git("checkout", "-q", "main")
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn("carried from {}".format(answered[:7]), found[1])
        self.assertEqual([(line["number"], line["from"], line["to"]) for line in project.ledger()
                          if line["kind"] == "merge-carried"], [(13, answered, head)])


if __name__ == "__main__":
    unittest.main()
