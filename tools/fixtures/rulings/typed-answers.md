# Ruling: a line the principal types answers a question by the gate's rule, not by the model's reading

The principal answered a plan by typing "OK" and nothing was recorded: the next call asked again, or a model took the words for the approval and said so itself. Another day a next command was read as a yes. Whether a typed line is an answer was decided by each model, on each host, each time (2026-12-25). It can err in two ways. A line wrongly taken for an answer approves work the principal did not approve; a line wrongly left asks for one click. The first is worse, so the gate decides by a list and an unclear line answers nothing. Which lines answer what is the family `words` of gate-rules.md, checked in every case; what the gate must see to know the line, and what it says of a question asked again, are the rules here.

### only-the-principals-own-line-is-an-answer
- en: In every case the principal's words, typed after the question or into its own field, answer it only when the conversation's record shows them as the first thing the principal said after the question was on their screen, while it still stood there.
- when: a prompt on Claude or Codex, also one typed on Codex while the question's own turn runs, as its terminal takes every answer, or words in the question's own field, while a prepared question waits
- except: nothing
- then: another conversation's or agent's message, a scheduled prompt, a turn `codex exec` started, a line that waited in Claude's queue while a turn ran, a line with a picture, and words that came within two seconds of the question or after its turn on Codex ended or was aborted answer nothing. Nor do words behind a remark, a summary or another question (the same one asked before is no other: `question-asked-again.md`), nor a line behind a question in the agent's prose, for which it may have been meant
- tolerable: a yes typed while a turn still runs is no answer and costs one click

### no-answer-is-told-before-the-record-shows-it
- en: In every case the agent hears that the principal's words answered a question, and what the question holds is released, only after the gate has read those words in the conversation's record; until then it hears that the question still waits.
- when: words that may be the answer, typed after the question or into its own field on Claude or Codex while it waits alone
- except: nothing
- then: where the record shows the line by the prompt's own hook, it is told there; where the record lags behind, the next call is decided with it and tells it, and a worker's call or the turn's end that reads it first leaves the telling to the conversation. Where the record shows more than the words (a picture) or another sender, the question stays, the conversation hears so, and what was prepared before that line is no longer asked
- tolerable: one call that only reads before the agent goes on; nothing is told of a line the record never shows

### words-that-choose-nothing-release-nothing
- en: In every case words that are neither an option's name, alone or on its line `- <name>` as Codex's terminal lists it, nor an approval word alone leave the question as it was, and the same question is put again and says why.
- when: such words typed after the question, in its own field on Claude or in Codex's reply, and an approval word there beside another waiting question, to a sample's question or to an exit
- except: what a question without a queue holds back ends at any words of the principal's, as it did, so that a correction can be made before the question is put again; one asked again in place of one that still waits holds on (`question-asked-again.md`)
- then: a queued question keeps what it holds, also when such words meet the question put again out of the queue, a queued Git review stays open, and a choice the lead went ahead on is neither confirmed nor undone, its exits waiting on; a tally counts the words as no answer; the agent hears that the question still waits, takes the words as what they are (a question to answer, a remark, a correction) and prepares the question again, a queued one in its place (`replaces`)
- tolerable: nothing

### a-sample-is-chosen-by-its-name-alone
- en: In every case a question that asks which sample or screen fits (`kind: sample`) is answered in words only by the name of one of its samples, or of the choice that asks for a change (`Revise`, `修正`).
- when: such a question waits alone, on Claude or Codex, and words are typed after it or into its own field
- except: nothing
- then: "OK", "はい", "yes" and "go on" choose nothing, the question waits and the agent hears so; a name is recorded as the click on it is, saves nothing and gives no mandate, and a tally counts any sample chosen as approved and `Revise` as revised
- tolerable: a principal who means the recommended sample by "OK" names it or clicks it

### an-options-name-counts-without-its-mark
- en: In every case the name of an option counts also when the principal leaves out the `（推奨）`, `(推奨)` or `(Recommended)` at its end, if exactly one option has that name then.
- when: words typed after the question or into its own field, alone or behind `- `, where an option's name alone would choose
- except: a line that is the whole name of an option as it stands, which is that option
- then: recorded as the click on that option is, under its whole name; two options that differ by the mark alone take the whole name of the one with it, or a click
- tolerable: nothing

### a-question-nobody-was-shown-takes-no-words
- en: In every case a typed line answers a question only when the host showed it to the principal in this conversation, unchanged, and it still may be asked.
- when: a question only prepared, queued and not asked, refused by a hook, closed, replaced, or asked before a resume or a compaction, and a pitch whose Card or pull request was answered at that head in another conversation meanwhile
- except: nothing
- then: the line answers nothing, and a pitch answered elsewhere is not said to wait; a closed question is offered again as before, and a yes to that offer answers no question
- tolerable: nothing

### a-later-line-cancels-an-approval-not-used-yet
- en: In every case what the principal says after they approved something that leaves the machine cancels the approval as long as it was not used, and the same content is asked again.
- when: a saved approval of a run on another machine, of a service or of a label's deletion is read, and again when it is used up; the conversation that gave it is the one looked at
- except: an approval an older gate saved, which does not name its conversation's record
- then: a line typed as a prompt or while a turn ran, and words in another question's field that name none of its options, cancel it, in a call of several questions the words in any field; choosing options there, one or several, does not. A line typed as a prompt cancels it from the moment its hook runs, also while the conversation's record does not show it yet; once that record has gone on past it, the record alone tells, so that a scheduled prompt cancels nothing. Where that record cannot be read or does not show the answer, the gate asks again
- tolerable: one more click where the line meant something else

### a-line-typed-before-the-answer-cancels-nothing
- en: In every case where the principal typed a line and then chose an option of the question on their screen, the choice counts as if the line had not been typed.
- when: a line typed on Claude while a turn runs, for any question, asked alone, queued or in one call with others: a plan, a pitch, a question that confirms, a Git review; the host writes the line down only when the turn takes it up, behind the answer, and runs its hook when it is typed or then
- except: the host gives the line or the answer no time, or the same one; a prompt's hook ran after the answer and the record does not show its line yet, for that line may be the later one; a resume, a fork or a clear since. The answer is then cancelled as by a later line
- then: by the host's own times the line came first, so the choice is recorded and carried out. Where the line's hook had already said that the question still waits, one line takes that back, so that nobody asks it again
- tolerable: one more click where the times cannot tell

### a-choice-that-is-not-recorded-is-told
- en: In every case where the principal chose an option and the gate could not record it, the conversation hears so at once, in one line, with the reason and the next step.
- when: the approval of a plan or of what a question confirms, and any answer to a pitch, whose proof does not hold or whose record cannot be written
- except: an earlier approval of the same question is on record; a Git review, whose own call is refused with the reason
- then: the line names each choice and its question, those of one call in one line, and says to tell the principal and to ask the same question again
- tolerable: nothing

### a-question-asked-again-says-why
- en: In every case a question asked again says in one line of the gate's own how the earlier asking ended and what changed since.
- when: the same decision asked again in its conversation, one that replaces another, a pitch of a Card or a pull request that was answered before, a Git review of the same place, in Japanese and in English
- except: nobody was shown the earlier one; the same content was approved already
- then: the time and the answer, or that no option was chosen, or for any question that confirms that a later line cancelled the answer; then what differs between what the two questions show: the parts of the report, its mandate, what it confirms, the pull requests it brings and the remarks' count, main brought in, the pull request's own commits by count and files, a rewritten history, the design's sentences, a commit's message and how many files were added, left out and changed, the difference and message of an edition, the title and text of a note or a pull request, each where there is one; a part without a name of its own is said to have changed. That nothing changed is said only when all of them are the same. The line stands behind the question's own lines, which lose no word to it; where it is longer than the question's limit, it is cut itself
- tolerable: a review that `show` prepares on Codex says what changed, and not why it is asked again; what the gate cannot read is said to be unread, never left out

| Case | Behaviour | Fixed by |
|---|---|---|
| a plan waits; the principal types "OK", "はい", "yes" in any letter case, or the first option's name, and nothing else | recorded as the click on the first option is, on both hosts; the work goes on | `test_an_approval_word_or_an_options_name_alone_answers_as_a_click_does` in `TypedAnswerTest`, tools/test_ddl_gate.py |
| Codex's terminal lists the options as text; "進める" or the copied line "- 進める", typed while the turn runs, also for a queued question asked alone and a proposal | recorded as that click is; the first call after it finds the mandate | `test_a_line_in_codexs_terminal_answers_while_the_turn_runs` in the same class, `test_go_typed_in_codexs_terminal_records_a_proposals_mandate` in `TurnPullRequestTest` |
| "- OK", another mark, a part of the name or more than it behind `- ` | answers nothing | `test_only_a_whole_options_line_is_that_options_name` in the same class |
| a plan waits; "OK、ただしR2は外して", "OK.", "yes please", a next command, a remark | no answer; the question stays, and the conversation hears so | `test_any_other_line_answers_nothing_and_the_question_stays` in the same class |
| a sample's question waits; "OK", "はい", "yes", "go on", then the name of a sample or "修正" | the approval words and any other line choose nothing; the name chooses that sample, or asks for the change | `test_a_sample_is_chosen_by_its_name_and_by_no_approval_word` in the same class |
| an option is called "すべて承認（推奨）" or "Approve all (Recommended)"; "すべて承認", "- Approve all" | recorded as the click on it is; nothing where two options have that name then | `test_an_options_name_counts_without_the_mark_that_recommends_it` in the same class |
| a plan waits; the name of another option ("見送る") | recorded as that choice; nothing is approved | `test_another_options_name_records_that_choice_and_approves_nothing` in the same class |
| the prompt's hook runs before the record holds the line, after it, or a worker's call or the turn's end reads it first | told as waiting until the record shows it, then as answered, once, in the conversation itself | `test_the_answer_is_told_only_once_the_record_shows_it` in the same class |
| "OK" with a picture beside it | answers nothing; the call that reads it says that the question still waits | the same test |
| a remark while no question waits | no question is looked for in the ledger | `test_a_remark_with_no_question_waiting_reads_no_question_in_the_ledger` in the same class |
| two questions that ask different things wait, then "OK" | no answer to either; both stay | `test_with_two_questions_waiting_no_line_answers_either` in the same class |
| a Git review, a question that confirms or an outward send waits, then "OK" or its first option's name, also right after a plan was approved in words | no answer; the same question stays and takes a click | `test_what_leaves_the_machine_takes_a_click_alone` in the same class |
| the same words in the question's own field, on Claude's dialog and in Codex's reply | as typed after it: the first option for a plan, none for an exit or beside another question | `test_words_typed_into_the_questions_own_field_count_alike`, `test_words_in_the_field_of_an_exits_question_choose_nothing` in the same class |
| "OK" typed or in the field less than two seconds after the question, or after its Codex turn ended or was aborted | answers nothing | `test_words_answer_only_a_question_that_stands_on_the_screen_and_was_read` in the same class |
| "OK" in Codex's field before the record holds the reply | the question waits, a queued one keeps what it holds; settled and told once the record shows it | `test_words_in_the_field_settle_nothing_before_the_record_shows_them` in the same class |
| a remark, then "OK" into the field of the question it left on Codex's screen | answers nothing | `test_words_in_the_field_of_a_question_that_no_longer_waits_choose_nothing` in the same class |
| a pitch stands here, its pull request is answered elsewhere, then "OK" | answers nothing, and nothing says that it waits | `test_no_words_answer_a_pitch_that_was_answered_in_another_conversation` in `TurnPullRequestTest` |
| the count of approvals and revisions, from the record and from the ledger | "OK" an approval, another option's name a revision, other words neither | `test_a_tally_counts_words_as_the_gate_takes_them` in `TypedAnswerTest` |
| "OK、ただしR2は外して" or a question typed into the field of a queued question | the question keeps what it holds; put again in its place, it says that no option was chosen | `test_words_that_choose_nothing_leave_a_queued_question_holding` in `QueueTest`, `test_words_that_choose_nothing_leave_a_queued_review_open` in `ExitGateQueueTest` |
| the same words in the field of a question the lead went ahead on | the choice is neither confirmed nor undone; no exit passes until the question put again is answered | `test_words_that_choose_nothing_neither_confirm_nor_overturn_it` in `ProvisionalTest` |
| the names of several options, which Claude joins into one answer | the answer to a question of several choices, as before | `test_words_that_choose_nothing_leave_a_queued_question_holding` in `QueueTest` |
| something typed after an exit was answered, before it ran | the answer is cancelled and the same content is asked again, as before | `test_a_message_typed_mid_turn_after_the_answer_revokes_the_review` in `GitReviewTest`, `test_a_typed_message_closes_the_question_and_not_the_preparation` in `ExitGateQueueTest` |
| a run or a label's deletion was confirmed, then something is typed before it starts | refused; it is asked again and says that the answer was cancelled | `test_what_the_principal_says_after_confirming_cancels_what_was_not_used_yet` and `test_a_stop_typed_after_confirming_holds_before_the_host_has_written_it` in `ConfirmationTest`, `test_a_line_typed_after_the_approval_cancels_a_labels_deletion` in `TurnCardTest`, `test_a_confirmation_cancelled_by_a_later_line_says_so_when_it_is_asked_again` in `TypedAnswerTest` |
| a line typed while a turn runs, then a plan, a queued plan, two queued plans in one call or a question that confirms is answered; the line's hook runs before the question is noted, at once, or behind the answer | recorded, each once; where the hook had said that the question still waits, that is taken back | `test_a_choice_made_after_a_line_counts_wherever_the_line_is_written` in `AnswerBehindALineTest`, `test_a_review_answered_after_a_line_lets_its_commit_through` in `GitReviewTest` |
| the same line typed after the answer, shown in the record, not shown yet, or without a time | a plan alone stays approved; anything else is cancelled, and the conversation hears so in one line | `test_a_line_typed_after_the_choice_cancels_it_and_the_conversation_hears_so` in the same class, `test_a_message_typed_mid_turn_after_the_answer_revokes_the_review` in `GitReviewTest` |
| a run was confirmed after a line was typed, and the record shows that line behind the answer | the approval stands until it is used | `test_a_saved_confirmation_stands_past_a_line_typed_before_its_answer` in the same class |
| the principal comes back after the question closed | asked whether to show it again, as before; a yes to that answers no question | `test_a_remark_leaves_a_held_question_waiting_and_one_that_closed_is_offered_again` in `CodexHoldTest` |
| a build pitch waits; "承認する", "OK", "承認しない", "Don't approve" | recorded as that click is; Approve lets that head's merge through and the other refuses it | `test_a_pitch_is_answered_by_the_name_of_its_answer_or_an_approval_word` in `TurnPullRequestTest` |
| a pull request was answered, then main came in, commits were added or its history was rewritten | the pitch's question says the answer before and what changed, in one line | `test_a_pitch_asked_again_says_the_answer_before_and_what_changed_since` in the same class |
| a plan or a Git review asked again, changed or not, also where the consequence fills its line | the same line, in a place of its own; the consequence keeps every word | `test_a_question_asked_again_says_why_and_what_changed`, `test_a_git_review_asked_again_says_why_and_what_changed` in `TypedAnswerTest` |
| a mandate, an edition's difference, a note's text or another shown part is all that changed | that part is named, never "nothing changed" | `test_every_part_a_report_shows_is_compared_when_it_is_asked_again`, `test_every_part_a_review_shows_is_compared_when_it_is_asked_again` in the same class |
| words of another sender, a line from the queue, one with a picture | answers nothing | `test_only_the_principals_own_line_answers` in the same class |
| a summary, a question in prose, a question of no ID or a remark between the question and the line | answers nothing | `test_a_line_that_may_answer_something_else_answers_nothing` in the same class |
| a question prepared, queued, refused, closed, still open in Claude's dialog, shown a moment ago, or of before a resume | answers nothing | `test_a_question_not_on_the_screen_takes_no_words` in the same class |
| an option that is itself called "Yes" or "OK", a question that takes several options | the option of that name; none | `test_the_words_a_question_offers_as_options_come_first` in the same class |
| "OK" typed into Claude's dialog where a Git review's own option is called "OK" | read as the click on it | tolerated: Claude's record holds the same text for both |
