"""Said before the morning time, "tomorrow morning" means this date's morning time."""
import re
import unittest

import walk


class TomorrowMorningBeforeTheMorningTimeTest(unittest.TestCase):

    def test_at_half_past_one_the_morning_is_in_a_few_hours_and_the_day_is_still_yesterdays(self):
        """With the machine's clock at 01:30 and the morning time 07:00, `clock --at morning` names 07:00 of the same
        calendar date, a few hours ahead; `clock` says the day is still the previous date."""
        project = walk.Project()
        self.addCleanup(project.close)
        project.machine_shows(1, 30)
        code, out, err = project.gate("clock", "--morning", "07:00")
        self.assertEqual((code, err), (0, ""), out)
        code, out, err = project.gate("clock")
        self.assertEqual((code, err), (0, ""), out)
        shown = re.match(r"Now \w{3} (\d{4}-\d\d-\d\d) 01:3\d [+-]\d\d:\d\d · day (\d{4}-\d\d-\d\d), turns at 07:00", out)
        self.assertTrue(shown, out)
        date, day = shown.group(1), shown.group(2)
        self.assertLess(day, date)  # still the previous date's day
        code, out, err = project.gate("clock", "--at", "morning")
        self.assertEqual((code, err), (0, ""), out)
        named = re.match(r"\w{3} (\d{4}-\d\d-\d\d) 07:00 [+-]\d\d:\d\d · book the wake 2 min after that: this machine "
                         r"\w{3} \1 07:02 · in (\d+) s", out)
        self.assertTrue(named, out)
        self.assertEqual(named.group(1), date)  # the same calendar date, not the next day's
        self.assertTrue(5 * 3600 <= int(named.group(2)) <= 5.6 * 3600, out)  # a few hours ahead
        project.machine_shows(6, 40)  # just before the morning time, the day has still not turned
        code, out, err = project.gate("clock")
        self.assertEqual((code, err), (0, ""), out)
        shown = re.match(r"Now \w{3} (\d{4}-\d\d-\d\d) 06:4\d [+-]\d\d:\d\d · day (\d{4}-\d\d-\d\d), turns at 07:00", out)
        self.assertTrue(shown, out)
        self.assertLess(shown.group(2), shown.group(1))


if __name__ == "__main__":
    unittest.main()
