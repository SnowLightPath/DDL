# Ruling: nothing is built before the principal said yes to it

The principal agrees in words: to the sentences of the experience, then to the plan, and to each sentence a correction changes. The commands ask for each yes; the gate stops the step that would go on without one. While they do not take part, the work goes on as a guess instead (nobody-answers.md). It can go wrong in two ways. A needless refusal annoys the person and takes the joy out of building. A miss lets one step go ahead, and the pull request still shows every sentence it changes before the principal approves it. So the gate refuses only what it can read for certain, says one next step in one or two sentences, and lets everything else go.

What they said yes to is kept by the gate, never told to it by the lead: the line they typed, and whole what the conversation had shown them since their last yes. A lead that shows two of three sentences gets a yes to two. The yes itself is asked on a panel, so a typed line that is doubtful is none and costs nothing; a person who did say yes, or who asked for something to go, is never refused for it.

### a-yes-is-the-whole-line
- en: In every case where the line the principal types is a yes and nothing else, the gate keeps it and all the conversation showed them since their last yes there, or since the command that began the work.
- when: the prompt's own hook, on Claude or on Codex; the line is a yes in Japanese or in English, as a voice types it too, followed by nothing but another, thanks or a request that the work start ("いいね、ありがとう", "OK、実装に入ってください"); or they choose the first answer of a prepared question of kind `draft`, `plan`, `card` or `pr`, whose report is part of what was shown
- except: a yes with a denial, a question, a "but", a change or another subject behind it ("うん、それは違うと思う", "はい、1つ質問があります。", "OK、でも色は違う"); a condition or a word that only begins like a yes ("OKなら進めて", "OK ボタンを直して"); what a wake, a peer, a child agent or a `codex exec` turn says; a conversation that showed nothing since
- then: an `agreed` line in the ledger, and the text whole in a file under `.ddl/agreed/`, which the gate alone writes and which holds the 200 latest of the last 60 days
- tolerable: a yes with more behind it ("OKです。Codexが弱い傾向にあります。") is none either; the panel follows, and the next rule is the way through

### a-missed-yes-costs-one-call
- en: In every case where they said yes in words the gate did not read as one, `agreed --words '<their words>'` keeps it, from the latest line they typed that holds them.
- when: the conversation showed them something before that line; the call is alone in its command. Its caller has read the line, so "この方向で。細かい所はまだだけど進めて" and "この方向で。コミットはしないで" are kept
- except: words they did not type; a line that is a bare no, or a bare no typed after it
- then: kept as any yes; else refused with the reason, nothing written

### an-answer-prepared-before-an-update-counts
- en: In every case where the principal chooses the first option of a question an older gate prepared, whatever that option was called, it is their yes to the draft after `/draft` and to the plan after `/realize` or in Sonata.
- when: the prepared report names no kind and holds no mark that it asks something else, which only a gate of now writes; the latest command typed before it was prepared is that one, within 24 hours; the answer is given now, or stands in the ledger already with no `agreed` line behind it
- except: a report with the mark, a confirmation, another option, a question that closed by itself, a `/turn` or a `/watch` typed since
- then: kept as any yes, with the report as what was shown, once
- tolerable: a question of another kind that an older gate prepared after `/draft` counts as the draft's: on the day of the update nobody who said yes is asked again

### words-that-want-no-plan-are-its-yes
- en: In every case where they agreed to the draft and then type that they want no plan, or order the build at once, `agreed --words '<their words>'` keeps it as their yes to the plan.
- when: the conversation still waits for a plan; they typed the line there after that yes, or since `/realize`; it says that they want no plan ("計画はいらない。すぐ直して", "skip the plan, just fix it") or orders something and says more than that. The model has read it; the gate checks these things alone
- except: a bare "作って", "直してください", "build it", which asks for the plan; a yes or a no alone; a question; a line before their yes to the draft; a bare no typed after it
- then: kept, and the edit goes through; the refusal of the first edit names this call in one clause
- tolerable: an order about something else, kept by a model that misread it, lets the build begin; its pull request shows the plan was never said yes to

### a-changed-sentence-waits-for-its-yes
- en: In every case where a commit on a Card's branch puts in, rewords or takes out a sentence of `## Experience` that nothing they said yes to shows, the gate refuses it while the principal takes part, inside a mandate, a `/draft` and a Turn alike.
- when: `git commit` on `card/<n>-<slug>` of this project; no kept text of the project shows the sentence, whichever conversation it was agreed in, compared sentence by sentence by its letters and digits alone (no stop, blank, bold, quotation or line break makes a difference, and struck text is left out); they typed or clicked less than the time after which they count as away ago, and did not say that they leave
- except: a sentence they typed themselves in this conversation ("「…」に変えて。それでOK"), with the one it takes the place of; one taken out that does not stand on main, since nobody agreed to it; a sentence whose source the staged history names (`- Added: … (use: …)` or `(code: …)`), or that a row of a swap's `| Out | Carried by |` names; the end of a merge; a commit whose Git review they approved; Aria, OpenCode, a run nobody watches
- then: refused with that sentence, as it becomes where it is reworded, and one next step: show it before and after, and send the commit again once they say yes

### the-first-edit-waits-for-the-plan
- en: In every case where a conversation that waits for a plan edits what is built, the gate refuses the edit while the principal takes part and no mandate answers for it.
- when: the latest command they typed is `/draft`, a `/ddl` that drafts, or `/realize`, or they typed none and said yes to a draft's question there; an edit, or a shell write the gate can place, of a file of the project or of a Card's work tree; no yes to a `plan` or `card` question since, and in Sonata no yes of any kind, in its question or typed
- except: an active mandate that reaches the conversation, whatever the call is; the notebook and its history; `.ddl/`, what Git ignores, a file outside the project; a member of a Run; the conversation of a Turn or a Watch; one where they typed no command and only said yes in words; Aria, OpenCode, a run nobody watches
- then: refused with the file and one next step: return the plan, ask its question with the input on stdin, send the call again after the yes; or, where they want none, keep their words (words-that-want-no-plan-are-its-yes)
- tolerable: a yes to the sentences in words opens no edit, since the plan's yes is the mandate, given in its question or by words that want no plan

| Case | Behaviour | Fixed by |
|---|---|---|
| "ok", "いいね、ありがとう", "それで進めて", "うん、それで", "OK、実装に入ってください" | a yes | `test_a_yes_is_the_whole_line_and_a_denial_a_question_or_a_change_behind_it_makes_it_none` in `AgreedBeforeBuiltTest`, tools/test_ddl_gate.py |
| "うん、それは違うと思う", "はい、でも2番目の文は要らない", "OK, but not the colour", "よくない", "いい加減にして", "OKじゃない", "良いわけないでしょう", "いいえ", "よいか？", "違う、いいねじゃなくて", "yes or no" | no yes | the same test |
| a yes after two messages, with a remark between; a second yes; a remark; a yes with nothing shown | both messages kept whole; only what was shown since the first; nothing kept | `test_a_yes_keeps_all_that_was_shown_since_the_command_or_their_last_yes` |
| "この方向で" and `agreed --words 'この方向で'`; the same with a condition behind it, or with a later line; words they did not type; a bare no; nothing shown before it | kept; kept; refused with the reason | `test_a_yes_the_pattern_missed_is_kept_by_the_words_they_typed` |
| a question with no kind, prepared by an older gate after `/draft`, `/realize`, `/turn`, or no command; the same with the mark of a gate of now; its answer, given before the update | the draft's, the plan's, none, none; none; kept once | `test_a_report_of_an_older_gate_asks_what_the_command_before_it_began`, `test_an_answer_an_older_gate_wrote_down_is_kept_as_a_yes_once` |
| an open draft and an unanswered panel on the day of the update, on Claude and on Codex | their answer opens the next step | `test_nothing_is_built_before_the_yes.py` under tools/fixtures/sentinels/ |
| "計画はいらない。すぐ直して", "skip the plan, just fix it", "すぐ直して" after their yes to the draft, or since `/realize`; "作って", "fix it", "色は青く", the first line before that yes, a "待って" behind it | the edit goes through; it waits for the plan still | `test_a_line_that_wants_no_plan_or_the_build_at_once_is_the_plans_yes` |
| a reworded sentence committed after a remark; after a yes to its new form alone; after a yes to both; in another conversation later | refused with the new one; refused with the old one; goes through; goes through | `test_a_changed_sentence_is_committed_once_they_said_yes_to_it_shown_whole` |
| the same sentence shown without its stop, struck beside bold, as a quotation over lines, as two items; with one other word | goes through; refused | `test_a_sentence_is_compared_by_its_letters_alone` |
| "「…」に変えて。それでOK"; "「…」は違う" | goes through; refused | `test_a_sentence_the_principal_typed_themselves_is_agreed` |
| "違う、それは消して" of a sentence nobody agreed to; a sentence of main taken out | goes through; refused | `test_a_sentence_nobody_agreed_to_goes_freely` |
| 5 texts where 3 are kept; one 61 days old; a ledger whose older lines are many | the 3 latest are read; deleted; read from its end | `test_what_was_agreed_is_kept_for_a_while_and_read_from_its_end` |
| its source stands in the staged history; they are away or said that they leave; a run nobody watches; main; a commit that changes no sentence; `git add design.md &&` before it | go through, the last refused | `test_a_commit_that_needs_no_new_yes_is_let_go` |
| a swap's Out table; a merge of main | go through | `test_a_swaps_out_table_and_a_merge_of_main_take_sentences_out_with_no_new_yes` |
| the same commit inside a Turn's mandate: they take part; they are out; they said yes | refused; allowed; allowed | `test_the_mandate_of_a_turn_lets_no_unagreed_sentence_through_while_they_take_part` |
| an edit and a shell write after `/draft` or `/realize`, before the plan's yes, also after a yes to the sentences; after the plan's yes | refused; let go | `test_the_first_edit_waits_for_the_plans_yes_and_a_yes_to_the_sentences_is_none` |
| the notebook, its history, `.ddl/`, an ignored file, one outside; a conversation with no command, a `/turn`, a `/watch`; they are out; an active mandate | let go, or answered by the mandate | `test_an_edit_that_waits_for_no_plan_is_let_go` |
| no command, and a yes in words; a yes to a draft's question; to a pull request alone | let go; refused; let go | `test_a_conversation_with_no_command_waits_for_a_plan_only_after_a_drafts_question` |
| Sonata: no command; `/realize`; an OK to its plan | let go; refused; let go | `test_in_sonata_any_yes_of_theirs_is_the_plans` |
| the same calls in Aria | nothing is said | `test_aria_waits_for_nothing` |
| a tool or a shell line writes `.ddl/agreed/` | refused as the ledger is | `test_what_was_agreed_is_written_by_the_gate_alone` |
| a whole draft and its plan, in the rows each host records | each yes opens its own step and no other | `test_nothing_is_built_before_the_yes.py` under tools/fixtures/sentinels/ |
| a sentence shown only in another language than the notebook's | refused: the refusal says to show it as the notebook holds it, beside its translation | none: the gate compares words, not meanings |
| a notebook that a line of the same call writes; a commit in a form no mandate reads (`-a`, `--amend`); a shell write the gate cannot place | goes on to the rules that read it (the Git review); the pull request shows it | none: the gate cannot read what it would hold |

A fix that lets a call through may not let a sentence through that they were never shown whole, and one that refuses may not refuse a call in a conversation that waits for no yes.
