"""A pull request the principal does not approve leaves their list, is fixed on its branch, and is asked again."""
import shlex
import unittest

import walk

CLOSE = "gh pr close 13 --repo owner/repo"
REOPEN = "gh pr reopen 13 --repo owner/repo"
MERGE = "gh pr merge 13 --repo owner/repo --match-head-commit {} --merge"
DELETE = "git push origin --delete card/12-idea"


class NotApprovedIsFixedAndOpenedAgainTest(unittest.TestCase):

    def pull(self, project, head, state="OPEN"):
        project.gh_answer("pr", 13, {"number": 13, "headRefOid": head, "headRefName": "card/12-idea", "baseRefName": "main",
                                     "state": state, "isDraft": False,
                                     "files": [{"path": "src/app.py", "additions": 1, "deletions": 0}]})

    def test_a_pull_request_not_approved_closes_is_fixed_and_opens_again(self):
        """A finished pull request waits for the principal: nobody closes it unasked. They answer 承認しない, and the gate tells
        the lead to close it now and how it comes back. It closes, its branch stays while the Card is open, and it does
        not open again at the commit the principal turned down. Once the fix is on the branch it opens again and is
        pitched; the first answer let nothing in, and 承認する lets exactly the fixed commit in."""
        project = walk.Project()
        self.addCleanup(project.close)
        _, record = project.built_after_go("card/12-idea")
        first = project.commit_on("card/12-idea", {"src/app.py": "print('App')\n"}, "Build the idea")
        project.git("push", "-q", "origin", "card/12-idea")
        self.pull(project, first)
        found = project.hook("pre-tool-use", CLOSE, record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("no answer Don't approve to it is recorded", found[1])

        record = project.principal_answers(project.prepare(pr={"number": 13, "head": first, "pitch": "build"}), "承認しない")
        self.assertIn("Close it now: `{}`".format(CLOSE), project.told)
        self.assertIn("send `{}`".format(REOPEN), project.told)
        found = project.hook("pre-tool-use", MERGE.format(first), record)
        self.assertEqual(found[0], "deny", found)
        found = project.hook("pre-tool-use", CLOSE, record)
        self.assertEqual(found[0], "allow", found)
        project.gh(*shlex.split(CLOSE)[1:])
        found = project.hook("pre-tool-use", DELETE, record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("keep it for the fix", found[1])
        found = project.hook("pre-tool-use", REOPEN, record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("the very commit the principal did not approve", found[1])

        fixed = project.commit_on("card/12-idea", {"src/app.py": "print('The app')\n"}, "Say it as the principal asked")
        project.git("push", "-q", "origin", "card/12-idea")
        found = project.hook("pre-tool-use", REOPEN, record)
        self.assertEqual(found[0], "allow", found)
        project.gh(*shlex.split(REOPEN)[1:])
        told = project.hook("post-tool-use", REOPEN, record,
                            tool_response={"stdout": "", "stderr": "", "interrupted": False, "isImage": False})[1]
        self.assertIn("Next: prepare the build pitch with pr (number 13,", told or "")
        self.pull(project, fixed)
        found = project.hook("pre-tool-use", MERGE.format(fixed), record)
        self.assertEqual(found[0], "deny", found)

        record = project.principal_answers(project.prepare(pr={"number": 13, "head": fixed, "pitch": "build"}), "承認する")
        found = project.hook("pre-tool-use", MERGE.format(first), record)
        self.assertEqual(found[0], "deny", found)
        found = project.hook("pre-tool-use", MERGE.format(fixed), record)
        self.assertEqual(found[0], "allow", found)


if __name__ == "__main__":
    unittest.main()
