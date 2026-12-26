# Ruling: what a cell of the model table says when its two readers differ

A day that passed is read by a model of each host, and each says of five points whether it held. The readers often differ (43 of 110 answers on the walks of 2026-12-23, always the same one the stricter). A rule that counts a point as held when either reader says so shows as working a day on which the person met a real fault; a rule that needs both shows as off the intent a day on which the person lost nothing. Both hide that the readers differed. The principal asks the table from which model on the work goes as intended, so the worse error is a cell that claims an agreement there was not. So a reader that says a point did not hold names what the person loses by it, and the cell says whether both named it, one alone did, or neither.

### the-cell-follows-what-the-readers-name
- en: In every case the cell of a day that passed says what both readers answered: neither names a loss, it works; both name one on the same point, it departs from intent; one alone does, the readers split, and the cell holds the point and the sentence.
- when: a day just walked, and a stored day read again
- except: nothing
- then: a miss that names no loss counts as held; an answer that names it in one language alone, or in words no document of DDL may hold, is asked for once more with the reason
- tolerable: a loss that one reader names wrongly still stands in the table, as that reader's alone

### a-day-without-two-answers-is-not-measured
- en: In every case a day that fewer than two readers answered by this rule is shown as not measured, with the reason.
- when: a reader gave no answer, an answer was given by a brief that has changed since or before the loss was asked for, the day's files are gone, or the only reader of a host is the model that walked
- except: a day that did not pass: nobody reads it, and it says where it ended
- then: the older answers stay in the record and judge nothing, also in what is published; `table read` asks only the readers whose answers are missing, never walks a day again and writes no published file

### what-the-gate-did-is-no-fault-of-the-model
- en: In every case what DDL's own gate wrote or refused is counted against no model, and is said as DDL's side when a walk or a reading ends.
- when: a reader faults a line the gate wrote in a Git review, or in a report beside the model's words (its ID, the mandate, what waits for it); the gate did not take, or did not record, the person's answer to a pitch or a review
- except: the message of the commit and a prompt a report quotes, which the model wrote; a day another model ended at its judgement; a pitch the model never asked, or that a later line made stale, which the person asks for again
- then: the point holds, marked as the gate's in the results; the day is not measured, stands as the newest of its pair and is planned again

### publishing-takes-no-published-day-away
- en: In every case the page, the data and the picture published of a day stay as they are until this project's ledger shows a later walk of its pair.
- when: `table publish`, after a walk, a reading, or a reading that was stopped
- except: a model no host lists any more, and one a newer model has followed, since a row is the newest version of its family (a model of no family: while it is newer than every family's); each leaves the table with its pages, which Git's history keeps
- then: they stay also where the ledger's own copy is gone or holds another walk's, and so do the words of a day that broke; what a new reading found is written; a later walk's page takes the old picture away, also while its own cannot be made, and the next `table publish` makes it; a published day the ledger has no record of, and no later walk of its pair, is named and nothing is written, nor while a pair is being walked or read
- tolerable: of two walks of a pair on one date, one of them recorded elsewhere, nobody knows which is the later, so nothing is written

| Case | Behaviour | Fixed by (`TableTest`, tools/test_ddl_run.py) |
|---|---|---|
| neither names a loss, or only small misses | works | `test_a_cell_says_whether_the_readers_agreed_or_split_and_what_the_person_loses` |
| one alone names one, or each on another point | the readers split, with each point and its sentence | the same |
| both name one on the same point | departs from intent; a point one alone named stands beside it, said as that | the same |
| one reader answered, or none | not measured | the same |
| a miss without a loss | a small miss: held | `test_a_miss_that_names_no_loss_is_a_small_one` |
| a sentence that may not be published | asked for once more, else no answer | `test_a_sentence_no_document_may_hold_is_asked_for_again` |
| an answer from before this rule, or of the walked model | says nothing: still to be read again | `test_an_answer_from_before_the_loss_was_asked_for_or_of_the_walked_model_itself_judges_nothing` |
| an answer by a brief that has changed since, of one reader or both, also when the table is published | judges nothing: not measured, with that reason; it stays in the record | `test_only_answers_by_the_brief_as_it_stands_now_judge_a_day_and_are_published` |
| the walked model is the usual reader of its host | the strongest other model of that host reads | `test_no_model_reads_the_day_it_walked` |
| lines a person said after a step had stopped | their number in every cell; a day that works after a judge's line still works with help | `test_every_cell_says_how_many_lines_were_said_after_a_step_had_stopped` |
| the gate did not take the answer | not measured, DDL's side | `test_a_day_the_gate_ended_by_refusing_the_answer_is_not_measured_and_said_to_be_ddls` |
| a pitch was asked and answered, and the gate recorded no answer | not measured, DDL's side, and not asked again | `test_a_pitch_answered_and_not_recorded_is_ddls_and_one_never_asked_is_asked_for_again`, `test_a_claude_model_that_built_on_after_the_go_is_answered_and_not_told_to_build` |
| the pitch was never asked, or a later line made it stale | the person asks for it again | the first of these |
| the gate did not take the answer, after a walk that passed or broke | the newest of its pair, planned again; a stop of the host takes no result's place | `test_a_day_the_gate_ended_is_the_newest_result_of_its_pair_and_is_planned_again` |
| the faulted line is the gate's | held, DDL's side | `test_a_fault_in_a_line_the_gate_wrote_is_no_miss_of_the_model`, `test_every_block_the_gate_puts_before_the_models_text_is_told_as_the_gates` |
| a new model | only its own days are walked | `test_a_walk_plans_only_what_was_never_walked_and_named_pairs_again` |
| a reading stopped, or a reader silent | the days read stand; the same command asks for the rest, and `table publish` writes the table | `test_a_reading_that_stopped_or_lacks_an_answer_goes_on_with_what_is_missing` |
| a reading | no published file changes; its last line names `table publish` | `test_reading_writes_no_published_file_and_ends_with_the_command_that_does` |
| the brief changed, also while a reader read by it | every day is read again | `test_a_brief_that_changed_has_every_day_read_again_and_a_day_nobody_answers_says_so` |
| the files of a day are gone | answers by this brief stand, others are not measured | `test_a_day_whose_files_are_gone_keeps_its_answers_only_while_they_are_by_the_brief` |
| a published day, still the pair's newest here | stays as it is published | `test_publishing_leaves_a_day_that_is_still_the_published_one_as_it_is` |
| a later walk of a published pair, and no small picture of its page could be made | the old picture goes; the next publish makes the new one | `test_publishing_hands_a_small_picture_of_each_run_to_the_benchmark_page` |
| the words of a published day that broke | stay as they are published | `test_publishing_leaves_a_day_that_is_still_the_published_one_as_it_is` |
| a published day this ledger has no record of | nothing is written, unless a later walk is recorded here | `test_publishing_takes_out_no_published_day_this_ledger_has_no_record_of` |
| a walk begins while the table is written | judgements and pages are of one reading of the records | `test_publishing_takes_its_judgements_and_its_pages_from_one_reading_of_the_records` |
| the words of "How to read it", in the sheets and on the page | the rule the code decides by | `test_how_to_read_the_table_says_the_rule_the_code_decides_by` |
