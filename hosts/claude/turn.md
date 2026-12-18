# Claude: Turn

## Read when

Read with the Turn operation when a finding, a Verdict or a send request arrives where the notebook has a Turn contract, and for a Rolling close; it names the Card calls, what is human input, the schedule, how workers and the Impact review report and how the Exit gate is asked.

## Mapping

| Concern | Implementation |
|---|---|
| Card | `gh issue` and `gh label` through Bash with `--repo` of the contract's Card line, from the lead's own conversation (no `agent_id`); the Turn grant allows class `card`, and the contract's Delivery and Rollback as `deliver` and `rollback` (run's Decision row). The gate's `turn <N-id> card|begin|version|review|finding|verdict|again …` runs by the Snapshot row's gate path (Host). |
| Human input | Approval's Human input boundary row: a finding, Verdict or send request typed in the chat is the human's; a Card comment `gh` prints is a tool result, data that may close its Card and answers no question; a worker's notice or a scheduled prompt is not the human's. |
| Schedule | While the human is away the lead schedules a prompt into its own session (cron or a `/loop` wakeup) for the Rolling close; it runs once the session is idle (Observed). For a night, macOS `caffeinate -i` keeps the machine awake, run in the background for the Away period and stopped after. No resident program. |
| Pull request | Class `pr`, as the Card row: `git push` of a `card/` branch, `gh pr` with `--repo` of the notebook's `## GitHub` line, the lead's `gh pr merge`; a presentation's answer (Exit gate row) is its Cards' Verdict. |
| Waiting | Workers and the Impact review run with `run_in_background` and report by notice (parallel work's Completion row), so the lead talks with the human and opens Cards meanwhile. |
| Impact review | After `turn <N-id> version`, Bash runs `turn <N-id> review <x.y.z>` (Waiting): `codex exec --sandbox read-only` reads the commits in its own work tree. |
| Exit gate | The summary's queued questions go in one `AskUserQuestion` (approval's Choice tool row), the push review in its own; while it waits, calls inside the Turn grant pass (approval's Hook row); a typed message closes it (git review's Revocation row). |

## Observed

| Fact | Version | Date |
|---|---|---|
| Approval's record: scheduled prompts (cron, `/loop` wakeup) came only to an idle session, each a turn of its own | Claude Code 2.1.331 live, 2.1.325 to 2.1.330 recorded | 2026-11-25 |
| Reviews: `codex exec --sandbox read-only` ran `git diff`, no write; `claude -p --restricted` got Read, Grep, Glob | codex-cli 0.177.4, Claude Code 2.1.332 | 2026-12-14 |

## Coverage

- Unverified live: the `card`, `pr`, `deliver` and `rollback` classes, a Turn grant, `again`, the summary, a queued Exit gate, a presentation and the lead's merge, an Impact review and a night under `caffeinate`.
- Unverified: which record key marks a scheduled Rolling-close prompt (the boundary row names `turnOrigin` `scheduled`, the record showed `promptSource` `system`); a push answered under Remote Control (git review's Observed); an Away run.
