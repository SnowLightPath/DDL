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
        """The conversation where the owner typed /turn is asked once and, on its first answer, holds the Turn; a /turn
        typed in another conversation then opens nothing and names the conversation that holds it, and the live
        conversations still show one Turn."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        project.started(project.transcript(walk.command("turn")))
        self.assertEqual(self.opened(project, walk.SESSION), {"state": "ask"})
        out = project.prepare(kind="turn", turn=True, decision="Turn を開くか", recommendation="開く")
        record = project.owner_answers(out, walk.labels(out)[0], before=walk.command("turn"))
        run = project.lead_run(out["reportId"], record, turn=True)
        led = self.opened(project, walk.SESSION)
        self.assertEqual((led["state"], led["run"], led["took"]), ("led", run, False))
        project.started(project.transcript(walk.command("turn", "保存を押しても、たまに保存されない")), SECOND)
        refused = self.opened(project, SECOND)
        self.assertEqual(refused["state"], "refused", refused)
        self.assertIn("Turn は別の会話で開いています（Claude {}、Run {}、".format(walk.SESSION[:8], run),
                      refused["reason"])
        self.assertEqual(self.opened(project, walk.SESSION)["run"], run)
        code, out, err = project.gate("conversations", "--session", "nobody", "--language", "ja")
        live = out.splitlines()[0].partition(": ")[2].split(" · ")
        self.assertEqual((code, live.count("Turn"), len(live)), (0, 1, 2), out + err)


if __name__ == "__main__":
    unittest.main()
