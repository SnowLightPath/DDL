# Codex: run

## Read when

Read before a plan names a mandate, with the Run operation; it names the mandate store, the hooks' decision under a mandate, the event file, the unmeasured answer times and the subcommands.

## Mapping

| Concern | Implementation |
|---|---|
| Grant record | Written by the gate at the first PreToolUse call after the principal's reply (step 1), else at Stop; the store is `$DDL_GATE_GRANT_DIR`, else `$XDG_STATE_HOME/ddl-gate`, else `$HOME/.local/state/ddl-gate`. A typed command (Formats) is a `UserMessage` starting `$<name>`. |
| Decision | PreToolUse denies a call step 1 denies and returns nothing for one it allows, which the PermissionRequest hook allows, an escalated (`sandbox_permissions`) check, gate call, commit or push too, and with `commit` or `pr` the local Git writes these need; none for shells but bash, sh, zsh, dash. |
| Event record | Hook events append to `.ddl/events.jsonl`, none at a close: idle 30 minutes, record unchanged. |
| Waiting | Each `wait_agent` ends within the hour: say how it goes, rewait. A reply ending with items left: the Stop hook has the desktop lead make its hourly `wake`. |
| Answer time | From the ledger: the hook's clock at the question's PreToolUse call and at the reply's UserPromptSubmit, else (a held turn) the reply's rollout `timestamp`; from a rollout, the `timestamp` of those two lines (unmeasured; none gives `not measured`). |
| Subcommands | By the Snapshot row's gate path (another project: `--cwd <absolute dir>` after it) and clause (Host): `report --run <N-id>` (or `--session <id>`, or `--runtime codex --transcript <file>`), `context (--run <N-id> | --session <id> | --runtime claude|codex --transcript <file>) [--over <bytes>]` and `context --startup --runtime claude|codex [--cwd <dir>]`, `run-start` (JSON on stdin), `run-item <N-id> <item> <status>`, `run-join <N-id> --peer <name> --runtime claude|codex [--lead]` and `run-leave <N-id>`. |

## Observed

| Fact | Version | Date |
|---|---|---|
| Under `codex exec -s workspace-write` a shell command could not write under `.git/` but could under a hidden work-tree directory | codex-cli 0.167.2 | 2026-11-23 |
| A PermissionRequest allow ran an escalated `git commit` unasked; no answer left Codex's question (TUI) or a reject (exec) | codex-cli 0.179.0 | 2026-12-22 |

## Coverage

- No mandate is recorded where `transcript_path` is null or before the hooks are trusted and enabled.
- Unverified: a hook process writing the user-level store; a live grant record.
