# Ruling: what a waiting question stops, and what a work tree keeps

A question that waits for the person stops the work it is about, and a Card's work tree keeps that Card's files apart. Each can go wrong in two ways. A wait can last longer than its answer, or hold a file nothing asks about: that costs the conversation a wait or one more call. Or a wait can end by the answer to something else, a held file can change through another name, a Run's items can go on in two places, or results can go with a removed tree: then work is done that no one agreed to, or is lost. So where the gate cannot tell, it waits or refuses and says why, and it lets go only what the person's answer names.

### the-answer-to-a-pitch-ends-only-that-pitchs-wait
- en: In every case where the person answered a pitched pull request in another conversation, the answer ends the wait of the conversation that holds the pull request's Card on that pitch, and on nothing else it reported or asked.
- when: the pitch's answer is recorded for this project, that pull request and that head, after the pitch was prepared, and reaches this conversation; every other sign of a wait since the person's last input is that pitch's own: its preparation, its question, and one report, the first after the preparation that names the pitch's ID and no other report's (`R-`) or Git review's (`G-`) or, naming no ID, its pull request (`#31`, or its address)
- except: another report, one that names neither, or one that names another ID, also beside the pitch's own; another prepared report or Git review; a second, different report after the pitch's own
- then: the wait has ended; in every excepted case it stays until the person answers here
- tolerable: a pitch's report that writes neither its ID nor `#<number>` keeps the wait, which one message in that conversation ends, and so does one that names another ID beside it, though that one is settled; one separate report that names the pull request, where the pitch's own report was never written, is read as the pitch's

### a-recorded-answer-ends-the-pitchs-wait-when-the-record-cannot-be-read
- en: In every case where a wait is kept only by the marker the turn's end left, the marker names the pitches that were all it waited on, and their recorded answers end it.
- when: the record is missing or unreadable, or on Codex shows no wait, while `<session>.pending` stands; at the turn's end every sign of a wait was a pitch's own, read as above from the record, or, where the record could not be read, from the turn's last message and the questions the conversation asked; a record that shows a report and the pitch's question but not its preparation (another shape) is read the same way
- except: the marker names no pitch (an older gate wrote it, or something else was waited on); a marker that already stood for something else when an unreadable turn ended; one of the named pitches is not answered; a question asked since is not one of them
- then: the marker holds nothing; an unreadable record is then answered as one without a marker
- tolerable: where the record cannot be read and the last message names a queued pitch by its number alone, nothing ties the two together: the wait stays

### the-place-of-all-work-trees-is-no-cards-work-tree
- en: In every case where a Card's work tree would be made at `.ddl/trees/` itself, the gate refuses it and names `.ddl/trees/card-<n>`.
- when: as in card-work-tree.md, with the path `.ddl/trees`, in any spelling
- then: refused with the call that makes it at `.ddl/trees/card-<n>`

### a-run-taken-over-is-not-taken-over-again
- en: In every case where a plan would take over a Run whose items a later Run took over, the start is refused, naming the Run that holds them now.
- when: an item of the named Run carries `takenOverBy`, whatever its status
- then: refused before anything is written, with the Run to name in `takeover` and in the plan's report instead; an item so marked keeps its mark
- tolerable: an item added to the old Run after its take-over is not carried on: it is planned again

### a-held-file-reached-by-another-path-is-held
- en: In every case where a call beside a question's held files writes a file that is the same file on disk (device and inode) as a held one, it is refused, saying so.
- when: the file written has another name (a hard link) that is a held file of the main work tree, or any file in a held Card's work tree; a waiting or a queued question alike
- except: another Card's file that only a held glob written into the work trees reaches (`.ddl/trees/*/src/*.py`): an item built in the main work tree holds nothing there, unless it is the same file on disk
- then: refused as the held file is, ending with `<path> is the same file on disk as a held one`
- tolerable: a directory a command names is not searched for such files

### the-advice-to-try-an-earlier-version-loses-no-result
- en: In every case where `keep` or `validate` refuses a directory outside the project, its advice to check an earlier version out says to keep results outside that tree, and to look with `git status --ignored` before removing it.
- when: `--cwd` names a directory that is neither the project's nor a linked work tree of it
- then: refused as before; only the text changed: `git worktree remove` deletes files Git ignores without stopping

### a-page-opens-beside-a-question-only-through-a-usual-shell
- en: In every case where a call opens a pitched pull request's page or a local page file while a question waits, it passes only when it names no shell or a usual one.
- when: Codex's `shell` field, or the shell of an argv call, is none, or sh, bash, zsh, dash or fish by its bare name or from `/bin`, `/usr/bin`, `/usr/local/bin` or `/opt/homebrew/bin`
- then: passes; with any other shell it waits for the answer

### a-hold-stops-only-the-held-items-work-tree
- en: In every case where a question holds items and a call acts only in another Card's work tree, the call goes on, wherever the conversation stands, also in the held item's own work tree.
- when: the call names that other tree itself: an edit of absolute paths in it, a shell call whose working directory is in it, a command that begins with `cd <tree> &&`, or one whose every program besides reads is a script of that tree named by its absolute path, with no other word that could be a file where the shell stands; and it is work the mandate covers: an edit, a test or a check, `sed -i` on files the mandate's globs cover, or that tree's own `ddl_gate.py validate --rules`; an asked and a queued question, Claude and Codex alike
- except: a write in the held item's work tree or of a held file in the main work tree, also by an absolute path or after a second `cd`; a relative word that may be a file where the shell stands (`--out r.txt`, `tools/held.py`); a `sed` script that writes a file of its own (`w`); a program the gate does not know
- then: goes on beside the question; in every excepted case it waits for the answer. A question with neither `holds` nor `queue` stops everything, as before
- tolerable: a script of another Card's tree run from the held tree could itself write where the shell stands, as a test run from the main work tree could before; a command in the other tree that no class of the mandate names still waits

### the-same-question-prepared-again-is-one-question
- en: In every case where a question is prepared without `replaces` while a queued one with the same decision line and the same options waits in the project, on the same pull request or none, and the two hold the same or one of them holds nothing, the new one takes the older one's place, and the answer to either ends both and what they hold.
- when: `prepare-report`, with `queue: true` or asked at once; two questions hold the same when they name the same Run and items, or, once the older one's Run is no longer open (finished, or a Turn a later one renewed), the same Card, or items of the same names where no Card is known; `replaces` is judged by the same measure
- except: a question whose answer decides more than its words, on either side: one that asks a mandate or a confirmation, goes ahead provisionally, or pitches another project's pull request; an older one whose marker does not say whether it is such a one; another decision line, other options or another pull request; other items of an open Run; a Git review
- then: the preparation names the older one (`replaces`), what the new one holds is held from then on, and it waits as its own conversation's, whatever became of the older one's; a queued one is the one asked from then on, one asked at once leaves the older waiting until the answer; an older one answered during the preparation stays answered, and the new one is not asked
- tolerable: the recommendation, the consequence and the full text may differ between the two: the answer is to the decision and its options, which are the same words, and the lead goes by the one that was answered. Told apart by those texts, a question written again after a summary would never meet its older copy, and the person would be asked twice while the Card stays held; read as one, the most that is lost is the older wording. Two different questions written with the same words and options, one of which holds nothing, are read as one

| Case | Behaviour | Fixed by |
|---|---|---|
| Card 9 held, the shell in its work tree: `cd <card-8> && sed -i '' -e … tools/held.py && git diff --numstat tools/held.py` | goes on | `test_a_workers_commands_in_its_own_work_tree_go_on_though_the_conversation_stands_in_the_held_one` in `HoldTest`, tools/test_ddl_gate.py |
| the same place: `python3 <card-8>/tools/check_x.py source`, `<card-8>/tools/ddl_gate.py validate --rules`, `<card-8>/tools/test_x.py -k one` | goes on | the same test |
| the same place: `sed -i` of `tools/held.py`, of `<card-9>/tools/held.py` after `cd <card-8>`, or after a second `cd` back | must wait | the same test |
| the same place: a script of card 8 with `--out r.txt`, with `tools/held.py`, or with `--out <card-9>/tools/held.py` | must wait | the same test |
| #31's pitch, its report, then a separate `+++DDL_REPORT`; Merge given to #31 elsewhere | still waits | `test_a_separate_report_after_an_answered_pitch_still_waits` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| #31's pitch and its report alone; Merge given elsewhere | the wait ends, as before | `test_the_principals_merge_given_elsewhere_ends_the_holders_wait_on_its_pitch` |
| a Codex record the gate cannot read, a marker left by #31's pitch; Merge given elsewhere | the wait ends | `test_an_answered_pitch_ends_its_wait_though_the_record_cannot_be_read` in `TurnPullRequestTest` |
| the same with a marker left by another report | still waits | the same test |
| the pitch's report also names another report or Git review | still waits, though the pitch is answered | `test_a_report_that_names_another_open_decision_beside_an_answered_pitch_still_waits` in `TurnPullRequestTest` |
| `git worktree add -b card/7-fix-args .ddl/trees main` | refused with `.ddl/trees/card-7` | `test_a_cards_work_tree_made_outside_the_project_is_refused_with_the_call_that_makes_it_inside` |
| a plan takes over a Run whose items another Run holds | refused, naming that Run | `test_takeover_is_refused_for_a_run_another_run_took_over` in `RunStartTakeoverTest`, tools/test_ddl_run.py |
| a main work tree's file hard-linked with one in a held Card's work tree | refused, saying it is the same file on disk | `test_the_same_file_on_disk_as_a_held_one_is_held_and_another_cards_own_file_is_not` in `HoldTest`, tools/test_ddl_gate.py |
| another Card's `src/app.py` beside a held `.ddl/trees/*/src/*.py` | must not be refused | the same test |
| `keep --cwd` in a folder outside the project | refused, the advice naming where results stay | `test_keep_runs_in_a_linked_work_tree_it_is_given_and_a_peer_chaining_cd_is_told_to_give_it` |
| `open plan.html` through `/tmp/x/sh` while a question waits | waits for the answer | `test_a_page_opens_beside_a_question_only_through_a_usual_shell` in `TurnPullRequestTest` |
| the same through no named shell, `zsh` or `/opt/homebrew/bin/fish` | must not be refused | the same test |
| a queued question that holds an item, prepared again queued or asked at once, with its holds or none | named as replaced; one answer ends the hold and leaves nothing to ask | `test_the_same_question_prepared_again_is_one_question_and_one_answer_ends_its_hold` in `QueuedTraceTest`, tools/test_ddl_gate.py |
| the same words on another item of the open Run, or another decision | must stay a question of its own | the same test |
| the older one's Run ended and another carries the item on | the new one takes its place, with `replaces` or without | `test_a_question_of_a_run_that_ended_is_asked_again_in_the_run_that_carries_its_item_on` in `QueuedTraceTest` |

A fix acts only on these rows: it never ends a wait the person's answer does not name, and never holds a file by a glob where the item is not built.
