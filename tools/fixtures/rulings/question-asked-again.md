# Ruling: a question asked again takes over the wait of the first

The principal often answers a question in words: a remark, a correction, another wish. The conversation then asks the same question again, and they choose. Each asking is prepared anew and has an ID of its own, so the gate has to say which of them still waits. That can go wrong in two ways. The first asking can wait on after the choice: the report then names a question nobody asks any more, and the items it holds stand still for good. Or a wait can end by the answer to something else: then work goes on that no one agreed to. So a wait passes only to a question that asks the same in the same conversation, what the first one held stays held until the choice, and where the gate cannot tell, the first one waits on.

### the-question-asked-again-waits-for-the-first
- en: In every case where a conversation asks again what it asked before and no choice answered, the first asking waits no longer: the later one waits in its place, and its answer ends the wait of both.
- when: a prepared report or Git review is asked, on Claude or on Codex; the same conversation asked one before it with the same decision line and the same option labels, or the same Card's proposal or the pitch of the same pull request, or, both being of `kind` `sample`, with the same decision line, whatever samples each shows; that one has no answer by a choice: the principal typed past it, answered it in words, or closed it
- except: both hold items and share none, so that they are about other work; the first stands in the queue on its own (it asks a mandate or a confirmation, or goes ahead provisionally) and the later one does not take its place; the first one timed out, which ends its wait as before; its preparation is gone, so that nothing tells what it asked
- then: the later one's `asked` line in the ledger names the first (`ends`). The Run's report, the count of open questions, the count per kind, the Turn's questions and the morning brief take the two for one question, which waits until the later one is answered; so does the gate where words answer only a question that waits alone (`typed-answers.md`). An item the first one held is held by the later one until then, also when the later one does not say what it holds. Words or a time-out that close the later one end no wait: while the first one has no answer, the question goes on waiting, as one, with the items of both, until a choice
- tolerable: an asking of before this ruling waits on until the question is asked once more. Of a conversation's questions without a choice the twenty newest are read

### words-count-as-no-answer
- en: In every case where questions are counted, the principal's own words are no answer: the question is neither approved nor revised by them.
- when: the four count lines and the count per kind; from the ledger or from a conversation's record; a question of any kind, a sample's too
- except: the names of several options, to a question that takes several, are an answer. Where the ledger has the answer without an option and the report that would tell the two apart is gone, it counts as revised in the count lines, as before
- then: the question counts as asked and without an answer

### a-chosen-sample-is-an-approval-wherever-it-is-counted
- en: In every case where the principal chose one of the samples a question showed, the answer counts as an approval, also once the temporary report is gone.
- when: a question of `kind` `sample`; any choice but its last, which asks for a change; the four count lines and the count per kind, from the ledger or from a conversation's record
- except: a sample's question asked before this ruling, whose `asked` line does not say how many samples it showed: once its report is gone, only its first sample counts as an approval, as before
- then: approved, of the kind `sample`; the `asked` line keeps how many samples the question showed (`samples`)

### a-chosen-sample-retires-only-its-own-question
- en: In every case where the principal chose a sample, every other question that was prepared before it can still be asked and answered, and that same question, as it was prepared before the choice, cannot be asked once more.
- when: any choice but the last of a question of `kind` `sample`, on Claude or on Codex; another question on the screen, or prepared and not asked yet
- except: the choice that asks for a change and the principal's own words are a new input, as before: on Codex they retire what was prepared before them
- then: the other questions stay as they are. A sample's question with the same decision line, prepared before the choice, is refused as answered already, and prepared anew it is asked

### a-samples-answer-settles-no-queued-question
- en: In every case where a sample's question is prepared, it takes no queued question's place, so its answer ends no wait of a question that merely has the same words.
- when: `kind` is `sample`; a question waits in the queue with the same decision line and option labels, in this conversation or in another
- except: the preparation names that question itself (`replaces`)
- then: the queued question waits on with the items it holds, until its own answer

### a-pitch-that-waits-is-asked-as-it-stands
- en: In every case where a pitch waits in the queue and the commit it pitches has not moved, its question can be asked and answered as it was prepared, whatever the principal typed and whatever became of the conversation since.
- when: a report prepared with `queue: true` that pitches a pull request or a proposal, without `confirm`, whose mandate, when it asks one, has not ended; the queue holds it as the latest asking of its question; no screen has shown it yet; its head is the tip of a branch of a remote in the clone it lies in; since then a typed line, a compaction, a resume, a fork or a clear; asked alone, or in one call with others on Claude
- except: GitHub says that the pull request was merged or closed, or the proposal's Card closed: the question is refused with what happened. The head moved, the mandate ended, the queue does not hold it, or the principal saw it already and chose nothing: it is prepared again, as before, and then says why it is asked again. An answer the record shows is kept, whatever became of the branch or of GitHub since the question was on the screen. Every other question, a queued one that pitches nothing and a Git review too, is as before
- then: the question passes, and its answer is held against the moment the question went on the screen: a click counts when nothing the principal said and no compaction, resume, fork or clear stands between the two or behind it. The refusal of a stale queued question names `queue`, `replaces` and the same decision line, with which it is prepared again
- tolerable: a head another clone pushed meanwhile is not known here until the next fetch; the merge names its head and GitHub refuses it at another

| Case | Behaviour | Fixed by |
|---|---|---|
| the principal types past a question, answers it in words in its own field, or closes it; the same question is asked again; for a decision and for a sample's question that shows other samples the second time; on Claude and on Codex | the Run's report, the open count, the count per kind, the held items and the brief name the later one alone, and none once a choice answers it | `test_the_question_asked_again_is_the_one_that_waits_until_its_choice` in `AskedAgainTest`, tools/test_ddl_gate.py |
| the later one does not say what it holds | the first one's items stay held until its answer, then go on | `test_what_the_first_one_holds_stays_held_until_the_one_asked_again_is_answered` in the same class |
| the principal types past a question; the same one asked again closes by words in its field, on Claude and on Codex, or by a time-out | it goes on waiting as one line with the items of both, and the runner starts none of them, until it is asked once more and a choice answers it | `test_the_question_asked_again_waits_on_when_words_or_a_timeout_close_it` in the same class; `test_a_question_asked_again_that_no_choice_closed_waits_on_with_the_items_of_both` in `WaitingAndRestoreTest`, tools/test_ddl_run.py |
| asked a third time | the last one waits for both before it | `test_the_question_asked_a_third_time_ends_the_wait_of_both_before_it` |
| a plan's question is closed without a word, once or twice, and asked again; then "OK" or the first option's name, typed after it or into its own field; on Claude and on Codex | the last one waits alone, so the words approve it, and nothing before it | `test_a_question_asked_again_after_it_closed_waits_alone_and_takes_the_words` in `TypedAnswerTest`, tools/test_ddl_gate.py |
| another decision, other options, the same words about other items, a sample's question beside a decision with its line, the same question in another conversation, one that stands in the queue on its own | the first one must wait on | `test_a_question_that_asks_something_else_ends_no_wait` |
| the first one is itself put on the screen once more | it waits again | `test_a_question_asked_again_is_one_line_with_the_items_of_both` in `WaitingAndRestoreTest`, tools/test_ddl_run.py |
| a Git review of the same commit asked again after words; one with another message | the later one alone waits; the other is a question of its own | `test_a_review_asked_again_after_words_is_the_one_that_waits` in `ExitGateQueueTest`, tools/test_ddl_gate.py |
| the count of a conversation's record, which reads no ledger | no question open once the later one is answered | `test_the_count_of_a_conversations_record_leaves_none_open_either` in `AskedAgainTest` |
| the Turn's questions, asked again under two new IDs | one asked, one answered | `test_a_question_put_again_under_a_new_id_is_one_question_asked_and_one_answered` in `TurnTest`, tools/test_ddl_run.py |
| words to a decision or to a sample's question; the names of several options | no answer; an answer | `test_words_answer_no_question_and_several_options_do`, `test_choosing_a_sample_revises_nothing_and_proposes_no_gate_to_go_ahead_on` in `KindsTest` |
| several options are chosen at once in a question that takes several | revised, in the count per kind as in the count lines | `test_several_options_chosen_at_once_revise_in_the_count_per_kind_as_in_the_count_lines` in `KindsTest`, tools/test_ddl_run.py |
| sample B is chosen, then the reports are cleared away | approved before and after, of the kind `sample`; the choice of a change stays revised | `test_a_chosen_sample_stays_an_approval_once_its_report_is_gone` in `AskedAgainTest`, tools/test_ddl_gate.py |
| sample B is chosen while a plan is prepared and another question is on the screen | both can be answered; the plan's approval is recorded | `test_a_chosen_sample_leaves_the_other_prepared_questions_as_they_were` in the same class |
| the same sample question, prepared twice, is asked again after the choice, also when no call ran in between | refused as answered already; prepared anew it is asked | the same test, `test_a_chosen_sample_is_read_before_its_question_is_asked_once_more` |
| a change is asked for, or words are typed, on Codex | what was prepared before is prepared anew, as before | `test_a_chosen_sample_leaves_the_other_prepared_questions_as_they_were` |
| the pitch of #31 waits in the queue; the principal types a line, or the conversation is compacted, resumed, forked or cleared; then it is asked and approved, on Claude and on Codex | asked as it stands, the answer is recorded and the merge passes | `test_a_pitch_that_waits_in_the_queue_is_asked_as_it_stands_whatever_came_since` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| two such pitches in one call after a compaction, and a line typed after their answer | both answers are recorded; with the line, neither is | `test_two_pitches_that_waited_are_asked_in_one_call_and_each_answer_is_recorded` in the same class |
| the branch got a commit, or the pitch was answered | must not be asked as it stands; prepared again under `replaces`, it is | `test_a_waiting_pitch_is_prepared_again_once_its_commit_moved_or_it_was_answered` |
| the pull request was merged or closed on GitHub meanwhile | must not be asked; the refusal says which and when | `test_a_waiting_pitch_that_github_says_is_decided_is_not_asked` |
| a pitch that waited is on the screen; the principal types a question of their own instead of choosing; the same pitch is asked again, on Claude and on Codex | refused as stale; the one prepared in its place says that no option was chosen and what changed, and its click is recorded | `test_a_waiting_pitch_the_principal_saw_already_is_asked_again_with_why` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| a pitch that waited is on the screen; another conversation brings main in on its branch before the click is recorded | the click is recorded, for the head it was asked for | `test_an_answer_to_a_waiting_pitch_counts_though_its_branch_moved_before_it_was_recorded` in the same class |
| two pitches answered in one dialog no hook noted; one of the two pull requests is merged before the record is read | the other's answer is recorded | `test_answers_read_back_from_the_record_count_though_github_shows_one_merged_since` in the same class |
| the same dialog, or one pitch asked alone; another conversation commits on one branch before the record is read | every answer is recorded, for the commit its question named | `test_answers_read_back_from_the_record_count_though_a_branch_moved_since` in the same class |
| a queued question that pitches nothing | prepared again, as before | `test_a_question_that_waits_with_something_else_than_a_pitch_is_prepared_again_as_before` |
| a question waits in the queue with the same line and options as a sample's question, which is answered | it must wait on, with its items | `test_a_samples_answer_leaves_another_conversations_question_waiting` |

A fix acts only on the waits: it never makes an answer out of words, and never ends the wait of a question that was not asked again.
