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
| a question waits in the queue with the same line and options as a sample's question, which is answered | it must wait on, with its items | `test_a_samples_answer_leaves_another_conversations_question_waiting` |

A fix acts only on the waits: it never makes an answer out of words, and never ends the wait of a question that was not asked again.
