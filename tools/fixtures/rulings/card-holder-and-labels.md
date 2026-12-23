# Ruling: who holds a Card, which role label it has, and who may change either

The gate keeps who holds a Card, reads which role a Card's label names, and lets only a Run's lead write Cards and pull requests. Each of the three was right as long as every number, file and output meant one thing. In rare cases they do not: two repositories use the same issue number, a command prints two addresses, a notebook or a Run's record cannot be read for a moment. The gate then took one of the meanings and acted on it. The rule for all of them: where the gate cannot tell, it records nothing or refuses, and says what it could not read; it never takes a Card from its holder, or lets a call through, by a guess. Ordinary use reads as before.

### a-card-is-held-by-repository-and-number
- en: In every case a Card's holder is kept and looked up by its repository and its number together, and a made Card gets its maker as holder only when the output names that one Card.
- when: an `owner` or `reopen` ledger line (a holder line posted, a Card made with one, a Card reopened), and every reading of who holds a Card: a relabel, close, holder line or pull request call, the live line, the Cards side by side
- except: a line or a call that names no repository reads as the project's own Card repository (the Turn contract's Card line, else `## GitHub`); a pull request call in one of the project's two repositories is about the project's own Card of its `card/<n>-` branch, whichever of the two holds it; a notebook that names neither repository tells no numbers apart where a line names none, as before
- then: a Card of another repository with the same number neither replaces nor frees the holder here, and is not named as a Card of this project; a Run's item is a Card of the Card repository, so a holder line on the same number in the project's other repository does not hide its lead's holding; after `gh issue create`, the holder is recorded when the output holds one issue address of the repository `--repo` names (any repository when it names none), and none is recorded when it holds two; the Watch's own record of the Cards it made (`watch/cards.jsonl`) is written by the same rule
- tolerable: `gh issue create … ; <a command that prints one Card's address>` where the create failed and the command after it ended well: the one address printed is taken as the made Card. A Card whose maker was not recorded has no holder until a holder line on it

### a-watch-gives-queued-only-to-a-card-without-a-role
- en: In every case where a Watch changes a Card's label, the gate knows the role labels from the notebook, and Queued goes only to a Card that has no other role label; the lead of the open Turn moves Cards even when its own join record is lost.
- when: a `gh issue edit` with a label from a conversation whose Watch is open
- except: the conversation leads the project's open Turn, as its membership says or, without one, as the Run's own peers.json says; DDL's public repository's receipt label
- then: the notebook is there and cannot be read: refused, to be tried again; Queued alone on a Card that already has another role label: refused, naming the Card and the label. A Card this Watch reopened goes to Queued with one label: one `gh issue edit` that adds Queued, by one name alone (the role's own or the contract's, never both), and removes exactly the other role labels the Card has now passes, and Queued alone on it is refused with that command to type. The reopening is the Watch's own while the ledger's `reopen` line of that repository and number is its conversation's, and no other conversation has written a holder line on the Card, relabelled it (the `relabel` line the gate writes when a relabel passes) or reopened it since; in every other case a call that removes a role label stays refused
- tolerable: a relabel made on GitHub's page, or by a call the gate did not see, leaves no line, so the Watch may still move that Card to Queued; the labels there are read at that moment all the same. A call that both reopens and relabels is refused, since its reopening is not recorded yet: sent as two calls it passes. With GitHub not answering, a call that removes a role label is refused. GitHub not answering within the bounded read lets Queued pass (`cards` then shows two labels). A notebook that is not there at all leaves the roles' own names, as before. The same Queued label given twice passes: it leaves one label

### a-merged-card-still-building-is-drift
- en: In every case where a merged pull request came from a Card's own branch and the Card is still open and labelled Building, `cards` says so, though the pull request forgot to name the Card.
- when: `cards`, over the merged pull requests gh lists
- except: a Card labelled Choose, Field, Queued or Away; a Card reopened (stateReason REOPENED); a closing reference whose repository neither the reference nor its address tells, where the Card repository is not the pull request's
- then: `#<n> open, pull request #<m> merged`; a closing reference that leaves its repository's name out is read by its address
- tolerable: gh's list says that a Card was reopened, not when, so one reopened before the merge is not shown. A Card built in several pull requests shows this line between two of them: the line changes nothing

### a-run-that-cannot-be-read-may-have-started
- en: In every case where the gate cannot tell whether a mandate's Run has started, or who leads the Run that did, the conversation that asked the mandate makes no Card or pull request call as its only possible lead.
- when: a Card or pull request call, a push of a Card's branch or bringing main in, from the conversation that asked a plan's mandate and leads none of its Runs
- except: a conversation that is the bound lead of a Run covering the call; a mandate whose own Run is read and names no lead (the call makes the asker its lead, as before); a Turn's and a Watch's mandate, which this does not concern
- then: `.ddl/runs` or a `run.json` cannot be read: refused, naming that path; a started Run of another mandate for the same repository whose lead is still joining (or whose peers.json cannot be read): refused, naming that Run, and the mandate that started none opens no way around it
- tolerable: a broken `run.json` of an old Run stops a new plan's calls too, until the plan's own Run starts or the file is repaired: the gate cannot tell whose it is. A Run's directory without a `run.json` is a Run being made, and counts as none. Two plans at once are not stopped: each call passes again once the started Run has its lead bound, by that lead, or once the second plan's Run starts

### a-closed-cards-item-is-done
- en: In every case where the gate learns that a Card closed, the open items of that Card in the Turn's Run become done, and a leftover item of a Card closed or reopened since makes no one its holder.
- when: a `gh issue close` whose answer says it closed or names the exit code 0, or a `gh pr merge` that succeeded, from any conversation of the project; the gate's `cards`; every reading of who holds a Card or of the live conversations' Cards
- except: a Card of another repository; an item begun (`turn … begin`, `run-item … running`), said again (`again`) or taken in (`card`) after the closing; a Card reopened by the Run's own lead, which keeps its item
- then: a `closed` ledger line {card, repo} is written, and each item becomes done as `run-item` makes it, with its `item` event. A merge closes the Cards GitHub says that pull request closes, once it reports it merged into the default branch, where that branch is known here. `cards` first settles, without the network, what the ledger's `closed` lines show, then writes such a line for each Card an open item or a holder line names that is not in GitHub's list of open Cards, and says how many items it settled. After another conversation reopened a Card, its item, done or not, holds nothing and takes nothing until it is begun, said again or taken in, or a holder line is written: the Watch can put the Card in the queue, and the Turn's lead is told of it at its turn's end
- tolerable: a ledger from before `closed` lines shows merges and closes only as allowed calls without their Card, and a merged branch does not prove its Card closed (one left at Choose stays open), so those items wait for the next `cards`, and so do those of a close whose end is not told (interrupted, its output sent elsewhere). While GitHub's list is cut at its limit, `cards` settles nothing from it. `cards` run between `again` and the reopening on GitHub settles the item once more: said again, it is ready. A Card closed and reopened on GitHub's page alone has no line; its item is as `cards` last saw it

### one-label-waits-for-the-principals-answer
- en: In every case the label Choose, and no other, says that the Principal's answer is awaited; the label Try, folded into it, still reads as Choose where it stands, and no call of a mandate puts it on a Card again.
- when: every reading of a Card's role (`cards`, the brief, the Watch's and the Turn's label rules); a `gh issue create` or `edit` under a mandate that adds a label
- except: a project whose Turn contract still names `Try=<label>` in Labels: the contract stays valid, that label reads as Choose, may still be put on, and `cards` says what it is now
- then: `Try` added is refused, naming the label for an awaited answer and the one for work that goes on. The Principal saw closed and answered Cards labelled Try and took them for their own move (2026-12-23)

### a-parked-card-is-field
- en: In every case where the Principal answers a Card "not now", it takes the label Field, with one line on what brings it back: no Turn takes it and no brief asks it, and the brief counts it.
- when: an answer to a Card labelled Choose, or words that say to leave a Card for now
- except: a held pull request, whose answer Hold is recorded for its head and which the brief counts as a held proposal
- then: `cards` counts it as watched, and names an item of it that is still open in the Turn's Run, for the lead to drop; the end of the brief says how many open Cards are watched or parked. No label is added for it: Field already means that no one moves until something happens. A dropped item loses nothing: the Card, its branch and its line on what brings it back stay, and an item takes no Card once it is dropped, so the Card labelled Queued again is told to the Turn's lead at its turn's end, who takes it anew
- tolerable: the count does not tell a parked Card from one watched in the Field record; the line on the Card does. Nothing starts a parked Card by itself when what its line names happens: the lead or the Principal sees it and changes the label. Between an item that waits for that (a parked Card would then be held, and built by the next look at the Run) and one that is taken anew, the second is right: a Card the Principal set aside is never built unasked

### a-role-label-goes-when-its-card-closes-or-its-answer-is-given
- en: In every case where a Card closed or its pull request was answered Merge, Go or Revise, the gate tells its lead which label to change, and `cards` names the Card until it is changed.
- when: a `gh pr merge` or `gh issue close` of the project's own Cards that succeeded, from a conversation that is no worker's; an answer recorded in another conversation than the holder's; `cards`
- except: a label that names no role; a Card reopened, which is open; an answer Pass or Hold; an answer to an earlier head
- then: after the call, one line with the `gh issue edit … --remove-label …` to send; with the answer, that its Cards are Building until it is in; `cards` counts the closed Cards that keep a role label and the open ones that wait for no answer as drift. The gate changes no label itself
- tolerable: `cards` reads the 200 newest closed Cards and the 100 newest open pull requests. It reads those of the project's `## GitHub` repository: `Closes #<n>` there names a Card only when the Cards live in that repository too, and `Closes <owner>/<repo>#<n>` or the branch's number names one kept elsewhere. A Card GitHub closes a moment after the merge is named all the same: the pull request's own Cards are read whatever their state

| Case | Behaviour | Fixed by |
|---|---|---|
| a Card made in another repository with the number of a held Card here | the holder here stays and may relabel; the other Card is its maker's | `test_a_card_of_another_repository_with_the_same_number_has_its_own_holder` in `TurnCardTest`, tools/test_ddl_gate.py |
| an item of #7, and another conversation's holder line on #7 of the `## GitHub` repository | each is held by its own holder; a third conversation relabels neither | `test_an_items_card_is_its_leads_though_another_repositorys_same_number_has_a_holder` in `TurnCardTest` |
| the Watch adds Queued under both its names (`todo,Queued`) on a Card it reopened | refused | `test_a_watch_adds_one_name_of_the_queued_label_only` in `TurnCardTest` |
| `gh issue create …; gh issue view …`, two addresses printed | no holder recorded | `test_a_made_card_gets_a_holder_only_when_the_output_names_one_card` in `TurnCardTest` |
| the Watch relabels while the notebook cannot be read | refused, to be tried again | `test_a_watch_changes_no_label_while_the_notebook_cannot_be_read` in `TurnCardTest` |
| the open Turn's lead, also the Watch, its join record lost, moves a Card to Building | passes | `test_a_watch_that_leads_the_turn_moves_a_card_without_its_join_record` in `TurnCardTest` |
| the Watch adds Queued to a Card labelled Building | refused, naming the label | `test_a_watch_gives_queued_only_to_a_card_without_another_role_label` in `TurnCardTest` |
| the Watch adds Queued to a Card without a role label, or GitHub does not answer | passes | the same test |
| the Watch adds Queued and removes the role labels there, on a Card it reopened | passes; Queued alone is refused with that command | `test_a_watch_moves_a_card_it_reopened_to_queued_until_another_conversation_takes_it` in `TurnCardTest` |
| the same on a Card another conversation reopened, relabelled or took since, or leaving a role label there | refused | the same test |
| `gh issue create` by the Watch, two addresses printed | no row in the Watch's record of its Cards | `test_a_watchs_record_takes_a_made_card_only_when_the_output_names_one_card` in `WatchTest` |
| merged from `card/<n>-…` without a closing reference, Card n Building | drift | `test_a_merged_card_branch_whose_card_is_still_building_is_drift` in `CardsTest` |
| the same, Card n labelled Choose, or reopened | must not be drift | the same test |
| a closing reference without its repository's name, the address naming the Card repository | drift | `test_a_closing_reference_without_a_repository_name_is_read_by_its_address` in `CardsTest` |
| `runs` or a `run.json` unreadable, another conversation leading | refused, naming the path | `test_a_run_that_cannot_be_read_stops_the_askers_card_and_pull_request_calls` in `TurnPullRequestTest` |
| two mandates, one Run started, its lead still joining | refused, naming that Run | `test_a_started_run_whose_lead_is_still_joining_is_not_passed_by_another_mandate` in `TurnPullRequestTest` |
| `gh issue close`, or a merge whose pull request closes the Card, succeeded | its items in the Turn's Run done; the live line names it no more | `test_a_card_seen_closing_settles_its_items_in_the_turns_run` in `TurnCardTest` |
| the call failed, was interrupted or does not tell its end, or names another repository | must not settle anything | the same test |
| another conversation reopens the Card; its leftover item | holds nothing until begun, said again or taken in, and then is its lead's again, in the live line too; the Watch's Queued passes | `test_a_reopened_cards_leftover_item_holds_nothing_until_it_is_begun_again` in `TurnCardTest` |
| the Turn's lead ends its turn, a reopened Card Queued and its old item done | told of the Card | `test_a_reopened_card_in_the_queue_is_left_to_take_though_its_old_item_is_done` in `TurnGoesOnTest` |
| a Card reopened, held or taken up again by a ledger line while `cards` reads GitHub's lists | stays as it is: the list is older than that line | `test_a_card_taken_up_while_the_lists_are_read_stays_open` in `CardsTest` |
| `gh issue create --label Try`, `gh issue edit 41 --add-label Try` | refused, naming Choose and Building | `test_no_card_gets_the_label_try_and_one_that_has_it_reads_as_choose` in `TurnCardTest` |
| the same where the Turn contract names `Try=try` | passes, and the contract stays valid | the same test |
| a merge whose pull request closes Cards that keep a role label | one line with the call that takes each label off; none for a worker, a failed merge or Cards without one | `test_a_merge_names_the_labels_its_closed_cards_keep` in `TurnCardTest` |
| `cards` with a closed Card that keeps a role label, an open one labelled Try, and one labelled Choose whose pull request was answered Merge | a line each, as drift | `test_cards_names_labels_that_wait_for_no_answer` in `CardsTest` |
| the same answered Hold, or answered at an earlier head | must not be named | the same test |
| a Card labelled Field, the brief and the Turn's end | not asked, not taken, counted in the brief's line of work in progress | `test_a_parked_card_is_counted_and_not_asked` in `BriefTest`, tools/test_ddl_run.py; `CardsTest`, `TurnGoesOnTest` |
| a parked Card labelled Queued again, its old item dropped | the Turn's lead is told of it at its turn's end | `test_a_parked_card_back_in_the_queue_is_left_to_take_though_its_item_was_dropped` in `TurnGoesOnTest` |
| `cards`, a Card labelled Field whose item in the Turn's Run is ready or running | named as drift, with the call that drops the item; not once it is dropped or done | `test_cards_names_the_open_item_of_a_parked_card` in `CardsTest`, tools/test_ddl_gate.py |
| the brief, a pull request that closes #41 and #42, both labelled Choose | the pull request alone is asked | `test_the_cards_a_pull_request_closes_are_not_asked_beside_it` in `BriefTest`, tools/test_ddl_run.py |
| `cards`, items of Cards not open on GitHub | done; an open Card's item as it is; nothing while the list is cut | `test_cards_settles_the_turns_items_of_closed_cards_and_keeps_an_open_cards` in `CardsTest` |
