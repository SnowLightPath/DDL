# What the real hosts taught

Read the section you change before writing.

Each entry: what happens → what to do. *Walked*: a model's day in a disposable copy. *Observed*: a conversation, probe or record. *Read*: documentation or source. Walks and probes: 2026-12-20 to 23, Claude Code 2.1.355, codex-cli 0.179.0, unless said; *12-25/26*: 2.1.358 Opus, 0.180.0 sol. [Model table](../model-table.md). Bracketed files (`hosts/<host>/`) hold the dated facts.

## Questions and answers

- **Codex**: a question leaves the screen when the turn ends (read; `approval.md`) → never end the turn after asking.
- **Codex**: while a Stop hook blocks, the question stays and an answer ends a `sleep` at once (probe) → walk the gate's own hold.
- **both**: models took "OK", the next command or a remark as approval (walked) → let the gate say what a line answers; else it waits.
- **both**: a bare "Choose A, B or C", or the same Git question after a correction, cannot be decided (walked) → say what each gives, what changed.
- **Claude**: the call after an answer came before the gate recorded it: refused (walked) → record a new answer before judging calls on it.
- **Claude**: an idle timeout returns selected answers too (`approval.md`) → prove an answer from question and submission.

## The sandbox and permissions

- **Codex**: `.git` is read-only: Git writes ask to leave (walked; unanswered: `run.md`) → list them.
- **both**: the sandbox refuses `os.nice(0)`; its `$TMPDIR` is not the hook's (used) → share files by the gate's store.
- **Claude**: `.git/worktrees/` is closed but for `EnterWorktree`'s (used) → the door commits.
- **Codex**: only PermissionRequest shows a call asking to leave; PreToolUse allows only with a new command (probe) → deny there, allow in PermissionRequest, test both.
- **Codex**: a mandate starts at the plan's answer: `$draft`'s earlier Git calls were rejected (walked) → check calls against that.
- **Codex**: with files denied, an approved call outside reads none and has no network; a program inside reads other processes' environment (probe) → let a hook's process sign in; pass no key by variable.
- **Codex**: a denied pattern below home stops renaming folders there; `network.enabled` without `features.network_proxy` opens every address (probe) → literal paths; set both.
- **Claude**: `|`, `$(…)`, `>`, `&&` keep an excluded command in; an `allowWrite` pattern opens nothing; pip, uv cannot ask macOS for trust (probe) → literal paths; a CA file.
- **Claude**: new settings reach running conversations; `additionalDirectories` are writable (probe).

## Hooks and what reaches the gate

- **Codex**: new or changed hooks are skipped until trusted in `/hooks` → leave `hooks.json` alone, or tell users.
- **Codex**: hook text is cut at about 2,500 tokens (read) → set `additionalContextLimit: 0`. Tool names arrive flattened → match both.
- **both**: a worker's call carries the lead's `session_id` plus an `agent_id` (`parallel-work.md`) → test lead-only rights with one.
- **both**: a SessionStart hook sees its host's launch environment (probe 12-25) → mark a worker you start there.
- **Codex**: the app gives shells and hooks Git settings (`GIT_CONFIG_*`; observed 12-26) → an `unset` reaches no hook.
- **both**: scheduled prompts, other sessions' messages and `codex exec` turns look typed (`approval.md`) → tell them by the record's fields.
- **Codex**: a skill loads by its exact name, not by `$DDL` (probe) → the hook names the file.
- **Codex**: records hold words and commands as `item_completed` items → try readers on real `~/.codex/sessions`.

## Shell calls models make

- **both**: models wrap gate calls: `cd … &&` or `NAME=1` before, `; echo "rc=$?"` or `2>&1 | tail` after, the path in a variable (walked) → test each form.
- **both**: a refusal giving the next call works, a list of forms does not (walked) → name what to remove, then the call.
- **Claude**: models committed a draft from outside its work tree (walked) → where place matters, refuse with `cd`, then the call.
- **Codex**: commands are recorded as `/bin/zsh -lc '…'`, a login shell that rebuilds `PATH` (walked) → unwrap it.

## Files, instructions and the start

- **Codex**: Sonata's nine gate calls never finished in a real sandbox; one sheet, `show` and `record` did (walked) → fold a sequence into one call.
- **Codex**: after `$ddl`, terra built at once on "write it now", and the set-up's Git review failed (walked) → draft the first words; the first `show` takes the set-up in.
- **Claude**: the outline is missing at a first start, late at the next (`start.md`) → test two starts.
- **Claude**: the first reply after `/clear` and `/realize #<n>` came before the protocol was read (walked 12-25) → put what it must do in the gate's text with the prompt.
- **Claude**: a role file's model, effort and `autoCompactWindow` hold in a child; `claude -p --agent <role>` takes only model and tools, loading every instruction file (`AGENTS.md` if `CLAUDE.md` is excluded; probe 12-25) → set `CLAUDE_CODE_EFFORT_LEVEL`, `CLAUDE_CODE_AUTO_COMPACT_WINDOW`, `--settings` `claudeMdExcludes` for both (hooks on).
- **Codex**: a role file's settings reach a child, not `codex exec` (probe 12-25, luna) → pass them as `-c`: 21,953 tokens to 14,051.

## Long work, waiting and waking

- **Codex**: only the app's `automation_update` wakes an ended turn, no approval asked; hooks there are unseen → `wake` checks each time.
- **Codex**: a hook naming one `sleep` and its length was obeyed, a vague one got empty replies (probe) → name the call.
- **Claude**: Stop names `background_tasks`, `session_crons` (probe 12-28).
- **Claude**: a scheduled prompt runs only when idle, after `/clear` in the new conversation → its command checks whose it is.
- **Claude**: a summary can come mid-turn, and a size set while the host ran never counted, even after `/clear` (walked 12-25; `start.md`) → expect it at the start's `autoCompactWindow` less 33,000; speak earlier.
- **Claude**: the summary opened with the gate's `PreCompact` points and kept the person's words (a narrow text lost them), but named the main work tree → take the place from the handover.
- **Codex**: its summary takes no instruction and quoted nothing typed; the `compacted` entry holds typed messages whole (`replacement_history`, `retained_context.user_messages`) → read them there.
- **Codex**: after each summary, several in a turn, SessionStart's output reached the model before its next request (walked 12-25; `start.md`) → hand over there; each text stands alone.
- **both**: long shell output is cut, on Claude a failing command's end too (`start.md`) → print the verdict briefly; use `keep`.

## What the models do with the wording

- **OpenAI models**: broke instructions, not rules the gate held (walked) → a rule whose breach ends the day goes in the gate; count the rest.
- **luna**: asked to save before making the Card until a refusal listed the steps; with no `claude` program, never typed the gate's `turn … review` → name the gate's call, not the program.
- **terra**: stopped after `gh pr ready` without a pitch → print the next step after it.
- **astra**: silently rewrote agreed sentences → keep the before, after, dropped form.
- **Claude**: a pitch's body opened with the sentence and its question, as written (walked) → write the question's first line too.
- **both**: the gate cut a sentence at a quoted stop and refused the whole (walked) → take what readers call a sentence.
- **Haiku**: left `test` and `check` out of its mandate: every check was refused → compare the two as it is prepared.

## Testing

- **both**: walk dispatch and questions on both hosts. Matching stamps hid different key handlers (observed 12-26) → compare each copy.
- **both**: use a real sandbox, Mac line endings and GitHub URL. Name stand-ins. Check Git permissions and what `gh` remembers.
- **Codex**: walks skip hook trust and subagents, and hold no installed gate or `~/.cache/ddl` (walked 12-27) → put public lists there by `--setup`.
- **Codex**: try `codex sandbox -P <profile> -C <dir> -- <command>` without a model first.
- **Codex**: a key alone uses ChatGPT sign-in (401) → set the provider with `-c`.
- **Codex**: `codex exec` sleeps on questions. Resume fires SessionStart, retiring them → end the step there and hide that event.
- **Claude**: `/draft` needs a human `stream-json` line → set `origin: {"kind": "human"}`.
- **both**: check the record for driver faults. Word checks and strict readers reject good results → ask what the person loses.
- **Claude**: read the walk's expected words in `ps` (12-27) → keep them off its line.

## Adding to this

After a walk (`tools/walk_hosts.py`), correct or add its entry: host, version, date, how known, what to do. Remove what was disproved. Plain host facts: its Observed table. Under 9,000 bytes; no private names or Card numbers.
