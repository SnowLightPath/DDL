# What the real hosts taught

How Claude Code, Codex and their models behaved while DDL was built and tested. Read the section for what you change before you write, and again before you test. A new finding goes in as [Adding to this](#adding-to-this) says.

Each entry says what happens → what to do. *Walked*: a model's small day in a disposable copy (2026-12-20 to 23, Claude Code 2.1.355, codex-cli 0.179.0, unless said). *Observed*: a real conversation, probe or record. *Read*: documentation or source only. Results per model: [model table](../model-table.md). A file in brackets is that host's, under `hosts/`: its Observed and Coverage sections hold the dated facts.

## Questions and answers

- **Codex**: a question leaves the screen when the turn ends, by design (read, 0.179.0; `approval.md`) → never end the turn after asking.
- **Codex**: while a Stop hook blocks, the question stays and an answer ends the model's `sleep` at once (probe, 0.179.0, 2026-12-22) → the gate's own hold is unseen live: walk it when you touch it.
- **both**: models took a typed "OK", the next command or another remark as approval (walked: terra, astra); a typed "merge" records nothing (walked: luna) → accept only the submitted choice; say the question still waits.
- **both**: "Choose A, B or C" alone, or the same Git question after a correction, cannot be decided (walked: astra, terra) → each option says what it gives; a repeated question says what changed.
- **Claude**: an idle timeout returns selected answers too (`approval.md`) → prove an answer from the prepared question and the submission.

## The sandbox and permissions

- **Codex**: `.git` is read-only and there is no network, so every Git write, fetch, push and `gh` call asks to leave the sandbox (walked) → list these calls for your step and who answers each; unanswered, the CLI asks the person and `codex exec` rejects.
- **Codex**: only PermissionRequest shows that a call asks to leave (`sandbox_permissions: require_escalated`), and PreToolUse cannot allow (probe, 0.179.0) → deny in PreToolUse, allow in PermissionRequest, test both.
- **Codex**: a mandate starts at the plan's answer, so `$draft`'s earlier Git calls were rejected (walked: astra) → check every call against what is granted at that moment.
- **Codex**: the gate's user-level store is outside the sandbox, so a subcommand that writes there asks once more, as `watch` did (walked, 0.180.0) → keep new state in the project's `.ddl/`, or add it to the sandbox rule.

## Hooks and what reaches the gate

- **Codex**: new or changed hooks are skipped until trusted in `/hooks`. This explains why `flow.md` and `turn.md` disagree on hooks under `codex exec` → leave `hooks.json` alone, or tell users to trust it again.
- **Codex**: hook text is cut at about 2,500 tokens by default (read) → set `additionalContextLimit: 0` on a hook that injects.
- **Codex**: tool names arrive flattened, as `clocksleep` (`approval.md`) → match both names.
- **both**: a worker's call carries the lead's `session_id` plus an `agent_id` (`parallel-work.md`) → test lead-only rights with one.
- **both**: scheduled prompts, other sessions' messages and `codex exec` turns look typed (`approval.md`) → tell them apart by the record's fields.
- **Codex**: records since at least 0.171 hold words and commands as `item_completed` items (`UserMessage`, `CommandExecution`). Watch and its fixtures used an older form, so it saw nothing (observed, 2026-12-23) → run a record reader on real files in `~/.codex/sessions`.

## Shell calls models make

- **both**: models wrap gate calls: `cd … &&` before, `; echo "rc=$?"` or `2>&1 | tail` after, the path in a variable, `NAME=1` in front (walked: Haiku most; Fable, Opus, terra) → test a new call in each form.
- **both**: a refusal that gives the next call works: all 14 of one round were recovered in one or two tries. A list of forbidden forms does not: Haiku resent the same `echo` (walked) → name the exact words to remove, then the call to type.
- **Claude**: Opus, Sonnet and Fable committed a draft from outside its work tree and asked a needless Git review (walked) → where the place matters, the refusal gives `cd`, then the call.
- **Codex**: commands are recorded as `/bin/zsh -lc '…'`, a login shell that rebuilds `PATH` (walked) → unwrap when reading; put stand-ins first there too.
- **Claude**: when a merge removed the work tree a shell stood in, its next command failed (observed) → keep a folder a conversation is in.

## Files, instructions and the start

- **Codex**: Sonata took nine gate calls, seven in exact form, and never finished in a real sandbox; one sheet and two calls (`show`, `record`) did (walked) → fold a sequence into one gate call.
- **Codex**: in Aria, models told the person about Git and Runs until its file listed what Aria lacks (walked) → say what a way lacks.
- **Claude**: the outline is missing at a first start and can lag at the next (`start.md`) → test a start-up change over two starts.

## Long work, waiting and waking

- **Codex**: no timer wakes a conversation (`turn.md`) → write "when you next speak", never a time; give timed work to Claude.
- **Codex**: its own instructions discourage waits over 60 seconds, and terra ended its turn after three (observed). A hook's reason naming one `sleep` call and its length was obeyed three times of three; a vague one brought empty replies (probe) → name the exact call.
- **Claude**: a scheduled prompt runs only when idle, and after `/clear` lands in the new conversation (observed, 2026-12-21) → such a command checks whose it is.
- **both**: long shell output is cut, and on Claude a failing command loses its end (`start.md`) → print the verdict briefly; use `keep`.

## What the models do with the wording

- **OpenAI models**: early walks broke at rules that were only instructions, not where the gate stopped them (walked) → a rule whose breach ends the day goes in the gate; only count the rest (sol's small checks outside `keep`).
- **luna**: asked to save before making the Card; a refusal listing the steps fixed it. It looked for the `claude` program, found none and called the review impossible, never typing the gate's `turn … review` → name the gate's call, not the program under it. In Aria its page contradicted a sentence → check each sentence.
- **terra**: stopped after `gh pr ready` without a pitch → print the next step after the call.
- **astra**: silently rewrote agreed sentences → keep the before, after, dropped form.
- **Haiku**: left `test` and `check` out of its mandate, so every check was refused → compare a mandate with the planned checks as it is prepared. In Aria it offered a sample already on the page → samples differ from what stands.

## Testing

- **both**: a simulated call proves the gate's decision on a payload you wrote, not that the host sends it, trusts the hook or shows the question → run the changed step on both hosts.
- **both**: stand-ins hid faults: a writable `.git` hid that Codex could not commit; a `gh` that forgot edits sent models investigating; a Mac hid Windows line endings → use the real sandbox; let `gh` remember.
- **Codex**: walks bypass hook trust and run without subagents → they show nothing about either.
- **Codex**: `codex sandbox -P <profile> -C <dir> -- /bin/zsh -lc '<command>'` runs a call without a model → try every call of a step before paying.
- **Codex**: with only a key in the environment it uses the ChatGPT sign-in and fails (401) → pass the provider as `-c` settings.
- **Codex**: under `codex exec` a model that asked sleeps until killed → end the step at the question. Resuming with the answer fires SessionStart, which retires the question → keep that event from the gate.
- **Claude**: a `stream-json` line without `origin: {"kind": "human"}` is not a person's, so `/draft` grants nothing → set it.
- **both**: many failures were the driver's: a waiting question not answered, the wrong branch, Card or work tree read → read the record before blaming the model.
- **both**: a word check failed a good page ("Frontier" without "Pareto"), and a time limit cut a day that was moving → only count words; let a model judge a stall.
- **both**: a strict reader finds a fault in every day → use one per host, and fail only what both fail.
- **both**: a walked model's `open` crashed the person's browser → record `open` instead.

## Adding to this

When a change was confirmed on real hosts (`tools/walk_hosts.py` writes `.ddl/walks/<date>-<name>/<host>/walk.md`), add or correct the entry it teaches: host, version, date, how it is known, what to do. Replace rather than append, and remove an entry a later version made untrue. A plain host fact goes in that host's Observed table; here goes what a builder must do about it. Where sources disagree, the newer real observation wins. Keep the file under 9,000 bytes, without private names or Card numbers.
