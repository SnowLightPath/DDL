# Codex: Turn

## Read when

Read before acting on `$turn`, `$watch`, a finding, a Verdict, a release request, a Rolling close or the morning brief, with the Turn operation; names the skills, the Card calls, the input boundary, when the Rolling close runs, the wait for workers, the Impact review and the Exit gate's question.

## Mapping

| Concern | Implementation |
|---|---|
| Card | Classes `card`, `deliver`, `rollback` and `pr` (Formats; `pr` with the lead's `gh pr merge`, its page: git review's Pitch page row) from the lead's own thread (no `agent_id`; run's Decision row); an escalated call gets no hook answer but these `gh` calls, a Card push and its Git writes, bringing main in too (git review's Decision row). The gate's `turn <N-id>` verbs, `turn open`, `queue --title <title> --body-file <path>` (anywhere), `cards` (`--language ja`) for the break's count line and drift, `conversations --session <ID>` at a start (the ID by `printenv CODEX_THREAD_ID`: Observed) and at "release" `release [--prepare --pin <personal environment repository>]` run by the Snapshot row's gate path (Host). |
| Open | `$turn` and `$watch` (`$watch close`), a `UserMessage` only. A shell call into an `also` project sets `workdir` there. |
| Human input | Approval's Human input boundary row: the human's `UserMessage`, at a turn's start or mid-turn, is input; a Card comment from `gh` is a tool result, data that may close its Card but answers nothing; a child agent's prompt or an `exec` turn is not. |
| Schedule | No self-wakeup: the Rolling close runs at the lead's turn boundaries (after a Delivery, a Verdict or a closed Card); a night's and Watch's timed work (`watch live`, the morning wake) are a Claude conversation's, yet its questions reach a Codex lead as mail (flow's Mail row), and `watch wake` wakes no Codex holder (Observed). |
| Waiting | The lead blocks in `wait_agent` for workers (parallel work's Completion row; Coverage). |
| Impact review | After `turn <N-id> version`, `turn <N-id> review <x.y.z> --detach` starts a one-shot child, never `wait_agent`: `claude -p --restricted` with only Read, Grep and Glob reads the diff and its own work tree; the lead reads the report at its next turn boundary (Schedule). |
| Exit gate | `brief` prints the morning brief; its decisions are asked by `request_user_input_async` (approval's Choice tool row), then the push review; the lead keeps its turn, works inside the Turn mandate, then holds with `sleep` (approval's Receipt row); a typed finding closes the question (git review's Revocation row). |

## Observed

| Fact | Version | Date |
|---|---|---|
| `codex exec`, `resume` too, ran no DDL hook | codex-cli 0.179.0 | 2026-12-21 |
| `$watch` ran whole, its session the hooks'; Codex asked at each `watch open`, `live`, `close` | codex-cli 0.180.0 | 2026-12-23 |

## Coverage

- Unverified: a Codex lead's Turn (`$turn`) with its morning brief, `again`, Impact review, `pr` class, pitch, merge, release, `queue` and `also`; `watch public`; `gh`, `claude -p` and `git worktree add` in the Codex sandbox (network escalation, a read-only `.git`); a detached child outliving its turn; Stop holding a turn end (`stop_hook_active`); typed input ending a `wait_agent` wait.
- Codex's own permission prompts are not in `Asked the human`: the lead counts them in the day's questions.
- A Rollback run unasked writes no allowed `rollback` line (only PermissionRequest does): the Impact review's range, Rollback count and `build.py --back` miss it.
