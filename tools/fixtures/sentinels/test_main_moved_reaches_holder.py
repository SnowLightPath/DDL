"""When main moves under a Card's files, the conversation that holds it hears whether its branch takes main."""
import unittest

import walk

HOLD = "gh issue comment {} --repo owner/repo --body 'Owner: Stage · Claude \"{}\"'"


class MainMovedReachesHolderTest(unittest.TestCase):

    def test_a_merge_into_main_tells_the_holder_of_an_overlapping_card_and_no_other(self):
        """Another Card's pull request merges into main with a change to the file a held Card changes too; at its next
        boundary the Card's conversation hears what merged, that its branch now conflicts with main in that file, and
        to bring main in and check again. A conversation whose Card changes other files hears nothing."""
        project = walk.Project()
        self.addCleanup(project.close)
        records = {}
        for card, session, name in ((12, "saving", "save"), (15, "writing", "docs")):
            records[session] = project.transcript(walk.said("続けて"))
            project.hook("pre-tool-use", HOLD.format(card, name), records[session], session_id=session)
        project.commit_on("card/12-save", {"src/app.py": "print('Saved')\n"}, "Save the list")
        project.commit_on("card/15-docs", {"docs/guide.md": "# Guide\n"}, "Write the guide")
        project.git("checkout", "-q", "main")
        project.gh_answer("pr", "list", [])
        project.hook("user-prompt-submit", None, records["saving"], session_id="saving", prompt="続けて")
        project.commit_on("card/11-load", {"src/app.py": "print('Loaded')\n"}, "Load the list")
        project.git("checkout", "-q", "main")
        project.git("merge", "-q", "--no-ff", "-m", "Merge pull request #13 from owner/card/11-load", "card/11-load")
        project.git("push", "-q", "origin", "main")
        told = project.hook("user-prompt-submit", None, records["saving"], session_id="saving", prompt="続けて")[1]
        self.assertRegex(told or "", r"Main moved: #13 merged at \d\d:\d\d \(1 merge since #12 left main\)\. #12 now "
                                     r"conflicts in src/app\.py\. Bring main in and check again\.")
        other = project.hook("user-prompt-submit", None, records["writing"], session_id="writing", prompt="続けて")[1]
        self.assertNotIn("Main moved:", other or "")


if __name__ == "__main__":
    unittest.main()
