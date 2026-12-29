#!/usr/bin/env python3
"""The plan's weekly usage: kept from what Claude Code hands its status line, compared with the pace that lasts until
the reset, and turned into how many conversations may be making a Card at once.

Run without arguments it stands before the person's own status line, `{ python3 ddl_usage.py || cat; } | ( <theirs> )`: what comes
in goes out unchanged and first, and only then is the usage in it kept, so theirs shows what it showed. It calls no
model and reads no network. `ddl_gate_core.py` asks the rest: `level`, `may_start`, `room`, `leave`, `news`.

Two files in the gate's user-level store (ddl_gate_core.grant_store), for this user alone:
- usage.json {week, sessions, level, told}: `week` {resets (epoch seconds), percent, from [percent, at], points
  [[percent, at], …], seen}, each point the moment the percent was first seen higher; `sessions` {conversation:
  [percent, at, resets, spent]}, the last value each status line showed in this week; `level` {now, off, since, resets}; `told`, the level the
  person last heard of.
- seats.json {seats, waits}: {conversation: {card, repo, at, record, root}} of who makes a Card, and of who waits to begin
  one.
Whoever changes a file reads and writes it under one lock (alone), and leaves it as it is without the lock.

The percent comes in whole numbers, about one in two hours at the pace that lasts. A difference of two readings would
therefore say 0 or 1 by chance: the pace is taken between the moments at which the percent rose.
"""
import contextlib
import json
import os
import subprocess
import sys
import time

HOUR = 3600
WEEK = 7 * 24 * HOUR
AIM = 97  # percent of the week that work may use up before the reset: the rest is room for what the readings miss
SPAN = 2 * HOUR  # the least time between the two rises a pace is taken from
HOLD = 30 * 60  # seconds a pace stands on one side of the level before the level follows it
FRESH = 2 * HOUR  # a reading older than this says nothing of now, and holds nobody
BEGINS = 60  # seconds after a seat was taken before its Card's branch must stand
QUIET = 30 * 60  # seconds without a word in a conversation's record after which its seat is free
KEPT = 24 * HOUR  # how long a Card that waits is kept
POINTS = 100  # rises kept: a week has no more
# The level by how many times the lasting pace the present one is (below each number), and the seats at it: how many
# conversations of this computer may be making a Card at once (None: no limit). At the last one AIM is used up, and what is
# left is for what was begun and what the person asks for.
LEVELS = (("spare", 0.8, None), ("even", 1.2, 4), ("fast", 1.6, 2), ("stop", 1e9, 1), ("spent", float("inf"), 0))
ORDER = [name for name, _, _ in LEVELS]
SEATS = {name: seats for name, _, seats in LEVELS}


def store():
    """The gate's user-level store (ddl_gate_core.grant_store): the path only."""
    return os.path.abspath(os.environ.get("DDL_GATE_GRANT_DIR") or os.path.join(
        os.environ.get("XDG_STATE_HOME") or os.path.join(os.path.expanduser("~"), ".local", "state"), "ddl-gate"))


def read(name):
    """The object in the store's file `name`; {} when it is absent or cannot be read."""
    try:
        with open(os.path.join(store(), name), encoding="utf-8") as fh:
            found = json.load(fh)
    except (OSError, ValueError):
        return {}
    return found if isinstance(found, dict) else {}


def write(name, value):
    """Make `value` the whole of the store's file `name`; a reader never sees half of it."""
    base = store()
    os.makedirs(os.path.dirname(base), exist_ok=True)
    if not os.path.isdir(base):
        os.mkdir(base, 0o700)
    beside = os.path.join(base, "{}.{}.{}".format(name, os.getpid(), time.time_ns()))
    fd = os.open(beside, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            json.dump(value, fh)
        os.replace(beside, os.path.join(base, name))
    except OSError:
        os.unlink(beside)
        raise


@contextlib.contextmanager
def alone():
    """Whether nobody else changes the store's two files meanwhile: False where the lock cannot be had within a second,
    since a call of the person's work never waits for a count, and then nothing is written."""
    fd, held = None, False
    try:
        os.makedirs(store(), mode=0o700, exist_ok=True)
        fd = os.open(os.path.join(store(), "usage.lock"), os.O_RDWR | os.O_CREAT, 0o600)
        for _ in range(50):
            try:
                if os.name == "nt":
                    import msvcrt
                    msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                held = True
                break
            except OSError:
                time.sleep(0.02)
    except OSError:
        pass
    try:
        yield held
    finally:
        if fd is not None:
            os.close(fd)  # which lets the lock go


def number(value):
    return type(value) in (int, float) and value == value and abs(value) != float("inf")


def reading(given):
    """(conversation, percent, resets, spent) of a status line's input, or None when it carries no weekly usage: an
    account without a plan's limit, and a conversation before its first answer. `spent`: the time its answers took until
    now, which stands still while it rests."""
    week = given.get("rate_limits") if isinstance(given, dict) else None
    week = week.get("seven_day") if isinstance(week, dict) else None
    session = given.get("session_id") if isinstance(given, dict) else None
    if not isinstance(week, dict) or not isinstance(session, str) or not session:
        return None
    percent, resets, cost = week.get("used_percentage"), week.get("resets_at"), given.get("cost")
    spent = cost.get("total_api_duration_ms") if isinstance(cost, dict) else None
    return (session, percent, resets, spent) if number(percent) and number(resets) else None


def taken(state, found, now):
    """`state` (usage.json's object) with the reading `found` (reading) taken in at `now`.

    A conversation at rest goes on showing the value of its last answer, so only a value that is new for its
    conversation counts, and the same one is a reading of now only after another answer. A later reset begins the week anew; an earlier one is last week's and says nothing. Within a
    week the percent rises: one lower by 1 came late, and one lower by 2 or more is a limit given back, from which the
    count begins again."""
    session, percent, resets, spent = found
    state = dict(state)
    sessions = {name: value for name, value in (state.get("sessions") or {}).items() if now < value[2]}
    before = sessions.get(session)
    new = not before or before[0] != percent or abs(before[2] - resets) > 60  # the same percent of another week is new
    answered = new or before[3:] != [spent]
    sessions[session] = [percent, now, resets, spent]
    state["sessions"] = sessions
    week = state.get("week")
    if not week or resets > week["resets"] + 60:
        state["week"] = {"resets": resets, "percent": percent, "from": [percent, now], "points": [], "seen": now}
    elif resets >= week["resets"] - 60:
        week = dict(week)
        if new and percent > week["percent"]:
            week.update(percent=percent, points=(week["points"] + [[percent, now]])[-POINTS:])
        elif new and percent <= week["percent"] - 2:
            week.update(percent=percent, points=[], back=True)
            week["from"] = [percent, now]
        if answered and percent == week["percent"]:
            week["seen"] = now
        state["week"] = week
    return settled(state, now)


def pace(week, now):
    """Percent of the week used per hour of late: between the last rise and the nearest one at least SPAN before it, and
    no more than the next rise, when it is overdue, leaves possible. Without two such rises the average since the week
    began, or since the limit was given back."""
    points = week["points"]
    if points:
        last = points[-1]
        early = next((point for point in reversed(points) if last[1] - point[1] >= SPAN), None)
        if early:
            return min((last[0] - early[0]) / (last[1] - early[1]), (last[0] - early[0] + 1) / (now - early[1])) * HOUR
    since, base = (week["from"][1], week["from"][0]) if week.get("back") else (week["resets"] - WEEK, 0)
    return (week["percent"] - base) / max(now - since, HOUR) * HOUR


def ratio(week, now):
    """How many times the pace that lasts until the reset the present one is."""
    left = AIM - week["percent"]
    return float("inf") if left <= 0 else pace(week, now) / (left / max(week["resets"] - now, 60) * HOUR)


def raw(week, now):
    times = ratio(week, now)
    return next(name for name, below, _ in LEVELS if times < below or below == float("inf"))


def settled(state, now):
    """`state` with its level: it follows the pace once that has stood on one side of it for HOLD, so that one reading
    changes nothing. That AIM is used up, or no longer, is no pace and counts at once."""
    found, level = raw(state["week"], now), state.get("level")
    if not level or level.get("resets") != state["week"]["resets"] or (found == "spent") != (level["now"] == "spent"):
        level = {"now": found, "off": 0, "since": now, "resets": state["week"]["resets"]}
    else:
        off = (ORDER.index(found) > ORDER.index(level["now"])) - (ORDER.index(found) < ORDER.index(level["now"]))
        if off and off == level["off"] and now - level["since"] >= HOLD:
            level = dict(level, now=found, off=0, since=now)
        elif off != level["off"]:
            level = dict(level, off=off, since=now)
    return dict(state, level=level)


def level(now=None):
    """(level, week) in force, or (None, None) where nothing is known of now: no reading, one older than FRESH, a week
    that ended. Then nothing is held."""
    now, state = time.time() if now is None else now, read("usage.json")
    try:
        week = state["week"]
        if now >= week["resets"] or now - week["seen"] > FRESH:
            return None, None
        return settled(state, now)["level"]["now"], week
    except (KeyError, TypeError, IndexError, ValueError):
        return None, None


def branched(seat, now):
    """Whether the Card of `seat` has a branch in its project: none does whose making failed, or that was merged and
    deleted. A seat taken a moment ago has none yet, and one whose project cannot be read is taken to have one."""
    if now - seat["at"] < BEGINS or not isinstance(seat.get("root"), str):
        return True
    try:
        said = subprocess.run(["git", "-C", seat["root"], "for-each-ref", "--count=1", "--format=%(refname)",
                               "refs/heads/card/{}-*".format(seat["card"])], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return True
    return said.returncode != 0 or bool(said.stdout.strip())


def alive(seat, now):
    """Whether the conversation of `seat` said something in the last QUIET seconds, by its record's time."""
    moments = [seat["at"]] if number(seat.get("at")) else []
    try:
        moments.append(os.stat(seat["record"]).st_mtime)
    except (OSError, KeyError, TypeError, ValueError):
        pass
    return bool(moments) and now - max(moments) < QUIET


def standing(now, empty=None):
    """({conversation: seat} of those alive whose Card is being made, {conversation: wait}) in seats.json. `empty`: the
    seats found before to have no branch (branched), for whoever holds the lock and must not wait for Git."""
    found = read("seats.json")
    seats, waits = ({name: one for name, one in (found.get(key) or {}).items() if isinstance(one, dict)}
                    for key in ("seats", "waits"))
    return {name: seat for name, seat in seats.items() if alive(seat, now) and (
        branched(seat, now) if empty is None else empty.get(name) != seat)}, \
        {name: wait for name, wait in waits.items() if number(wait.get("at")) and now - wait["at"] < KEPT}


def ends(week, now):
    """When the week's usage runs out at the present pace; None when it lasts until the reset."""
    speed = pace(week, now)
    out = now + (100 - week["percent"]) / speed * HOUR if speed > 0 else None
    return out if out and out < week["resets"] else None


def may_start(session, card, repo, record=None, now=None, asked=False, root=None):
    """None when the conversation may begin Card `card` of `repo` now, and it takes a seat; else {level, percent, resets,
    ends, seats, others}: as many others make a Card as the level seats. A conversation refused gives up the seat of the Card it
    made before, so the last one asking always gets one until AIM is used up. `asked`: the person asked for this Card here themselves, and
    what they decide is not held."""
    now = time.time() if now is None else now
    empty = {name: seat for name, seat in (read("seats.json").get("seats") or {}).items()
             if isinstance(seat, dict) and alive(seat, now) and not branched(seat, now)}
    with alone() as held:
        seats, waits, said = seated(session, card, repo, record, now, asked, root, empty)
        if held:
            write("seats.json", {"seats": seats, "waits": waits})
    return said


def seated(session, card, repo, record, now, asked, root, empty):
    """(seats, waits, may_start's answer) once the conversation asked to begin the Card."""
    seats, waits = standing(now, empty)
    mine, (found, week) = seats.pop(session, None), level(now)
    entry = {"card": card, "repo": repo, "at": now, "record": record, "root": root}
    if found and SEATS[found] is not None and len(seats) >= SEATS[found] and not asked \
            and not (mine and (mine.get("card"), mine.get("repo")) == (card, repo)):
        waits[session] = entry
        said = {"level": found, "percent": week["percent"], "resets": week["resets"], "ends": ends(week, now),
                "seats": SEATS[found],
                "others": sorted((seat.get("repo") or "", seat["card"]) for seat in seats.values())}
    else:
        seats[session], said = entry, None
        waits = {name: wait for name, wait in waits.items() if (wait.get("card"), wait.get("repo")) != (card, repo)}
    return seats, waits, said


def room(session, now=None):
    """Whether the conversation could begin another Card now, without taking a seat."""
    now = time.time() if now is None else now
    found = level(now)[0]
    if not found or SEATS[found] is None:
        return True
    return sum(name != session for name in standing(now)[0]) < SEATS[found]


def leave(session=None, card=None, repo=None):
    """Take out of the seats and of those who wait a conversation that closed, or whoever makes or waits to begin the
    Card `card` of `repo`, which was closed or went before the person."""
    def stays(name, one):
        return name != session if session else not isinstance(one, dict) or (one.get("card"), one.get("repo")) != (card, repo)
    if not os.path.exists(os.path.join(store(), "seats.json")):
        return
    with alone() as held:
        found = read("seats.json")
        left = {key: {name: one for name, one in (found.get(key) or {}).items() if stays(name, one)}
                for key in ("seats", "waits")}
        if held and left != found:
            write("seats.json", left)


def news(now=None):
    """What the person has not heard yet: {level, percent, resets, ends (ends), waits [(repo, card)]} once after the
    level changed, then None. A first level is news when few seats are left at it, and a change between two that leave
    room when a Card waits."""
    now = time.time() if now is None else now
    found, week = level(now)
    if not found:
        return None
    with alone() as held:
        state, waits = read("usage.json"), standing(now, {})[1].values()
        told = state.get("told")
        if told == found or not held:
            return None
        write("usage.json", dict(state, told=found))
    if not {told, found} & {"fast", "stop", "spent"} and not (told and waits):
        return None
    return {"level": found, "percent": week["percent"], "resets": week["resets"], "ends": ends(week, now),
            "waits": sorted({(wait.get("repo") or "", wait["card"]) for wait in waits})}


def main():
    given = sys.stdin.buffer.read()
    try:
        sys.stdout.buffer.write(given)
        sys.stdout.flush()
        os.close(sys.stdout.fileno())  # theirs starts to work with it now, not after the file is written
    except (OSError, ValueError):
        pass
    try:
        found = reading(json.loads(given))
        if found:
            with alone() as held:
                if held:
                    write("usage.json", taken(read("usage.json"), found, time.time()))
    except Exception:  # a status line is shown whatever became of the count
        pass
    os._exit(0)


if __name__ == "__main__":
    main()
