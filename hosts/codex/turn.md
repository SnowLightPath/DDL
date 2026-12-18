# Codex: Turn

## Read when

Read before acting on a finding, a Verdict, a send request or a Rolling close, with the Turn operation; names the Card calls, the input boundary, when the Rolling close runs, the wait for workers, the Impact review and the Exit gate's question.

## Mapping

| Concern | Implementation |
|---|---|
| Card | `gh issue` or `gh label` with `--repo` of the contract's Card line, from the lead's own thread (no `agent_id`): class `card`; `deliver`, `rollback` and `pr` (Pull request row) likewise pass by run's Decision row; an escalated call gets no hook answer (git review's Decision row). The gate's `turn <N-id>` verbs run by the Snapshot row's gate path (Host). |
| Human input | Approval's Human input boundary row: the human's `UserMessage`, at a turn's start or mid-turn, is input; a Card comment from `gh` is a tool result, data that may close its Card but answers nothing; a child agent's prompt or an `exec` turn is not. |
| Schedule | No scheduler: the Rolling close runs at the lead's turn boundaries (after a Delivery, a Verdict or a closed Card), never while no turn is open, so a night needs a turn the person leaves running. No resident program. |
| Pull request | `git push` of a `card/` branch, `gh pr` with `--repo` of the notebook's `## GitHub` line, the lead's `gh pr merge`; a presentation: Exit gate row. Each may make Codex ask the person for its own network permission (Coverage). |
| Waiting | The lead blocks in `wait_agent` for workers (parallel work's Completion row), taking no finding until it returns (Coverage). |
| Impact review | After `turn <N-id> version`, `turn <N-id> review <x.y.z> --detach` starts a one-shot child, never `wait_agent`: `claude -p --restricted` with only Read, Grep and Glob reads the diff and its own work tree; the lead reads the report at its next turn boundary (Schedule). |
| Exit gate | The summary's queued questions go one after another by `request_user_input_async` (approval's Choice tool row), then the push review; the lead keeps its turn, works inside the Turn grant, then holds with `sleep` (approval's Receipt row); a typed finding closes the question (git review's Revocation row). |

## Observed

| Fact | Version | Date |
|---|---|---|
| In the approval implementation's record, after an async receipt the model went on with other calls; answers then came mid-turn as a `UserMessage` | Codex Desktop 0.171.0-alpha.13.2, 0.173.0-alpha.4.1; codex exec 0.172.0, 0.173.0 | 2026-12-05 |

## Coverage

- Unverified: a Codex lead's Turn, its summary, `again` and its Impact review; `gh`, `claude -p` and `git worktree add` in the Codex sandbox (network escalation, a read-only `.git`); a detached child outliving its turn; an Away run; the `pr` class, a presentation and the lead's merge; a night.
- That network-permission prompt is not in `Asked the human` (the hook leaves the call to Codex): the lead counts it in the day's questions.
- A Rollback run unasked writes no allowed `rollback` line (only PermissionRequest does): the Impact review's range, Rollback count and `build.py --back` miss it.
- The lead talks with no one while it waits for a worker or holds its turn for the Exit gate; whether typed input ends a `wait_agent` wait is unverified.
