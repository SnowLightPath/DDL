# Codex: start

## Read when

Read once per Codex session after the entry and before the first command step; it supplies the Codex paths, hook events and saved-output call the shared operations leave open, while the approval, parallel work and Git review implementations name the Codex tools of each operation.

## Mapping

| Concern | Implementation |
|---|---|
| Session start | The `AGENTS.md` chain (global, then the project root down to the working directory) is read once per run before any work; memories are injected when `memories.use_memories` is on. In a DDL project whose root has no `AGENTS.md` the SessionStart hook says so, and the gate's `status` and doctor name the missing file (`Instruction file: none for codex (AGENTS.md); …`). In Sonata it names the Sonata sheet once. At a start, `/clear` and a compaction it gives the template's opening where no `AGENTS.md` loaded has it. |
| Compaction | The host's own summary; SessionStart (Notebook loading) then gives a pending report's ID and file and, where the project's Claude settings set DDL's `autoCompactWindow`, the gate's handover. |
| Notebook loading | At each SessionStart the hook in `.codex/hooks.json` (`session-start --runtime codex`, `additionalContextLimit: 0`) injects the notebook the project's deciding instruction file names, in the form the project's `AGENTS.md` Notebook line asks for (Notebook Implementation): the outline derived then, or the whole notebook; without that file or line, that notebook's outline, else the nearest `design.md`'s at or above the working directory. |
| Adapter paths | `.codex/` (`config.toml`, `agents/`, `hooks.json`, `hooks/`) and the project `AGENTS.md`; `bin/install.sh` puts them in `$HOME/.codex/` but `config.toml`, set by hand. Project configuration needs project trust, user-level hooks do not; review new or changed hooks in `/hooks` when asked. |
| Saved output | `python3 "$HOME/.codex/hooks/ddl_gate.py" keep [--run <N-id>] [--item <id>] [--language en|ja] [--cwd <dir>] -- <command>…`, or the project copy (Adapter paths); `validate [V<n>…] [--all] [--on <machine>]` takes them too. Options only before the first `--` (`--cwd`: run in `<dir>`); the command is argv without a shell: no pipe, redirect, `&&`, variable or glob; a refusal exits 2. The hook decides the call as it would the command alone: also while a decision is pending (Pending STOP). |
| Snapshot | `python3 "$HOME/.codex/hooks/ddl_gate.py" snapshot [--run <N-id>] [--item <id>] [--git-dir <dir> --work-tree <dir>]` (or `snapshot list`), or the project copy, from inside the project; unavailable while a decision is pending. |
| Clock | `clock [<UTC stamp>]` by the Snapshot row's gate path; its line comes at SessionStart, UserPromptSubmit and hourly at PreToolUse or a shell call's PostToolUse. |
| `+++DDL_PHASE` | Must. |
| `+++DDL_REPORT` | Must; the Stop hook records the marker (`transcript_path` may be null: Approval Implementation). |

## Observed

| Fact | Version | Date |
|---|---|---|
| In the app `/clear` is a message; a skill picked: `[$<name>](<file>)` | 0.180.0-alpha.5.1 | 2026-12-26 |
| In `codex exec`, `transcript_path` was set at SessionStart | codex-cli 0.163.0 | 2026-10-18 |
| With `model_auto_compact_token_limit` lowered in project `config.toml`, three compactions in one `codex exec` turn each fired SessionStart (`compact`), output a developer message | codex-cli 0.180.0 | 2026-12-25 |
| In `codex exec` (`--dangerously-bypass-hook-trust`) the SessionStart hook injected the whole outline under `# design.md outline (…)`, no scene body | codex-cli 0.171.0 | 2026-11-30 |
| There `@design.md` in an `AGENTS.md`, the project's only instruction file, injected the whole notebook | codex-cli 0.171.0 | 2026-11-30 |
| Of a 50,000-character shell output about 40,100 reached PostToolUse and the model, head and tail around a truncation mark, no file path | codex-cli 0.171.0 | 2026-11-29 |

## Coverage

- Lookup: Codex lists a project and a user-level skill of one name; Phase 0 reads the project's by path.
- Enforced: the SessionStart injection and command skills' `allow_implicit_invocation: false` (`agents/openai.yaml`), under Adapter paths' trust.
- Limits: an untrusted project, a disabled hook or a host without hooks leaves `design.md` to Phase 0; unverified: the GUI, hook trust in another host and an interactive session's clock line.
- `keep` is an instruction the hook does not force.
