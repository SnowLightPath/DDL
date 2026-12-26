"""In the morning brief, the principal decides a build pitch, and a proposal on its Card stands beside it."""
import unittest

import walk


class MorningBriefBuildPitchTest(unittest.TestCase):

    def test_approving_a_build_pitch_merges_exactly_the_pitched_head(self):
        """The morning brief lists a ready pull request as a build pitch with its address and head; the principal's
        approval of it lets exactly that head merge, and no other head, and the next brief counts the decision. A Card whose
        pushed branch holds a proposal, with no pull request, stands in the same brief with the Card's address and the
        branch's head; once the principal answers 保留, the next brief counts it as held and does not ask it."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.started(project.transcript(walk.said("おはよう")))
        project.built_after_go("card/12-idea")
        head = project.commit_on("card/12-idea", {"src/app.py": "print('App')\n"}, "Build the idea")
        url = "https://github.com/owner/repo/pull/13"
        project.gh_answer("pr", "list", [{"number": 13, "title": "The idea", "url": url, "headRefName": "card/12-idea",
                                          "headRefOid": head, "baseRefName": "main", "isDraft": False,
                                          "createdAt": walk.now_stamp()}])
        proposal, card = project.proposed("card/15-later"), "https://github.com/owner/repo/issues/15"
        project.gh_answer("issue", "list", [{"number": 15, "title": "A later idea", "url": card, "stateReason": None,
                                             "labels": [{"name": "Choose"}], "createdAt": walk.now_stamp()}])
        code, out, err = project.gate("brief", "--language", "ja")
        self.assertEqual((code, err), (0, ""), out)
        self.assertRegex(out, r"実装 project #13 The idea +\[承認する / 承認しない\]")
        self.assertIn("{}（コミット{}、{}）".format(url, head, project.root), out)
        self.assertIn("提案 project #15 A later idea  [進める / 修正 / 見送り / 保留]", out)
        self.assertIn("{}（コミット{}、{}）".format(card, proposal["head"], project.root), out)
        self.assertNotIn("今日判断するのは", out)  # no number of the principal's own: every pitch is asked
        out = project.prepare(pr={"number": 13, "head": head, "pitch": "build"})
        record = project.principal_answers(out, "承認する")
        merge = "gh pr merge 13 --repo owner/repo --match-head-commit {} --merge"
        found = project.hook("pre-tool-use", merge.format(head), record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn(out["reportId"], found[1])
        found = project.hook("pre-tool-use", merge.format("f" * 40), record)
        self.assertEqual(found[0], "deny", found)
        code, out, err = project.gate("brief", "--language", "ja")
        self.assertEqual((code, err), (0, ""), out)
        self.assertNotIn("今日判断するのは", out)
        project.principal_answers(project.prepare(kind="plan", card=proposal, grant=walk.mandate(
            ["src/**", *walk.NOTES], ["test", "commit", "pr"])), "保留")
        code, out, err = project.gate("brief", "--language", "ja")
        self.assertEqual((code, err), (0, ""), out)
        self.assertNotIn("#15", out)
        self.assertIn("保留中の提案1件", out)


if __name__ == "__main__":
    unittest.main()
