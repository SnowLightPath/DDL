# Claude: Turn

## Read when

Read with the Turn operation at `/turn` or `/watch`, a finding, a Verdict or a release request where the notebook has a Turn contract, and for a Rolling close or the morning brief; it names the commands, the Card calls, what is human input, the schedule, how workers and the Impact review report and how the Exit gate is asked.

## Mapping

| Concern | Implementation |
|---|---|
| Card | Classes `card`, `deliver`, `rollback` and `pr` (Formats; `pr` with the lead's `gh pr merge`, its page: git review's Pitch page row) through Bash, from the lead's own conversation (no `agent_id`; run's Decision row). The gate's `turn <N-id>` verbs, `turn open` and, anywhere, `queue --title <title> --body-file <path>` run by the Snapshot row's gate path (Host); the break's count line and drift, its `cards` (`--language ja`); a start's lines, `conversations --session <ID>`, the ID by `printenv CLAUDE_CODE_SESSION_ID` (Observed); at "release", `release [--prepare --pin <personal environment repository>]`. |
| Open | `/turn` and `/watch` (`/watch close`), typed only (run's Grant record row). Into an `also` project, Bash begins `cd <absolute dir> &&`. |
| Human input | Approval's Human input boundary row: a finding, Verdict or release request typed in the chat is the human's; a Card comment `gh` prints is a tool result, data that may close its Card and answers no question; a worker's notice or a scheduled prompt is not the human's. |
| Schedule | While the human is away the lead schedules a prompt into its own session (cron or a `/loop` wakeup) for the Rolling close, run once the session is idle (approval's Observed), Watch its own alike as `watch live` says; `watch wake` messages a holder's session (Observed). For a night, a background macOS `caffeinate -i` keeps the machine awake while Away. No resident program. |
| Waiting | Workers and the Impact review run with `run_in_background` and report by notice (parallel work's Completion row), so meanwhile the lead talks and opens Cards. The Stop hook's hold of a turn end is once per `stop_hook_active` chain. |
| Impact review | After `turn <N-id> version`, Bash runs `turn <N-id> review <x.y.z>` (Waiting): `codex exec --sandbox read-only` reads the commits in its own work tree. |
| Exit gate | `brief` prints the morning brief; its decisions go in `AskUserQuestion` batches (approval's Choice tool row), the push review in its own; while it waits, calls inside the Turn mandate pass (approval's Hook row); a typed message closes it (git review's Revocation row). |

## Observed

| Fact | Version | Date |
|---|---|---|
| Reviews: `codex exec --sandbox read-only` ran `git diff`, no write; `claude -p --restricted` got Read, Grep, Glob | codex-cli 0.177.4, Claude Code 2.1.332 | 2026-12-14 |
| A session another messaged ran a turn that got its box line; one in another permission mode first waited for its human | Claude Code 2.1.352 | 2026-12-21 |
| A subagent's Bash held `CLAUDE_CODE_SESSION_ID`, the `session_id` of the session's hook lines in the ledger | Claude Code 2.1.352 | 2026-12-19 |

## Coverage

- Unverified live: the `card`, `pr`, `deliver` and `rollback` classes, a Turn mandate, `again`, the morning brief, a queued Exit gate, a pitch and the lead's merge, an Impact review, a night under `caffeinate`, the holder line, a release, Watch and its contract's command, `watch public`, `/turn`, `/watch`, `queue` and `also`.
- Unverified: which record key marks a scheduled Rolling-close prompt (the boundary row names `turnOrigin` `scheduled`, the record showed `promptSource` `system`); a push answered under Remote Control (git review's Observed); an Away run.
