"""What the principal says in a Draft becomes a Queued Card, and the Draft goes on."""
import json
import unittest

import walk

DRAFT = "draft-conversation"
SAID = "そういえば、ブリーフの件数が開くたびにずれる"
QUEUE = "python3 \"$HOME/.claude/hooks/ddl_gate.py\" queue --title 'ブリーフの件数がずれる' --body-file card.md --language ja"


class SaidInDraftBecomesQueuedCardTest(unittest.TestCase):

    def test_a_finding_said_in_a_draft_goes_on_a_queued_card_and_the_draft_goes_on(self):
        """In a conversation where the principal typed /draft, a finding said there passes the gate with no question and
        becomes a Card labeled Queued in the private Card repository, naming the open Turn; the conversation is still
        the Draft: its /draft still commits the notebook, and its proposal is asked on Card #12."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        project.turn_begun()
        record = project.transcript(walk.command("draft", "#12"), walk.said(SAID))
        project.started(record, DRAFT)
        project.write("card.md", SAID + "\n\nThe count in the brief differs each time it opens (made-up numbers: 3, 4).\n")
        found = project.hook("pre-tool-use", QUEUE, record, session_id=DRAFT)
        self.assertEqual(found[0], "allow", found)
        project.gh_answer("issue", "create", 47)
        code, out, err = project.gate("queue", "--title", "ブリーフの件数がずれる", "--body-file", "card.md",
                                      "--language", "ja", session=DRAFT)
        self.assertEqual((code, err), (0, ""), out)
        self.assertEqual(json.loads(out), {"card": 47, "repo": "owner/repo", "turn": "Turn",
                                           "change": "`python3 {} queue --card 47 --body-file <path>`, with `--withdraw` "
                                                     "to take it back".format(project.gate_file)})
        self.assertIn("issue create --repo owner/repo --title ブリーフの件数がずれる --body-file card.md --label todo",
                      project.gh_calls())
        code, out, err = project.gate("conversations", "--session", "nobody", "--language", "ja")
        self.assertEqual((code, err), (0, ""), out)
        self.assertEqual(out.splitlines()[0], "作業中の会話: Turn · Draft")
        card = project.proposed("card/12-idea")
        project.write("design-history.md", "# History\n\n- Why the new idea, said again.\n")
        project.git("add", "design-history.md")
        found = project.hook("pre-tool-use", "git commit -m 'Write the proposal'", record, session_id=DRAFT)
        self.assertEqual(found[0], "allow", found)
        self.assertIn("/draft", found[1])
        code, out, err = project.gate("prepare-report", "--runtime", "claude", session=DRAFT, stdin={
            "language": "ja", "kind": "plan", "decision": "新しい案を作るか", "recommendation": "進める",
            "consequence": "実装が始まる", "detail": "## 提案\n\nThe new idea.\n", "queue": True, "card": card,
            "grant": walk.mandate(["src/**", *walk.NOTES], ["test", "commit", "pr"])})
        self.assertEqual(code, 0, err)
        self.assertEqual(walk.labels(json.loads(out)), ["進める", "修正", "見送り", "保留"])


if __name__ == "__main__":
    unittest.main()
