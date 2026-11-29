# Claude: flow

## Read when

Read with the Flow operation before a runner, a resource's use or a Run's mail; it names the subcommands, how a service is reached and the events that hand mail over.

## Mapping

| Concern | Implementation |
|---|---|
| Subcommands | By the Snapshot row's gate path and clause (Host): `mail send --run <N-id> --to <lead|all|peer> [--kind note|amend|handoff] (--text <one line> | --file <file | ->) [--as <peer>]` (or `mail read --run <N-id> --peer <peer> [--all]`), `resources`, `measure <machine>`, `remote <machine> [--snapshot <ref|commit>] [--run <N-id>] [--item <id>] [--artifacts <glob>…] [--timeout <minutes>] [--keep] [--confirmed <R-id>] -- <command>…`, `service <name> --prompt-file <file> [--schema <file>] [--approve] [--confirmed <R-id>]` and `runner <N-id> [--max <n>] [--stagger <seconds>] [--timeout <minutes>] [--model <model>] [--host codex|claude]`. |
| Resources | A `codex:` service only through `service`. |
| Mail | A member's main conversation (no `agent_id`) gets its unread mail as `additionalContext` at PreToolUse, UserPromptSubmit, SessionStart and a shell call's PostToolUse; a worker gets mail only by its prompt. |

## Observed

| Fact | Version | Date |
|---|---|---|
| A hook's `additionalContext` from the Mail row's four events reached the model (`claude -p`, 4/4 twice); a subagent got only its own PreToolUse and PostToolUse text, its calls the lead's `session_id` plus an `agent_id` | Claude Code 2.1.330 | 2026-11-23 |

## Coverage

- Mail handover is covered by simulated dispatch, its reaching the model only under `claude -p` (Observed).
- No Observed row covers a `measure`, `remote`, `service` or `runner` call made from Claude.
