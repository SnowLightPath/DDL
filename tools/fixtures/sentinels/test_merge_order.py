"""Overlapping pull requests enter main one at a time, in one order every conversation sees."""
import unittest

import walk

HOLD = "gh issue comment {} --repo owner/repo --body 'Owner: Stage · Claude \"{}\"'"
MERGE = "gh pr merge {} --repo owner/repo --match-head-commit {} --merge"


class MergeOrderTest(unittest.TestCase):

    def test_the_later_answered_pull_request_waits_for_the_one_ahead_and_hears_its_turn(self):
        """Two conversations each hold a Card whose pull request changes src/app.py, and the principal answers Merge
        to #13, then to #16. Both hear the order; the holder of #16 is refused its merge with the pull request ahead
        named, while #13 merges. Once main took #13, the holder of #16 hears it is its turn, and its merge goes
        through."""
        project = walk.Project()
        self.addCleanup(project.close)
        records = {}
        for card, session, name in ((12, "saving", "save"), (15, "listing", "list")):
            records[session] = project.transcript(walk.said("続けて"))
            project.hook("pre-tool-use", HOLD.format(card, name), records[session], session_id=session)
        heads = {13: project.commit_on("card/12-save", {"src/app.py": "print('Saved')\n"}, "Save the list"),
                 16: project.commit_on("card/15-list", {"src/app.py": "print('Listed')\n"}, "List the items")}
        project.git("checkout", "-q", "main")
        pulls = [{"number": 13, "headRefName": "card/12-save", "baseRefName": "main", "isDraft": False},
                 {"number": 16, "headRefName": "card/15-list", "baseRefName": "main", "isDraft": False}]
        project.gh_answer("pr", "list", pulls)
        for number in (13, 16):
            project.principal_answers(project.prepare(pr={"number": number, "head": heads[number], "pitch": "build"}),
                                      "マージ", before=walk.said("ピッチを見せて"))
        told = project.hook("user-prompt-submit", None, records["listing"], session_id="listing", prompt="続けて")[1]
        self.assertIn("Order for src/app.py: #13 → #16. Yours (#16) is second; #13 is merging now.", told or "")
        waits = project.hook("pre-tool-use", MERGE.format(16, heads[16]), records["listing"], session_id="listing")
        self.assertEqual(waits, ("deny", "DDL: #13 is ahead of #16 for src/app.py (order: #13 → #16). Merge #16 after "
                                         "it; meanwhile work on another Card or stack on #13."))
        found = project.hook("pre-tool-use", MERGE.format(13, heads[13]), records["saving"], session_id="saving")
        self.assertEqual(found[0], "allow", found)
        project.git("merge", "-q", "--no-ff", "-m", "Merge pull request #13 from owner/card/12-save", "card/12-save")
        project.git("push", "-q", "origin", "main")
        project.gh_answer("pr", "list", pulls[1:])
        told = project.hook("user-prompt-submit", None, records["listing"], session_id="listing", prompt="続けて")[1]
        self.assertRegex(told or "", r"Your turn: #13 merged at \d\d:\d\d and nothing is ahead of #16\. Bring main "
                                     r"in, check, merge\.")
        found = project.hook("pre-tool-use", MERGE.format(16, heads[16]), records["listing"], session_id="listing")
        self.assertEqual(found[0], "allow", found)


if __name__ == "__main__":
    unittest.main()
