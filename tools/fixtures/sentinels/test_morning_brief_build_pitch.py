"""In the morning brief, the owner decides a build pitch."""
import unittest

import walk


class MorningBriefBuildPitchTest(unittest.TestCase):

    def test_merge_on_a_build_pitch_merges_exactly_the_pitched_head(self):
        """The morning brief lists a ready pull request as a build pitch with its address and head; the owner's Merge
        on it lets exactly that head merge, and no other head, and the next brief counts the decision."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.started(project.transcript(walk.said("おはよう")))
        project.built_after_go(13, "card/12-idea")
        head = project.commit_on("card/12-idea", {"src/app.py": "print('App')\n"}, "Build the idea")
        url = "https://github.com/owner/repo/pull/13"
        project.gh_answer("pr", "list", [{"number": 13, "title": "The idea", "url": url, "headRefName": "card/12-idea",
                                          "headRefOid": head, "baseRefName": "main", "isDraft": False,
                                          "createdAt": walk.now_stamp()}])
        project.gh_answer("issue", "list", [])
        code, out, err = project.gate("brief", "--language", "ja")
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("実装 project #13 The idea", out)
        self.assertIn("{}（版 {}、{}）".format(url, head, project.root), out)
        self.assertIn("きょう判断するのは 2 件まで", out)  # the proposal's Go already counts
        out = project.prepare(pr={"number": 13, "head": head, "pitch": "build"})
        record = project.owner_answers(out, "マージ")
        merge = "gh pr merge 13 --repo owner/repo --match-head-commit {} --merge"
        found = project.hook("pre-tool-use", merge.format(head), record)
        self.assertEqual(found[0], "allow", found)
        self.assertIn(out["reportId"], found[1])
        found = project.hook("pre-tool-use", merge.format("f" * 40), record)
        self.assertEqual(found[0], "deny", found)
        code, out, err = project.gate("brief", "--language", "ja")
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("きょう判断するのは 1 件まで", out)


if __name__ == "__main__":
    unittest.main()
