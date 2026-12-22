"""Every conversation knows the time on the human's clock."""
import json
import os
import re
import time
import unittest

import walk

ZONE = "America/New_York"  # west of UTC and with summer time, so a fixed offset or a wrong hour shows


def shown_here(moment):
    """`moment` as the gate should show it on a machine set to ZONE: date, hours and minutes."""
    before = os.environ.get("TZ")
    os.environ["TZ"] = ZONE
    time.tzset()
    try:
        return time.strftime("%Y-%m-%d %H:%M", time.localtime(moment))
    finally:
        if before is None:
            os.environ.pop("TZ", None)
        else:
            os.environ["TZ"] = before
        time.tzset()


class EveryConversationKnowsTheTimeTest(unittest.TestCase):

    def assertShowsNow(self, text, start):
        found = re.search(r"(?:^|\n)Now \w{3} (\d{4}-\d\d-\d\d \d\d:\d\d) [+-]\d\d:\d\d", text)
        self.assertTrue(found, text)
        self.assertIn(found.group(1), {shown_here(start), shown_here(time.time())})

    def test_a_prompt_and_a_session_start_bring_the_time(self):
        """The human's prompt and a session start each bring a line that begins `Now ` with the time on the machine's
        clock, here a zone west of UTC."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.env["TZ"] = ZONE
        transcript = project.transcript(walk.said("おはよう"))
        payload = {"session_id": walk.SESSION, "transcript_path": transcript, "cwd": str(project.root),
                   "hook_event_name": "SessionStart", "source": "startup"}
        start = time.time()
        code, out, err = project.gate("session-start", "--runtime", "claude", stdin=payload)
        self.assertEqual((code, err), (0, ""), out)
        self.assertShowsNow(json.loads(out)["hookSpecificOutput"]["additionalContext"], start)
        start = time.time()
        found = project.hook("user-prompt-submit", None, transcript, prompt="おはよう")
        self.assertShowsNow(found[1] or "", start)


if __name__ == "__main__":
    unittest.main()
