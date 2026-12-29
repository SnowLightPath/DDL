"""The week's usage lasts until its reset: while it would run out before, a new Card waits and the one begun goes on."""
import json
import os
import pathlib
import subprocess
import sys
import time
import unittest

import walk

BEGIN = "git worktree add -b card/{0}-work .ddl/trees/card-{0} main"
STATUS_LINE = pathlib.Path(__file__).resolve().parents[2] / "ddl_usage.py"


class NewCardWaitsForTheUsageTest(unittest.TestCase):

    def seen(self, percent, hours, session):
        """The host hands the status line of `session` the week's usage, as it did `hours` ago; the person's own line
        still gets every byte of it."""
        given = json.dumps({"session_id": session, "rate_limits": {"seven_day": {
            "used_percentage": percent, "resets_at": self.now + 72 * 3600}}}).encode()
        done = subprocess.run([sys.executable, str(STATUS_LINE)], input=given, capture_output=True, env=self.env)
        self.assertEqual(done.stdout, given)
        if hours:  # the moment it was seen
            path = pathlib.Path(self.env["DDL_GATE_GRANT_DIR"]) / "usage.json"
            state = json.loads(path.read_text())
            week = state["week"]
            week.update(seen=self.now - hours * 3600, **{"from": [week["from"][0], self.now - hours * 3600]})
            week["points"] = [[n, min(at, self.now - hours * 3600)] for n, at in week["points"]]
            state.pop("level", None)
            path.write_text(json.dumps(state))

    def test_while_the_week_would_run_out_a_new_card_waits_and_the_one_begun_goes_on(self):
        """Two conversations work while the week's usage runs out two days early. The first begins a Card; the second is
        told that its Card waits, and why, and is asked nothing; the first goes on. When the first closes, the second
        begins with the same call. The person hears it in one line, once."""
        project = walk.Project()
        self.addCleanup(project.close)
        self.now, self.env = time.time(), dict(os.environ, **project.env)
        for percent, hours in ((40, 9), (41, 8), (56, 0)):
            self.seen(percent, hours, "first")
        records = {name: project.transcript(walk.said("続けて")) for name in ("first", "second")}

        def begins(session, card):
            verdict, said = project.hook("pre-tool-use", BEGIN.format(card), records[session], session_id=session)
            return "DDL usage" not in (said or "") or verdict != "deny", said or ""
        self.assertTrue(begins("first", 12)[0])
        passed, said = begins("second", 14)
        self.assertFalse(passed)
        self.assertIn("56% of the week's usage is used, and at this pace it runs out", said)
        self.assertIn("so #14 waits; nothing that was begun is held", said)
        self.assertTrue(begins("first", 12)[0])
        told = [project.hook("user-prompt-submit", None, records["second"], session_id="second", prompt="どう？")[1] or ""
                for _ in range(2)]
        self.assertIn("Card #14 waits, and what was begun goes on", told[0])
        self.assertNotIn("Card #14 waits", told[1])
        project.hook("session-end", None, records["first"], session_id="first", reason="other")
        self.assertTrue(begins("second", 14)[0])


if __name__ == "__main__":
    unittest.main()
