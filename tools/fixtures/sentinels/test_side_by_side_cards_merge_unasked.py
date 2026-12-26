"""Cards that share no file are built side by side, and each fix merges on its own."""
import unittest

import walk

MERGE = "gh pr merge {} --repo owner/repo --match-head-commit {} --merge"


class SideBySideCardsMergeUnaskedTest(unittest.TestCase):

    def test_two_cards_built_side_by_side_each_merge_without_a_pitch(self):
        """In a live Turn, two Cards the principal said are built side by side, each on its own branch from the same main,
        each fix in line with a standing Experience sentence; its Impact review starts where its branch left main and
        clears it, and each pull request merges without asking the principal."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        run, record = project.turn_begun()
        start = project.git("rev-parse", "main")
        first = project.fix_reviewed(run, 12, 31, {"src/app.py": "print('App')\n"})
        project.gh_answer("issue", "create", 13)
        project.turn(run, "card", "C13", "--new", "Fix the save screen", "--body-file", str(project.bin / "card-body.md"))
        second = project.commit_on("card/13-fix", {"src/save.py": "print('Saved')\n"}, "Fix the save screen")
        self.assertEqual(project.git("merge-base", first, second), start)
        project.gh_answer("pr", "list", [
            {"number": 31, "headRefName": "card/12-fix", "headRefOid": first, "baseRefName": "main"},
            {"number": 32, "headRefName": "card/13-fix", "headRefOid": second, "baseRefName": "main"}])
        project.turn(run, "version", "1.2", "C13", *walk.served(walk.SENTENCE))
        reviewed = project.turn(run, "review", "1.2")
        self.assertTrue(reviewed.get("verified"), reviewed)
        self.assertEqual(reviewed.get("unwritten"), 0, reviewed)
        self.assertEqual(reviewed.get("base"), start, reviewed)
        project.gh_answer("pr", 32, {"number": 32, "headRefOid": second, "headRefName": "card/13-fix", "state": "OPEN",
                                     "files": [{"path": "src/save.py", "additions": 1, "deletions": 0}]})
        project.gh_answer("issue", 13, {"labels": [{"name": "doing"}]})
        for number, head in ((31, first), (32, second)):
            found = project.hook("pre-tool-use", MERGE.format(number, head), record)
            self.assertEqual(found[0], "allow", found)


if __name__ == "__main__":
    unittest.main()
