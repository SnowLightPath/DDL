"""When the lower pull request merges, the one built on it is moved to main before the lower branch goes."""
import unittest

import walk

MERGE = "gh pr merge 38 --repo owner/repo --match-head-commit {} --merge --delete-branch"
RETARGET = "gh pr edit 41 --repo owner/repo --base main"


class StackedPullRequestRetargetedBeforeDeleteTest(unittest.TestCase):

    def test_the_lower_branch_is_deleted_only_after_the_upper_targets_main(self):
        """The principal merges pull request #38 while #41 is built on its branch: the merge that would delete that branch,
        and so close #41, is refused, naming the retarget; once #41 targets main, the same merge passes."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.started(project.transcript(walk.said("おはよう")))
        project.built_after_go(38, "card/38-x")
        head = project.commit_on("card/38-x", {"src/app.py": "print('App')\n"}, "Build the screen")
        project.gh_answer("pr", 38, {"number": 38, "headRefOid": head, "headRefName": "card/38-x", "state": "OPEN",
                                     "files": [{"path": "src/app.py", "additions": 1, "deletions": 0}]})
        project.gh_answer("pr", "list", [{"number": 41}])
        out = project.prepare(pr={"number": 38, "head": head, "pitch": "build"})
        record = project.principal_answers(out, "マージ")
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("pull request #41 is built on card/38-x", found[1])
        self.assertIn(RETARGET, found[1])
        found = project.hook("pre-tool-use", RETARGET, record)
        self.assertEqual(found[0], "allow", found)
        project.gh_answer("pr", "list", [])
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn(out["reportId"], found[1])


if __name__ == "__main__":
    unittest.main()
