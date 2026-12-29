# Ruling: one line shows the whole way, and where the person is on it

A person who does not know DDL sees one question, or one wait, and not what lies before and behind it. So the gate shows them the whole way in one line, with the step they are at, what is theirs to decide there, and what an answer brings. It can go wrong in two ways. A line that comes too often annoys, and nobody reads the next one. A line that names a wrong step misleads, and is worse than none. So it comes once for each step, it is told from what the gates recorded and never from what the assistant writes, and where the record does not tell the step for certain nothing is said.

The way has seven steps: sentences, outlook, plan, build, use and correct, close, approval. After the merge the line says that the work is done, whether anything remains, and what the person can say next.

### the-step-comes-from-the-record
- en: In every case where a conversation holds a piece of work, its step is what the ledger and its Run say, the latest line first.
- when: `/draft` or `/realize` typed, by its name alone on the `prompt` line; a question the gate prepared, by the step it carried; a yes (`agreed`); a commit on the Card's branch or a Card queued after a yes in words; the items of the open Run it leads; its pull request marked ready or asked; the answer to it, and the merge the gate let through
- except: a yes in words alone, which does not say to what; a plan's yes whose Run did not begin; a pull request that waits after "not approved", or whose merge was refused; a new `/draft` while its Run goes on; a start older than a day with no Run: nothing is said
- then: `build` while something of the Run is left to build, `use` once all of it is there and through every correction after it, `close` once its closing item began, `approval` while the pull request waits for its answer
- tolerable: a merge made on GitHub, past the gate, gets no last line; a conversation begun by an older gate gets its first line at its next question or its Run

### the-line-comes-once-for-a-step
- en: In every case where a turn gives the conversation back to the person, the line is said if the step is another than the one last said there, or if they are back after 30 minutes.
- when: the end of a turn, through the message the host shows the person itself, after what is said there already
- except: a turn the gate holds, or one that goes on by itself; a prepared question that waits, which carries the way; a worker, a member that does not lead, a Turn, a Watch, Aria, OpenCode, a run nobody watches, an ordinary conversation
- then: one line, in the language of the Run, else of the conversation; back after a while, it says after how long; the line last said is never said again, and the one after the merge comes once
- tolerable: a long turn the person waited through is no absence, since the time counts from the end of the turn before

### a-question-carries-the-way
- en: In every case where the gate prepares a question that is a step of the way, the question shows the way in a line of its own after its first five.
- when: the kinds draft, plan, card and sample, and a pull request's, prepared by the conversation that holds the work
- except: a mandate for something else, a question about another project, a report of another kind, a conversation the host does not name
- then: the way with its step marked, without the two other parts, since the question itself says them; the turn's end is silent about that step
- then: the outlook is the step only of the question that follows their yes with no typed line of theirs between; after such a line, changed or added sentences are asked, and the step is the sentences again
- tolerable: the sentences asked together with a short outlook stand at the sentences

| Case | Behaviour | Fixed by |
|---|---|---|
| each step from `/draft` to the merge, and the next work after it | one line at each, none between | `test_each_step_is_told_once_from_the_record_alone` in `WayLineTest`, tools/test_ddl_gate.py |
| an English conversation that quotes Japanese; an English Run | in English | `test_an_english_conversation_reads_it_in_english` |
| merged with the Card closed; with the Card still open; with two Cards made meanwhile | nothing remains; one more piece waits; two wait | `test_what_remains_after_the_merge_is_said` |
| not approved; to be fixed; merge refused | nothing; use and correct; nothing | `test_a_pull_request_that_was_not_merged_says_no_end` |
| an assistant that writes "we agreed, on to the plan" and no record of it; another conversation's `/draft`; `/turn`, `/watch`; a worker; a held turn; a day later | nothing | `test_no_line_where_nothing_tells_the_step_or_nobody_is_to_read_it` |
| the same work in Aria | nothing | `test_aria_says_none` |
| back after 29 minutes; after two hours; a long turn | nothing; the line, with how long; nothing | `test_back_after_half_an_hour_reads_where_they_were_and_never_the_same_line_twice` |
| the questions for the sentences, the outlook and the plan, and the turn's end after each | the sixth line shows the way; the end is silent | `test_a_prepared_question_carries_the_way_after_its_five_lines_and_the_end_is_silent` |
| after the first yes they type 「返す予定の日も見えるようにして」, and the changed sentences are asked; then their yes, and the outlook | the sentences again; the outlook | the same test |
| a pull request's question; one of another project | carries it; does not | `test_a_pull_requests_question_carries_the_way_too` |
| every line in both languages | at most 110 full-width characters, no command, ID or label | `test_every_line_is_short_and_names_no_command_and_no_label` |
| the Card goes on without an answer | said once, in the last two parts | `test_a_card_that_goes_on_unanswered_says_so_once` |
| a ledger of many megabytes | only its end is read, in under 50 ms | `test_a_long_ledger_costs_little` |
| a person who types only plain words, on Claude and on Codex | told at each step where they are, once | `test_a_newcomer_sees_the_way.py` under tools/fixtures/sentinels/ |

A fix that says the line in one more case may not say it twice for one step, and may not read the step from anything the assistant wrote.
