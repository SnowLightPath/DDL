"""A conversation that led two projects and was cleared is gone in both: the next /turn leads them at once, with what
the principal had added to the Turn."""
import json
import shlex
import unittest

import walk

NEXT = "next-conversation"


class ClearedLeadFreesBothProjectsTest(unittest.TestCase):

    def opened(self, project, session):
        """What `turn open` says in the conversation `session`, as /turn runs it: of the first project and the second."""
        code, out, err = project.gate("turn", "open", "--language", "ja", session=session)
        self.assertEqual((code, err), (0, ""), out)
        found = json.loads(out)
        return [found, *found["also"]]

    def led(self, project, where):
        """The principal's conversation asked the Turn of the project at `where` and answered, now its lead: the Run."""
        out = project.prepare(where, kind="turn", turn=True, decision="Turnを開くか", recommendation="開く")
        record = project.principal_answers(out, walk.labels(out)[0], before=walk.command("turn"), where=where)
        return project.lead_run(out["reportId"], record, turn=True, where=where)

    def test_a_cleared_conversation_leaves_both_turns_to_the_next_one(self):
        """The principal's conversation leads the Turns of two projects that share their Cards. While it is at work, a
        /turn typed elsewhere is refused in both, naming it. It asks a mandate for more paths in the first project, which
        the principal approves. The principal types /clear, then /turn in the conversation that follows: it takes both
        Turns over at once, with no question and no wait, joins them by the calls it was given, and leads both; the
        added mandate, too, lets its edits, its worker's and its pull request calls through, unasked."""
        project = walk.Project(turn=True, github="owner/first")
        self.addCleanup(project.close)
        second = project.beside("second", "owner/second", cards="owner/first")
        first = project.transcript(walk.command("turn"))
        project.started(first)
        project.started(first, cwd=second)  # the second project is one this machine has worked in
        runs = [self.led(project, (None, None)), self.led(project, (second, None))]
        self.assertEqual([(turn["state"], turn["run"]) for turn in self.opened(project, walk.SESSION)],
                         [("led", run) for run in runs])
        added = project.prepare(kind="plan", decision="体験のページも直せるようにするか",
                                grant=walk.mandate(["experience/**", *walk.NOTES], ["commit", "pr", "card"]))
        project.principal_answers(added, walk.labels(added)[0], before=walk.said("体験のページも直して"))
        typed = project.transcript(walk.command("turn"))
        project.started(typed, NEXT)

        def page(**fields):
            return project.hook("pre-tool-use", {"file_path": str(project.root / "experience" / "index.html"),
                                                 "content": "<p>Today</p>\n"}, typed, tool="Write", session_id=NEXT, **fields)
        self.assertEqual(page(), (None, None))  # the approval reaches its asker alone while that one leads
        for turn in self.opened(project, NEXT):
            self.assertEqual(turn["state"], "refused", turn)
            self.assertIn(walk.SESSION[:8], turn["reason"])

        code, out, err = project.gate("session-end", "--runtime", "claude", stdin={
            "session_id": walk.SESSION, "transcript_path": first, "cwd": str(project.root),
            "hook_event_name": "SessionEnd", "reason": "clear"})
        self.assertEqual((code, out, err), (0, "", ""))
        taken = self.opened(project, NEXT)
        self.assertEqual([(turn["state"], turn["run"], turn["took"]) for turn in taken],
                         [("led", run, True) for run in runs])
        for turn in taken:
            code, out, err = project.gate(*shlex.split(turn["join"])[2:], session=NEXT)
            self.assertEqual((code, err), (0, ""), out)
            project.hook("post-tool-use", turn["join"], typed, session_id=NEXT, tool_response={
                "stdout": out, "stderr": "", "interrupted": False, "isImage": False})
        self.assertEqual([(turn["state"], turn["run"], turn["took"]) for turn in self.opened(project, NEXT)],
                         [("led", run, False) for run in runs])
        for worker in ({}, {"agent_id": "worker-1"}):
            self.assertEqual(page(**worker), ("allow", "DDL: inside grant {} (edit)".format(added["reportId"])))
        self.assertIn(added["reportId"], project.gate("status")[1])


if __name__ == "__main__":
    unittest.main()
