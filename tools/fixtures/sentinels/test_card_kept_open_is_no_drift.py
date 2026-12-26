"""A Card the lead leaves open on purpose after its pull request merged is no label drift, and the break's count
shows a drift as a line, never as an error."""
import unittest

import walk


class CardKeptOpenIsNoDriftTest(unittest.TestCase):

    def test_a_card_left_open_after_its_pull_request_is_no_drift_and_the_break_reports_no_error(self):
        """The lead's pull request on the Card's branch says it closes nothing, so after its merge the Card stays
        open for the principal to decide. At the break the count shows the Card where it waits and no drift line. A
        Card a merged pull request says it closes is still a drift line, and the count the break runs ends 0."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        open_cards = [{"number": 41, "title": "The lantern board forgets the last errand", "labels": [{"name": "choose"}]}]
        kept_open = {"number": 42, "headRefName": "card/41-lantern-errand", "closingIssuesReferences": []}
        project.gh_answer("issue", "list", open_cards)
        project.gh_answer("pr", "list", [kept_open])

        self.assertEqual(project.gate("cards", "--language", "ja"),
                         (0, "Card 1件（あなたの番1 · リードの番0 · 経過観察0）\n", ""))
        self.assertEqual(project.gate("cards", "--check")[0], 0)

        closing = {"number": 43, "headRefName": "card/41-lantern-errand", "closingIssuesReferences": [{"number": 41}]}
        project.gh_answer("pr", "list", [closing, kept_open])
        code, out, err = project.gate("cards", "--language", "ja")
        self.assertEqual((code, err), (0, ""))
        self.assertIn("#41は開いたままですが、PR #43はマージ済みです", out.splitlines())

    def test_a_card_closed_by_a_merge_keeps_no_label_that_reads_as_the_principals_move(self):
        """A merge closed a Card labelled as awaiting the principal's answer: until its label is off, the break's count
        names the Card with the call that takes the label off."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        call = "gh issue edit 41 --repo owner/repo --remove-label choose"
        closed = {"number": 41, "title": "The lantern board forgets the last errand", "labels": [{"name": "choose"}]}
        project.gh_answer("issue", "list", [])
        project.gh_answer("issue", "closed", [closed])
        project.gh_answer("pr", "list", [])
        self.assertIn("クローズしたCardに役割のラベルが残っています: #41。外すコマンド: {}".format(call),
                      project.gate("cards", "--language", "ja")[1].splitlines())
        project.gh_answer("issue", "closed", [dict(closed, labels=[])])
        self.assertEqual(project.gate("cards", "--language", "ja"),
                         (0, "Card 0件（あなたの番0 · リードの番0 · 経過観察0）\n", ""))


if __name__ == "__main__":
    unittest.main()
