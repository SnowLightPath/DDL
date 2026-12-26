"""A morning wake the host fires a little early still prepares the brief of that morning."""
import datetime
import re
import unittest

import walk

EARLY = datetime.timedelta(seconds=90)  # how long before its time a host may fire a one-shot wake


class EarlyWakePreparesThatMorningsBriefTest(unittest.TestCase):

    def line(self, project):
        code, out, err = project.gate("clock")
        self.assertEqual((code, err), (0, ""), out)
        return out

    def test_a_wake_fired_90_seconds_before_its_time_prepares_the_brief_of_the_day_that_began(self):
        """At 22:30 a wake is booked at the machine time `clock --at morning` gives, and the host fires it 90 seconds
        before that. The day has turned by then: the brief made at the wake is that day's, and the clock line says so."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.gh_answer("pr", "list", [])
        project.gh_answer("issue", "list", [])
        project.machine_shows(22, 30)
        code, out, err = project.gate("clock", "--morning", "07:00")
        self.assertEqual((code, err), (0, ""), out)
        code, out, err = project.gate("clock", "--at", "morning")
        self.assertEqual((code, err), (0, ""), out)
        booked = re.search(r"this machine \w{3} (\d{4}-\d\d-\d\d \d\d:\d\d) · ", out)
        self.assertTrue(booked, out)
        fired = datetime.datetime.strptime(booked.group(1), "%Y-%m-%d %H:%M") - EARLY
        project.machine_shows(fired.hour, fired.minute)
        today = r"Now \w{3} (\d{4}-\d\d-\d\d) \d\d:\d\d [+-]\d\d:\d\d · day \1, turns at 07:00 · morning brief "
        self.assertRegex(self.line(project), today + "not prepared yet")
        code, out, err = project.gate("brief", "--language", "en")
        self.assertEqual((code, err), (0, ""), out)
        self.assertRegex(self.line(project), today + r"ready since 07:0\d")


if __name__ == "__main__":
    unittest.main()
