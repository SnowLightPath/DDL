# Ruling: a sentence a reflect adds to the Experience is shown with where it came from

A reflect, alone or inside a Close, writes into the Experience what use and the code taught, and asks nothing first: that is what the principal wants of it. But the notebook holds only what the principal agreed to, and a sentence added this way looks like one they said. It can err in two ways. The principal can be asked before every such sentence, and the work stops for answers that never changed one. Or a sentence nobody said can stand among the agreed ones, seen by no one. So nothing is asked, and the history says of each added sentence what the principal said, what use showed, or which code it was read from; the gate names one without that line, and lists those read from the code alone apart, for the principal to call wrong.

### an-added-sentence-names-its-source
- en: In every case where the notebook's `## Experience` says as built a sentence it did not hold at the base, `context --swap` lists that sentence whole with its source, and fails while the history names none.
- when: the source stands on one line that this change put into the history, outside a fence: `- Added: <sentence> (said <date>: <words>)`, `(use: <date or #Card>)` or `(code: <place>)`; the sentence compared without bold marks, backquotes, blanks and its last stop; half-width or full-width brackets
- except: a sentence agreed before the work: planned in the notebook at the base, or word for word in an entry of the history for a draft or a plan (its title says so, or holds a report's ID, and does not call itself a Close); one only reworded at its place; one that moved; a notebook that is itself new at the base
- then: `SWAP_FAILED`, each such sentence, and the line to write; with no source to name, the sentence is taken out and the principal is asked
- tolerable: a sentence of a plan whose history entry does not hold it word for word needs its line too, with the approved report's ID as the words; the gate checks that a source is named, not that it is true: the reader of the pairs and the principal do; the details that follow a list item's bold sentence are listed as what went in, without a source, as the pitch compares them

### what-nobody-said-stands-apart
- en: In every case where the history names the code alone as the source of an added sentence, that sentence is listed apart, and a build pitch is refused until its pull request's body shows the sentence below a line that says nobody said it.
- when: `context --swap`; `prepare-report` for a build pitch, the history read at the pitched head, in the project whose pull request it is; the line begins with `言われていない文` or `Nobody said this`, as a heading, an item or in bold
- except: a sentence whose last `- Added:` line says that the principal said it, or that use showed it
- then: the sentence is named, with the line to put it below
- tolerable: a sentence that was said, put below that line too, is not found: the principal reads it as unsaid and says otherwise; the Git review of a work without a pull request shows the added sentences by the command's text alone

### a-sentence-called-wrong-goes-out
- en: In every case where the history gained a line `- Dropped:` with a sentence that a reflect had added, that sentence leaves the notebook without another that carries it.
- when: the sentence has an `- Added:` line in the history, of this work or an earlier one; what else the `- Dropped:` line holds, its details, goes with it
- except: a sentence with no `- Added:` line; a sentence of the Intent or the Binding Decisions
- then: listed under `Out` as taken back
- tolerable: the gate cannot tell who wrote the `- Dropped:` line; the list shows the sentence as going out, and the principal sees it

| Case | Behaviour | Fixed by |
|---|---|---|
| an added sentence with no line, an empty source, a date with no words, a line in a fence, a line an earlier work wrote | must fail, naming the sentence and the line to write | `test_an_added_sentence_with_no_source_fails_and_the_line_to_write_is_said` in `ContextTest`, tools/test_ddl_run.py |
| each of the three sources, in an English and in a Japanese history | listed whole with its source; what only the code showed apart | `test_an_added_sentence_is_listed_whole_by_its_source_and_what_nobody_said_apart` in the same class |
| nothing added | one line, `Added by the reflect (0)` | `test_swap_names_what_went_in_and_out_and_the_sentence_that_carries_it` in the same class |
| a sentence a draft or a plan holds word for word, or the notebook held as planned | passes with no line | `test_a_sentence_agreed_before_the_work_needs_no_source` in the same class |
| a sentence reworded at its place, or moved | passes with no line, as before | `test_swap_shows_a_change_no_blank_section_table_or_line_end_can_hide` in the same class |
| an added sentence the principal called wrong | goes out with no carrier; no other sentence does | `test_an_added_sentence_the_principal_calls_wrong_goes_out_and_the_history_says_so` in the same class |
| a pull request's body that shows such a sentence among the others | must be refused, naming it | `test_a_build_pitchs_body_sets_apart_what_only_the_code_showed` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| the words of `/reflect` and of a Close | the source in the history alone, the list in the report, the pull request and the Git review | `ReflectCommandTest` and `test_pinned_rejects_an_added_sentence_shown_without_its_source` in tools/test_protocol.py |
