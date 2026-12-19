# Codex: run

## Read when

Read before a plan names a mandate, with the Run operation; it names the mandate store, the hooks' decision under a mandate, the event file, the unmeasured answer times and the subcommands.

## Mapping

| Concern | Implementation |
|---|---|
| Grant record | Written by the gate at the first PreToolUse call after the human's reply (step 1), else at Stop; the user-level store is `$DDL_GATE_GRANT_DIR`, else `$XDG_STATE_HOME/ddl-gate`, else `$HOME/.local/state/ddl-gate`. A typed `/draft` (Formats) is a `UserMessage` starting `$draft`. |
| Decision | PreToolUse denies a call step 1 denies and returns nothing for one it allows, which the PermissionRequest hook then allows; none for a call run by a shell other than bash, sh, zsh or dash, and only a read's from a `workdir` outside the root. |
| Event record | The hook's events append to `.ddl/events.jsonl`. |
| Answer time | From the ledger: the hook's clock at the question's PreToolUse call and at the reply's UserPromptSubmit, else (a held turn) the reply's rollout `timestamp`; from a rollout, the `timestamp` of those two lines (unmeasured; none gives `not measured`). |
| Subcommands | By the Snapshot row's gate path and clause (Host): `report --run <N-id>` (or `--session <id>`, or `--runtime codex --transcript <file>`), `context (--run <N-id> | --session <id> | --runtime claude|codex --transcript <file>) [--over <bytes>]` and `context --startup --runtime claude|codex [--cwd <dir>]` (each reads only), `run-start` (JSON on stdin), `run-item <N-id> <item> <status>` and `run-join <N-id> --peer <name> --runtime claude|codex [--lead]`. |

## Observed

| Fact | Version | Date |
|---|---|---|
| Under `codex exec -s workspace-write` a shell command could not write under `.git/` but could under a hidden work-tree directory | codex-cli 0.167.2 | 2026-11-23 |

## Coverage

- No mandate is recorded where `transcript_path` is null or before the hooks are trusted and enabled.
- Unverified: whether a hook process can write the user-level store (else no mandate is recorded); a live grant record and allow.
