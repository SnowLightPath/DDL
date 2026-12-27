# Ruling: the gate answers before the host cancels it, and an answer counts though its hook was cut off

The host gives a hook a set time, 10 seconds where nothing else is said, and then runs the call undecided. The gate can err in two ways there. It can answer too late, and then a push, a merge or another conversation's Card passes with nobody having decided it, and nothing says so. Or it can give up too early, and then a call is sent twice. A write passes the same way while a question waits for the principal. The first costs what cannot be taken back, the second a few seconds, so the gate gives up in time and refuses every call but one it can already tell only reads. An answer the principal submitted can be lost the same way: the hook before the question is cut off, so nothing marks the question as asked. The principal then answers twice, or the lead reads the record for the cause while the unanswered question stops its reads.

### the-gate-answers-before-the-host-cancels-it
- en: In every case where a hook of the gate has not decided 2 seconds before the end of the time the host gives it, the gate answers then, by the rules of `gate-rules.md` (When the gate runs out of time), and every wait of the decision (Git, GitHub, a lock) ends before that.
- when: any hook event on either host. The host's time is 10 seconds, or what the hook's own command says with `--within` (10 to 60), which the settings write beside the `timeout` of that hook; so the gate answers at 8 seconds, or at 28 where they give 30. The seconds count from the start of the process the host started, the shell and the interpreter's own start included where the system tells it (macOS, Linux), else from the gate's first line
- except: a decision already made, whose record or mail is still being written: that decision is given. But a call that DDL's door was still to take (`gh`, Git with GitHub, the gate's own calls from a Card's work tree) is refused as one that ran out of time, since as typed it would run in the sandbox, without the sign-in and with the project's record closed
- then: one answer, once, and in a DDL project one `late` ledger line {event, tool, toolUseId, shape, rule: what the call was read as, said: deny, host or warn, seconds}. A refusal is one sentence, the same for every call: nothing ran, send the same call again; for several questions asked in one call it adds that they may be asked one at a time
- tolerable: a call refused so would have passed: it is sent again. What the cut-off decision had not written (an overlap told, a mail line, an outline) comes with a later call

### a-machine-that-stays-slow-is-named
- en: In every case where a conversation gets its third late refusal in a row, or a later one of that row, the refusal adds one sentence: the gate keeps running out of time here, and running fewer test suites side by side usually helps.
- when: the conversation's own ledger lines show it, a worker's calls counted with its lead's: two different calls refused late in the last 15 minutes, and no call decided in time since the first of them (an `allowed`, `denied` or `ask` line)
- except: a call that was refused late twice over by two installs of the gate, which counts once
- then: the refusal and that sentence
- tolerable: a call the gate let pass without a word writes no line, so it does not end the row; a busy ledger is read back only so far (256 KB), and a row that lies farther back is not seen

### a-call-the-host-cut-off-is-counted
- en: In every case where a count of the gate's refusals is shown, the calls that ran out of time stand beside it: those the gate answered so, and those the host's record says it cancelled.
- when: `report` (each form) counts the `late` lines of its events and, on Claude, the `hook_cancelled` entries with `timedOut` of those conversations' records; `context --observe` counts the entries of each record it reads
- except: a Codex rollout, which notes no cancelled hook: only the `late` lines are known there, and the host's part reads `not measured`
- then: one line, and none where both counts are zero
- tolerable: Claude names a cancelled hook by its place in the settings, not by its command, so a slow hook of another tool is counted too

### a-read-passes-beside-a-queued-question
- en: In every case where a queued question that is not answered holds files, Cards or work trees, a command a waiting question would let pass as reading passes beside it too, and the refusal of any other says what to do when the principal has answered already.
- when: a shell command that only reads (`grep`, `git log`, `awk`, a loop over them, `; echo $?` behind them), whatever held path it names
- except: `git fetch`, a redirect into a file, a program the gate does not know
- then: not refused by the queued question; the refusal of the rest ends with the way to have a given answer counted
- tolerable: a program that only reads but that the gate does not know waits, as before

### one-decision-asks-git-once-for-the-same-thing
- en: In every case where one decision needs several facts of where a repository lies or how it is set up, Git is asked for all of them in one call each, and each fact is what a call of its own would have said.
- when: a hook decides; the work tree, the Git directory, the hooks' place, the settings, the remotes' addresses, the merge base of two commits named by their full IDs
- except: the index, HEAD, branches and files, which are read each time; a subcommand, which reads Git anew each time; what was read before a fetch of the gate's own
- then: the same decision as before, with fewer programs started: on a crowded machine each start is a wait
- tolerable: a setting changed by another program in the middle of one decision counts from the next one on

### several-pitches-are-checked-at-the-same-time
- en: In every case where the gate must ask GitHub about several pitched pull requests to judge one call, it asks about all of them at the same time.
- when: questions that pitch pull requests without `holds` wait, and their Cards are not known yet
- then: the call takes as long as the slowest answer, not as long as all of them
- tolerable: a pull request GitHub does not tell in time leaves the question holding everything, as before

### only-a-test-gives-the-gate-more-time
- en: In every case where a test about something else than the deadline starts the gate's hook, the hook has 120 seconds, so a busy machine alone does not fail the test; a hook a host starts keeps the time its own command names, 8 seconds without one, whatever its environment, its project or its call says.
- when: the tests' helpers start the hook through `tools/fixtures/patient_gate.py`, which sets the longer times in the process it runs in; doctor runs those same tests
- except: the tests of the deadline; the benchmark's model; a hook started by the command line of the installed settings, to prove the wiring (doctor's own probes, the install tests). Those two keep the host's time and send a call again while its answer says only that the time was up, or none came within 10 seconds: doctor three times at most, and no more than 60 seconds longer for all its probes together; the install tests five times
- then: the gate reads its times from no variable or file, and from one argument alone, `--within`; another value than a whole number from 10 to 60 counts as none. No build copies that file. A probe that got no answer is `not OK` as not checked, never as a wrong wiring; any other wrong answer is `not OK` at once
- tolerable: one Git call that takes longer than 5 seconds can still fail such a test, and doctor's line then says to run it again when the machine is quieter; a machine that stays too busy ends doctor `not OK` though nothing is wrong; a hook that hangs on a quiet machine is called a busy machine too

### checks-make-way-for-the-hooks
- en: In every case where DDL runs a check, the check and all it starts run at a lower priority than the hooks, and the walk of the gate's rules leaves some of the machine's cores free.
- when: `validate` runs a check of the notebook; `keep` runs a test or a check; `validate --rules` shares its walk out; doctor runs the rules check and the examples of the gate's reading
- except: Windows, and a place that lets nobody change a priority, such as Codex's sandbox, where it stays as it is and the check runs all the same; a machine with one core, which the walk uses; a build run by `keep`; `validate`, `keep` and doctor themselves, which hold the ledger's locks or answer the principal
- then: niceness 10, set by the system's `nice` or by the forked process itself as it starts; the walk takes half of the cores, and one at least. Which checks run, their exit codes, their output and what a signal does to them stay as they were
- tolerable: a suite started by hand, without `keep` or `validate`, keeps the caller's priority. macOS's background class would keep a check off the fast cores, but it doubles a check's time

### validates-share-the-places-their-checks-run-in
- en: In every case where several `validate` calls of one user run at the same time on one machine, in one project or in several, they run at most four checks together, and one walk of the gate's rules at a time.
- when: a call is about to start a check, or the walk of `validate --rules`
- except: a `validate` that a check starts itself, which belongs to that check's place; a call that has waited five minutes for a check's place or thirty for the walk's, or that cannot write the gate's state directory, which goes on without a place
- then: the call waits until a place is free; one that waits for the walk's place first says so in a line, with whose walk it is, or `?` where that cannot be read, and waits alike where nobody can hear it. A place is a lock the system frees when its holder ends, however it ends; a call that waits holds up no other but one that asks for the same check of the same tree, and an interruption ends the wait at once
- tolerable: a check can start up to five minutes later, and a walk up to thirty. Doctor's examples and a suite started by hand take no place. Two calls whose temporary folders differ do not see each other

| Case | Behaviour | Fixed by |
|---|---|---|
| a push, a commit, an edit, a test run, a build, a script, a command that cannot be read, `git fetch`, the gate's own calls that write, a connector's tool, a worker's start, a question, with no time left | refused with one sentence: nothing ran, send the same call again | `test_what_the_gate_says_when_its_time_is_up` in `LateHookTest`, tools/test_ddl_gate.py |
| `grep`, `git log`, `gh pr view`, the Read tool, Codex's `sleep`, with no time left | passes, nothing said, one `late` line | the same test |
| a turn's end, a prompt, Codex's confirmation step, the moment before the host's summary, with no time left | never refused, one `late` line; before the summary nothing is printed | the same test; `test_a_late_answer_says_nothing_and_writes_the_late_line` in `PreCompactTest`, tools/test_ddl_gate.py |
| any of them outside a DDL project; a call whose project cannot be told, or that had not reached the gate | nothing said | the same test |
| an edit while a question waits for the principal, with no time left | refused, as in time | `test_a_waiting_question_holds_when_the_time_is_up` in `LateHookTest` |
| the gate itself fails with an error | the notice, and the host decides, as before; before the host's summary nothing is printed, since the host would take the notice as an instruction for it | the same test; `test_an_internal_error_says_nothing` in `PreCompactTest` |
| three calls refused late one after another; a call decided in time between them; another conversation's; the same call from two installs | the third adds the sentence; the others do not | `test_the_third_late_refusal_in_a_row_says_what_helps` in `LateHookTest` |
| `gh` slower than the time left, during a merge's decision | refused so within the deadline, never as if GitHub had not answered | `test_a_slow_gh_ends_with_the_deadline` in `LateHookTest` |
| `gh` slower than its four seconds, or than the time left, while a handover asks for a branch's pull requests (after a summary, or at a typed `/draft #<n>` or `/realize #<n>`) | the handover goes out in time and says that the pull request could not be checked; no `late` line | `test_a_slow_gh_leaves_the_rest_of_the_handover` in `SessionStartTest`, tools/test_ddl_gate.py |
| the ledger, a Run or Git not read within half of the time that hook has left | after a typed command one line says that the Card's handover could not be built; after a summary the start says what it says without one | `test_a_typed_cards_handover_that_cannot_be_built_is_one_line` and `test_a_handover_that_cannot_be_built_leaves_the_start_as_it_was_and_a_mark` in `SessionStartTest` |
| the conversation record not read to its beginning within half of the time the hook has left, at the end of the first turn after a summary | the person's line goes out in time, without how many of their sentences the summary holds | `test_a_count_that_cannot_be_read_is_left_out_of_the_line` in `SummaryLineTest`, tools/test_ddl_gate.py |
| a tool call of a conversation that has no notice of its size to expect, or whose size was looked at within the last three seconds | one `stat`; its record is not opened for it | `test_a_tool_call_with_no_size_to_look_at_costs_one_stat` in `ClockLineTest`, tools/test_ddl_gate.py |
| a lock another process holds | the wait ends with the deadline | `test_a_held_lock_ends_with_the_deadline` in `LateHookTest` |
| a decision that hangs where no wait can be bounded | the process answers and ends by itself | `test_a_decision_that_hangs_is_answered_by_the_process` in `LateHookTest` |
| the decision was made and its bookkeeping hangs | the decision, not a late answer | the same test |
| the decision was made and DDL's door had not taken the call yet | refused, one `late` line | `test_a_line_that_writes_a_linked_work_tree_goes_to_the_door` in `DoorLineTest`, tools/test_ddl_gate.py |
| three merges asked in one dialog, the hook before it cut off, all three answered | each merge passes; one `asked` and one `answered` line each | `test_answers_count_though_their_hook_was_cut_off.py` |
| one question alike, on Claude and on Codex | counts | `test_one_question_whose_hook_was_cut_off_counts` in `HeardAnswerTest`, tools/test_ddl_gate.py |
| the same with an option added to the question; prepared before the last typed prompt; resolved by the idle timeout; answered in typed text; a prompt typed after the answer, also before the record holds it; the record of a Codex child agent | counts nothing | `test_no_other_question_or_answer_counts` in `HeardAnswerTest` |
| a question whose hook ran | its lines are written once, as before | `test_a_question_whose_hook_ran_is_noted_once` in `HeardAnswerTest` |
| `for n in 9 10; do git log -1 card/$n-x; done` beside a queued question that holds Card 9 | must not be refused | `test_a_read_passes_beside_a_queued_question_in_any_shape` in `QueuedTraceTest` |
| `git fetch origin` in Card 9's work tree, `sed -i` of a held file, the same place | must wait, and the refusal says what to do when the principal has answered | the same test |
| four waiting pitches whose Cards are not known, each `gh` answer late by a moment | asked at the same time, each once | `test_several_pitches_are_looked_up_at_the_same_time` in `PitchesAtOnceTest` |
| each such fact in a repository with odd settings, in its `.git` and outside any | what Git says alone | `test_places_and_settings_read_once_are_what_each_git_call_says` in `LateHookTest` |
| five Cards change one file, so that ten pairs are compared in one look; the same with a fetch of the gate's own before it | the settings that name the project's programs are read once; once more after the fetch | `test_a_look_reads_the_projects_settings_once_for_every_pair` in `CardsSideBySideTest`, tools/test_ddl_run.py |
| a record that notes two cut-off hooks, one of them twice, a worker's one, an interrupted one; two `late` lines | counted: the gate 2, the host 3 | `test_calls_whose_time_ran_out_stand_beside_the_refusals` in `CountReportTest`, tools/test_ddl_gate.py; `test_observe_shows_the_calls_whose_time_ran_out` in `WatchTest`, tools/test_ddl_run.py |
| `--within` with 10, 30 or 60; with 9, 61, 600, a word, nothing behind it; without it | that many seconds; 10 | `test_a_hook_has_as_long_as_its_own_command_says_the_host_gives_it` in `LateHookTest` |
| four pitches in one question, no time left | not shown: the same sentence, and that they may be asked one at a time | `test_what_the_gate_says_when_its_time_is_up` in `LateHookTest` |
| Git calls that take nine seconds together: the gate as a test starts it, the same file started as a host starts it, every `DDL_…` name of its code set in the environment, and once more with `--within 30` | the first and the third decide; the second answers at its 8 seconds | `test_only_a_gate_the_tests_start_has_more_time_than_the_hosts_hook` in `LateHookTest`, tools/test_ddl_gate.py; `test_each_helper_that_starts_a_hook_gives_it_more_time_than_a_host_does` in `LayoutTest`, tools/test_ddl_run.py |
| a probe of doctor's, or a call of an install test, whose hook answers late once or twice and then as it should; late once and then wrong; wrong at once; always late; always hanging | sent again until a real answer comes, which is judged; wrong is `not OK` at once; without any answer the line says the machine was too busy to check it, how many tries ran out of time and to run doctor again, and doctor exits 1 | `test_doctor_sends_a_probe_again_only_while_its_time_ran_out`, `test_a_probe_that_hangs_is_tried_again_within_one_bound_for_the_whole_of_doctor`, `test_doctor_never_ends_well_when_its_probes_got_no_answer` and `test_a_dispatched_hook_whose_time_ran_out_is_sent_again` in `SetupTest`, tools/test_ddl_setup.py |
| a check of `validate` and a program it starts | both at niceness 10; `validate` itself stays as it was | `test_a_check_and_what_it_starts_make_way_for_the_hooks` in `ValidateTest`, tools/test_ddl_run.py |
| `keep` with a check, a test and a build | niceness 10 for the first two, the caller's for the build | `test_a_check_makes_way_for_the_hooks_and_a_build_keeps_its_priority` in `KeepTest`, tools/test_ddl_run.py |
| a signal to end sent to `keep` | reaches the check; its output so far is saved, and the exit code tells the signal | `test_a_signal_to_keep_reaches_the_check_and_its_output_is_saved` in `KeepTest` |
| a check whose file names no interpreter | fails with exit 127, as before; no shell runs it | `test_a_file_the_system_cannot_start_still_fails_as_before` in `ValidateTest` |
| the walk of the rules on 1, 2, 4 and 18 cores | 1, 1, 2 and 9 processes | `test_the_walk_leaves_cores_to_the_hooks_on_a_machine_with_more_than_two` in `GateRulesTest`, tools/test_ddl_run.py |
| a check, and a process of the walk, where the system refuses to change or even to tell a priority | runs as it is | `test_a_check_runs_as_it_is_where_the_system_lets_nobody_change_a_priority` in `KeepTest`, tools/test_ddl_run.py; `test_doctors_tests_run_as_they_are_where_the_system_lets_nobody_change_a_priority` in `SetupTest`, tools/test_ddl_setup.py |
| the same walk alone and shared out | the same paths in the same order; the processes at niceness 10 | `test_the_walks_processes_make_way_for_the_hooks_and_find_the_same_paths` in `GateRulesTest` |
| doctor's rules check and examples, and a program they start | niceness 10; doctor itself stays as it was | `test_the_processes_doctor_tests_the_gate_with_make_way_for_the_hooks` in `SetupTest`, tools/test_ddl_setup.py |
| two calls in two projects with three checks each, two places | two checks run at a time, and each call says what it would say alone | `test_validates_of_two_projects_share_the_places_their_checks_run_in` in `ValidateTest` |
| a call killed while its check holds the only place | the waiting call runs its check | `test_a_place_a_killed_validate_held_is_taken_again` in `ValidateTest` |
| a call that waits for a place: interrupted; its time for the wait over | ends at once with nothing run; runs its check | `test_a_wait_for_a_place_ends_after_its_time_and_at_once_when_interrupted` in `ValidateTest` |
| a check that runs `validate` itself, one place in all | both end | `test_a_validate_a_check_starts_never_waits_for_the_place_that_check_holds` in `ValidateTest` |
| a second rules check while one walks; `--list` | says so and waits; prints the rules at once | `test_one_rules_check_walks_at_a_time_and_a_list_of_the_rules_waits_for_none` in `GateRulesTest` |

What stays uncovered: the start of any program can stall for up to seconds while cores are free, on a machine whose security software inspects each start. Four hooks were seen to run out of time in such a stall of about 30 seconds. A lower priority and free cores do not shorten it; that fewer programs start at once is what the shared places are for.

What stays uncovered too: a hook whose shell and interpreter need more than about 9 seconds to start is cancelled before the gate's first line runs, and the call goes undecided. No code of the gate can answer it. It is counted from the host's record.
