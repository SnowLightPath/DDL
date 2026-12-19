# Claude: run

## Read when

Read with the Run operation before a plan names a mandate; it names the gate's grant and event records, its decision under a mandate, the transcript fields behind the counts and the subcommands.

## Mapping

| Concern | Implementation |
|---|---|
| Grant record | The gate writes it in the user-level store (`$DDL_GATE_GRANT_DIR`, else `$XDG_STATE_HOME/ddl-gate`, else `$HOME/.local/state/ddl-gate`) at the first PreToolUse call or Stop whose transcript holds the answer (step 1); a typed `/draft` (Formats) is a `user` entry, `origin.kind` `human`, holding `<command-name>/draft</command-name>`. |
| Decision | PreToolUse answers a call step 1 allows with `permissionDecision: allow`, reason `DDL: inside grant <R-id> (<kind>)` (`/draft`: `DDL: inside the /draft mandate (<kind>)`), and one it denies with `deny`. |
| Event record | The hook's five events append to `.ddl/events.jsonl`. |
| Answer time | From a transcript: the `timestamp` of the question's tool-call entry and of its answer's (`toolUseResult.answers`); from the ledger, the hook's clock at the question's PreToolUse call and that answer `timestamp`. One carrying `afkTimeoutMs` counts as a timeout (approval). |
| Subcommands | By the Snapshot row's gate path and clause (Host): `report --run <N-id>` (or `--session <id>`, or `--runtime claude --transcript <file>`), `context (--run <N-id> | --session <id> | --runtime claude|codex --transcript <file>) [--over <bytes>]` and `context --startup --runtime claude|codex [--cwd <dir>]` (each reads only), `run-start` (JSON on stdin), `run-item <N-id> <item> <status>` and `run-join <N-id> --peer <name> --runtime claude|codex [--lead]`. |

## Observed

| Fact | Version | Date |
|---|---|---|
| In one session's transcript six questions carrying an ID had a `timestamp` on their tool-call and answer entries, 10 to 291 seconds apart; no submitted answer carried `afkTimeoutMs` | Claude Code 2.1.330 | 2026-11-23 |
| `claude -p`, a mandate of `tools/**` and `test`: the hook's `allow` ran a test and an in-mandate Edit unprompted, its `deny` stopped another; unhooked, all three were refused; with no saved record, no allow | Claude Code 2.1.330 | 2026-11-24 |

## Coverage

- A mandate's record is covered by simulated dispatch only, the allow only under `claude -p` (Observed).
- Claude writes the transcript asynchronously, so the mandate and the `answered` line may be recorded some calls after the answer.
