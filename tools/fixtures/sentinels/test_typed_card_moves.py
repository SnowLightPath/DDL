"""A Card goes on where the principal types it: the command with its number moves it there, and its holder hears so."""
import json
import unittest

import walk

NEW, OTHER = "drafting", "asking"
HOLDS = "gh issue comment 20 --repo owner/repo --body '担当: Draft · Claude「list」'"
RELABEL = "gh issue edit {} --repo owner/repo --add-label doing"
EDIT = "gh pr edit 21 --repo owner/repo --title 'Show the list'"


class TypedCardMovesTest(unittest.TestCase):

    def told(self, project, transcript, session=walk.SESSION):
        """What the gate tells the conversation `session` as it makes its next tool call."""
        code, out, err = project.gate("pre-tool-use", "--runtime", "claude", stdin=project.payload(
            "pre-tool-use", "git status", transcript, session_id=session))
        self.assertEqual((code, err), (0, ""))
        return (json.loads(out) if out else {}).get("hookSpecificOutput", {}).get("additionalContext", "")

    def test_a_card_the_turn_holds_moves_to_the_conversation_where_the_principal_typed_it(self):
        """The Turn holds Cards #20, whose pull request #21 is open, and #22. A conversation where the principal only
        spoke of #20 is refused, and hears what passes. The principal types `/draft #20` in a new conversation: its
        holder line and its pull request call pass. Before its next call the Turn hears who has #20 and that it is
        to stop there; its item of #20 is dropped, its calls on #20 and #21 are refused, and #22 goes on. When the
        Turn then lets #22 go, the conversation refused on it hears that it is free."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        run, turn = project.turn_begun()
        for card in (20, 22):
            project.turn(run, "card", "C{}".format(card), "--ref", str(card))
        head = project.commit_on("card/20-list", {"design.md": (project.root / "design.md").read_text(encoding="utf-8")
                                                  + "\n- The principal sees the list.\n"}, "Propose the list")
        project.git("checkout", "-q", "main")
        project.gh_answer("pr", 21, {"number": 21, "headRefOid": head, "headRefName": "card/20-list", "state": "OPEN",
                                     "isDraft": True, "files": [{"path": "design.md"}]})
        said = project.transcript(walk.said("#20 と #22 を続けて"))
        decision, reason = project.hook("pre-tool-use", HOLDS, said, session_id=OTHER)
        self.assertEqual(decision, "deny")
        self.assertIn("passes once the principal types `/draft #20` or `/realize #20` here, or the holder drops", reason)
        self.assertEqual(project.hook("pre-tool-use", RELABEL.format(22), said, session_id=OTHER)[0], "deny")
        self.assertIn("wants to change Card #20, which you hold.", self.told(project, turn))

        typed = project.transcript(walk.command("draft", "#20"))
        for call in (HOLDS, EDIT):
            found = project.hook("pre-tool-use", call, typed, session_id=NEW)
            self.assertEqual(found[0], "allow", found)
        told = self.told(project, turn)
        self.assertIn("Card #20 moved: Draft · Claude「list」 holds it now, for the principal typed /draft #20 there. "
                      "Stop work on #20 and leave its branch and pull request to that conversation. Its open items are "
                      "dropped: C20 ({}). Your other items go on.".format(run), told)
        self.assertNotIn("moved", self.told(project, turn))
        for call in (RELABEL.format(20), EDIT):
            decision, reason = project.hook("pre-tool-use", call, turn)
            self.assertEqual(decision, "deny")
            self.assertIn("Card #20 is held by another conversation (Draft · Claude「list」", reason)
        self.assertEqual(project.hook("pre-tool-use", RELABEL.format(22), turn)[0], "allow")

        code, _, err = project.gate("run-item", run, "C22", "dropped")
        self.assertEqual(code, 0, err)
        told = self.told(project, said, OTHER)
        self.assertIn("Card #22 is free: Turn · Claude let it go.", told)
        self.assertNotIn("#20", told)


if __name__ == "__main__":
    unittest.main()
