# Codex: start

## Read when

Read once per Codex session after the entry and before the first command step; it supplies the Codex paths, hook events and saved-output call the shared operations leave open, while the approval, parallel work and Git review implementations name the Codex tools of each operation.

## Mapping

| Concern | Implementation |
|---|---|
| Session start | The `AGENTS.md` chain (global, then the project root down to the working directory) is read once per run before any work; memories are injected when `memories.use_memories` is on. In a DDL project whose root has no `AGENTS.md` the SessionStart hook says so, and the gate's `status` and doctor name the missing file (`Instruction file: none for codex (AGENTS.md); …`). |
| Compaction | The conversation is summarized; the SessionStart hook (Notebook loading) runs again, injects the same and re-states a pending report's ID and file. |
| Notebook loading | The SessionStart hook in `.codex/hooks.json` (`session-start --runtime codex`, `additionalContextLimit: 0`) injects the notebook that the project's deciding instruction file names, in the form that the Notebook line of the project's `AGENTS.md`, Codex's own file, asks for (Notebook Implementation), the outline derived then or the whole notebook, as additional context at every SessionStart event (wiring: Approval Implementation); without that file or the line, the outline of that notebook, else of the nearest `design.md` at or above the working directory; all of it when the hook is enabled and trusted. |
| Adapter paths | `.codex/config.toml`, `.codex/agents/`, `.codex/hooks.json`, `.codex/hooks/` and the project `AGENTS.md`; `bin/install.sh` puts the same files under `$HOME/.codex/`, except `config.toml`, which is set by hand. Project-local configuration needs project trust, user-level hooks do not; review new or changed hooks in `/hooks` when the host asks. |
| Saved output | `python3 "$HOME/.codex/hooks/ddl_gate.py" keep [--run <N-id>] [--item <id>] [--language en|ja] -- <command>…`, or the project copy (Adapter paths). Options only before the first `--`; the command is argv without a shell: no pipe, redirect, `&&`, variable or glob; a refusal exits 2. The hook decides the call as it would the command alone: also while a decision is pending (Pending STOP). |
| Snapshot | `python3 "$HOME/.codex/hooks/ddl_gate.py" snapshot [--run <N-id>] [--item <id>] [--git-dir <dir> --work-tree <dir>]` (or `snapshot list`), or the project copy, from inside the project; unavailable while a decision is pending. |
| `+++DDL_PHASE` | Must. |
| `+++DDL_REPORT` | Must; the Stop hook records the marker, as `transcript_path` may be null (Approval Implementation). |

## Observed

| Fact | Version | Date |
|---|---|---|
| In `codex exec` design.md was injected at session start by the SessionStart hook and `transcript_path` was set | codex-cli 0.163.0 | 2026-10-18 |
| Under `codex exec` with a lowered automatic-compaction limit the conversation compacted twice within one turn, and SessionStart fired with source `compact` each time | codex-cli 0.171.0 | 2026-11-29 |
| In `codex exec` (`--dangerously-bypass-hook-trust`) the SessionStart hook injected the outline under `# design.md outline (injected by the DDL adapter; it stays in context)`: its first line, a scene heading and its last line were quoted, with no scene body in context | codex-cli 0.171.0 | 2026-11-30 |
| There the whole notebook was injected for the line `@design.md` of an `AGENTS.md` that was the project's only instruction file | codex-cli 0.171.0 | 2026-11-30 |
| Of a 50,000-character shell output about 40,100 reached PostToolUse and the model, head and tail around a truncation mark, with no file path | codex-cli 0.171.0 | 2026-11-29 |

## Coverage

- Lookup: Codex lists a project skill and a user-level skill of the same name both; Phase 0 reads the project copy by path.
- Enforced: the SessionStart injection above and `allow_implicit_invocation: false` in `agents/openai.yaml` of command skills, under the trust in Adapter paths.
- Limits: an untrusted project, a disabled hook or a host that does not run hooks leaves Phase 0 to read `design.md`; a notebook changed after the event shows at the next start or compaction; the GUI and hook trust in another host are unverified.
- `keep` is an instruction the hook does not force.
