# Ruling: a question nobody answers closes, and its work goes on as a guess

While the principal takes part, nothing is built before their yes (agreed-before-built.md). When nobody answers, the work does not stand still: what only shapes a Card is decided as recommended, built as a pitch up to its pull request, and marked there as a guess. A time that runs out is an answer to nothing. What a pitch may not do stays with the principal: main, a release, a message sent out, money, a deletion, a Binding Decision, the Turn's contract.

It can go wrong in two ways. A question that holds the work of someone who left costs a night. A guess that passes for something they agreed to costs their trust, so every text here says which of the two it is.

### a-question-nobody-answers-closes
- en: In every case where a prepared question closes with nobody's answer, that is no yes; the work it shapes goes on as a pitch, and every other question waits in the list for the principal.
- when: the host reports the time-out of a question with an ID, on Claude or on Codex. What shapes the work is a question of the kind `draft`, `plan`, `card` or `sample`; a pull request, a decision, a confirmation, a gate and a Git review are the others
- except: Sonata and Aria, where nothing is pitched and nothing is saved: the question waits, and the reply ends with one line that says so. A plain question without an ID is not the gate's
- then: a `ran-out` line in the ledger, and the conversation hears once what goes on: on Claude with the closed question's own result, on Codex from the hold that waited. The turn end says it only where no such result was heard (settings from before), or where a question that shapes the work closed and the turn ends with nothing done since. A principal who typed and clicked nowhere since the question was asked counts as away in every conversation, until their next line
- tolerable: Codex takes a question away when its waiting ends, so a model that ends the wait early closes it early

### a-question-no-screen-showed-holds-nothing
- en: In every case where the gate itself kept a question off the screen because nobody is there, that question holds no work.
- when: a report or a Git review, queued or not, refused as they left, are away, or the Card is a pitch; Claude or Codex alike
- then: the next call, an edit and the turn's end go on as if it had not been asked. It approved nothing, and it is asked again only once it is prepared with `queue: true`, or when they are back

### a-pitch-builds-up-to-its-pull-request
- en: In every case where the Card of a conversation is a pitch, its project's edits, checks, commits, pushes of its own branch and its pull request need no question.
- when: its question ran out, they left, they are away, they handed that Card over, or the pitch mode is on; they typed the command that began the work there; the notebook's `## Turn` names the paths and its `## GitHub` repository may hold Cards
- except: main, a tag, a release, a machine, a service, an instruction file, a Binding Decision, the `## Turn` section; another Card, its files, its branch, its pull request and its issue. Its own are the Cards the principal named there, the one its question names, and the one it holds or made; with none yet, the first one it makes or takes that no other conversation holds
- then: allowed, with a `pitched` line in the ledger; what goes further is refused with the way on: leave it, and say so in the pull request. A commit that holds more names the pitch's mandate, the paths outside it alone, and the call that commits the rest: no Git review, which nobody would answer
- tolerable: a `#12` in any line they typed there makes #12 its own, also where they only spoke of it. A mandate they gave for more reaches as far as it says

### a-guess-is-told-apart
- en: In every case where a pull request holds a sentence or a plan nobody said yes to, its body and its question say which parts are agreed and which are a guess; in every case, what a question calls agreed was shown whole to the principal and said yes to.
- when: `gh pr create` whose body the gate can read, and the preparation of its question
- except: a pull request whose sentences and plan were all agreed; a branch where nothing was pitched; a body no line of the call names
- then: refused with the two lists to put in, `Agreed` and `A guess, not agreed yet`, in Japanese `合意済み` and `見込み（まだ合意していない）`. On a branch built as a pitch only a text they said yes to makes a change agreed, whoever brought the change and whatever source its history names; a body that calls a guess agreed is refused
- tolerable: a sentence they typed themselves in a pitch stays a guess until a text shows it and they say yes

### a-guess-ends-with-their-answer
- en: In every case where the principal answers a pitch, an approval is their yes to its guesses, a refusal leaves none of them, and a remark makes it a draft they talk about.
- when: they approve or turn down its pull request, or type a line in its conversation
- except: a conversation that waits with several pitches, or the Turn's, where a line is about the pitch whose number it names
- then: approved, its guesses count as agreed; turned down, the pull request is to be closed and nothing more is built on it; talked about, the question leaves the list and an edit waits for what they agree to now
- tolerable: a line about something else in the conversation of one pitch takes its question out of the list; it is asked again when the talk ends

### the-pitch-mode-lasts-until-they-are-back
- en: In every case where the principal asks for pitches in words, every Card of every project on this machine is a pitch until they say that they are back.
- when: a typed line that names the mode or asks for pitches for all work ("ピッチモードで動作して下さい", "work in pitch mode"), in any conversation, also with an instruction behind it ("今日はピッチモードで。#12 を直して")
- except: a line that says no to it ("ピッチモードで進めないで", "don't work in pitch mode"), one that only says that they leave or call later, a question about it, a quotation or a paste, and words about one Card, which hand over that one alone; Sonata and Aria, where it changes nothing
- then: neither their next line nor a click ends it; words that say they are back do, or that it is over ("ピッチモードをやめる", "no more pitch mode"), in any conversation; "おはよう" does not. A conversation hears of it at its start and with `context`, and with their first line after 30 minutes without one: since when it is on, and to end the answer with one line that says so and which words end it. No other line of theirs brings a word of it

### the-time-is-asked-once-on-a-machine
- en: In every case where `/ddl` begins on a machine that was never asked, the principal chooses once how long a question stays open: 5 minutes, 10 minutes or never.
- when: `ddl_gate.py question-time` without a value says whether it was asked; `question-time 5m`, `10m` or `never` keeps the answer
- except: any other value, which is refused with nothing written
- then: kept on this machine for every project, beside the gate's other settings, and in Claude Code's own setting, `never` too: where that setting is missing its desktop app closes a question all the same. Before they chose, nothing is written there

| Case | Behaviour | Fixed by |
|---|---|---|
| a draft's question runs out, on Claude and on Codex; the sentence is committed, pushed and pitched without the marks, then with them; the principal approves | goes on; the unmarked one refused; the approval is the yes to the guess | `test_the_card_goes_on_as_a_guess_marked_as_one_and_their_approval_is_the_yes_to_it` in `test_a_question_nobody_answers_becomes_a_pitch.py` under tools/fixtures/sentinels/ |
| the sentence was agreed, the plan's question runs out | the plan alone is a guess | `test_a_plan_nobody_answers_is_the_guess_and_the_sentence_they_agreed_to_is_none` in the same file |
| they leave, or ask for the pitch mode, with a question prepared; then they are back | no question comes on a screen until they are back | `test_they_leave_and_no_question_comes_up_until_they_are_back` |
| a question that shapes the work closes, and the model stops right there; it goes on by itself | its result says that the work goes on, and the turn end holds once; nothing more is said | `test_a_turn_that_stops_right_after_a_question_nobody_answered_goes_on_once` in the same file, `test_a_question_nobody_answered_says_so_with_its_own_result_and_the_turns_end_says_no_more` in `AskedAgainTest`, tools/test_ddl_gate.py |
| a pitch changes a sentence, its history says the principal asked for it, and no agreed text shows it; one an agreed text shows | a guess in the body and the question, and a body that calls it agreed is refused; agreed | `test_what_nobody_agreed_to_is_a_guess_whoever_brought_it` in the same file; `test_a_pitch_calls_agreed_only_what_an_agreed_text_shows`, `test_a_body_that_calls_a_guess_agreed_is_refused` in `AgreedBeforeBuiltTest` |
| the same question runs out in Sonata | nothing is saved, the question waits | `test_in_sonata_a_question_nobody_answers_saves_nothing_and_waits` |
| the first `/ddl` on a machine; a second one; `/ddl 5m` | asked once; not asked; changed | `test_the_time_is_asked_once_on_a_machine_and_changed_by_a_word` |
| on the Card's branch as a pitch: a commit that changes the instruction file, or a Binding Decision; a push to `main`, a merge of its own pull request | each refused | `test_a_pitch_reaches_its_pull_request_and_no_further` |
| a pitch comments on, edits, closes the issue of another Card, edits its files, commits on or pushes its branch; the same on its own, from the Card's own work tree too | each refused with its own Card named; goes on | `test_a_pitch_works_on_its_own_card_alone`; whose a Card is: `test_a_pitch_works_on_the_cards_of_its_own_conversation_alone` in `AgreedBeforeBuiltTest`, tools/test_ddl_gate.py |
| out, a commit that holds a file outside the mandate, a Git review and a report asked for it, then `status`, an edit, and the commit without the file | refused with that path alone and the way on; each question kept off the screen; all three go on | `test_a_question_no_screen_showed_holds_nothing`; the ways on: `test_a_pitchs_commit_with_more_in_it_is_told_a_way_on_that_asks_nothing` in `AgreedBeforeBuiltTest`; a question of its own that no queue holds: `test_once_they_say_they_leave_nothing_goes_on_a_screen_until_their_next_words` in `TurnPullRequestTest` |
| the calls of a pitch, one after the other | gh is asked once in ten minutes what a private or an internal repository is; each time for a public one, and before a push or a `gh` call | `test_what_gh_said_of_a_private_repository_serves_ten_minutes` in `AgreedBeforeBuiltTest` |
| the pitch is turned down | its pull request is to be closed; a build on its guess is refused | `test_turned_down_nothing_of_the_guess_stays` |
| the principal types a remark in its conversation | its question leaves the list, and an edit waits for their yes | `test_talked_about_it_is_no_guess_to_go_on_with` |
| each kind of question closes, on Claude and on Codex, in a Symphony and in Sonata; the principal clicked elsewhere meanwhile | the four that shape the work go on, every other waits; one who clicked is not away | `test_only_a_question_that_shapes_the_work_goes_on_without_an_answer` in `AgreedBeforeBuiltTest`, tools/test_ddl_gate.py |
| words that ask for pitches, that hand one Card over, that speak of the mode; words that end it, and other lines typed while it holds | every Card; that Card; nothing. It ends; it stays | `test_the_words_that_ask_for_pitches_and_the_ones_that_hand_one_card_over`, `test_the_pitch_mode_ends_with_the_words_that_say_so_and_no_other` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| the mode is on; two lines of theirs; "おはよう" after half an hour; one more; "ピッチモードをやめる" | nothing; that it is on still, and the words that end it; nothing; it is over | `test_the_pitch_mode_is_named_once_when_they_come_back_to_it` in the same class |

A fix may not let a guess pass for something agreed, and may not put a question on a screen nobody looks at.
