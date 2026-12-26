# Ruling: heavy checks run on a batch machine, within a week's points

The checks of this project keep the principal's machine busy for the better part of an hour, and a machine with a batch queue runs them in minutes. `validate <IDs> --on <machine>` sends them there as one job. It can err in four ways: it can count something as checked that was not, it can blame a check for what the machine lacks, it can spend more than the principal allowed, and it can stop when the machine is away. So a check either passed there or runs here, a job is counted before it is sent, and nothing about the machine ends the call.

The machine, its queue and its prices stand in the person's own resource table, never in a project: `batch = "pbs"`, `queue`, `group` (where the site asks who pays), `hours` (the most one job may take), `points` (what an hour costs), `week` (the most points of one week) and `until` (the last day a job is sent).

### a-check-goes-where-it-can-run
- en: In every case a check named by `validate --on` runs there or here, and the lines say which ran here and why.
- when: a machine of the resource table with `batch`, reached as `remote` reaches one: a mandate that names it with `remote-run` and hands over `code`, or, with `confirm = "each run"`, a confirmation of these very words
- except: a machine `remote` would refuse, or one without `batch`: the call is refused and nothing runs
- then: here run a check with a line `# here: <why>` below its command, one that builds, whose files are wanted here, one with a file that a handover leaves out or Git does not track, one that runs whole and whose last run read a file no handover carries, one that names a commit, one that has not run here yet though its program is here (a check that only looks whether a file is there leaves no trace of it, so its first result comes from a run that has this machine's files; one that lacks here what only the other machine has goes after that one failure), and one whose newest pass took under a minute, as its newest run did (a failure alone tells no time, as it may have ended early), and every check while a new file that no commit holds yet lies in the work tree; the others go together as one job. A test that skips itself there runs here, and the check passes only when both pass; where the output only counts the skipped tests (pytest, `unittest discover`), the whole check runs here for the result that counts
- tolerable: a check that reads a file left out without declaring or naming it goes, and runs here as well, each time its inputs change; the line above is what keeps it here from the start. A gate older than this one refuses the whole table once an entry has these keys, other machines with it: they are added after every gate that reads the table is renewed, on each machine it is synced to and the copies in projects too, and taken out before a return to an older one

### a-result-there-stands-as-one-here
- en: In every case a check that passed there stands as one that passed here, and one that did not pass there has the result of its run here.
- when: the job brought back an answer for the check: its exit status, its output and what it read
- except: a check that did not pass there and cannot run here at all (its program is not on this machine, or the ledger takes no second output): the failure there stands
- then: the result of either place is recorded in the same form, so the same content is not checked again. A pass there counts only where the check saw what is here: one that asked for a file that lies here and did not go runs here too, and so does one whose last pass read such a file and which did not ask for it there (it goes through a folder, or passes over a file that is not there; a test that skipped itself there runs here anyway, and a file it reads here is none), or one that went through a folder holding such a file when no run tells its reads, or the folder's names have changed since; the line names the file or the folder. What a tool keeps for itself (`__pycache__`, `.pytest_cache`, `.mypy_cache`, `.ruff_cache`) counts neither as read nor as lacking. For a pass there, its line in `validated` and its `kept` event name the machine; a file that was handed over is recorded as the check saw it, and so is one it read there that is another here or missing (a generated file), so that the next `validate` runs the check here; anything else it read is recorded by its content here. A check that did not pass there, whatever the reason (a program or a dependency the machine lacks, a real failure), runs here too, and only this result is in `validated`; one line says that it failed there, whether it passed here, and where the output from there is saved
- tolerable: a unittest file runs in parts, so its time is that of its parts together; one that gathers its tests in its own way (`unittest.main` with more than `verbosity`) runs whole. A real failure takes the time of both runs. A check changed after its last run so that it goes through a folder it did not go through before can pass there without a file of this machine's. A file that a test which skipped itself there reads here counts as that test's, though another test of the same check passes over it there without a word

### the-weeks-points-are-a-cap
- en: In every case the points of a week's jobs stay within the entry's `week`, and spending them is no aim.
- when: a job is about to be sent
- except: a job sent from another machine or by hand: no ledger here holds it
- then: the most the job may take is counted first, under a lock, over the ledgers of every project the gate knows; past the cap, or after the day `until`, no job is sent. Each hour a job began counts whole, up to `hours`; one whose end is unknown counts as the most it may take, one that never began as nothing. The week begins on Monday, at the morning of the principal's clock. The first day of a week that has a brief says the last week's jobs, points used and points left in one line
- tolerable: a job counted at its most until it ends can keep a second one from being sent beside it

### a-machine-that-is-away-stops-nothing
- en: In every case a job that gives no answer leaves its checks to run here, and one line says why.
- when: the machine is not reached, the snapshot is not taken, the queue refuses the job or does not start it within 15 minutes, the job passes `hours` or ends without an answer, the connection ends, or the project's build fails there
- except: nothing
- then: a job still waiting or running is taken off the queue, its directory is removed (read-only files too), and the checks run here as without `--on`
- tolerable: a directory that cannot be removed, or that the lost connection hid, is named in a line by its whole path

| Case | Behaviour | Fixed by |
|---|---|---|
| heavy checks, one marked, one with a withheld file | must be one job, recorded as here, and not run again | `test_the_heavy_checks_run_as_one_job_and_stand_as_a_run_here_does` in `BatchTest`, tools/test_ddl_run.py |
| a light check, an untracked file, a commit's name | must run here, without a connection | `test_a_light_check_an_untracked_file_and_a_commits_name_stay_here` in the same class |
| a new file that no commit holds, in no scope | every check runs here, the line names the file; once committed they go | `test_no_check_goes_while_a_new_file_that_no_commit_holds_lies_in_the_work_tree` |
| fails there for what the machine lacks: a program, a file Git does not track, the expected line | runs here, passes, and stands as passed for the next `validate`; the line names the output from there | `test_a_check_that_fails_there_for_what_the_machine_lacks_passes_here` |
| passes there on a file the build just made, an older one of which lies here, or none | the next `validate` says that the file changed and runs the check here | `test_a_generated_file_older_here_than_there_opens_the_check_here_next` |
| fails there and here | the check fails with its output from here | `test_a_check_that_fails_there_and_here_has_failed_here` |
| fails there and cannot run here | the failure there stands, and the line says so | `test_a_failure_there_stands_where_the_check_cannot_run_here` |
| an output that only counts the tests skipped there | the whole check runs here, the line says how many; where it cannot run here, the pass there stands and the line says so | `test_a_check_whose_output_only_counts_skipped_tests_runs_here_too` |
| passes there without a file that lies here: one it asks for by name; one met on the way through a folder | runs here too, and that result counts; the line names the file or the folder | `test_a_check_that_passes_there_without_what_lies_here_runs_here_too` |
| a test file with its own loader | runs whole there, and its own tests decide | `test_a_program_that_gathers_its_tests_in_its_own_way_runs_whole` |
| a check whose last run read the notebook, in no scope of its own | stays here, the line names it | `test_a_check_that_read_the_notebook_last_time_stays_here` |
| a unittest file, one test of which reads the notebook and skips itself there | goes each time; only that test runs here | `test_a_test_that_reads_the_notebook_keeps_only_itself_here` |
| one test skips itself there, another passes over the notebook there without a word | the whole check runs here, and that result counts; the line names the notebook | `test_a_test_that_passes_over_the_notebook_is_not_covered_by_another_that_skips` |
| the last run failed before it read a file of this machine's | passes there, runs here too, and that result counts | `test_a_run_that_failed_midway_does_not_tell_what_a_check_reads` |
| a check that has not run here yet | runs here, without a connection; from then on a change sends it | `test_the_first_run_of_a_check_is_on_this_machine` |
| the cache a tool left for itself | the pass there stands | `test_what_a_tool_left_for_itself_is_nothing_the_machine_lacks` |
| a check that builds | runs here, without a connection | `test_a_check_that_builds_stays_here` |
| a test skipped there fails here | the check fails | `test_a_test_skipped_there_that_fails_here_fails_the_check` |
| the week's points would not hold the job; the last day has passed | no job, the checks run here, the line says why | `test_a_job_that_could_pass_the_weeks_points_is_not_sent`, `test_no_job_goes_after_the_tables_last_day` |
| the week and the hour | from Monday's morning; a begun hour is a whole one, and a job never more than it was counted for | `test_the_principals_week_begins_on_monday_at_their_morning_and_last_weeks_points_do_not_count`, `test_every_hour_a_job_began_is_a_whole_one`, `test_a_job_past_its_limit_is_ended_and_its_checks_run_here` |
| refused, not started, ended without an answer, connection lost | the checks run here, the line says which | `test_a_machine_that_gives_no_answer_leaves_the_checks_here_and_says_why` |
| past `hours`; not reached; the build fails there | the same | `test_a_job_past_its_limit_is_ended_and_its_checks_run_here`, `test_a_machine_that_is_not_reached_costs_nothing`, `test_the_projects_build_runs_before_the_checks_and_its_failure_leaves_them_here` |
| a check leaves read-only files | nothing stays on the machine | `test_a_directory_a_check_made_read_only_is_removed_too` |
| the week's line | once, on the first day with a brief | `test_the_week_is_said_in_one_line_on_its_first_day_with_a_brief` |
| a machine without `batch`, code or a mandate; one that asks each run | refused before anything ran; one confirmation, one job | `test_a_machine_is_named_only_as_remote_names_one` |
| the table's keys | an entry that breaks them is refused, as any other | `test_a_batch_machine_declares_its_queue_its_limit_and_what_it_costs` in `ResourceTableTest`, tools/test_ddl_gate.py |
| the call at the gate | allowed only with the checks' classes and `remote-run` for the machine | `test_validate_on_a_machine_is_its_checks_and_the_gates_remote_of_that_machine`, `test_validate_on_a_machine_needs_the_mandate_for_the_checks_the_machine_and_the_code` |
