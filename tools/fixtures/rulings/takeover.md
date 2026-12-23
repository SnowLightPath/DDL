# Ruling: when a new plan's Run may take over a Run whose lead stopped

A takeover (`run-start` with `takeover`) can be wrong in two ways. It can refuse a Run that could have been carried on safely; that costs the person one more step, which the refusal names. Or it can move items that are not safe to move: an item could run before the work it waits on, or an old runner could keep changing items that now belong to the new Run. Those mistakes are hard to see and hard to undo. So the takeover refuses whenever it is unsure. It writes nothing when it refuses, and it never repairs or changes the old Run itself.

| Case | Behaviour | Fixed by |
|---|---|---|
| an unfinished item that would move waits (`after`) on an item the old Run dropped; once moved, it would be free to start without that work | refused, naming both items; nothing written | `test_takeover_is_refused_when_an_item_waits_on_an_item_the_old_run_dropped` in `RunStartTakeoverTest`, tools/test_ddl_run.py |
| the old Run's runner still holds `runner.lock` (its lead may be silent while the runner keeps writing); the lock is held from the check until the old items are dropped | refused; nothing written | `test_takeover_is_refused_while_a_runner_holds_the_old_runs_lock` in `RunStartTakeoverTest`, tools/test_ddl_run.py |
| after the takeover the old lead comes back and moves an item the new Run took over; the new Run's ready copy would do the same work again | `run-item` refused, naming the Run that holds the item; nothing written | `test_the_old_lead_back_cannot_move_an_item_a_later_run_took_over` in `RunStartTakeoverTest`, tools/test_ddl_run.py |

A fix acts on these rows only by refusing. It never cuts a dependency, drops an item, or stops a runner on the person's behalf.

## A Run goes to the next conversation of the same Card

A Run whose lead's conversation ended is also taken over without a new plan, by the conversation in which the person typed the same command for one of the Run's Cards. That needs the Run's Cards. A Turn's items carry them; a plan's items mostly do not, and then every takeover was refused and the person was asked again for a plan already approved.

### a-run-is-known-by-the-cards-its-record-tells
- en: In every case where a Run's lead conversation ended and the person typed `/realize #<n>` or `/draft #<n>` in a new one, or it works in Card n's work tree, the Run and its mandate pass to the new conversation when Card n is one of the Run's Cards; a refused `run-join … --lead` names the condition that is missing.
- when: a Card, pull request, commit or `run-join … --lead` call of a conversation that is not the lead of a plan's Run under an unexpired mandate
- except: a Turn's Run, which `turn open` passes on; a child agent; a runner's worker; a peer of another open Run
- then: the Run's Cards are its items' `card` numbers; only for a Run without any, the Cards the gate already has on record, read without the network: the holder lines (as a Stage, or with no work named) and the `card/<n>-…` commits of the Run's leads, and the pull request the mandate was approved on (its branch, and the `Closes #<n>` lines kept beside the report). A lead that led several Runs: each Card is of the Run its latest such line falls in, a line before its first Run being that one's. Nothing is written into the Run's record
- tolerable: a lead that wrote no holder line and made no commit, on a plan approved without a pull request, leaves no Card, so the Run is not taken over and the refusal says that; `card` on the items avoids it. A holder line written just before a lead's second Run, with nothing after it, counts for its first

| Case | Behaviour | Fixed by |
|---|---|---|
| no item carries a Card; the ended lead held Card 12, or committed on its branch, or its mandate came from that Card's pull request; `/realize #12` typed | taken over; mandate and edits pass | `test_a_run_whose_items_name_no_card_passes_by_what_the_gate_has_on_record` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| the same, `/realize #13` typed; or a lead whose Card 12 belongs to its later Run | must not be taken over | the same test |
| `run-join … --lead` refused | names the live lead, the Run without a Card, or the Run's Cards and the one typed | `test_a_refused_join_names_the_condition_a_takeover_lacks` in `TurnPullRequestTest` |

## A Turn whose mandate is older than its contract

A Turn's mandate lasts days, and the notebook can change under it: the project moves to pull requests, or widens the paths. `/turn` then carried the old mandate on without a question, and the first thing the new contract asked for was refused without a word on why. It can err by asking once more for a contract that changed in a word, or by carrying on a mandate that refuses the work: the first costs one answer, the second stopped the lead for good.

### a-turn-whose-contract-changed-is-asked-once-more
- en: In every case where `turn open` finds the project's lasting Turn led by this conversation, or its lead gone, and the notebook asks for another mandate than the one it was approved for, it asks the mandate again, saying why, and the new Run carries the unfinished items.
- when: `## GitHub` names a repository that the mandate holds no `pr` for, or another one than its own; or `## Turn` is not the text it was approved for
- except: a Turn whose lead is live in another conversation, which is named and kept; a notebook without a valid contract, which is refused as before; a mandate that cannot be read
- then: `{"state": "ask", "renews": <run>, "why": …}`; `run-start` with `"turn": true` copies the old Run's unfinished items with how each Card came in (said by the Principal, or raised by Watch), drops them there (`takenOverBy`), and ends the old Turn (`turn.renewedBy`), so that one Turn lasts in the project and a release finds its lead; when the contract's Card repository changed, no item goes over, since its number would name another Card, and `run-start` prints which Cards stay open in the old one (`left`) for the lead to say: a Card left and named is found again, one carried under another Card's number is not; until the answer nothing changes
- tolerable: the old mandate holds until it expires for what it allows: it was approved for that time. The old Run's versions and reviews stay with it, so the new Run's first version has no version before it. A mandate that runs out between the question and its answer renews nothing: the new Turn opens empty, and its open Cards are on GitHub, where the Turn takes them from the queue

| Case | Behaviour | Fixed by |
|---|---|---|
| `## GitHub` added, or the Mandate line changed, while the Turn lasts; the old lead's conversation, or another one after it is gone | asked, with the reason; the new Run holds the ready and running items | `test_turn_open_asks_once_more_when_the_contract_changed_and_carries_the_open_cards` in `CommandsStartWorkTest`, tools/test_ddl_run.py |
| the old lead's conversation joins the new Run | must be let in: the renewed Run is closed for its members | the same test |
| the same, its lead live elsewhere | must be refused, naming the lead | the same test |
| `git push origin card/12-…` under a Turn's mandate without `pr` | refused, saying that the mandate holds no `pr` and that /turn asks it again | `test_a_card_push_without_pr_in_the_mandate_says_that_turn_asks_it_again` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
