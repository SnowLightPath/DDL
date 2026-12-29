# Ruling: a pull request asks the principal to approve what is finished

A pull request on the principal's list asks one thing: approve what was built, or not. Approved, it goes in; not approved, it leaves the list. The gate can go wrong in two ways. It can let something else stand on that list: a draft, a proposal, work whose notebook still plans a sentence, or a pull request nobody may act on, and the principal then opens a page that is no question for them. Or it can take a question away from them: close what waits for their answer, or delete work that only they had to give up. So nothing unfinished opens, a finished one closes only on their answer or for something that stands in its place, and every refusal says the call that comes next.

### a-build-has-two-answers
- en: In every case where a build is pitched, the question has two answers, Approve and Don't approve (「承認する」「承認しない」), and each one says in one line what follows it.
- when: a report prepared with `pr` for a finished pull request, in English or Japanese; Claude or Codex alike; the morning brief shows the same two
- except: a proposal, which is asked on its Card and has Go, Revise, Pass and Hold (draft-question.md); an answer to a question an older version asked, with Merge, Revise, Pass and Hold: Merge lets that head merge, Pass lets the pull request be closed, Revise and Hold count as no answer
- then: the answer is kept as `merge` or `decline` for that head. A typed 「OK」 is the first option, as in every question. The approval holds when main moves (merge-answer-carries.md)

| Case | Behaviour | Fixed by |
|---|---|---|
| the pitch of #31 in English and in Japanese | two options, each with its description | `test_a_pitched_pull_request_takes_two_answers_in_either_language` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| a pitch an older version asked, answered after the update with each of its four options | recorded as chosen; only Merge lets it merge | `test_a_pitch_an_older_version_asked_with_four_answers_still_records_what_was_chosen` in the same class |
| the brief of a day with a build that an older version's Hold or Revise answered | asked again; one answered Pass or Don't approve is not | `test_a_pull_request_an_older_version_s_answer_held_is_asked_again_and_a_closed_answer_is_not` in `BriefTest`, tools/test_ddl_run.py |

### a-pull-request-not-approved-is-closed-and-its-way-on-is-said
- en: In every case where the principal answers Don't approve, whoever carries that answer out is told to close the pull request now, how it comes back after a fix, and how the work stops.
- when: the answer is recorded, in the conversation that holds the Card or in any other; Claude or Codex alike
- except: none
- then: the holder of the Card, or without one the conversation that asked, reads at its next call: close it now (`gh pr close <n> --repo <repo>`); to fix, the same branch, a push, `gh pr reopen <n> --repo <repo>` and a new pitch; to stop, close the Card with the reason, then delete the branch. Asked from another project, each call begins with its `cd`

| Case | Behaviour | Fixed by |
|---|---|---|
| answered in the conversation of the lead | told there, at the next call | `test_a_finished_pull_request_closes_after_dont_approve_at_its_head_and_keeps_its_branch` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| answered in another conversation, while one holds the Card | the holder is told, with what the Card is labelled meanwhile | `test_dont_approve_given_elsewhere_is_told_to_the_cards_holder_with_what_follows` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| the whole way from the finished pull request to its merge | closed, fixed on its branch, opened again, pitched again, approved, merged | `test_a_pull_request_not_approved_closes_is_fixed_and_opens_again` in tools/fixtures/sentinels/test_not_approved_is_fixed_and_opened_again.py |

### a-finished-pull-request-closes-on-an-answer-or-for-what-stands-in-its-place
- en: In every case where a finished pull request is closed inside a mandate, the principal's latest answer at its head is Don't approve, its closing comment names what stands in its place or the stopped Card it is built on, or the conversation that holds its Card says in that comment what is to be fixed; any other is refused.
- when: `gh pr close <n> --repo <repo>` in the repository of the notebook's `## GitHub`, whatever files it changes; the comment (`--comment`) names another pull request of that repository that is open or merged, or the Card whose branch this one is built on, once that Card is closed and no pull request of its branch was merged; a number counts with Japanese text right beside it (`#31に置き換えた`, `（#31）`), but not inside a word of Latin letters and digits (`a#31`, `#31abc`) and not as another repository's (`owner/repo#31`); or the comment opens with `Rework:`, `直し中:` or `作り直し:` and says something behind it, and the calling conversation holds the Card; Claude or Codex alike
- except: a draft an older version left, also one somebody marked ready since, which its holder closes at any time (it asks nothing); a pull request whose head main holds already (pull-requests-main-holds.md); an older version's Pass, which closes as Don't approve does
- then: allowed inside the grant, the branch and the Go kept. One closed for a fix leaves the principal's list, and `gh pr reopen` brings it back at the same number. The refusal says how the pitch is prepared, and the three comments that close without an answer
- tolerable: a comment that names an open pull request which does something else closes this one, for the gate cannot tell what replaces what; its page on GitHub keeps the comment, and it opens again

| Case | Behaviour | Fixed by |
|---|---|---|
| #31 with no answer, with Approve, with an answer at another head | refused, the pitch named | `test_a_finished_pull_request_closes_after_dont_approve_at_its_head_and_keeps_its_branch` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| #31 with no answer; the comment says `Rework: the first screen is empty`, in Japanese too | closes from the conversation that holds its Card, and opens again; refused from any other, and with nothing behind the word | `test_a_finished_pull_request_its_holder_wants_to_fix_leaves_the_list_and_comes_back` in the same class |
| #31 after Don't approve at its head | closes; with `--delete-branch` refused while its Card is open | the same test |
| the first call after the click, while only the conversation's record holds the answer, on Claude and Codex: after Don't approve the close, opening it again at that commit, the deletion of its branch with the Card open; after Approve the merge | closes; refused; refused; merges | `test_the_call_right_after_dont_approve_is_decided_with_it`, `test_the_call_right_after_the_answer_merges` in the same class |
| the comment names an open or a merged pull request, in English or with Japanese around the number, a closed one, none that exists; the Card below, open, closed, or closed with its branch merged | closes for the first two and for the Card that stopped; else refused, saying which it is | `test_a_pull_request_closes_unanswered_only_for_what_its_comment_names_in_its_place` in the same class |
| a draft, and a proposal's draft marked ready on GitHub | closes, its branch kept | `test_a_draft_an_older_version_left_closes_at_any_time_and_keeps_its_branch` in the same class |

### the-latest-answer-to-a-head-counts-wherever-it-was-given
- en: In every case where the principal answered a pull request at one head more than once, only the latest of those answers counts, whichever conversation it was given in, for the merge, the close and the deletion of the branch alike.
- when: the answers this project keeps to that pull request at that head, by the time of the answer; an Approve to an earlier head that would carry over main (merge-answer-carries.md), when a later answer to the pull request was given anywhere; Claude or Codex alike
- except: who acts on an answer, which stays as it is: the conversation it was given to, the one that holds the Card, and every conversation of the project for one given in another project
- then: a conversation whose own answer was replaced by a later one elsewhere merges, closes and deletes nothing on it, and its refusal says that an answer holds until a later one; the conversation of the later answer acts on that one. A question whose pitch was answered stays answered

| Case | Behaviour | Fixed by |
|---|---|---|
| Don't approve in Claude's conversation, then Approve in Codex's; and the other way round, at the same head and at one main was brought into since | Claude's closes nothing, merges nothing and carries nothing; Codex's acts on the later answer | `test_the_latest_answer_to_a_head_counts_wherever_it_was_given` in `TurnPullRequestTest`, tools/test_ddl_gate.py |

### an-approve-does-not-bring-in-work-below-that-was-not-approved
- en: In every case where a pull request was approved while it was built on another Card's branch, and that branch's own pull request was closed without being merged, its merge is refused as long as it would bring the lower one's work into main.
- when: the one merge form, with the answer Approve at that head or one that carries to it; the branch the pull request is built on as GitHub shows it now, or was built on as it was pitched, so also after it was moved onto main; that branch's last pull request is closed and not merged, and no other of it is open; Claude or Codex alike
- except: the lower one was merged, or no commit of its own is left in the head to merge (merge commits and commits main holds are not its own; both branches may have taken main in since they parted, and the lower one may have gone on): the approval stands; the lower one is open: the pull request is moved onto main first, as before; a pull request that stood on main as it was pitched, whose page showed the principal all it brings in, whatever work it took in; an answer recorded before the pitch kept that branch, once the pull request is moved
- then: refused, with both ways on: take the lower work out of the branch (its commits are named), push, move it onto main and pitch it again at its new head; or fix the lower one, open it again and pitch it, and once it is merged the same merge passes
- tolerable: gh cannot list that branch's pull requests: refused until it does. gh cannot show the pull request itself: the branch it was built on as it was pitched is looked at all the same. A lower commit this machine does not have counts as work the branch holds

| Case | Behaviour | Fixed by |
|---|---|---|
| #31 approved on #30's branch; #30 open, closed, merged, closed after an earlier one of its branch was merged; its commits on main; gh cannot tell; each before and after #31 is moved onto main | told to move, then merges; refused; told to move, then merges; refused; told to move, then merges; refused | `test_an_approve_does_not_bring_in_the_work_below_that_was_closed_unmerged` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| #32 approved on main with the same commits in it | merges | the same test |
| gh cannot show #31 as it is merged, with `--delete-branch` or without; #30 closed | refused | the same test |
| #30 closed, both branches took main in, #30's went on, so that the commit they last share is main's; then #30's commit in #31 is on main | refused, on that branch and moved onto main; merges | `test_an_approve_does_not_bring_in_the_work_below_after_both_branches_took_main_in` in the same class |

### a-branch-not-approved-goes-only-with-its-card
- en: In every case where the principal did not approve a pull request, its branch is deleted only once its Card is closed, for the fix is made on that branch.
- when: `gh pr close <n> --delete-branch` or `git push origin --delete card/<n>-…`, at the head they answered or with a fix committed on it since; whichever conversation they answered in, and whichever one deletes; the Card as gh reports it, in the project's Card repository
- except: a branch another open pull request is built on, which stays in every case; a branch main holds already
- then: refused with the call that closes the Card; the same call passes once it is closed, however old the answer is, for a conversation that may act on the answer; any other asks first where the branch changes the notebook
- tolerable: gh cannot say whether the Card is closed: the branch stays

| Case | Behaviour | Fixed by |
|---|---|---|
| a branch that changes the notebook: no answer, Approve, Don't approve with the Card open, then closed, then with a fix committed since | refused, refused, refused, deleted, deleted | `test_a_branch_that_changes_the_notebook_goes_only_after_an_answer_that_lets_it_go` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| a branch that changes no notebook file | goes with no answer, but stays after Don't approve while the Card is open, for the conversation that asked and for any other | `test_a_branch_that_changes_no_notebook_file_goes_without_an_answer_but_stays_for_the_fix` in the same class |
| a branch that changes the notebook, not approved in Claude's conversation, deleted from Codex's, also once a commit for the fix came after the answer | refused while the Card is open, and once it is closed until Codex's has an answer; Claude's then deletes it | `test_an_answer_that_lets_a_branch_go_is_acted_on_by_the_conversation_it_reaches` in the same class |

### a-pull-request-opens-again-with-something-new
- en: In every case where a closed pull request is opened again, its branch on GitHub holds a commit the principal has not turned down.
- when: `gh pr reopen <n> --repo <repo>`, with `--comment` or without; the branch's tip on GitHub, not the head the closed page still shows; Claude or Codex alike
- except: one closed with no answer, which opens as it is; one built on another Card's branch waits for that branch's own pull request, as a new one does, and does not open again once that one was merged, for GitHub moves no closed pull request onto main
- then: allowed inside the grant, and the build pitch is the next step (readied-pitch.md). Where the branch below was merged: refused, with the way that works: bring main in, push, open a new pull request from the same branch, and name the closed one on the Card. At the very commit answered Don't approve, or an older version's Pass, however long ago: refused, saying to commit and push the fix first; with no branch on GitHub: refused with the push

| Case | Behaviour | Fixed by |
|---|---|---|
| the commit answered Don't approve, then a fix pushed; the branch gone; on another Card's branch without its pull request, with it merged, with it open; an older version's Pass past its days | refused, opens; refused; waits, refused with the calls that open a new one, each of which passes, opens; refused | `test_a_pull_request_not_approved_opens_again_only_with_something_new_on_its_branch` in `TurnPullRequestTest`, tools/test_ddl_gate.py |

### no-unfinished-work-opens-a-pull-request
- en: In every case where a pull request would be put before the principal in a project that keeps its work on GitHub, it is refused while it is a draft, while its branch's notebook still marks a sentence of its Card as planned, and while an open Run still holds unfinished work of that Card.
- when: `gh pr create --draft` and `gh pr ready --undo` in every case; `gh pr create`, `gh pr ready` and `gh pr reopen` for a `card/<n>-…` branch whose `## Experience` opens a sentence with `（構想、Card #<n>）` or `(planned, Card #<n>)`, or whose Card has an item of kind write, verify or explore that is neither done nor dropped; whoever calls, under whatever mandate or none; Claude or Codex alike. A call that names no branch (`--head`, a number) or no `--repo` is judged by the folder it runs in: the one its command was started in, or where a `cd <folder>` before it leads (`cd <work tree> && gh pr create …`, also on a line of its own, and with a variable set once). `gh pr ready` and `gh pr reopen` are judged by the notebook at the commit GitHub gives as the branch's tip, when that commit is here, else as it was last pushed or fetched here
- except: a project that does not run as DDL, one with no private `## GitHub`, a call on another repository; a planned sentence of another Card; an item that closes, integrates or has no Card; an item of a Turn, which is the Card itself and is done only once the Card closes
- then: refused, naming the sentences and where their mark comes off, or the items and the call that ends each. A draft's refusal says that a proposal is asked on its Card
- tolerable: what Git, gh or the Run cannot tell refuses nothing: the pitch and the answer still stand between that pull request and main. So does a folder the gate cannot tell, as the gate's other readers of a `cd` leave it: `cd -`, `cd ~`, `pushd`, a `cd` in a group, a loop or another shell, one to a folder that is not there, and one that only ran if a command before it went through

| Case | Behaviour | Fixed by |
|---|---|---|
| `--draft`, `-d`, `--undo`, with a mandate, without one, under /draft, by a worker | refused; where the repository is public, or the notebook names none, the call is judged as before | `test_no_pull_request_opens_as_a_draft_or_goes_back_to_one_whoever_calls` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| a planned sentence of the Card and one of another Card; items open, done and dropped; the same items in a Turn | refused with the sentence and with the items; opens once neither is left; opens in a Turn | `test_a_pull_request_waits_until_its_notebook_plans_nothing_and_its_items_are_done` in the same class |
| marked ready or opened again while the notebook at GitHub's tip still plans the sentence and the branch as last fetched here does not; the same with a tip that is not here | refused; opens | the same test |
| from main, `cd <the Card's work tree>` before `gh pr create` or `gh pr ready` that name no branch, with `--repo` or without, in each form; from the work tree, a `cd` to main; a folder that cannot be told; another repository's folder | refused; not refused; not refused; not refused | `test_a_pull_request_without_a_named_branch_is_judged_where_its_call_runs` in the same class |
| `gh pr ready 31` or `gh pr reopen 31` with no `--repo` that went through, after a read from main and a `cd` into the Card's work tree, or where the folder cannot be told; the same in another repository's folder | the build pitch is told as the next step and the turn end waits for it once (readied-pitch.md); neither | `test_a_pull_request_marked_ready_from_its_work_tree_is_told_its_next_step_whatever_stands_before` in the same class |
| the walk at Close: the sentence still planned, then built | refused, then opened and pitched | `test_close_opens_the_pull_request_once_nothing_is_planned_and_pitches_the_build` in tools/fixtures/sentinels/test_close_opens_the_pull_request.py |

A fix never lets a pull request that waits for the principal close without their answer or a named reason, never opens unfinished work, and never deletes a branch whose Card goes on.

### a-pitch-opens-in-the-language-it-is-asked-in
- en: In every case where a finished pull request is pitched in another language than a sentence it adds or takes out, the question opens with that sentence's translation, marked as one, and the sentence itself stands above the translation in the body and in the question's file.
- when: a report prepared with `pr`; the sentence holds no Japanese letter and the question is Japanese, or it holds one and the question is not; Claude or Codex alike
- except: two languages written in the same letters (English and German), which the gate cannot tell apart; every changed sentence is too long for the question's first line; a change without a sentence
- then: the body gives the translation on the line right below the quote (`訳: …`, `Translation: …`), and `decision` opens with it word for word, `（訳）` or `(translation)` right after it. A question that opens with the sentence in its own language, or with a translation the body does not hold, is refused, and the refusal says that line and that mark
- tolerable: a translation that says something else goes through, for the gate cannot judge a meaning; it stands beside its original in the body and in the file

| Case | Behaviour | Fixed by |
|---|---|---|
| an English sentence, asked in Japanese: with its translation, with the sentence itself, with a translation the body lacks, without the mark, without the original in the file | prepared; the others refused, with the line and the mark | `test_a_build_pitch_opens_in_the_language_it_is_asked_in` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| a Japanese sentence, asked in English | the same, with `Translation:` and `(translation)` | the same test |
| the translation behind the sentence itself (`The list opens on today.`→`一覧は今日から開く。（訳）`); the sentence itself behind the translation | refused; prepared | the same test |
| a question an older version queued, opening with the sentence itself, prepared again with `replaces` and the translation | takes the older one's place, one question waits; with another pull request's number it is refused | `test_a_waiting_pitch_is_asked_again_with_another_opening` in the same class |
| a sentence in the language of the question | opens the question word for word, as before | `test_a_build_pitchs_question_shows_a_sentence_its_head_changes` in the same class |
