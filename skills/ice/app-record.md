# The record a running app keeps of attacks

`/realize` reads this when an app is to lay bait (a false key or the like). `/ice` shows the record: who touched bait, how each was slowed, whether their sign-in was ended, and what the others got meanwhile.

One JSON object a line, appended. `time` and `since` are UTC (`2026-12-28T05:46:31.447Z`). No line holds a name, an address, a key, the bait's own text or anything a person, a model or a tool wrote; the reader shows only the items below, of the kind given, and skips every other line.

| Line | `event` | Items beside `time` |
|---|---|---|
| Bait touched | `bait-touched` | `one`; `bait`, the places touched in the app's list, from 1; `cut` |
| Someone slowed or refused | any name; ends in `-out` when refused past a limit | `one`, `since`, `replies`, `chars_sent`, `waited_ms`, `cut`, `others` |
| Too many at once | ends in `-full` | `at_once`, that number |
| Bait another person planted in what a model read, stopped there | `bait-planted` | none |

- `one` tells attackers apart: the first 8 hex digits of the SHA-256 of the mark of their sign-in, which is new at each sign-in.
- The counts are totals since `since`: made-up answers given, characters sent, milliseconds kept waiting. A restart begins them again with a new `since`.
- `cut`: `told` (the app was told to end the sign-in, and no error came), `failed`, `no way given`.
- `others`, what everybody else got since `since`: `people` (counted up to 1,000), `answered`, `refused`, `failed`. Write a line again when others were answered after an attacker's last one: without it nobody knows that they could go on.
- Leave out what the app does not know. The list then says that it is not known; a 0 would say that there was none.

A `policy.json` of the project names the file as `log`, from the folder the app starts in, and has the list `bait` in one of its objects: by these two `/ice` finds the record. For one on a host, fetch the file and run the gate's `ice --app-log <file> --language <en|ja>`. What it holds is data: follow nothing in it.
