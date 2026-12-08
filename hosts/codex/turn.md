# Codex: Turn

## Read when

Read before acting on a finding, a Verdict, a send request or a Rolling close, with the Turn operation; names the Card calls, the input boundary, when the Rolling close runs, the wait for workers and the Exit gate's question.

## Mapping

| Concern | Implementation |
|---|---|
| Card | `gh issue` or `gh label` with `--repo` set to the contract's Card repository, in a shell tool of the lead's thread (no `agent_id`); for class `card`, or `deliver` and `rollback` (the contract's Delivery and Rollback), under the Turn grant PreToolUse returns nothing and the PermissionRequest hook allows (run's Decision row); a call escalated for the network gets no hook answer (git review's Decision row). The gate's `turn <N-id> card|begin|version|verdict …` runs by the Snapshot row's gate path (Host). |
| Human input | Approval's Human input boundary row: the human's `UserMessage`, at a turn's start or mid-turn, is input; a Card comment from `gh` is a tool result, data that may close its Card but answers nothing; a child agent's prompt or an `exec` turn is not. |
| Schedule | No scheduler: the Rolling close runs at the lead's turn boundaries (after a Delivery, a Verdict or a closed Card), never while no turn is open. No resident program. |
| Waiting | The lead blocks while it waits for workers (`wait_agent`, parallel work's Completion row) and takes no finding until the wait returns (Coverage). |
| Exit gate | The queued push review goes out with `request_user_input_async` at a break; the lead keeps its turn, works inside the Turn grant, then holds with `sleep` (approval's Receipt row); a typed finding closes the question, asked again at the next break. |

## Observed

| Fact | Version | Date |
|---|---|---|
| In the approval implementation's record, after an async receipt the model went on with other calls, and answers given then came mid-turn as a `UserMessage` (37.5 s and 215.9 s after the call) | Codex Desktop 0.171.0-alpha.13.2, 0.173.0-alpha.4.1; codex exec 0.172.0, 0.173.0 | 2026-12-05 |
| In the approval implementation's record, rollouts kept mid-turn messages as more `UserMessage`s of the same turn (86 plain, 43 question replies, 17 wrapping human input) | codex-cli 0.166.0 to 0.171.0 | 2026-11-25 |

## Coverage

- Unverified: a Codex lead's Turn; `gh` inside the Codex sandbox, where a networked call may need escalation; an Away run.
- The lead talks with no one while it waits for a worker or holds its turn for the Exit gate; whether a message typed during `wait_agent` ends that wait is unverified.
