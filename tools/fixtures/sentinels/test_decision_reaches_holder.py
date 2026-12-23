"""The principal's answer to a pull request belongs to it: given in any conversation, it reaches the Card's holder."""
import unittest

import walk

HOLD = "gh issue comment 12 --repo owner/repo --body 'Owner: Stage · Claude \"idea\"'"
MERGE = "gh pr merge 13 --repo owner/repo --match-head-commit {} --merge"


class DecisionReachesHolderTest(unittest.TestCase):

    def test_merge_answered_in_another_conversation_reaches_the_holder_and_lets_its_merge_through(self):
        """A conversation holds Card #12, whose pull request #13 is pitched and answered Merge in the principal's own
        conversation; at the holder's next boundary the gate tells it the answer, and the holder's merge of that head
        passes without asking again, while a third conversation's merge of it does not."""
        project = walk.Project()
        self.addCleanup(project.close)
        holding = project.transcript(walk.said("続けて"))
        project.hook("pre-tool-use", HOLD, holding, session_id="building")
        head = project.commit_on("card/12-idea", {"src/app.py": "print('Idea')\n"}, "Build the idea")
        project.git("checkout", "-q", "main")
        project.gh_answer("pr", "list", [{"number": 13, "headRefName": "card/12-idea", "baseRefName": "main",
                                          "isDraft": False}])
        out = project.prepare(pr={"number": 13, "head": head, "pitch": "build"})
        project.principal_answers(out, "マージ")
        told = project.hook("user-prompt-submit", None, holding, session_id="building", prompt="続けて")[1]
        self.assertRegex(told or "", r"Decided: the Principal answered Merge to #13 at \d\d:\d\d, in Claude\. Carry "
                                     r"it out\. Its Cards wait for no answer now: label them Building until it is in\.")
        found = project.hook("pre-tool-use", MERGE.format(head), holding, session_id="building")
        self.assertEqual(found[0], "allow", found)
        elsewhere = project.transcript(walk.said("マージして"))
        found = project.hook("pre-tool-use", MERGE.format(head), elsewhere, session_id="bystander")
        self.assertNotEqual(found[0], "allow", found)


if __name__ == "__main__":
    unittest.main()
