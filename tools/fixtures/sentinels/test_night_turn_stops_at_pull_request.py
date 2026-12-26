"""Turn builds up to the pull request overnight."""
import unittest

import walk

MERGE = "gh pr merge 31 --repo owner/repo --match-head-commit {} --merge"
PULL = "https://github.com/owner/repo/pull/31"


class NightTurnStopsAtPullRequestTest(unittest.TestCase):

    def test_the_night_turn_merges_nothing_and_takes_the_next_card_however_many_wait(self):
        """While the principal is away, the Turn builds a Card to its pull request and merges nothing, and
        with seven pull requests waiting for a pitch it takes the next Card all the same."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        run, record = project.turn_begun()
        project.gh_answer("issue", "list", [{"number": 12, "labels": [{"name": "away"}]}])
        project.gh_answer("pr", "list", [])
        head = project.fix_reviewed(run, 12, 31, {"src/app.py": "print('App')\n"}, labels=("away",))
        found = project.hook("pre-tool-use", MERGE.format(head), record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("waits for the build pitch: Card #12 was taken while the principal was away", found[1])
        project.started(record)
        project.gh_answer("pr", "list", [{"number": 31, "title": "The night's fix", "url": PULL, "headRefName": "card/12-fix",
                                          "headRefOid": head, "baseRefName": "main", "isDraft": False,
                                          "createdAt": walk.now_stamp()}])
        code, out, err = project.gate("brief", "--language", "ja")
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("実装 project #31 The night's fix（夜間にTurnが作成）", out)
        self.assertIn(PULL, out)
        project.gh_answer("issue", "list", [{"number": 13, "labels": [{"name": "away"}]}]
                          +[{"number": n, "labels": [{"name": "try"}]} for n in range(1, 8)])
        project.gh_answer("pr", "list", [{"number": 100 + n, "headRefName": "card/{}-fix".format(n)}
                                         for n in range(1, 8)])
        code, out, err = project.gate("turn", run, "card", "C13", "--ref", "13")
        self.assertEqual((code, err), (0, ""), out)
        self.assertEqual([event["card"] for event in project.ledger() if event["kind"] == "card"], [12, 13])


if __name__ == "__main__":
    unittest.main()
