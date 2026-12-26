# Claude: start

## Read when

Read once per Claude session, after the entry and before the first command step, for the Claude paths, hook events and the saved-output call; the tool names are in the approval, parallel work and Git review implementations.

## Mapping

| Concern | Implementation |
|---|---|
| Session start | In context already, never to be read again: the user and project `CLAUDE.md` (or `.claude/CLAUDE.md`) and the automatic memory file; nested `CLAUDE.md` files and path-scoped rules load on demand. In a DDL project whose root has no instruction file of Claude's the SessionStart hook says so, and the gate's `status` and doctor name the missing file (`Instruction file: none for claude (CLAUDE.md, .claude/CLAUDE.md); …`). At a start, `/clear` and a compaction it gives the template's opening where no instruction file Claude loads has it. |
| Compaction | Where the project's settings set DDL's `autoCompactWindow` for the lead's model, the gate tells what the summary keeps, the person's sentences verbatim first, then hands over. `CLAUDE.md`, the memory file and the outline's import reload; SessionStart re-states a pending report's ID and file. |
| Notebook loading | The Notebook line (Notebook Implementation) is an import: Claude loads the file it names with the guidance at start and after compaction, the gate's outline file for `@../.ddl/outline/design.md` in `.claude/CLAUDE.md` (`@.ddl/outline/design.md` from a root `CLAUDE.md`; another notebook file: its path in place of `design.md`); subagents get it unless their definition sets `omitClaudeMd`. Claude takes the first such line in the files it loads, else nothing loads. The SessionStart hook injects no notebook; its line says when it wrote the file at this start or keeps none. |
| Adapter paths | `.claude/settings.json` (hooks, `env`, `attribution`), `.claude/agents/explorer.md` and `worker.md`, `.claude/hooks/ddl_gate.py`, the import line in `.claude/CLAUDE.md`; `bin/install.sh` mirrors them under `$HOME/.claude/`. In the project alone: the outline file in `.ddl/outline/`. |
| Saved output | `python3 "$HOME/.claude/hooks/ddl_gate.py" keep [--run <N-id>] [--item <id>] [--language en|ja] [--cwd <dir>] -- <command>…`, or the project copy (Adapter paths); `validate [V<n>…] [--all] [--on <machine>]` takes them too. Options only before the first `--` (`--cwd`: run in `<dir>`); the command is argv without a shell: no pipe, redirect, `&&`, variable or glob; a refusal exits 2. The hook decides the call as it would the command alone: also while a decision is pending (Pending STOP). |
| Snapshot | `python3 "$HOME/.claude/hooks/ddl_gate.py" snapshot [--run <N-id>] [--item <id>] [--git-dir <dir> --work-tree <dir>]` (or `snapshot list`), or the project copy, from inside the project; unavailable while a decision is pending. |
| Clock | `python3 "$HOME/.claude/hooks/ddl_gate.py" clock [<UTC stamp> \| --at <HH:MM \| morning \| +<n>m \| +<n>h>]`, or the project copy; the line comes as `additionalContext` at SessionStart and UserPromptSubmit, and at PreToolUse or a Bash call's PostToolUse an hour after the last. A cron or `/loop` schedule takes the machine time `--at` prints; the morning wake (Turn) is a `CronCreate` prompt at the one `clock --at morning` prints, 2 min past the morning as it may fire 90 s early, its notice a `PushNotification` where offered (Observed). |
| Gate calls | Alone, in literal words: the path above or a written-out one, never `~`, nothing before or after (`keep --cwd <dir>`, not `cd <dir> &&`). Its files change by Edit or by Python that only changes files (a here-document, or a `.py` written and run in one call): no gate module, no program; its ledger and state by its subcommands (a command naming them only reads). Writes name literal paths. `gh`: literal words, `--repo <owner/repo>`, a loop only to view. |
| `+++DDL_PHASE` | Should, above all in a long session. |
| `+++DDL_REPORT` | Must; the Stop hook records it (Approval Implementation). |

## Observed

| Fact | Version | Date |
|---|---|---|
| Summary at 369,338 tokens, `autoCompactWindow` 400,000 (default): mid-turn, same session | Claude Code 2.1.358 | 2026-12-25 |
| An `@` import of a missing file was skipped silently | Claude Code 2.1.302 | 2026-10-18 |
| A `claude -p` session quoted the head line, the tail line and line 1,100 of a 61,640 B file without a tool: the `@../.ddl/outline/design.md` import loaded it whole from an ignored dot-directory, unasked | Claude Code 2.1.332 | 2026-11-29 |
| That head line was the one a project SessionStart hook replaced in that run: the import was read before the hook's rewrite | Claude Code 2.1.332 | 2026-11-29 |
| A first `claude -p` start, no outline file yet: no outline in context; the hook's one line named the file it wrote (46,128 B). The second start: the import loaded the outline (first line, a scene heading and last line quoted; no scene body); no hook text | Claude Code 2.1.332 | 2026-11-30 |
| A protocol file named `claude.md` beside the implementations was injected as a nested `CLAUDE.md` when a neighbouring file was read (case-insensitive filesystem) | Claude Code 2.1.316 | 2026-11-02 |
| Invoking `ddl-protocol` by name through the `Skill` tool in a `-p` session loaded the user-level copy although the project had its own; only reading its path reached that | Claude Code 2.1.316 | 2026-11-02 |
| Shell output of 50,000 characters: on exit 1 the model got 10,040 (lines 1–50 and 251–300 around a truncation mark, the last 200 nowhere; no file, no PostToolUse); on exit 0, a 2 KB preview and a saved file's path | Claude Code 2.1.332 | 2026-11-29 |
| `CronCreate` and `PushNotification` were offered, in the deferred tool list | Claude Code 2.1.352 | 2026-12-20 |
| One-shot `CronCreate` prompts booked at 7:00 fired at 06:59:54, 06:59:31 and 06:59:16 (December 22, 24, 25) | Claude Code 2.1.352, 2.1.357 | 2026-12-25 |

## Coverage

- Enforced: the import line, the SessionStart re-statement and `disable-model-invocation: true` in command skill frontmatter, under trusted project or user-level settings.
- Outline: the import loads it before the hook's rewrite (Observed), so it is stale until the next start or compaction when the notebook changes outside a session and absent at a first start; at a start the hook's line names the file to read. A Card's work tree has one only for a conversation started in it; else see `git diff main -- design.md` there. Unverified: the import's re-read after compaction.
- Lookup: the `Skill` tool resolves a skill name to the user-level copy; Phase 0 reads the project copy by path (Observed).
- Naming: never name a protocol file `claude.md` or `CLAUDE.md`; it would load as a nested instruction file (Observed).
- `keep` is an instruction the hook does not force.
- Unverified live: the clock line on a scheduled wake; the morning `PushNotification`.
