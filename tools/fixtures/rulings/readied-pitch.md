# Ruling: a pull request marked ready is pitched before the turn ends

In a project that keeps its work on GitHub, the work is decided as its pull request's build pitch: marking the pull request ready for review only opens the page, and the Principal decides nothing until the pitch is asked or queued for the morning brief. The gate can go wrong in two ways. It can hold a turn end that owes nothing: that costs the conversation one more reply, once, and the line it reads names the step. Or it can let the turn end while the pitch is missing: then the pull request waits ready on GitHub, nothing asks about it, and no one is told. So the gate says the next step right after the ready, holds the turn end once where the ledger and GitHub both say the pitch is missing, and lets every turn end it cannot tell go on.

### a-pull-request-marked-ready-is-told-its-next-step
- en: In every case where a conversation marks a pull request of the project's private `## GitHub` repository ready for review by its number, in a project that runs as Symphony, the gate adds the next step to that conversation's context and records the ready in the ledger.
- when: a `gh pr ready <n>` call that succeeded (a number, `#<n>` or the pull request's address; `--repo` the notebook's `## GitHub` repository, or none); the instruction file names neither `→ DDL-ARIA` nor `→ DDL-SONATA`; gh reports that repository private; Claude or Codex alike
- except: `--undo`; the call failed; it names the pull request by branch or not at all; `--repo` names another repository
- then: one added line `Next: prepare the build pitch for this head (pr: number <n>, pitch: build), then ask it or queue it for the morning brief.` (none to a worker, whose lead owes the pitch) and a ledger line `{"kind": "readied", "number": <n>, "repo": <repo>, "host", "session"}`; the call itself is decided as before

### a-turn-end-waits-for-the-build-pitch-of-the-head-marked-ready
- en: In every case where the newest pull request a conversation marked ready has no build pitch prepared since, and GitHub reports it open and ready at a head no build pitch names, that conversation's turn end is held once with the same line.
- when: the conversation's Stop; its newest `readied` line that no `prepared` line of a build pitch for that number followed (a report prepared with `pr` writes its number and head in that line, and a proposal its pitch too), and no hold of its own followed; the project still runs as Symphony and its `## GitHub` names the same repository; one `gh pr view` within 4 seconds reports the pull request open, not a draft, at a head no `prepared` build pitch names
- except: a report of this turn waits for the Principal; the turn goes on from a Stop hook already; a worker's Stop; the pitch was prepared for that head (before or after the ready) or since the ready; GitHub cannot be read, or reports it merged, closed or a draft again
- then: held once (`decision: block`, the Next line) with a ledger line `{"kind": "pitch-owed", "number", "repo", "head"}`; the next turn end goes on unless the pull request is marked ready again
- tolerable: a head pushed after a pitch prepared since the ready is not read, and that turn end goes on: a turn end that owes nothing by the ledger asks GitHub nothing

| Case | Behaviour | Fixed by |
|---|---|---|
| a conversation on Claude or on Codex marks #31 ready in a Symphony project with a private `## GitHub` | the Next line in its context, a `readied` line; a ready that failed adds neither | `test_a_pull_request_marked_ready_is_told_its_next_step_on_either_host` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| that conversation ends its turn with no pitch | held once with the Next line; the turn that goes on from the hold, and the next turn end, end | `test_a_turn_end_is_held_once_until_a_build_pitch_names_the_head_marked_ready` |
| a worker's turn end | never held | the same test |
| marked ready again at the head a build pitch named already | must not be held | the same test |
| marked ready after a DDL update at the head whose build pitch the older gate prepared (its `prepared` line names only the report) | must not be held, nor the pitch asked again; a later head no pitch names is held once | `test_a_build_pitch_prepared_by_an_older_gate_counts_for_its_head_after_the_update` |
| marked ready again at a later head no pitch names | held once | the same test |
| GitHub cannot be read at the turn end | must not be held | the same test |
| that conversation marks its Run's `close` item done while the pitch is owed | refused with the Next line, every time until the pitch exists; another item's done, and the close once the pitch exists, go on | `test_a_close_ends_only_once_the_ready_pull_request_has_its_build_pitch` in `FlowTest`, tools/test_ddl_run.py |
| the same ready and turn end in a project that runs as Sonata | no line, no `readied` line, must not be held | `test_a_pull_request_marked_ready_in_sonata_holds_nothing` |
| Aria, no `## GitHub` or a public one, `--undo`, another repository, a pull request named by branch, a report waiting for the Principal | no line and no hold, as before | none: each is read before the line or the hold and ends it |

A fix acts only on the held and told rows: it never holds a turn end the ledger or GitHub cannot show to owe a pitch, and never lets a turn end go unheld while the pull request marked ready has no build pitch for the head GitHub reports.
