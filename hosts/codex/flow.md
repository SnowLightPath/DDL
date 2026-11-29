# Codex: flow

## Read when

Read before a runner, a resource's use or a Run's mail, with the Flow operation; it names the subcommands, how a machine and a service are reached, and how mail arrives and wakes a peer.

## Mapping

| Concern | Implementation |
|---|---|
| Subcommands | By the Snapshot row's gate path and clause (Host): `mail send --run <N-id> --to <lead|all|peer> [--kind note|amend|handoff] (--text <one line> | --file <file | ->) [--as <peer>]` (or `mail read --run <N-id> --peer <peer> [--all]`), `resources`, `measure <machine>`, `remote <machine> [--snapshot <ref|commit>] [--run <N-id>] [--item <id>] [--artifacts <glob>…] [--timeout <minutes>] [--keep] [--confirmed <R-id>] -- <command>…`, `service <name> --prompt-file <file> [--schema <file>] [--approve] [--confirmed <R-id>]` and `runner <N-id> [--max <n>] [--stagger <seconds>] [--timeout <minutes>] [--model <model>] [--host codex|claude]`. |
| Resources | A `codex:` service carrying `confirm`, and any write to a service, only through `service`; a read may use the plugin itself; `remote` for an ssh machine. |
| Mail | PreToolUse, UserPromptSubmit, SessionStart and a shell call's PostToolUse return a member's unread mail as additional context (Observed); `codex exec resume <session> "<message>"` wakes a peer between turns. |

## Observed

| Fact | Version | Date |
|---|---|---|
| Trusted in `/hooks`: PostToolUse bound a joining `codex exec` session, the lead's mail came as additional context, a non-lead's `prepare-git-review` was denied | codex-cli 0.171.0 | 2026-11-25 |
| Resuming a session (Mail row) ran one turn of it (5 s) | codex-cli 0.167.2 | 2026-11-23 |

## Coverage

- The gate does not see a direct plugin call: the Resources row binds as an instruction.
- Binding a joining session and handing it the lead's mail are observed under `codex exec` with trusted hooks only (Observed).
