"""The hearing: Watch asks a running conversation."""
import unittest

import walk

WATCH = "watch-conversation"
QUESTION = "What made the same check fail three times?"
NOTE = "The same check failed three times in a row."


class HearingAsksRunningLeadTest(unittest.TestCase):

    def test_watch_asks_the_running_turn_and_tells_it_what_it_saw(self):
        """Watch's question reaches the running Turn's lead at its next tool call, once, what Watch tells that
        project's Turn reaches it the same way, and neither stands in for the principal's answer the lead waits for."""
        project = walk.Project(turn=True)
        self.addCleanup(project.close)
        project.turn_begun()
        ddl = project.beside("ddl", "owner/ddl")
        project.watch_opened(project.root, where=(ddl, WATCH))
        code, out, err = project.gate("watch", "ask", "--to", "claude-" + walk.SESSION, "--text", QUESTION, cwd=ddl,
                                      session=WATCH)
        self.assertIn("Hearing sent → project A's Turn (claude-principal-conversation)", out, err)
        out = project.prepare(decision="この直しを進めるか")
        waiting = (walk.said("Turn を始めて"), walk.prepared(out), walk.asked(out))
        found = project.hook("pre-tool-use", "git status", project.transcript(*waiting))
        self.assertIn(QUESTION, found[1] or "")
        code, out, err = project.gate("watch", "tell", "--project", str(project.root), "--text", NOTE, cwd=ddl,
                                      session=WATCH)
        self.assertIn("Told project A's Turn (claude-principal-conversation)", out, err)
        record = project.transcript(*waiting, walk.delivered(found[1]))
        told = project.hook("pre-tool-use", "git status", record)
        self.assertIn(NOTE, told[1] or "")
        self.assertNotIn(QUESTION, told[1])
        found = project.hook("pre-tool-use", "touch src/new.py", record)
        self.assertEqual(found[0], "deny", found)
        self.assertIn("is waiting for the principal's answer", found[1])


if __name__ == "__main__":
    unittest.main()
