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
        the Draft and its /draft still commits the notebook."""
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
                                           "change": "queue --card 47 --body-file <path> [--withdraw]"})
        self.assertIn("issue create --repo owner/repo --title ブリーフの件数がずれる --body-file card.md --label todo",
                      project.gh_calls())
        code, out, err = project.gate("conversations", "--session", "nobody", "--language", "ja")
        self.assertEqual((code, err), (0, ""), out)
        self.assertEqual(out.splitlines()[0], "いま動いている会話: Turn · Draft")
        notebook = (project.root / "design.md").read_text(encoding="utf-8")
        project.git("checkout", "-q", "-b", "card/12-idea")
        project.write("design.md", notebook + "\n- The principal sees the new idea work.\n")
        project.git("add", "design.md")
        found = project.hook("pre-tool-use", "git commit -m 'Write the proposal'", record, session_id=DRAFT)
        self.assertEqual(found[0], "allow", found)
        self.assertIn("/draft", found[1])


if __name__ == "__main__":
    unittest.main()
