"""Nothing outlives its holder: a question whose conversation ended is withdrawn, and a closed Card's tree goes."""
import datetime
import json
import os
import unittest

import walk

GONE, NEXT = "gone-conversation", "next-conversation"


class NothingOutlivesItsHolderTest(unittest.TestCase):

    def stop(self, project, transcript):
        """The turn's end of the conversation NEXT, as Claude ends it: what the gate tells it."""
        payload = {"session_id": NEXT, "transcript_path": transcript, "cwd": str(project.root),
                   "hook_event_name": "Stop", "stop_hook_active": False, "last_assistant_message": "続けます。"}
        code, out, err = project.gate("stop", "--runtime", "claude", stdin=payload)
        self.assertEqual((code, err), (0, ""))
        return json.loads(out).get("systemMessage", "") if out else ""

    def test_a_question_whose_conversation_ended_is_withdrawn_and_a_closed_cards_tree_goes(self):
        """A conversation prepared a question to ask later and closed 40 minutes ago, nobody taking its work over;
        Card #12's pull request #13 merged and its work tree is clean. Another conversation's turn end does not name
        that question; at its next prompt the gate withdraws it and removes the tree and its merged branch, and the
        next turn's end says one question was withdrawn and asks nothing."""
        project = walk.Project()
        self.addCleanup(project.close)
        question = project.prepare((None, GONE), decision="あとでまとめて聞く", queue=True)
        code, _, err = project.gate("session-end", "--runtime", "claude", stdin={
            "session_id": GONE, "cwd": str(project.root), "hook_event_name": "SessionEnd", "reason": "other"})
        self.assertEqual((code, err), (0, ""))
        ledger = project.root / ".ddl" / "events.jsonl"
        before = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=40)).strftime(
            "%Y-%m-%dT%H:%M:%S.000Z")
        lines = [json.loads(line) for line in ledger.read_text(encoding="utf-8").splitlines()]
        ledger.write_text("".join(json.dumps(dict(line, ts=before) if line.get("session") == GONE else line,
                                             separators=(",", ":")) + "\n" for line in lines), encoding="utf-8")

        project.commit_on("card/12-idea", {"src/idea.py": "print('idea')\n"}, "Build the idea")
        project.git("checkout", "-q", "main")
        tree = project.root / ".ddl" / "trees" / "card-12"
        project.git("worktree", "add", "-q", str(tree), "card/12-idea")
        project.git("merge", "-q", "--no-ff", "-m", "Merge pull request #13 from owner/card/12-idea", "card/12-idea")
        project.git("push", "-q", "origin", "main")

        working = project.transcript(walk.said("続けて"))
        self.assertNotIn(question["reportId"], self.stop(project, working))
        project.hook("user-prompt-submit", None, working, session_id=NEXT, prompt="続けて")
        withdrawn = [line for line in project.ledger() if line.get("kind") == "withdrawn"]
        self.assertEqual([(line["id"], line["reason"]) for line in withdrawn], [(question["reportId"], "ended")])
        self.assertFalse(os.path.exists(str(tree)))
        self.assertEqual(project.git("branch", "--list", "card/12-idea"), "")
        self.assertEqual([(line["tree"], line["branch"], line["card"]) for line in project.ledger()
                          if line.get("kind") == "tree-removed"], [(".ddl/trees/card-12", "card/12-idea", 12)])
        told = self.stop(project, working)
        self.assertIn("Withdrawn: 1 question whose conversation ended or whose pull request closed. Nothing is asked.",
                      told)
        self.assertNotIn(question["reportId"], told)
        self.assertNotIn("Withdrawn", self.stop(project, working))


if __name__ == "__main__":
    unittest.main()
