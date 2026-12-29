#!/usr/bin/env python3
"""The weekly usage kept from the status line (ddl_usage.py): what counts as a new value, the pace, the level and the
seats."""
import json
import os
import random
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import ddl_usage as usage  # noqa: E402

HOUR = 3600
RESETS = 2_000_000_000
BEGAN = RESETS - 7 * 24 * HOUR


class UsageTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.store = os.path.join(folder.name, "store")
        before = os.environ.get("DDL_GATE_GRANT_DIR")
        os.environ["DDL_GATE_GRANT_DIR"] = self.store
        self.addCleanup(lambda: os.environ.pop("DDL_GATE_GRANT_DIR") if before is None
                        else os.environ.update(DDL_GATE_GRANT_DIR=before))

    def see(self, percent, now, session="a", resets=RESETS, spent=None):
        """`spent`: how long the conversation's answers took until now; without it one more came since the last reading."""
        usage.write("usage.json", usage.taken(usage.read("usage.json"), (session, percent, resets, now if spent is None else spent),
                                              now))
        return usage.read("usage.json")

    def run_at(self, rate, hours, start=BEGAN + 24 * HOUR, used=10.0, step=300):
        """Work that uses `rate` percent an hour for `hours`, seen every `step` seconds; the moment it ended."""
        for tick in range(int(hours * HOUR / step) + 1):
            now = start + tick * step
            self.see(int(used + rate * tick * step / HOUR) + 1, now)
        return now


class ReadingTest(UsageTest):
    def test_the_status_line_shows_what_it_showed_and_the_usage_is_kept(self):
        given = json.dumps({"session_id": "s", "model": {"display_name": "Opus"}, "cwd": "/日本語",
                            "rate_limits": {"seven_day": {"used_percentage": 19, "resets_at": RESETS}}}).encode()
        done = subprocess.run([sys.executable, os.path.join(HERE, "ddl_usage.py")], input=given, capture_output=True)
        self.assertEqual((done.returncode, done.stdout, done.stderr), (0, given, b""))
        self.assertEqual(usage.read("usage.json")["week"]["percent"], 19)

    def test_an_input_without_a_weekly_limit_or_no_json_passes_and_keeps_nothing(self):
        for given in (b"", b"{", b"[]", b'{"session_id": "s"}', b'{"session_id": "s", "rate_limits": {"seven_day": null}}',
                      b'{"session_id": "s", "rate_limits": {"seven_day": {"used_percentage": "19", "resets_at": 1}}}'):
            done = subprocess.run([sys.executable, os.path.join(HERE, "ddl_usage.py")], input=given, capture_output=True)
            self.assertEqual((done.returncode, done.stdout, done.stderr), (0, given, b""))
        self.assertEqual(usage.read("usage.json"), {})
        self.assertEqual(usage.level(BEGAN), (None, None))

    def test_a_conversation_at_rest_does_not_take_back_what_another_saw(self):
        now = BEGAN + 24 * HOUR
        self.see(19, now, "rest")
        self.see(20, now + 60, "busy")
        week = self.see(19, now + 120, "rest")["week"]
        self.assertEqual((week["percent"], week["points"]), (20, [[20, now + 60]]))
        self.assertEqual(self.see(19, now + 180, "late")["week"]["percent"], 20)

    def test_a_conversation_at_rest_says_nothing_of_now_however_long_it_shows_its_value(self):
        self.run_at(1.0, 6)
        now = BEGAN + 40 * HOUR
        percent = self.see(17, now, spent=5)["week"]["percent"]
        for hours in range(1, 4):
            self.see(17, now + hours * HOUR, spent=5)
        self.assertEqual(usage.level(now + 3 * HOUR), (None, None))
        self.see(17, now + 3 * HOUR, spent=6)  # it answered once more
        self.assertIsNotNone(usage.level(now + 3 * HOUR)[0])
        self.see(30, now + 4 * HOUR, "b")
        week = self.see(17, now + 40 * HOUR, spent=6)["week"]  # shown again more than a day later
        self.assertEqual((percent, week["percent"], week.get("back")), (17, 30, None))

    def test_a_limit_given_back_counts_from_there_and_a_new_week_from_its_start(self):
        now = BEGAN + 24 * HOUR
        self.see(60, now)
        week = self.see(5, now + 60)["week"]
        self.assertEqual((week["percent"], week["points"], week["from"]), (5, [], [5, now + 60]))
        week = self.see(1, RESETS + 60, resets=RESETS + usage.WEEK)["week"]
        self.assertEqual((week["percent"], week["resets"]), (1, RESETS + usage.WEEK))
        self.assertEqual(self.see(60, RESETS + 120, "old")["week"]["percent"], 1)

    def test_the_same_percent_in_a_new_week_is_a_new_value(self):
        self.see(5, RESETS - 60, "a")
        self.see(1, RESETS + 60, "b", RESETS + usage.WEEK)
        self.assertEqual(self.see(5, RESETS + 120, "a")["week"]["percent"], 1)  # still last week's
        self.assertEqual(self.see(5, RESETS + 180, "a", RESETS + usage.WEEK)["week"]["percent"], 5)


class LevelTest(UsageTest):
    def test_a_steady_pace_gives_its_own_level_whenever_it_is_read(self):
        """The whole numbers never make a steady pace look like another level's, wherever in a percent it starts."""
        lasting = (usage.AIM - 14) / 140  # percent an hour, a day into the week
        for times, wanted in ((0.4, "spare"), (1.0, "even"), (1.4, "fast"), (2.2, "stop")):
            for used in (10.0, 10.3, 10.7, 10.95):
                with self.subTest(times=times, used=used):
                    usage.write("usage.json", {})
                    self.run_at(times * lasting, 9, used=used)
                    state, start = usage.read("usage.json"), BEGAN + 33 * HOUR
                    self.assertEqual(state["level"]["now"], wanted)
                    self.assertEqual(usage.level(start)[0], wanted)

    def test_the_level_follows_only_what_lasts_half_an_hour(self):
        now = self.run_at(0.55, 8)
        self.assertEqual(usage.level(now)[0], "even")
        week = usage.read("usage.json")["week"]
        jump = week["percent"] + 6
        self.see(jump, now + 60)
        self.assertEqual(usage.level(now + 120)[0], "even")
        self.see(jump, now + 60 + usage.HOLD)
        self.assertEqual(usage.level(now + 120 + usage.HOLD)[0], "stop")

    def test_nothing_is_known_after_two_hours_without_a_reading_or_past_the_reset(self):
        now = self.run_at(2, 6)
        self.assertEqual(usage.level(now)[0], "stop")
        self.assertEqual(usage.level(now + usage.FRESH + 60), (None, None))
        self.assertEqual(usage.level(RESETS), (None, None))
        self.assertTrue(usage.room("x", now + usage.FRESH + 60))

    def test_a_spoiled_file_holds_nobody(self):
        for spoiled in ({"week": 3}, {"week": {}}, {"week": {"resets": RESETS, "seen": BEGAN}}, {"week": None}):
            usage.write("usage.json", spoiled)
            self.assertEqual(usage.level(BEGAN + 60), (None, None))
            self.assertIsNone(usage.may_start("a", 1, "o/r", now=BEGAN + 60))


class SeatTest(UsageTest):
    def at(self, level, now=BEGAN + 24 * HOUR):
        """A store whose level is `level` at `now`."""
        rate = {"spare": 0.1, "even": 0.55, "fast": 0.8, "stop": 2}[level]
        self.assertEqual(usage.level(now := self.run_at(rate, 9))[0], level)
        return now

    def test_as_many_begin_as_the_level_seats(self):
        for level, seats in (("even", 4), ("fast", 2), ("stop", 1)):
            with self.subTest(level=level):
                usage.write("usage.json", {})
                usage.write("seats.json", {})
                now = self.at(level)
                begun = [usage.may_start(str(n), n, "o/r", now=now) is None for n in range(1, 7)]
                self.assertEqual(begun, [n <= seats for n in range(1, 7)])

    def test_no_limit_while_usage_is_spare_or_unknown(self):
        self.assertTrue(all(usage.may_start(str(n), n, "o/r", now=BEGAN) is None for n in range(9)))
        now = self.at("spare")
        self.assertTrue(all(usage.may_start(str(n), n, "o/r", now=now) is None for n in range(9)))

    def test_the_card_begun_goes_on_and_what_the_person_asked_for_begins(self):
        now = self.at("stop")
        self.assertIsNone(usage.may_start("a", 1, "o/r", now=now))
        self.assertIsNone(usage.may_start("a", 1, "o/r", now=now + 60))
        said = usage.may_start("b", 2, "o/r", now=now)
        self.assertEqual((said["level"], said["seats"], said["others"]), ("stop", 1, [("o/r", 1)]))
        self.assertIsNone(usage.may_start("b", 2, "o/r", now=now, asked=True))

    def test_a_closed_or_quiet_conversation_frees_its_seat(self):
        now = self.at("stop")
        usage.may_start("a", 1, "o/r", now=now)
        self.assertFalse(usage.room("b", now))
        usage.leave("a")
        self.assertTrue(usage.room("b", now))
        usage.may_start("a", 1, "o/r", now=now)
        self.see(usage.read("usage.json")["week"]["percent"] + 2, now + usage.QUIET)
        self.assertTrue(usage.room("b", now + usage.QUIET))

    def test_a_seat_whose_card_has_no_branch_or_was_closed_is_free(self):
        now = self.at("stop")
        root = os.path.join(self.store, "project")
        subprocess.run(["git", "init", "-q", "-b", "main", root], check=True)
        usage.may_start("a", 1, "o/r", now=now, root=root)
        self.assertFalse(usage.room("b", now + 1))  # its branch is being made
        self.assertTrue(usage.room("b", now + usage.BEGINS))  # and was not
        subprocess.run(["git", "-C", root, "-c", "user.name=x", "-c", "user.email=x@example.invalid", "commit", "-q",
                        "--allow-empty", "-m", "base"], check=True)
        subprocess.run(["git", "-C", root, "branch", "card/1-x"], check=True)
        self.assertFalse(usage.room("b", now + usage.BEGINS))
        usage.leave(card=1, repo="other/r")
        self.assertFalse(usage.room("b", now + usage.BEGINS))
        usage.leave(card=1, repo="o/r")
        self.assertTrue(usage.room("b", now + usage.BEGINS))

    def test_seats_taken_and_left_at_once_lose_nothing(self):
        """Twelve processes at a time take a seat of their own or leave one: every change stands."""
        now = BEGAN
        for n in range(12):
            usage.may_start("old{}".format(n), n, "o/r", now=now)
        code = ("import sys; sys.path.insert(0, {!r}); import ddl_usage as u; n = int(sys.argv[1]); "
                "u.may_start('new%d' % n, 100 + n, 'o/r', now={}) if n % 2 else u.leave('old%d' % n)").format(HERE, now)
        running = [subprocess.Popen([sys.executable, "-B", "-c", code, str(n)]) for n in range(12)]
        self.assertEqual([one.wait() for one in running], [0] * 12)
        self.assertEqual(sorted(usage.read("seats.json")["seats"]), sorted(
            ["old{}".format(n) for n in range(1, 12, 2)] + ["new{}".format(n) for n in range(1, 12, 2)]))

    def test_one_can_always_begin(self):
        """Whatever the order in which conversations end their Cards and ask for the next, some Card is being made: the
        last one asking is never held."""
        now, draw = self.at("stop"), random.Random(7)
        for _ in range(200):
            usage.write("seats.json", {"seats": {str(n): {"card": n, "repo": "o/r", "at": now} for n in range(5)}})
            order = [str(n) for n in range(5)]
            draw.shuffle(order)
            begun = [usage.may_start(name, 10 + int(name), "o/r", now=now) is None for name in order]
            self.assertEqual(begun, [False] * 4 + [True])

    def test_the_last_three_percent_are_kept_for_what_was_begun_and_what_the_person_asks_for(self):
        now = self.at("stop")
        self.assertIsNone(usage.may_start("a", 1, "o/r", now=now))
        now += 60
        self.see(97, now)
        self.assertEqual(usage.level(now)[0], "spent")  # at once, unlike a pace
        self.assertIsNone(usage.may_start("a", 1, "o/r", now=now))
        self.assertEqual(usage.may_start("a", 2, "o/r", now=now)["seats"], 0)
        self.assertFalse(usage.room("a", now))
        self.assertIsNone(usage.may_start("a", 2, "o/r", now=now, asked=True))
        self.see(40, now + 60)  # the limit was given back
        self.assertNotEqual(usage.level(now + 60)[0], "spent")

    def test_the_person_hears_a_change_once_with_what_waits(self):
        self.assertIsNone(usage.news(BEGAN))
        now = self.at("stop")
        usage.may_start("a", 1, "o/r", now=now)
        usage.may_start("b", 2, "o/r", now=now)
        said = usage.news(now)
        self.assertEqual((said["level"], said["waits"]), ("stop", [("o/r", 2)]))
        self.assertLess(said["ends"], RESETS)
        self.assertIsNone(usage.news(now + 60))

    def test_a_change_between_two_calm_levels_is_news_only_once_a_card_waits(self):
        now = self.at("even")
        self.assertIsNone(usage.news(now))
        for n in range(5):
            usage.may_start(str(n), n, "o/r", now=now)
        self.assertIsNone(usage.news(now))  # the level is the one it was
        usage.write("usage.json", dict(usage.read("usage.json"), told="spare"))
        said = usage.news(now)
        self.assertEqual((said["level"], said["ends"], said["waits"]), ("even", None, [("o/r", 4)]))
        self.assertIsNone(usage.news(now))
        usage.leave(card=4, repo="o/r")  # closed before it was begun
        self.assertEqual(usage.standing(now)[1], {})

    def test_without_the_lock_nothing_is_written(self):
        now = self.at("stop")
        usage.may_start("a", 1, "o/r", now=now)
        before = usage.read("seats.json")
        with usage.alone() as held:
            self.assertTrue(held)
            self.assertIsNotNone(usage.may_start("b", 2, "o/r", now=now))
            usage.leave("a")
            self.assertIsNone(usage.news(now))
        self.assertEqual(usage.read("seats.json"), before)
        self.assertIsNotNone(usage.news(now))


if __name__ == "__main__":
    unittest.main()
