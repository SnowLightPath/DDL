"""The Watch sees two Cards overlap and may set the order they merge in, with a reason, never ahead of an answer."""
import unittest

import walk

HOLD = "gh issue comment {} --repo owner/repo --body 'Owner: Stage · Claude \"{}\"'"
MERGE = "gh pr merge {} --repo owner/repo --match-head-commit {} --merge"
REASON = "#16 leaves #13 less to redo"


class WatchMediatesTest(unittest.TestCase):

    def test_the_watch_reads_the_overlap_and_sets_the_order_the_merge_follows(self):
        """Two conversations hold Cards whose pull requests #13 and #16 change src/app.py, and the principal answered
        Merge to #13 alone: the Watch's order putting #16 first is refused, naming the answer. Once #16 is answered
        too, `watch live` shows the pair and the order by the answers, #13 first; the Watch's order with its reason
        puts #16 first, and the merge follows it: #13 waits for #16, which merges, and the next reading shows the
        order with the Watch's reason."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        records = {}
        for card, session, name in ((12, "saving", "save"), (15, "listing", "list")):
            records[session] = project.transcript(walk.said("続けて"))
            project.hook("pre-tool-use", HOLD.format(card, name), records[session], session_id=session)
        heads = {13: project.commit_on("card/12-save", {"src/app.py": "print('Saved')\n"}, "Save the list"),
                 16: project.commit_on("card/15-list", {"src/app.py": "print('Listed')\n"}, "List the items")}
        project.git("checkout", "-q", "main")
        project.gh_answer("pr", "list", [{"number": 13, "headRefName": "card/12-save", "baseRefName": "main",
                                          "isDraft": False},
                                         {"number": 16, "headRefName": "card/15-list", "baseRefName": "main",
                                          "isDraft": False}])
        project.principal_answers(project.prepare(pr={"number": 13, "head": heads[13], "pitch": "build"}), "マージ",
                                  before=walk.said("ピッチを見せて"))
        project.watch_opened(project.root, where=(None, "watching"))
        code, out, err = project.gate("watch", "order", "16", "13", "--reason", REASON, session="watching")
        self.assertEqual((code, out), (2, ""), err)
        self.assertIn("#13 has the Principal's Merge answer and #16 has none", err)
        project.principal_answers(project.prepare(pr={"number": 16, "head": heads[16], "pitch": "build"}), "マージ",
                                  before=walk.said("ピッチを見せて"))
        project.hook("user-prompt-submit", None, records["listing"], session_id="listing", prompt="続けて")
        code, out, err = project.gate("watch", "live", session="watching")
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("· collisions: pairs 1, orders 1:", out)
        self.assertIn('  Overlap: #12 (Stage · Claude "save") and #15 (Stage · Claude "list") both change src/app.py. '
                      "Git would conflict merging them now.", out)
        self.assertIn("  Order for src/app.py: #13 → #16\n", out)
        code, out, err = project.gate("watch", "order", "16", "13", "--reason", REASON, session="watching")
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("Order set: #16 → #13 ({})".format(REASON), out)
        waits = project.hook("pre-tool-use", MERGE.format(13, heads[13]), records["saving"], session_id="saving")
        self.assertEqual(waits, ("deny", "DDL: #16 is ahead of #13 for src/app.py (order: #16 → #13). Merge #13 after "
                                         "it; meanwhile work on another Card or stack on #16."))
        found = project.hook("pre-tool-use", MERGE.format(16, heads[16]), records["listing"], session_id="listing")
        self.assertEqual(found[0], "allow", found)
        code, out, err = project.gate("watch", "live", session="watching")
        self.assertIn("  Order for src/app.py: #16 → #13 (Watch: {})".format(REASON), out)


if __name__ == "__main__":
    unittest.main()
