# What the real hosts taught

Read the section for what you change before writing and testing.

Each entry: what happens → what to do. *Walked*: a model's small day in a disposable copy. *Observed*: a real conversation, probe or record. *Read*: documentation or source. Walks and probes: 2026-12-20 to 23, Claude Code 2.1.355, codex-cli 0.179.0, unless said; *12-25/26*: 2.1.358 Opus, 0.180.0 sol. [Model table](../model-table.md). Bracketed files (`hosts/<host>/`) hold the dated facts.

## Questions and answers

- **Codex**: a question leaves the screen when the turn ends (read; `approval.md`) → never end the turn after asking.
- **Codex**: while a Stop hook blocks, the question stays and an answer ends a `sleep` at once (probe) → walk the gate's own hold, unseen live.
- **both**: models took "OK", the next command or a remark as approval (walked) → let the gate say what a line answers; else it waits.
- **both**: a bare "Choose A, B or C", or the same Git question after a correction, cannot be decided (walked) → say what each option gives, what changed.
- **Claude**: the call right after an answer came before the gate recorded it: refused (walked 12-26) → record a new answer before judging calls on it.
- **Claude**: an idle timeout returns selected answers too (`approval.md`) → prove an answer from the prepared question and the submission.

## The sandbox and permissions

- **Codex**: `.git` is read-only, with no network: Git writes, fetch, push and `gh` ask to leave (walked; unanswered: `run.md`) → list them and who answers.
- **Codex**: the sandbox refuses `setpriority`, even `os.nice(0)` (probe) → go on without it.
- **Codex**: only PermissionRequest shows a call asking to leave; PreToolUse cannot allow (probe) → deny there, allow in PermissionRequest, test both.
- **Codex**: a mandate starts at the plan's answer: `$draft`'s earlier Git calls were rejected (walked) → check calls against what is granted then.
- **Codex**: writing the gate's user-level store asks once more (walked) → keep new state in `.ddl/`.

## Hooks and what reaches the gate

- **Codex**: new or changed hooks are skipped until trusted in `/hooks` → leave `hooks.json` alone, or tell users.
- **Codex**: hook text is cut at about 2,500 tokens (read) → to inject, set `additionalContextLimit: 0`. Tool names arrive flattened → match both.
- **both**: a worker's call carries the lead's `session_id` plus an `agent_id` (`parallel-work.md`) → test lead-only rights with one.
- **both**: a SessionStart hook sees its host's launch environment (probe 12-25) → mark a worker you start there.
- **Codex**: the app gives shells and hooks Git settings (`GIT_CONFIG_*`; observed 12-26) → an `unset` reaches no hook.
- **both**: scheduled prompts, other sessions' messages and `codex exec` turns look typed (`approval.md`) → tell them by the record's fields.
- **Codex**: a skill loads by its exact name, not by `$DDL` (probe 12-26) → the hook names the file.
- **Codex**: records hold words and commands as `item_completed` items → try a reader on real `~/.codex/sessions`.

## Shell calls models make

- **both** (Claude 2.1.358, Codex 0.180.0, walked 12-26): wrapped calls fail. For Cards run `mktemp`, then `gh issue list` alone to its literal path.
- **both**: a refusal giving the next call works (14 of 14), a list of forbidden forms does not (walked) → name the words to remove, then the call.
- **Claude**: Opus, Sonnet and Fable committed a draft from outside its work tree and asked a needless Git review (walked) → where place matters, refuse with `cd`, then the call.
- **Codex**: commands are recorded as `/bin/zsh -lc '…'`, a login shell that rebuilds `PATH` (walked) → unwrap it.

## Files, instructions and the start

- **Codex**: Sonata's nine gate calls never finished in a real sandbox; one sheet, `show` and `record` did (walked) → fold a sequence into one call.
- **Codex**: in Aria, models spoke of Git and Runs until its file listed what Aria lacks (walked) → say what a way lacks.
- **Codex**: after `$ddl`, terra built at once on "write it now", and the set-up's Git review failed (walked) → draft the first words; the first `show` takes the set-up in.
- **Claude**: the outline is missing at a first start and can lag at the next (`start.md`) → test start-up over two starts.
- **Claude**: the first reply after `/clear` and `/realize #<n>` came before the protocol was read (walked 12-25) → put what it must do in what the gate gives with the prompt.
- **Claude**: a role file's model, effort and `autoCompactWindow` hold in a child; `claude -p --agent <role>` takes only model and tools, loading every instruction file (`AGENTS.md` if `CLAUDE.md` is excluded; probe 12-25) → set `CLAUDE_CODE_EFFORT_LEVEL`, `CLAUDE_CODE_AUTO_COMPACT_WINDOW`, `--settings` `claudeMdExcludes` for both (hooks on).
- **Codex**: a role file's settings reach a child, not `codex exec` (probe 12-25, luna) → pass them as `-c`: 21,953 tokens to 14,051.

## Long work, waiting and waking

- **Codex**: no timer wakes a conversation (`turn.md`) → write "when you next speak", never a time.
- **Codex**: told to avoid waits over 60 s, terra ended its turn after three (observed). A hook naming one `sleep` and its length was obeyed, a vague one got empty replies (probe) → name the exact call.
- **Claude**: a scheduled prompt runs only when idle, after `/clear` in the new conversation (observed) → its command checks whose it is.
- **Claude**: a summary can come mid-turn, and a size set while the host ran never counted, even after `/clear` (walked 12-25; `start.md`) → expect it at the start's `autoCompactWindow` less 33,000; speak earlier.
- **Claude**: the summary opened with the gate's `PreCompact` points and kept the person's words (a narrow text lost them), but named the main work tree; the record shows no hook (walked 12-25) → see the ledger's `pre-compact` line; take the place from the handover.
- **Codex**: its summary takes no instruction and quoted nothing typed; the `compacted` entry holds typed messages whole (`replacement_history`, `retained_context.user_messages`; walked 12-25) → read them there.
- **Codex**: after each summary, several in a turn, SessionStart's output reached the model before its next request (walked 12-25; `start.md`) → hand over there; each text stands alone.
- **both**: long shell output is cut, on Claude a failing command's end too (`start.md`) → print the verdict briefly; use `keep`.

## What the models do with the wording

- **OpenAI models**: broke instructions, not rules the gate held (walked) → a rule whose breach ends the day goes in the gate; count the rest.
- **luna**: asked to save before making the Card until a refusal listed the steps; with no `claude` program, never typed the gate's `turn … review` → name the gate's call, not the program.
- **terra**: stopped after `gh pr ready` without a pitch → print the next step after the call.
- **astra**: silently rewrote agreed sentences → keep the before, after, dropped form.
- **Claude**: a pitch's body opened with the sentence and its question, as written, with the branch (walked, 2.1.358) → write the question's first line too.
- **both**: the gate cut a sentence at a quoted stop and refused the whole (walked) → take what readers call a sentence.
- **Haiku**: left `test` and `check` out of its mandate: every check was refused → compare the two as it is prepared.

## Testing

- **both**: simulation leaves hook trust, dispatch and question display untested → run the changed step on both.
- **both**: stand-ins hid faults: a writable `.git`, that Codex could not commit; a Mac, Windows line endings. A forgetful `gh`, a folder as `origin` and an unannounced `codex` misled models → real sandbox, GitHub's URL, named stand-ins.
- **Codex**: walks skip hook trust and subagents → they show neither.
- **Codex**: `codex sandbox -P <profile> -C <dir> -- <command>` runs a call without a model → try a step's calls first.
- **Codex**: with only a key in the environment it uses the ChatGPT sign-in: 401 → pass the provider by `-c`.
- **Codex**: under `codex exec` a model that asked sleeps until killed; resuming fires SessionStart, retiring the question → end the step at the question; hide that event from the gate.
- **Claude**: a `stream-json` line without `origin: {"kind": "human"}` is not a person's: `/draft` grants nothing → set it.
- **both**: many failures were the driver's (a question unanswered) → read the record first.
- **both**: a word check failed a good page, a limit cut a moving day → count words; a model judges stalls.

## Adding to this

After a walk (`tools/walk_hosts.py`), add or correct its entry: host, version, date, how known, what to do. Replace, not append; remove what was disproved. Plain host facts go in its Observed table. Under 9,000 bytes; no private names or Card numbers.
