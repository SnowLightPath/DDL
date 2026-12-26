"""/turn opens the Turn in one conversation, and a second /turn names that one."""
import json
import unittest

import walk

SECOND = "second-conversation"


class TurnOpensInOneConversationTest(unittest.TestCase):

    def opened(self, project, session):
        """What `turn open` prints in the conversation `session`, as /turn runs it."""
        code, out, err = project.gate("turn", "open", "--language", "ja", session=session)
        self.assertEqual((code, err), (0, ""), out)
        return json.loads(out)

    def test_turn_opens_where_it_was_typed_and_a_second_turn_opens_none(self):
        """The conversation where the principal typed /turn is asked once and, on its first answer, holds the Turn; a /turn
        typed in another conversation then opens nothing and names the conversation that holds it, and the live
        conversations still show one Turn."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        project.started(project.transcript(walk.command("turn")))
        self.assertEqual(self.opened(project, walk.SESSION), {"state": "ask"})
        out = project.prepare(kind="turn", turn=True, queue=True, decision="Turn を開くか", recommendation="開く")
        record = project.principal_answers(out, walk.labels(out)[0], before=walk.command("turn"))
        run = project.lead_run(out["reportId"], record, turn=True)
        led = self.opened(project, walk.SESSION)
        self.assertEqual((led["state"], led["run"], led["took"]), ("led", run, False))
        project.started(project.transcript(walk.command("turn", "保存を押しても、たまに保存されない")), SECOND)
        refused = self.opened(project, SECOND)
        self.assertEqual(refused["state"], "refused", refused)
        self.assertIn("Turnは別の会話で開いています（Claude {}、Run {}、".format(walk.SESSION[:8], run),
                      refused["reason"])
        self.assertEqual(self.opened(project, walk.SESSION)["run"], run)
        code, out, err = project.gate("conversations", "--session", "nobody", "--language", "ja")
        live = out.splitlines()[0].partition(": ")[2].split(" · ")
        self.assertEqual((code, live.count("Turn"), len(live)), (0, 1, 2), out + err)

    def test_turn_typed_once_leads_both_projects_that_share_its_cards(self):
        """With two projects on one machine keeping their Cards in one repository, the conversation where the principal
        typed /turn is asked about both in one dialog and, once answered, leads the Turn of both; a second `turn open`
        names both as led and asks nothing more."""
        project = walk.Project(turn=True, github="owner/first")
        self.addCleanup(project.close)
        second = project.beside("second", "owner/second", cards="owner/first")
        project.started(project.transcript(walk.command("turn")))
        project.started(project.transcript(walk.command("turn")), cwd=second)
        self.assertEqual(self.opened(project, walk.SESSION),
                         {"state": "ask", "also": [{"root": str(second), "name": "second", "state": "ask"}]})
        here = project.prepare(kind="turn", turn=True, queue=True, decision="Turn を開くか", recommendation="開く")
        code, out, err = project.gate("--cwd", str(second), "prepare-report", "--runtime", "claude", stdin={
            "language": "ja", "kind": "turn", "turn": True, "queue": True, "decision": "もう一つの Turn を開くか",
            "recommendation": "開く", "consequence": "答えのとおりに進む", "detail": "## Turn\n\nSecond.\n"})
        self.assertEqual((code, err), (0, ""), out)
        there = json.loads(out)
        both = [here, there]
        batch = {"questions": [made["nativeRequest"]["questions"][0] for made in both]}
        before = walk.command("turn")
        asked = [{"type": "assistant", "message": {"role": "assistant", "content": [
            {"type": "tool_use", "id": walk.QUESTION_ID, "name": "AskUserQuestion", "input": batch}]}}]
        answered = [{"type": "user", "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": walk.QUESTION_ID, "content": "User has answered your questions."}]},
            "toolUseResult": {"questions": [], "answers": {walk.question(made): walk.labels(made)[0] for made in both},
                              "annotations": {}},
            "permissionDecision": {"decision": "accept", "source": "user_temporary"}}]
        decision = project.hook("pre-tool-use", batch, project.transcript(before, walk.prepared(here),
                                walk.prepared(there)), tool="AskUserQuestion", tool_use_id=walk.QUESTION_ID)
        self.assertEqual(decision, (None, None))
        record = project.transcript(before, walk.prepared(here), walk.prepared(there), asked, answered)
        project.hook("pre-tool-use", "git status", record)
        runs = [project.lead_run(here["reportId"], record, turn=True),
                project.lead_run(there["reportId"], record, turn=True, where=(second, None))]
        led = self.opened(project, walk.SESSION)
        self.assertEqual((led["state"], led["run"]), ("led", runs[0]), led)
        self.assertEqual([(also["root"], also["state"], also["run"]) for also in led["also"]],
                         [(str(second), "led", runs[1])], led)


if __name__ == "__main__":
    unittest.main()
