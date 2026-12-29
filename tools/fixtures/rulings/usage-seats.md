# Ruling: a new Card waits while the week's usage would run out before its reset

A plan's weekly usage is shared by every conversation of a computer. The gate reads it from what Claude Code hands the status line, a whole percent, and holds back only the beginning of a Card. It can err in two ways: it can hold a Card that had room, which costs time while usage is left over; or it can let one begin that uses up the week, and then every conversation stands still until the reset. Work that was begun is never the one to pay: a Card left half made has used its share for nothing.

### a-new-card-waits-for-a-seat
- en: In every case where a Claude Code conversation begins a Card while as many others on this computer make one as the pace of the week's usage seats, the gate refuses the call that begins it, says what is used, how it ends and how many are at work, and holds nothing else.
- when: a shell call that makes the first branch `card/<n>-…` of a Card (`git worktree add -b`, `git switch -c`, `git checkout -b`, `git branch`, the gate's `take <n>`), in a project that runs as Symphony. The seats are 4 at the pace that lasts, 2 from 1.2 times it, 1 from 1.6 times it, none once 97 % is used, and without a limit below 0.8 times it
- except: the Card has a branch already, here or fetched; the person asked for it here (a Card made from what they said in the Turn, or one that a line they typed there in the last 24 hours names); a conversation of Codex or OpenCode, whose models use other limits; no reading of the last two hours, as in an account without a weekly limit
- then: the refused conversation gives up the seat of the Card it made before, so until 97 % is used the last one asking always gets one: some Card is always being made. From there on the rest is kept for what was begun and what the person asks for. The turn's end asks for no Card there is no seat for. A seat is free again when its Card's pull request goes before the person, the Card is closed, its branch was never made or is gone, or its conversation closes
- tolerable: a line that names the Card and asks for something else lets it begin; a seat stays taken for 30 minutes after a conversation fell silent without closing; a conversation that makes several Cards at once holds one seat, which goes with one of them; a call passes that begins the Card after a command whose name is a variable, and one is counted whose branch lies in a part that never runs; without the lock on the count within a second, the call is judged and leaves no trace

| Case | Behaviour | Fixed by |
|---|---|---|
| one conversation makes a Card at 60 % with the week running out, another begins one, by any of the five calls and however Git takes the name | refused, naming the percent and that 1 Card is being made | `test_a_new_card_waits_while_others_are_made_and_the_weeks_usage_would_run_out` in `TurnGoesOnTest`, tools/test_ddl_gate.py |
| the same call for the Card it makes already, for a Card whose branch stands, from Codex, at the pace that lasts | must not be refused | the same test |
| a Card made from what the person said, one they name in a line of their own; one made from Watch's note, one that only another session's message or another repository's or project's number names | begins; waits | `test_a_card_the_person_asked_for_here_begins_whatever_the_usage` in the same class |
| the Turn's lead ends its turn with Queued Cards left and no seat | ends, and is held once the other conversation closed | `test_the_turns_end_asks_for_no_card_there_is_no_seat_for` in the same class |
| the call goes to another project by `cd`; one call begins two Cards | judged by the project it goes to; each Card is read | the first test of this table |
| a branch that was never made; a Card closed; seats taken and left by twelve processes at once | the seat is free; no change is lost | `test_a_seat_whose_card_has_no_branch_or_was_closed_is_free`, `test_seats_taken_and_left_at_once_lose_nothing` in `SeatTest`, tools/test_ddl_usage.py |
| five conversations end their Cards and ask for the next, in any order | the last one asking begins | `test_one_can_always_begin` in `SeatTest`, tools/test_ddl_usage.py |
| 97 % is used and one conversation alone goes on | its Card goes on, the next one waits, one the person asks for begins | `test_the_last_three_percent_are_kept_for_what_was_begun_and_what_the_person_asks_for` in the same class |

### the-pace-is-taken-between-rises
- en: In every case the pace is taken between the moments at which the percent rose, never from the difference of two readings.
- when: two rises at least two hours apart are known; before that, the average since the week began or since a limit was given back
- except: that 97 % is used, or no longer, is no pace and counts at once
- then: the level follows the pace once that has stood on one side of it for half an hour. A value a conversation at rest goes on showing is no new one: it never takes back what another saw, and tells nothing of now until the conversation answers again
- tolerable: after a change of pace the level is late by the time to the next rise and half an hour. It is no more than about two hours at the pace that lasts, and less when usage is fast

| Case | Behaviour | Fixed by |
|---|---|---|
| a steady pace of 0.4, 1.0, 1.4 and 2.2 times the lasting one, begun anywhere within a percent | the level of that pace | `test_a_steady_pace_gives_its_own_level_whenever_it_is_read` in `LevelTest`, tools/test_ddl_usage.py |
| a conversation at rest shows 19 after another saw 20 | the week stands at 20 | `test_a_conversation_at_rest_does_not_take_back_what_another_saw` in `ReadingTest`, tools/test_ddl_usage.py |
| a conversation at rest shows its value for three hours, and again a day later | nothing is known of now after two; the week keeps what others saw | `test_a_conversation_at_rest_says_nothing_of_now_however_long_it_shows_its_value` in the same class |
| a conversation shows in the new week the percent it showed in the last | a new value | `test_the_same_percent_in_a_new_week_is_a_new_value` in the same class |
| the limit is given back within the week; a new week begins | counted anew from there | `test_a_limit_given_back_counts_from_there_and_a_new_week_from_its_start` in the same class |
