# Ruling: the answer Approve carries over main when nothing the principal has not seen is in the notebook

The principal answers Approve to a pull request at one head. Another pull request goes in first, so the lead brings main in and the head moves. The gate can go wrong in two ways. It can ask again although the principal has seen every sentence: that costs them a question, and it is the usual case when two pull requests make the same line change and the first one goes in, since the second one's change is then smaller. Or it can carry the answer to a notebook text they never saw: a sentence reworded in a conflict's resolution, or one that was lost there. The second is worse, so the gate compares the text itself, line by line, at both heads and in main at both times, and asks again when any line has no source the principal knows.

### a-merge-carries-when-main-holds-what-left-the-change
- en: In every case where only main was brought in after the principal answered Approve, the answer carries to the new head when each line the pull request still changes in the notebook's Experience or Binding Decisions is one it changed at the answered head, and whatever else differs from the text of the answered head is what main itself changed since.
- when: the answer Approve to an earlier head, whose own change to the whole project differs at the new one; of `## Experience` and of `## Binding Decisions`, the lines taken out and put in, each head against main as it held it then, blank lines aside; Claude or Codex alike
- except: a line the pull request now puts in or takes out and did not at the answered head; a line of the answered head that is gone, or one it had taken out that stands again, where main did not do the same; a change to the Rulings the Turn contract names, which must be the same at both heads as before
- then: carried, once what carrying asks besides holds as before: another model's review of the new head, no commit of the branch's own after the answer, the answer's days and its conversation, and no later answer to that pull request in any (pull-requests-ask-for-approval.md). Otherwise `The Principal's Approve to #13 at … does not carry to …: its change to a sentence of the notebook's Experience changed: it now puts in “…”; pitch it again …`, naming the first such line
- tolerable: a line that only moved within its section between the answered head and the new one, by a resolution that did not have to move it, may ask again: which line moved is not always told. A line main changed otherwise beside the principal's is main's own, which went in by its own answer

| Case | Behaviour | Fixed by |
|---|---|---|
| #12 and #13 reword one line of scene A alike, #13 adds a sentence to scene B; both answered Approve, #12 goes in, main brought into #13, another model's review of the new head | #13 merges on its answer | `test_an_answer_stands_when_main_took_the_same_line_first` in tools/fixtures/sentinels/test_merge_answer_stands.py |
| the shared line and one beside it in one conflict, resolved to the text of the answered head | carries | `test_a_merge_answer_carries_when_main_holds_what_left_its_change` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| the added sentence reworded in the resolution, or dropped there; main worded the shared line otherwise and the resolution keeps either wording; a new sentence | must be asked again, the line named | the same test |
| a change to the Experience, a Binding Decision or a Ruling made in the resolution | must be asked again | `test_what_the_person_saw_changing_in_a_resolution_asks_again` in the same class |

### a-merge-carries-past-what-main-already-holds
- en: In every case where the answer would carry but for findings another model's review of the new head made in ordinary use, it carries when each of them is one the lead confirmed as true, kept on a Card that stays open after the pull request, and marked as what main already holds, and the gate read that the pull request's own change against main lies nowhere near its place.
- when: `turn finding <x.y.z> <F-id> true --kept <item> --main` for each such finding of that head's reviews, the item one with a Card, or `--kept '#<n>'` for the Card itself, in a Stage's Run as in a Turn's; the place as the review names it (`<path>:<line>`), in the head's text; Claude or Codex alike
- except: a place the pull request's own change (the head against its merge base with the fetched main) puts in or takes out, or within ten lines of one; a place that names no line of a file it changes, or a line the file does not have at the head; an item without a Card; a Card the pull request closes, by its branch or by the `Closes` lines its answered pitch kept on this machine; anything that cannot be read; a finding that comes from the two changes together, which the lead does not mark
- then: carried, the call's line naming those findings and that each is on its Card, each with its review (`F1 of 1.4-<attempt>`) once an earlier review of that head found one of them; the ledger's `merge-carried` line keeps the same names; Codex, which shows no reason of an allow, gets that line once among the gate's notices. The head stays unverified, so a merge nobody was asked about waits as before. A refused Card says which one to name instead; other refused marks say `--main is refused: … is not shown to lie outside what this pull request changes against main, so it counts as the pull request's own.`
- tolerable: a finding near the pull request's own lines that is main's all the same asks again; and a finding whose place is main's but whose cause is the pull request's, marked by mistake, goes in with the line that names it, and the mark asks GitHub nothing, so a Card that is closed already, or that the pull request closes without a record of it on this machine, is taken, where asking again for each defect main already has costs the principal a question for every pull request behind it

| Case | Behaviour | Fixed by |
|---|---|---|
| the review of the head with main in finds two things in ordinary use, both in files only main changed; the lead marks both | carries, both named | `test_a_merge_answer_carries_past_a_finding_on_what_main_already_holds` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| one of the two not triaged yet, or confirmed without the mark; a later review of the head finds another | must be asked again | the same test |
| findings of two or three reviews of one head, all marked | carries, each named with its review, in the ledger too | the same test |
| the same merge on Codex, asked of both its hooks, then sent again | allowed, the line told once | `test_codex_hears_once_what_the_reason_of_a_carried_merge_says` in the same class |
| a place in the pull request's own lines, ten lines from them, without a line in a file it changes, in no file of the head, past the last line of a file; main cannot be read | the mark is refused | `test_a_finding_is_mains_only_where_the_pull_request_changes_nothing_near` in the same class; `test_a_finding_is_marked_as_mains_only_outside_the_pull_requests_own_change` in tools/test_ddl_run.py |
| kept on an item without a Card, on the Card of the pull request's branch, on one its `Closes` lines name | the mark is refused, saying how to name another Card | `test_a_finding_marked_as_mains_is_kept_on_a_card_that_stays_open_after_the_pull_request` in tools/test_ddl_run.py |
| kept on an item of another Card, or on `'#9'` | marked | the same test |

### an-approved-pull-request-takes-no-commit-of-its-own
- en: In every case where a push would add a commit of its own to an open pull request the principal's latest answer approved, the gate refuses it and says that the fix goes to the next Card.
- when: the push of its Card branch by the lead, Claude or Codex alike, within the answer's days
- except: a merge of main; a pull request a review found a defect of its own in, in ordinary use, untriaged or confirmed, by the last review of the approved head or of it with main brought in: it cannot go in as it stands, so the fix is pushed and the principal is asked once more with what changed; one that is closed, or whose head on GitHub holds such a commit already; when GitHub does not tell which pull request the branch has
- then: the refusal names the pull request, the head and the time of the answer, how to make the next Card's branch from here, and what to record when the pull request itself has a defect. The commit stays where it is
- tolerable: another approved pull request goes into main first, and comes in with it. A small fix waits for its own Card, where taking it along would ask the principal the same pull request again: three of them were asked six times on 2026-12-28

| Case | Behaviour | Fixed by |
|---|---|---|
| main merged into #31, which is approved | pushed, on Claude and Codex | `test_an_approved_pull_request_takes_no_commit_of_its_own_and_the_fix_goes_to_the_next_card` in `TurnPullRequestTest` |
| a commit of its own on top | refused, with the next step; passes with a defect of its own on record, found at the approved head or after main came in, closed, or already there on GitHub | the same test |
| the defect was found in the commit added after the answer; or found at the approved head, and gone by the review once main came in | refused as before | the same test |

### the-brief-does-not-ask-what-merges-on-its-answer
- en: In every case where the principal's latest answer to an open pull request is Approve, given at an earlier head, and the merge would take it at the head as it is now, the morning brief does not ask that pull request, and one line names it.
- when: `brief`, also with `--pr`; the reading is the merge's own, over the answers any conversation of the project was given
- except: the answer does not carry, does not carry yet (no other model's review of the head), or cannot be read, as for a head never fetched here; a later answer; one past its days
- then: no pitch, not counted as waiting, `Your earlier answer still stands: DDL #41. Its conversation merges it`

| Case | Behaviour | Fixed by |
|---|---|---|
| #70 answered Approve, main brought in with a resolution, the review's one finding marked as main's | not asked; named in one line | `test_a_pull_request_that_merges_on_an_answer_given_before_main_came_in_is_not_asked_again` in `BriefTest`, tools/test_ddl_run.py |
| no review of the new head; its finding not marked; a commit of its own; a head never fetched here; another answer given later; the answer's days over | must be asked | the same test |

A fix carries an answer only to a text each line of which the principal answered or main brought: it never weighs whether a changed sentence means the same.
