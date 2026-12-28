# Ruling: a job on a cluster goes in unasked up to the points that were approved

A cluster asked the principal before every run, because each job costs points. The answer was the same nearly every time, and the work stood still until it came. What the principal wants to hold is the sum, not each run. So the plan's question names the most points a machine's jobs may take, the jobs inside it go in without a question, and one that would pass it stays out until the principal has raised it. It can err in three ways: it can spend more than was approved, it can stop work that was approved, and it can say a number that is not so.

What a node costs in an hour of each queue stands in the person's own resource table, `rates = ["<queue>=<points>"]`, never in a project. It counts apart from the week's points of the heavy checks (`checks-on-a-batch-machine.md`).

### the-question-says-the-most-points
- en: In every plan's question whose `grant.budget` holds `points`, the line on the mandate says each machine and the most points its jobs may take.
- when: `prepare-report` with a `grant`, on Claude or Codex, in either language
- except: a machine that is not in the mandate, or whose table entry has no `rates`: the preparation is refused and says which is missing; more machines than the line has room for: refused too, and told to name fewer
- then: the line reads `abci: up to 60 points` (`abciは60ポイントまで`), and so does the report's budget line
- tolerable: a gate older than this one refuses the whole table once an entry has `rates`, other machines with it: they are added after every gate that reads the table is renewed

### a-job-inside-the-limit-goes-in-unasked
- en: In every case the points of the jobs a work puts in through `remote` stay within the newest limit approved for it, and a job inside it asks nothing.
- when: `remote` on a machine with `rates`, under an active mandate that names points for it and reaches the conversation, also where the table says `confirm`
- except: a command the principal confirmed itself (`--confirmed`): its jobs go in whatever the limit, and are counted; `validate --on`, whose jobs the week's points hold
- then: the machine counts each job at the most it may take (rate x nodes x hours of walltime x tasks) before its queue gets it, under a lock, so that two at once do not pass the limit together. Mandates of one Run, and of the Runs that work passed from or to, add up: a raised limit keeps what was used, and the limit a conversation has raised while its Run goes on is that Run's, whether `--run` names it or not. A finished job counts what it took once the queue says so. The count is on the machine and in the ledger, and the larger of the two holds
- tolerable: a job whose end the queue does not tell for certain (an array, one that ran twice, one it no longer knows) stays at its most, so work can be asked about earlier than it had to be; never later. A `qsub` called by its whole path, one that a job itself calls once the command has ended, and a job changed later (`qalter`) are not counted

### a-job-past-the-limit-stays-out-and-says-what-is-missing
- en: In every case a job that would pass the limit, or that cannot be counted, is not put in, and the answer says why and what to do next.
- when: the count of the work and the job's most are above the limit; the job names no walltime or no queue, a queue without a rate, or a priority above 0; its words or its `#PBS` lines cannot be read; the count is held by another call for too long or cannot be written; the mandate names no points for the machine
- except: a command the principal confirmed itself
- then: `qsub` exits 3 with one line, `DDL: not put in: this job needs up to 32 points, and 32 of the 60 for abci are used.` The JSON's `points` holds the limit, what is used, what is needed, and the next step in words: ask the principal once for a higher limit. A count that cannot be kept asks for none: only what stayed out goes in again. Without a limit on a machine that asks each run, `remote` is refused as before
- tolerable: a script that goes on after a failed `qsub` runs to its end; its own exit status stays the command's

### the-points-used-are-read-afterwards
- en: In every report of a Run with a limit, and every brief of a project with such a Run at work, one line says the points used of the limit.
- when: `report --run`; `brief`
- except: a Run without a limit: its report says what was counted, if anything, and the brief says nothing
- then: `Points: abci 23.5 of 60` (`ポイント: abci 60のうち23.5`), from the ledger alone, a decimal at most, rounded up
- tolerable: a job that ended since the last `remote` of the work still counts at its most there

| Case | Behaviour | Fixed by |
|---|---|---|
| a plan with points, in both languages | the question and the report say each machine's most | `test_the_question_says_up_to_how_many_points_a_machine_may_take` in `GrantReportTest`, tools/test_ddl_gate.py |
| a plan that names its machines in another order; more points than the line shows | the question is the stored one and can be answered; the preparation is refused | the same test |
| `rates` that are no such list; on a machine not reached by ssh | the table is refused | `test_a_machine_names_what_an_hour_of_a_node_costs_in_each_queue` in `ResourceTableTest` |
| points for a machine without `rates`, or not in the mandate | the preparation is refused | `test_points_go_only_to_a_machine_whose_queues_have_rates` in `ResourcePreparationTest` |
| a machine that asks each run, with and without a limit; another name of the same machine | the gate lets `remote` through only under the limit | `test_a_limit_of_points_stands_in_for_the_question_each_run`, `test_a_machine_with_rates_is_not_reached_past_its_count` in `ResourceAnswerTest` |
| a limit approved later in the conversation | reaches it | `test_a_later_limit_of_points_reaches_the_conversation_it_was_given_in` in the same class |
| `qsub` inside a script, within the limit | goes in with its own words, unasked, one event | `test_a_job_within_the_limit_goes_in_unasked_from_inside_a_script` in `PointsTest`, tools/test_ddl_run.py |
| a job that would pass the limit | stays out; needed, used and limit are said; a smaller one still goes in | `test_a_job_that_would_pass_the_limit_does_not_go_in_and_the_answer_says_what_is_missing` |
| several at once, in one command and in two | never past the limit together | `test_calls_at_once_do_not_pass_the_limit_together` |
| options joined or apart, comma lists, several chunks, arrays, `#PBS` lines, standard input, a program after `--` | counted, the larger of two | `test_the_words_and_the_lines_of_the_script_are_counted_as_the_queue_reads_them` |
| no walltime, no queue, no rate, a priority above 0, a form not read | stays out and says which | `test_a_job_that_cannot_be_counted_does_not_go_in_and_says_why` |
| the queue refuses the job; it gives no number | takes nothing; stays at its most | `test_a_job_the_queue_refuses_takes_nothing_and_one_without_a_number_stays_at_its_most` |
| a job has ended | counts what it took, once certain, also before another is kept out | `test_finished_jobs_count_what_they_took`, `test_finished_jobs_make_room_before_a_job_is_kept_out` |
| a raised limit; the count's file is lost; a Run taken over | what was used stays | `test_a_raised_limit_keeps_what_the_run_used` |
| a raised limit used without `--run`, then with it | one count, and the Run's report names the new limit | `test_a_raised_limit_is_one_count_whether_a_call_names_the_run_or_not`, `test_a_raised_limit_is_one_count_where_nobody_knows_the_conversation` |
| no limit; another conversation's limit; a caller nobody knows, among several conversations' limits | asks as before, or puts no job in | `test_the_principal_is_asked_as_before_without_a_limit`, `test_mandates_of_several_conversations_give_no_limit_to_a_call_of_no_known_one` |
| the queue's answer breaks off | the job whose part has no end stays at its most | `test_an_answer_of_the_queue_that_breaks_off_changes_nothing` |
| the count cannot be written | the job stays out, and no higher limit is asked for | `test_a_count_that_cannot_be_written_asks_for_no_higher_limit` |
| a confirmed command | its jobs go in and count | `test_a_confirmed_commands_jobs_go_in_whatever_the_limit_and_are_counted` |
| a lock left behind, one always held, a queue that hangs | taken away; the job stays out; the count stays | `test_a_lock_left_behind_and_one_held_stop_nothing_forever`, `test_a_queue_that_does_not_answer_leaves_the_count_at_its_most` |
| a Run's report and the brief | one line each | `test_the_report_and_the_brief_say_what_a_run_used` |

A fix acts only on what `remote` runs: jobs a person puts in on the machine are theirs, and no limit here holds them.
