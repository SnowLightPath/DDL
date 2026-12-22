# DDL maintainer reference

For everyday use, see the [project README](../../README.md) or the [Codex](../../hosts/codex/README.md) and [Claude](../../hosts/claude/README.md) guides.

## Installation reference

The installer runs the [generator](../../tools/build.py) first, then symlinks the twelve skills (eleven commands and `ddl-protocol`), the `explorer` and `worker` agents and the gate hook from `dist/` into each selected host's home, and merges the adapter's settings fragment. With no host flag it selects the host homes that exist; if neither does, pass `--claude` or `--codex`.

The two Codex agent definitions are the exception: Codex does not follow links to an agent definition, so the installer writes `~/.codex/agents/explorer.toml` and `worker.toml` as regular files: one marker comment line (DDL's installed copy, overwritten by the next install), then the bytes of the file in `dist/`. A copy is written where nothing is, over a link (its target named and left alone) or over a file beginning with the marker line; anything else is not OK and is kept. The installer removes and names a Codex push rule link an older install left in `~/.codex/rules/`.

| Host | Merged file | DDL settings |
|---|---|---|
| Claude | `~/.claude/settings.json` | Gate hooks; spawn depth 1 and attribution off, global for every project |
| Codex | `~/.codex/hooks.json` | Gate hooks, PermissionRequest among them |

Existing settings stay; the first change keeps a `.ddl-backup` beside the file. The installer does not write Codex `config.toml`; to match SWARM's `max: 5`, set `[agents] max_concurrent_threads_per_session = 5` yourself (doctor reports a missing cap as optional).

Install, doctor and uninstall take `--claude`, `--codex` and `--dry-run`; doctor also accepts `--strict` ([Validation](#validation)). Uninstall removes DDL's links, the agent copies (when what follows the marker equals the tracked definition under `hosts/codex/agents/`; a differing marked file is left and named) and the merged fragment. It leaves unrelated settings, the gate's mandate store (named if non-empty, removed if empty) and a project's `.ddl/` ledger. Hooks need Python 3.11+ (install writes its path; an older one runs a newer), else fail open; the protocol still applies as instructions.

### Updating a linked installation

Pull in the DDL clone, then rerun the installer: it rebuilds `dist/`, rewrites the two copied agent definitions when they differ and refreshes the merged settings.

```bash
bash DDL/bin/install.sh
bash DDL/bin/doctor.sh
```

For a project-contained layout, `bash DDL/bin/install.sh --project your-project` (optional host flag) builds, then copies `dist/claude/.claude/` into the project's `.claude/` or `dist/codex/` into the project's root, keeping an existing instruction file and, once, a `.ddl-backup` of each file it replaces. Repeat it to update. Codex requires project and hook trust.

## Source files and generated files

Never edit `dist/` by hand. The [generator](../../tools/build.py) rebuilds both untracked layouts from the sources below. Hooks never import the subcommands in `tools/ddl_run.py`.

| Source | Generated into `dist/` |
|---|---|
| `skills/<name>/SKILL.md` (eleven commands) | `dist/claude/.claude/skills/<name>/SKILL.md` byte for byte; `dist/codex/.agents/skills/<name>/SKILL.md` with `/name` as `$name`, plus `agents/openai.yaml` (no implicit invocation) |
| `protocol/SKILL.md` and `protocol/<operation>.md` (nine operations) | `skills/ddl-protocol/` in each host's layout, with `{host}` and `{Host}` rendered |
| `hosts/<host>/{start,approval,parallel-work,git-review,run,flow,turn}.md` | Folded into that host's protocol only: `start.md` becomes the entry's `## Host` section, the other six the `## Implementation` section (Mapping, Observed, Coverage) of the operation of the same name |
| `hosts/claude/guidance.md`, `settings.json`, `agents/` | `dist/claude/.claude/CLAUDE.md`, `settings.json`, `agents/` |
| `hosts/codex/guidance.md`, `hooks.json`, `config.toml`, `agents/` | `dist/codex/AGENTS.md` and `dist/codex/.codex/` |
| The same `guidance.md`; the generated entry, `approval.md`, `notebook.md` | Beside the ddl skill: `guidance.md` byte for byte (what `/ddl` writes) and Aria's copy `aria/{protocol,approval,notebook}.md`, whole parts adding no sentence |
| the gate's three files, `tools/field_notes.json` | Side by side in `claude/.claude/hooks/` and `codex/.codex/hooks/`, with `VERSION` (the commit built, `unknown` outside Git, named in the ledger and by `context --observe`) and `RELEASE` (the newest `v<n>` tag, no file without one); `--check` only needs those two to exist |

Installed protocols omit `hosts/`. Reading map links target `#implementation` or `#host`. Keep `claude.md` out of `hosts/`. On case-insensitive systems Claude loads it as nested instructions, so the generator renames `guidance.md` at build time. This repo's `.claude/settings.json` excludes `dist/claude/.claude/CLAUDE.md` from loading. That file, the repo's instructions and its notebook stay private.

The [protocol](../../protocol/SKILL.md) links all nine operations. Each has Read when, Syntax, Operands, Operation, Formats, Example, Exceptions and Implementation. Only host implementations name tools. They refer to operations without links and have Read when, Mapping, Observed (Fact, Version, Date) and Coverage. Notebook and Command authoring need only `start.md`.

### Project overrides and session context

A project's own command skill overrides the installed command; `commands/<name>.md` can add project facts such as target paths, protected terms and validation commands. Commands use the project's protocol copy if present, else the user-level copy under `~/.claude/skills/` or `~/.codex/skills/`; links inside the protocol resolve relative to the selected copy.

A session starts with the notebook's outline, not all of it. The gate derives it mechanically (see the Outline of [Notebook](../../protocol/notebook.md) and `ddl_gate_core.py`): a first line with the notebook's name, the first 12 hex characters of its SHA-256 and its bytes; Intent, Direction, Acceptance Gates and Turn whole; each Experience scene's heading, opening paragraphs and item heading sentences; every Binding Decision line as it stands (never dropped or shortened); other sections as headings with first sentences; one list item per Validation check. Headings carry the notebook's line numbers, and before work that touches a section the agent reads its body at those lines. A notebook with no such shape loads whole.

The gate keeps the outline at `.ddl/outline/<notebook path>` in the main work tree, rewriting it at a session start, a prompt and a stop on both hosts when it is missing or differs, replacing it in one step through no symbolic link, and removing it when the named notebook is gone. A notebook outside the work tree, or in a linked one other than a Card's (`.ddl/trees/`), gets no file. The line under `## Notebook` of an instruction file, `@<path>` alone on a line, selects the form: a path under `.ddl/outline/` asks for the outline, a line naming the notebook loads it whole (the way back when the outline missed something). Codex reads the line from `AGENTS.md`; Claude from `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md`, and from `AGENTS.md` only where the directory holds none of them. Without a line the default holds: the outline on Codex, nothing on Claude (Aria's file imports `@../design.md`).

On Claude the line is an import and the SessionStart hook injects nothing of its own; it adds one line when a start wrote the outline file (`DDL: the notebook outline <file> was written…`), or a line saying no outline is kept here and why. In Claude Code 2.1.332 (2026-11-29, 2026-11-30) the import loaded the outline from the ignored `.ddl/` without a question and before the hook's rewrite, so a project's first start has none in context and an outside edit lags until the next start; the re-read after a compaction is unverified. Codex's trusted SessionStart hook injects the outline (or the whole notebook for `@design.md`) at every SessionStart, compaction included (seen with codex-cli 0.171.0, same dates); without `AGENTS.md` or the line, the outline of the notebook the deciding instruction file names, else the nearest `design.md`. With an untrusted project, no hooks or an Aria folder, Phase 0 reads `design.md`.

Neither host loads `design-history.md` at start. The hook records the transcript path in the ledger's `session-start` event, used by `context --session` and `context --run`. Workers: [Parallel work](../../protocol/parallel-work.md), each host's `parallel-work.md`. The Claude agent definitions name each role's tools in a `tools` list that holds no tool that starts or messages an agent; the Codex role files keep the contract in their text, since no key was found that narrows a role's tools. Section ownership, retirement and the marks commands write are defined in [Notebook](../../protocol/notebook.md).

## Protocol summaries

- [Batch approval](../../protocol/approval.md) covers the displayed set in one report file and one five-line native question.
- [Close](../../protocol/close.md) runs reflect, docs, language pairs and validation for `/realize` and `/commit`, then one Git review or, with private `## GitHub`, a pull request and build pitch.
- [Turn](../../protocol/turn.md) covers the loop under `## Turn` and every conversation's morning brief.
- [Run](../../protocol/run.md) covers mandates, items, members and counts. [Flow](../../protocol/flow.md) covers the runner, `restore`, `measure`, `remote`, `service`, mail and `confirm`.

## Model table

Only DDL's Watch builds the [model table](../model-table.md); other projects use its published results. For the OpenAI API, use the Keyless project `plan` and `show` read from the resource list.

1. Run `python3 tools/ddl_gate.py table plan [--limit <tokens>] [--weekly <tokens>]`. Ask once to approve its pairs, token and time estimates, limits and schedule.
2. Once approved, run `python3 tools/ddl_gate.py table walk --limit <tokens> --weekly <tokens> --keyless <project> [--step-minutes 20]`. Start at the middle effort; go down on a pass, up on a failure. Try at most three efforts per model. `--as aria|sonata|symphony` walks that way's floor, then a control, once a DDL version; `--pairs <model>:<effort>,…` only those.
3. Each week, check for new host models, efforts and OpenAI API models. Test only new pairs. `--fill` on `plan` and `walk` tries the remaining efforts; past the weekly limit, open a Card and ask in the morning brief. Keep removed models' last dated results on Cards.
4. Note model failures in the table. For DDL failures, open one Card per cause across models. After its fix ships, retest only the pairs it failed and each model's lowest passing pair.
5. `python3 tools/ddl_gate.py table publish` writes `docs/benchmarks/results-page/` (`results.json`, `README.md`, `README.ja.md`, `runs/`) and `docs/model-table.md` from the walked pairs.

## Runtime boundaries

Host hooks inspect dispatched tool calls. A report stays pending (a prepared report or Git review in the record, a question with its ID, or line-initial `+++DDL_REPORT`) until a human answer, typed message or approved plan. Non-human input keeps the wait and question open; the ledger's `prompt` line names the rule. Claude excludes other-session or agent prompts (`<cross-session-message`, `<agent-message`, `<teammate-message`), worker notifications and scheduled prompts. Codex excludes child-agent prompts (`agent_id`) and turns started by `codex exec` or `resume`, identified from that turn's `task_started` row (`turn_attribution.turn_trigger` `exec`, by turn ID alone). If uncertain, input remains human; a reply envelope in such a turn never answers.

While waiting, only exact known read tools, report preparation, the prepared question, input-free polling (Codex `sleep` with only whole-number `duration_ms` from 1 to 43,200,000) and bounded literal shell reads pass. Because codex-cli 0.171.0 flattened namespaced tools ([observed](../../hosts/codex/approval.md#observed)), the gate matches `sleep`, `wait_agent` and `list_agents` under both names (`clocksleep`, …), holding other namespaced tools. It denies unknown tools, worker follow-ups, scripts, unsupported shell forms and questions that lack the pending ID or differ from the prepared question. After a resume or compaction, the gate rejects earlier preparations even if the question and ID still match.

Child calls use the parent's pending decision. Claude names the parent's record in the payload. Codex finds it by `session_id` from the child's forked record. A Codex child cannot create a mandate. The gate reads no thinking blocks or reasoning items.

This static guardrail is not complete STOP enforcement or a sandbox. Runtime paths, async transcript timing and unexpected errors limit it; general STOP errors fail open with a warning. Invocation or receipt alone does not clear pending state, and summaries, worker notices and other agents' messages do not approve work. See [Approval](../../protocol/approval.md) and [Native question observations](#native-question-observations).

### Project detection

The hook acts only in a DDL project: its instruction file (`CLAUDE.md`, `.claude/CLAUDE.md` or `AGENTS.md`, searched from the working directory up to the repository root or `$HOME`) contains the line `→ DDL-PROTOCOL`; `design.md` is not the criterion. Elsewhere every hook event returns at once (no STOP state, Git review or outline; `git commit` and `git push` run as usual). The decision is cached per session and recomputed at each prompt and start; the non-DDL path targets 30 ms or less.

One line says what a project runs as: `→ DDL-SONATA` or `→ DDL-SYMPHONY` in the file with the marker, and Symphony when it has neither. An Aria folder's file has `→ DDL-ARIA` and no marker, which ends the search whatever a parent holds: the gate says and writes nothing there (no ledger, no outline).

`python3 ddl_gate.py status` and `bin/doctor.sh` print whether the directory is a DDL project and which file and line decided, then a line per recorded mandate, `Runs as: Sonata` (or Symphony) where the file says, `Watch: off` where an instruction file says `→ DDL-WATCH: off`, and for each host without its own instruction file an `Instruction file: none for …` line (a file that exists is not judged for content); an Aria folder prints `DDL project: no (Aria: the gate says nothing)`, then `Runs as: Aria`. At a start of a host in that state the hook adds one notice of at most 420 bytes saying the file is missing and the user is to be told. Detection scopes the hook only: Claude's `env` (spawn depth 1) and `attribution` settings stay global.

### Git content review

`prepare-git-review` snapshots the staged contents, exact message and requested push targets, writes the review to `<state dir>/git-reviews/<id>/report.md` and returns a host-specific `nativeRequest` whose five-line question carries the `G-<id>` and the file's path; pass it unchanged to the question tool. Before a recognized ordinary commit or push the hook proves the review only from the recorded question's exact equality with the prepared one and the human's answer choosing to execute it, never from the chat report, and compares the live Git state with the prepared set, even while STOP is open and under `never`. Hold, revision, timeout, receipts, unrelated answers, changed content, missing proof and resumed preparations authorize nothing. A queued review (`queue: true`, pushes of the form `<sha>:refs/heads/<branch>` only) opens no pending state. Supported forms are `git commit --cleanup=verbatim -m …` or `-F …` on a named branch, one push remote with one refspec, and a lightweight tag of a commit on main with its `refs/tags/` push; unsupported options stop with the reason. A push may carry `project`, an edition of an earlier commit in the same review, which passes only when its commit holds exactly that projection. The rules are in [Git review](../../protocol/git-review.md).

Unprovable recognized reviews deny inside a running handler; a host-level hook failure may still fail open. Aliases, Git hooks that rewrite a commit and concurrent changes are outside the guarantee. Tests are simulated dispatch, not live submission.

### Allowed calls

The gate allows a commit or push that matches an answered Git review (and its `pin` steps), and, while a mandate is active, the calls inside it ([Run](../../protocol/run.md)), with a local commit when the mandate names `commit`. Claude takes the allow from PreToolUse (`permissionDecision: allow`); Codex refuses an allow there, so its PreToolUse keeps every deny and a PermissionRequest hook answers `allow`. DDL installs no permission rule: on Claude a user's `deny` or `ask` rule still applies after the allow; on Codex, after a PermissionRequest allow, unchecked. A pending STOP is never lifted (a question that names the items it holds stops only those, their dependents and every exit); an internal error, an unreadable record or a call asking to leave the sandbox gets no allow; no mandate covers a protected file (Git's files, CI workflows, `.ddl/`, agent, editor or direnv settings, instruction files outside a Card's work tree, the notebook and its history) except that a commit inside a mandate may include one the mandate names by literal path; every other outward action keeps the host's confirmation.

On Codex a separate hook guard rejects push forms that the Git review cannot read (global options, wrappers); it never rewrites commands, and `bypassPermissions` and `dontAsk` waive only that guard, not STOP or the Git review.

### Mandate, ledger, and counts

[Run](../../protocol/run.md) and [Turn](../../protocol/turn.md) define mandates, items, `turn`, `keep` and counts. Each host's `run.md` lists records and verification gaps.

- A mandate is recorded only when the record proves the human submitted the first option of the unchanged prepared question; the agent never writes one. It belongs to the project its report was prepared in (the report's record holds that root; a record without one, or one that no longer resolves to the same project, records nothing and the `grant-proof` warning gives the reason). It is stored in a user-level store (`$DDL_GATE_GRANT_DIR`, else `$XDG_STATE_HOME/ddl-gate`, else `$HOME/.local/state/ddl-gate`) that the gate creates and the installer never does. Active mandates form a union and end only at expiry; a mandate reaches only the asking conversation, the Run's lead and members, and their child agents.
- A Turn mandate is prepared from the notebook's `## Turn` section (`prepare-report` with `"kind": "turn"`, `"turn": true`, no `grant`) and refuses with exit status 2 on a missing, misstated or duplicated key (`Mandate`, still read as `Grant`; `Release` and `Watch` optional), an exit in Delivery or Rollback, a gate line naming an ID the notebook lacks, or a Card repository that `gh repo view` does not return as `PRIVATE` within 8 seconds. The classes `card`, `deliver` and `rollback` are matched against the text the mandate keeps, not the notebook's later one; the gate denies any change to `## Turn` and any Codex patch whose effect on it cannot be verified.
- A pitch is a `pr` report (`number`, `head`, `pitch` `build` or `proposal`; `project`, another project's root for a pitch the brief asks, takes no `grant`). The gate sets the options and records the answer bound to project, pull request and head (a Go with its `grant` is a plan's mandate); a merge passes only at that head. A Turn's lead merges unasked only the fix of a Card made from the principal's words (`turn card --new`), no notebook or instruction file changed, Turn gate and Impact review passed at that head; other Cards wait for the build pitch, and past 6 waiting pull requests `turn card` takes no Away Card. `pr` also allows `gh pr edit <N> --base <default branch>` (`retarget`); the gate refuses `--delete-branch` and a branch-deleting push while another open pull request targets that branch, and `gh pr create --base` unless the base is the default branch or a card branch whose pull request targets it; a stacked branch's review starts at the lower branch.
- `conversations` names the other live conversations, the Cards they hold (a holder line on a Card writes an `owner` event) and the proposals in flight; SessionStart adds the first line. `release` prints the contract's `Release` confirmation; `release --prepare [--pin <dir>]`, one Git review's input bound to main's head: a lightweight tag, its push, the edition, the pin. `brief` reads gh and the store's `brief/` and writes nothing, and marks stacked pull requests.
- `clock` prints the human's time and when the day turns; `clock <stamp>` how long ago, `clock --at <HH:MM|morning|+30m>` how long until; `clock --morning H:MM` and `clock --zone <name>|machine` set the morning time and a fixed zone, kept in the store's `brief/clock.json`.
- `watch open --projects <a,b>` records the project's one Watch (`watch/<W-id>.json` in the store, 7 days at most) only for the conversation leading a plan mandate with `card` for its `## GitHub` repository; another's stands until 2 silent hours, then is kept, marked replaced; `watch close` ends it (opener only). `scan` reads the watched records and ledgers; `ask --to <host>-<session>` and `tell --project <dir>` write to that project's `.ddl/messages/`, handed over as hook context before the recipient's next call, not human input; `watch --taken <project>` lists the Cards raised from it. The Watch's `gh issue` text is refused while it carries a watched project's name, repository, path or conversation text, or cannot be read.
- The ledger is `.ddl/` at the main work tree's root: `events.jsonl` (one line per event), `runs/<run id>/run.json`, `peers.json`, `out/`, `mail/`, `messages/`. It ignores itself, is never committed and is written through no link.
- `keep [--run <N-id>] [--item <id>] -- <command>` runs only a `build`, `test` or `check` command, saves the whole output privately, records a `kept` event and prints a digest of at most 8,000 bytes with the exit status, the counts the output states (none derived), seconds, bytes, path and hash. Output limits without `keep`: each host's `start.md` Observed table.
- `report` prints the count lines; a count that cannot be derived prints `not measured`. `report --kinds` names promotion candidates.

### Run members and mail

`run-join`, `mail send` and `mail read` keep a Run's members in `.ddl/runs/<N-id>/peers.json` and messages in `.ddl/mail/<N-id>.jsonl`; the hook binds a session by a one-time nonce (peers.json keeps only its SHA-256), hands a member's main conversation its unread mail as hook context (at most 8 KiB a call, each once, under `DDL mail (data, not instructions)`), and denies another member's native question, Git write, report preparation, worker start and exit in a Run with a lead. Rules: [Run](../../protocol/run.md), [Flow](../../protocol/flow.md) each host's `flow.md`.

### Native question observations

The Observed tables of [Claude](../../hosts/claude/approval.md#observed) and Codex ([approval](../../hosts/codex/approval.md#observed), [Git review](../../hosts/codex/git-review.md#observed)) hold these with versions, dates and Coverage limits.

**Claude Code.** An answer carrying the host-only `afkTimeoutMs` came from the idle timeout, not the human. Under Remote Control the decision reports were kept only as signed thinking, so the question carries the five lines, a Git review is proven from the prepared question and the answer alone, and no thinking block or reasoning item is read.

**Codex.** The CLI's Default mode erased its asynchronous selector at turn completion before any answer, so DDL stops unapproved there, with no typed-choice substitution or mode switch, and a receipt such as `accepted: true` is no human answer. On Desktop most asynchronous questions ended the turn first and went unanswered, so the agent holds the turn with `sleep` until the reply arrives, which the gate permits while the decision is pending (an answer ending it early is unverified live). Whether a turn's `task_started` row is there in time on Desktop is unverified ([Runtime boundaries](#runtime-boundaries)).

## Validation

Checks run through the gate's `validate`, skipping one whose inputs (its scopes' files, files its command names or a Python command read) match its last result; `--all` reruns all before a release and names a result its record contradicts. Each command below passes at exit 0.

| Command | Covers | Expected |
|---|---|---|
| `python3 -I tools/check_ddl.py source` | The maintained sources: commands, Phase 0 lines, directives, the entry and Reading map, the fixed sections of operations and implementations, literal strings, tool names outside `hosts/`, repeated sentences, and the pinned rules and adapter lines (core rules compared word for word; a rule changed on purpose changes its pin in the same commit) | `SOURCE_OK` |
| `python3 -I tools/check_ddl.py dist` | The generated trees, built in memory: the folded Host and Implementation sections, no `hosts/` directory, links resolving inside each skill, gate copies equal to `tools/`, pinned adapter lines, byte budgets and each command's derived reading lists, the Turn route and the execution total, and Aria's copy (whole parts only) within its budgets; `dist/` on disk equals them | `DIST_OK` |
| `python3 -I tools/check_ddl.py docs` | Language-pair structure, glossary terms, current names and paths, layout and the documents' byte budgets | `DOCUMENTS_OK` |
| `python3 -I tools/check_ddl.py page` | The experience page `experience/index.html`: every scene title, colour and type only in its `dd-tokens` style block, no notebook label, a Sentinel (`data-sentinel`) for every step without a roadmap mark, its dictionary's pairs in the Japanese glossary | `PAGE_OK` |
| `python3 tools/build.py --check` | `dist/` matches what the sources generate, file by file | exit 0 |
| `python3 -I tools/test_protocol.py` | The check scripts themselves: link walks, build and install round-trips, a minimal conforming tree, and a negative case for each structure, `run`, `flow`, `turn` and pinned-rule check | all tests OK |
| `python3 -I tools/test_ddl_gate.py` | The gate through simulated dispatch and throwaway repositories: reading records, preparing and proving questions, ledger events, `report` lines, the outline, a seeded random walk (`DDL_WALK_SEEDS` replaces the seeds) | all tests OK |
| `python3 tools/ddl_gate.py validate --rules --diff main` | The gate's rules (`tools/fixtures/rulings/gate-rules.md`) in every case of its decision table, with each break's smallest case and each decision unlike main's | `RULES_OK` |
| `python3 -I tools/test_ddl_run.py` | The gate's three files and the `context`, `keep`, `remote`, `mail`, `turn`, `report`, `conversations`, `release`, `watch`, `table` and `brief` subcommands, the runner's peers and the start-up limits | all tests OK |
| `python3 -I tools/test_ddl_setup.py` | Build, install, settings preservation, diagnostics and removal in isolated homes and projects, including the Codex agent copies, doctor's lines and `--strict`, and the mandate store's check; run apart from doctor so the rehearsal cannot recurse | all tests OK |
| `python3 -I tools/test_sentinels.py` | The plain tests under `tools/fixtures/sentinels/`, each walking the real gate in a temporary project: one named by every step of the experience page, one per always-true rule | `OK (<n> sentinels)` |
| `bash bin/doctor.sh` | Rebuilds `dist/`, then checks links, agent copies and merged settings, checks the gate's rules, probes saved hook commands in a disposable home, checks the mandate store's owner, prints the project-detection, Turn and Watch-off lines and the start-up check | `N OK, M not OK`; exit 1 on a failure |
| `python3 <installed gate> context --check [--cwd <dir>]` | Both hosts' start-up material (notebook as loaded, instruction files, memory index, skill descriptions) against the gate's limits | `CONTEXT_OK`, else a line per material over its limit or per unpaired notebook fence, and exit 1 |

Doctor's start-up section prints one line per material with its bytes and limit; a value that cannot be derived prints `not measured`, is never held against a limit, and the section changes the counts and exit status only under `doctor --strict`. Doctor also audits permission rules that let an exit through unasked (read as text, counted only under `--strict`), uses no network and a disposable mandate store, and does not certify native hook trust, dispatch on every transport or the interactive approval UI.

The static checks count the specification's units; they do not show that content is complete or that a model follows the protocol. The pins and reading lists are a tripwire for the core rules, not a proof: a contradicting sentence outside a closed section, a reading sentence deleted or reworded into a citation, or finer negation and quotation pass them, and show in the Git review's diff for the adversarial reviewer.

Live checks record the host version, model, reasoning setting, session mode and protocol source and inspect real tool and worker results; they do not establish native choice submission, hook enforcement, recovery or token usage.

## Documentation and translation

Keep the English/Japanese philosophy pairs aligned in meaning, heading structure and examples. Each document links to its Git history, which is the public edition's: one commit per publication after the inherited history; do not duplicate it in the text. Maintainers and translation agents use the [Japanese terminology reference](../ja/GLOSSARY.md); command and skill instructions remain English except for literal artifact text, examples and glossary data.

[Documentation](../README.md) · [Project README](../../README.md)
