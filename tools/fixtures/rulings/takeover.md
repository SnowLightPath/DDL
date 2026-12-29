# Ruling: when a new plan's Run may take over a Run whose lead stopped

A takeover (`run-start` with `takeover`) can be wrong in two ways. It can refuse a Run that could have been carried on safely; that costs the principal one more step, which the refusal names. Or it can move items that are not safe to move: an item could run before the work it waits on, or an old runner could keep changing items that now belong to the new Run. Those mistakes are hard to see and hard to undo. So the takeover refuses whenever it is unsure. It writes nothing when it refuses, and it never repairs or changes the old Run itself.

| Case | Behaviour | Fixed by |
|---|---|---|
| an unfinished item that would move waits (`after`) on an item the old Run dropped; once moved, it would be free to start without that work | refused, naming both items; nothing written | `test_takeover_is_refused_when_an_item_waits_on_an_item_the_old_run_dropped` in `RunStartTakeoverTest`, tools/test_ddl_run.py |
| the old Run's runner still holds `runner.lock` (its lead may be silent while the runner keeps writing); the lock is held from the check until the old items are dropped | refused; nothing written | `test_takeover_is_refused_while_a_runner_holds_the_old_runs_lock` in `RunStartTakeoverTest`, tools/test_ddl_run.py |
| after the takeover the old lead comes back and moves an item the new Run took over; the new Run's ready copy would do the same work again | `run-item` refused, naming the Run that holds the item; nothing written | `test_the_old_lead_back_cannot_move_an_item_a_later_run_took_over` in `RunStartTakeoverTest`, tools/test_ddl_run.py |

A fix acts on these rows only by refusing. It never cuts a dependency, drops an item, or stops a runner on the principal's behalf.

## A Run goes to the next conversation of the same Card

A Run whose lead's conversation ended is also taken over without a new plan, by the conversation in which the principal typed the same command for one of the Run's Cards. That needs the Run's Cards. A Turn's items carry them; a plan's items mostly do not, and then every takeover was refused and the principal was asked again for a plan already approved.

### a-run-is-known-by-the-cards-its-record-tells
- en: In every case where a Run's lead conversation ended and the principal typed `/realize #<n>` or `/draft #<n>` in a new one, or it works in Card n's work tree, the Run and its mandate pass to the new conversation when Card n is one of the Run's Cards; a refused `run-join … --lead` names the condition that is missing.
- when: a Card, pull request, commit or `run-join … --lead` call of a conversation that is not the lead of a plan's Run under an unexpired mandate
- except: a Turn's Run, which `turn open` passes on; a child agent; a runner's worker; a peer of another open Run
- then: the Run's Cards are its items' `card` numbers; only for a Run without any, the Cards the gate already has on record, read without the network: the holder lines (as a Stage, or with no work named) and the `card/<n>-…` commits of the Run's leads, and the Card whose proposal the mandate was approved on (one an older gate asked as a draft pull request: that one's branch, and the `Closes #<n>` lines kept beside the report). A lead that led several Runs: each Card is of the Run its latest such line falls in, a line before its first Run being that one's. Nothing is written into the Run's record
- tolerable: a lead that wrote no holder line and made no commit, on a plan that was no Card's proposal, leaves no Card, so the Run is not taken over and the refusal says that; `card` on the items avoids it. A holder line written just before a lead's second Run, with nothing after it, counts for its first

| Case | Behaviour | Fixed by |
|---|---|---|
| no item carries a Card; the ended lead held Card 12, or committed on its branch, or its mandate came from that Card's proposal, or from its draft pull request under an older gate; `/realize #12` typed | taken over; mandate and edits pass | `test_a_run_whose_items_name_no_card_passes_by_what_the_gate_has_on_record` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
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

## A mandate added to a Turn goes on with it

A Turn's mandate reaches the conversation that takes the Turn over; one the principal added later, asked by its lead for other paths, reached only the conversation that asked. So each new conversation of the Turn asked for the same thing again: three times in 14 hours. It can err by asking once more for what was approved, or by handing a mandate to a conversation the principal did not mean: a member that does not lead, another Run, a plan's own work. The second is worse, so the mandate goes on only with the lead of the one Run its asker led when it was approved.

### a-mandate-added-to-a-turn-reaches-its-later-lead
- en: In every case where the principal approved a mandate in a conversation while it led a Turn's Run, that mandate reaches, until its own expiry, also the conversation that leads that Run later and its workers.
- when: the grant record names the Run (`addedTo`), written with the approval: the conversation that asked was then the bound lead of a Turn's Run whose mandate had not expired, in the project the mandate is for, and had become its lead before the answer; the caller is the Run's bound lead now, by `turn open` after `/clear` or from a quiet lead; Claude or Codex alike
- except: a member of the Run that does not lead it, a runner's worker of it among them; another Run, one that renews this Turn too, and another project; a mandate approved before the conversation led the Turn or after it stopped leading; a Turn's own mandate, which goes with its Run; a Watch's (`card` alone, no path), which stays with its Watch; a proposal's Go, whose work starts a Run from its Card; a mandate from whose report a Run of its own started, or may have, a Run in the ledger being unreadable: it goes with that Run
- then: the later lead has it as a lead (its Card and pull request calls pass), a child agent of it as a child agent; the allow, `status` and the refusals name it by its ID as any other. The conversation that asked keeps it as before, and is told at the approval that it goes on with the Turn and needs no Run of its own
- tolerable: a mandate recorded before this rule names no Run, and is asked once more; so is one of a Turn that a new contract renewed. A plan's mandate approved in the Turn's conversation reaches its next lead until the plan's Run starts, which that lead may start

| Case | Behaviour | Fixed by |
|---|---|---|
| the Turn's lead asks `experience/**`, commit, pr and card and is answered; `/clear`; `/turn` in a new conversation | an edit there passes, also of its child agent, with no question | tools/fixtures/sentinels/test_cleared_lead_frees_both_projects.py |
| a member that does not lead, a conversation outside the Run, the asker of a Turn it leads no more | must not be reached by what was approved there | `test_a_mandate_added_to_a_turn_reaches_who_leads_that_run_and_no_one_else` in `GrantMembershipTest`, tools/test_ddl_gate.py |
| approved before the conversation led the Turn, after another took it, or for another project; a Watch's; a proposal's Go; one with a Run of its own | must not go on with the Turn | the same test |

## A mandate goes to the conversation that asked for it

Questions wait in one queue, and the conversation the principal looks at shows them: often the Watch, for all the others. The mandate was recorded for the conversation that got the answer, so the one that had asked was refused 38 seconds after the principal's Go, and asked the same thing again. It can err by asking once more for what was approved, or by handing a mandate to a conversation that did not ask for it. The second is worse, so it belongs to the one conversation whose preparation put that question in the queue, as the gate noted it then, and to no other. A mandate has one owner: with two, the one that showed the question became the lead of the asker's Run by its first Card call.

### a-mandate-shown-elsewhere-reaches-the-conversation-that-asked
- en: In every case where a conversation puts a question with a mandate in the queue and the principal approves it on another conversation's screen, the mandate belongs to the conversation that put it there, as if it had been approved there, and not to the one that showed it; each is told so at its next step.
- when: the question was prepared with `queue: true`, its host named the conversation that prepared it, and its marker still waited when it was shown; a plan's, a proposal's, a Turn's and a Watch's mandate alike, for whichever project; the record names the asker as its conversation and the other one as `shownBy`
- except: a question whose host named no conversation, or shown without the queue, and an asker that closed since: it belongs to the one that got the answer, as before
- then: the asker makes its calls under it, its child agents too; it becomes the lead of the Run at its first Card or pull request call, opens the Turn or the Watch it asked, and the line on starting that Run goes to it. A mandate of the Turn's lead is added to that Turn (`addedTo`), never to the Turn of one that only showed the question
- tolerable: an asker that rests hears of it when it goes on: the one that showed the question is told to wake it. One that ended without a word (Codex tells none) keeps the mandate, and the same is asked again

| Case | Behaviour | Fixed by |
|---|---|---|
| asked by the Turn, shown and answered in the Watch's conversation, on Claude or Codex | the Turn's calls pass, and it hears of the answer | `test_a_mandate_approved_on_another_conversations_screen_reaches_the_one_that_asked` in `GrantMembershipTest`, tools/test_ddl_gate.py |
| the conversation that showed it, a third one, or the same session name on the other host | must not be reached | the same test |
| the asker closed before the answer | the one that showed it goes on with it | the same test |
| the asker leads a Turn, or only the one that showed it does | added to the asker's Turn; to none | `test_a_mandate_the_turns_lead_asked_goes_on_with_the_turn_whoever_showed_it` |
| a plan's mandate with `pr` or `card`, answered elsewhere | the asker leads the Run, never the one that showed it | `test_the_conversation_that_asked_leads_the_run_of_a_mandate_shown_elsewhere` |

## A conversation that leads two projects ends in both

One conversation may lead the Turns of two projects. Its end was written only in the project it stood in, so the other one took it for live for 30 more minutes and refused the principal's next `/turn`. It can err by counting a closed conversation as live, which costs the principal a wait, or by counting one at work as gone, which lets another conversation take its Run: the second is worse, so only the host's word ends a conversation, and its word that one goes on brings it back.

### a-conversation-ends-in-every-project-it-is-a-member-of
- en: In every case where the host says that a conversation ended, each project it is a member of counts it as gone at once, and in every case where the host says that it was resumed, each counts it as live again.
- when: Claude's `SessionEnd`, whatever its reason (`clear`, `resume`, `prompt_input_exit`, `other`), and its `SessionStart` of the source `resume`; the projects are the one the conversation stands in and those its member index names, each once
- except: a child agent's end or start; a project whose directory is gone, cannot be read or is no DDL project any more, which is passed over without a word; a conversation that only fell silent; Codex, which tells no end: there 30 minutes without a line of its own, in which its own record did not change either, count as one. A conversation in a long turn that only waits or reads writes no line, but its record goes on, and its Run, its Cards and its mail stay its own
- then: a `session-end` line with the reason (on a resume a `session-start` line) in each ledger. After an end the next `/turn` leads there at once, its Cards go to the next holder line, and its Watch may be taken over; without one all three stay its own, as before
- tolerable: a project the index does not name gets no such line: one where the conversation posted a holder line or opened a Watch without being a member of a Run, or whose Run it was a member of is closed. Its Cards stay held there until 30 minutes after its last call in that project, and its Watch until two hours after. A Codex conversation that began in one project and works on in another is still counted as live in the first while its record goes on, and in the other, whose ledger does not name its record, 30 minutes after its last line there, as every conversation was before

| Case | Behaviour | Fixed by |
|---|---|---|
| a conversation leads the Turns of two projects and ends by `clear`; `/turn` in a new one | leads both at once | `test_a_conversation_that_led_two_projects_ends_in_both` in `CommandsStartWorkTest`, tools/test_ddl_run.py |
| the same, not ended, or resumed since | must be refused in both, naming it | the same test |
| a Codex lead without a ledger line for two hours, its record written 10 or 29 minutes ago; then 31 | live: named, mailed, its Run not taken by `/turn` or a plan; then gone | `test_a_codex_conversation_that_waits_in_a_long_turn_is_live` in `CodexHoldTest`, tools/test_ddl_gate.py |
| a child agent's end; a member project that is gone or no DDL project any more | no line; no line there and no `.ddl/` made, the others as usual | `test_a_closed_conversation_says_so_once_in_each_project_it_is_a_member_of` in `AdapterDispatchTest`, tools/test_ddl_gate.py |
