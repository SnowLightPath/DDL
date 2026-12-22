"""Two Cards that change the same file reach both of their conversations before they conflict."""
import unittest

import walk

HOLD = "gh issue comment {} --repo owner/repo --body 'Owner: Stage · Claude \"{}\"'"


class OverlapReachesBothTest(unittest.TestCase):

    def test_two_card_branches_that_change_one_file_tell_both_holders_once(self):
        """Two conversations each hold a Card and change the same file on its branch, with no pull request yet; at
        each one's next boundary the gate tells it, in one line, the other Card and conversation, the file, that Git
        would conflict merging them now, and that the other has no pull request; the next boundaries tell nothing
        again."""
        project = walk.Project()
        self.addCleanup(project.close)
        records = {}
        for card, session, name in ((12, "saving", "save"), (14, "loading", "load")):
            records[session] = project.transcript(walk.said("続けて"))
            project.hook("pre-tool-use", HOLD.format(card, name), records[session], session_id=session)
        project.commit_on("card/12-save", {"src/app.py": "print('Saved')\n"}, "Save the list")
        project.commit_on("card/14-load", {"src/app.py": "print('Loaded')\n"}, "Load the list")
        project.git("checkout", "-q", "main")
        project.gh_answer("pr", "list", [])
        told = {session: project.hook("user-prompt-submit", None, records[session], session_id=session,
                                      prompt="続けて")[1] or "" for session in ("saving", "loading")}
        self.assertIn('Overlap: #12 (Stage · Claude \\"save\\") and #14 (Stage · Claude \\"load\\") both change '
                      'src/app.py. Git would conflict merging them now. #14 has no pull request yet.', told["saving"])
        self.assertIn('Overlap: #14 (Stage · Claude \\"load\\") and #12 (Stage · Claude \\"save\\") both change '
                      'src/app.py. Git would conflict merging them now. #12 has no pull request yet.', told["loading"])
        for session in ("saving", "loading"):
            again = project.hook("user-prompt-submit", None, records[session], session_id=session, prompt="続けて")
            self.assertNotIn("Overlap:", again[1] or "")


if __name__ == "__main__":
    unittest.main()
