"""The morning brief is prepared at the morning time the human sets; no line of theirs is met with it, and it opens when
they look."""
import json
import unittest

import walk


class MorningBriefReadyAtMorningTimeTest(unittest.TestCase):

    def line(self, project, transcript):
        found = project.hook("user-prompt-submit", None, transcript, prompt="おはよう")
        return found[1] or ""

    def test_the_first_brief_after_the_morning_time_is_ready_when_the_person_looks(self):
        """With the morning time set to 06:30 and the machine's clock past it, the line says the brief is not prepared
        yet; the first `brief` run then records it as prepared, the next prompt's line says nothing of it, and who looks
        sees that it is ready."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.machine_shows(9, 15)
        code, out, err = project.gate("clock", "--morning", "06:30")
        self.assertEqual((code, err), (0, ""), out)
        self.assertIn("turns at 06:30", out)
        project.gh_answer("pr", "list", [])
        project.gh_answer("issue", "list", [])
        transcript = project.transcript(walk.said("おはよう"))
        self.assertIn("morning brief not prepared yet", self.line(project, transcript))
        code, out, err = project.gate("brief", "--language", "en")
        self.assertEqual((code, err), (0, ""), out)
        self.assertNotIn("morning brief", self.line(project, transcript))
        code, out, err = project.gate("clock")
        self.assertEqual((code, err), (0, ""), out)
        self.assertRegex(out, r"morning brief ready since 09:\d\d")


if __name__ == "__main__":
    unittest.main()
