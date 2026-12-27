# DDL maintainer reference

For everyday use, see the [README](../../README.md) or the [Codex](../../hosts/codex/README.md) and [Claude](../../hosts/claude/README.md) guides.

## Installation reference

The installer runs the [generator](../../tools/build.py) first, then symlinks the thirteen skills (twelve commands and `ddl-protocol`), the `explorer` and `worker` agents and the gate hook from `dist/` into each selected host's home, and merges the adapter's settings fragment. With no host flag it selects the host homes that exist; if neither does, pass `--claude` or `--codex`.

The two Codex agent definitions are the exception: Codex does not follow links to an agent definition, so the installer writes `~/.codex/agents/explorer.toml` and `worker.toml` as regular files: one marker comment line (DDL's installed copy, overwritten by the next install), then the bytes of the file in `dist/`. A copy is written where nothing is, over a link (its target named and left alone) or over a file beginning with the marker line; anything else is not OK and is kept. In DDL's source repository the links lead to a copy of GitHub's `main` that no sandboxed command writes (`bin/ddl_copy.py`); `tools/build.py --back` takes up the one before.

| Host | Merged file | DDL settings |
|---|---|---|
| Claude | `~/.claude/settings.json` | Gate hooks; spawn depth 1 and attribution off, global for every project |
| Codex | `~/.codex/hooks.json` | Gate hooks, PermissionRequest among them |

Home installs add the sandbox settings (`hosts/claude/ice.json`, `hosts/codex/ice.toml`) to Claude's settings and Codex's `config.toml`, after a first `.ddl-backup`, and keep what they added in `ddl-ice.json`. `hooks/ddl_door.py` is a copy: the hook starts it outside the sandbox for a call of `gh`, git, `open` or the gate, and the host runs one that reads its output. The sandbox's caches: `~/.cache/ddl` (Claude: by `$CLAUDE_ENV_FILE`).

Install, doctor and uninstall take `--claude`, `--codex` and `--dry-run`; doctor also accepts `--strict` ([Validation](#validation)). Uninstall removes DDL's links, the agent copies (when what follows the marker equals the tracked definition under `hosts/codex/agents/`; a differing one is left and named) and the merged fragment. It leaves unrelated settings, a non-empty mandate store (named) and a project's `.ddl/`. Hooks need Python 3.11+ (install writes its path; an older one runs a newer), else fail open; the protocol still applies as instructions.

### Updates

`bash DDL/bin/update.sh` takes in the published `main` only when a key in the installed `bin/signers` signed it and it continues that version, then runs the new installer. Install makes `git pull` in the clone refuse the same (`branch.main.mergeOptions`, `gpg.ssh.allowedSignersFile`). A first clone, a submodule and a list without a key check nothing.

Between building the edition and pushing it, a release runs `release --sign`: it signs with the key `.public-edition/edition.json` names (`signing_key`; one in the Secure Enclave asks for the finger), and the gate refuses the push of an unsigned edition.

For a project-contained layout, `bash DDL/bin/install.sh --project your-project` (optional host flag) builds, then copies `dist/claude/.claude/` into the project's `.claude/` or `dist/codex/` into the project's root, keeping an existing instruction file and, once, a `.ddl-backup` of each file it replaces. Repeat it to update. Codex requires project and hook trust.

## Source files and generated files

Never edit `dist/` by hand. The [generator](../../tools/build.py) rebuilds both untracked layouts from the sources below. Hooks never import the subcommands in `tools/ddl_run.py`.

| Source | Generated into `dist/` |
|---|---|
| `skills/<name>/SKILL.md` (twelve commands) | Unchanged under `dist/claude/.claude/skills/`. Under `dist/codex/.agents/skills/` with `$name`, `.agents/skills/`, `$HOME/.codex/skills/`, `AGENTS.md` and `agents/openai.yaml` (explicit; `ddl` as `$DDL`) |
| `skills/realize/scripts/` | Both hosts' `realize/scripts/`, limited to `REALIZE_SCRIPTS` in `tools/build.py`. |
| `protocol/SKILL.md` and `protocol/<operation>.md` (nine operations) | `skills/ddl-protocol/` in each host's layout, with `{host}` and `{Host}` rendered |
| `hosts/<host>/{start,approval,parallel-work,git-review,run,flow,turn}.md` | Folded into that host's protocol only: `start.md` becomes the entry's `## Host` section, the other six the `## Implementation` section (Mapping, Observed, Coverage) of the operation of the same name |
| `hosts/claude/guidance.md`, `settings.json`, `agents/` | `dist/claude/.claude/CLAUDE.md`, `settings.json`, `agents/` |
| `hosts/codex/guidance.md`, `hooks.json`, `config.toml`, `agents/` | `dist/codex/AGENTS.md` and `dist/codex/.codex/` |
| The same `guidance.md`; the generated entry, `approval.md`, `notebook.md` | Beside the ddl skill: `guidance.md` byte for byte (what `/ddl` writes) and Aria's copy `aria/{protocol,approval,notebook}.md`, whole parts adding no sentence |
| the gate's five files, `tools/field_notes.json` | Side by side in `claude/.claude/hooks/` and `codex/.codex/hooks/`, with `VERSION` (the commit built, `unknown` outside Git, named in the ledger and by `context --observe`) and `RELEASE` (the newest `v<n>` tag, no file without one); `--check` only needs those two to exist |

Installed protocols omit `hosts/`. Reading map links target `#implementation` or `#host`. Keep `claude.md` out of `hosts/`. On case-insensitive systems Claude loads it as nested instructions, so the generator renames `guidance.md` at build time. This repo's `.claude/settings.json` excludes `dist/claude/.claude/CLAUDE.md` from loading and sets each lead model's `autoCompactWindow`. That file, the repo's instructions and its notebook stay private.

The [protocol](../../protocol/SKILL.md) links all nine operations and says when each is read. Each has Read when, Syntax, Operands, Operation, Formats, Example, Exceptions and Implementation. Only host implementations name tools. They refer to operations without links and have Read when, Mapping, Observed (Fact, Version, Date) and Coverage. Notebook and Command authoring need only `start.md`.

### Project overrides and session context

A project's own command skill overrides the installed command; `commands/<name>.md` can add project facts such as target paths, protected terms and validation commands. Commands use the project's protocol copy if present, else the user-level copy under `~/.claude/skills/` or `~/.codex/skills/`; links inside the protocol resolve relative to the selected copy.

A session starts with the notebook's outline. The gate derives it mechanically (see the Outline of [Notebook](../../protocol/notebook.md) and `ddl_gate_core.py`): a first line with the notebook's name, the first 12 hex characters of its SHA-256 and its bytes; Intent and Turn whole; Direction and Acceptance Gates, long lines by their opening; each Experience scene's heading, opening paragraphs, item heading sentences and later paragraphs' first sentences; every Binding Decision whole, without its reason; other sections as headings with first sentences; an item per Validation check. Headings carry line numbers, where the agent reads a section's body before work that touches it. A notebook with no such shape loads whole.

The gate keeps the outline at `.ddl/outline/<notebook path>` in the main work tree, rewriting it at a session start, a prompt and a stop on both hosts when it is missing or differs (in one step, through no link), and removing it when the named notebook is gone. A notebook outside the work tree, or in a linked one other than a Card's (`.ddl/trees/`, for one started there), gets no file. The line under `## Notebook` of an instruction file, `@<path>` alone on a line, selects the form: a path under `.ddl/outline/` asks for the outline, a line naming the notebook loads it whole (the way back when the outline missed something). Codex reads the line from `AGENTS.md`; Claude from `CLAUDE.md`, `.claude/CLAUDE.md` or `CLAUDE.local.md`, and from `AGENTS.md` only where the directory holds none of them. Without a line the default holds: the outline on Codex, nothing on Claude (Aria's file imports `@../design.md`).

On Claude the line is an import and the SessionStart hook injects nothing of the notebook; it gives the opening and the ways of working no instruction file has, and one line when a start wrote the outline file (`DDL: the notebook outline <file> was written…`), or says why no outline is kept here. The import comes before the hook's rewrite, so a project's first start has none in context and an outside edit lags until the next start. Codex's trusted SessionStart hook injects the outline (or the whole notebook for `@design.md`) at every SessionStart, compaction included; without `AGENTS.md` or the line, the outline of the notebook the deciding instruction file names, else the nearest `design.md`. Runner workers get none of it. With an untrusted project, no hooks or an Aria folder, Phase 0 reads `design.md`.

Where a project's own Claude settings give a model the `autoCompactWindow` in the gate's `LEAD_SEAMS` (the installer writes none), the gate tells Claude what the summary keeps (`pre-compact`) and hands the state over after it; Codex takes no such instruction, and the handover follows its own summary. The first `/draft #<n>` or `/realize #<n>` typed in a new or cleared Symphony conversation brings its Card's handover at any setting, unless only that conversation, since it started or was cleared, has worked on the Card.

Neither host loads `design-history.md` at start. The hook records the transcript path in the ledger's `session-start` event, used by `context --session` and `context --run`. `context` prices requests from `PRICES` in `tools/ddl_run.py` (change `PRICE_READ`, their read date, with it); `context --seam` shows where Claude Code summarizes each lead model's conversation and what that setting cost against DDL's. Watch's bases: `AGAIN_BASE`, `AGAIN_BASES` (dated `AGAIN_BASE_DAY`); only a Card's pull request moves a `LEAD_SEAMS` value. Workers: [Parallel work](../../protocol/parallel-work.md), each host's `parallel-work.md`; what each role runs on (model, effort, sizes) is `ROLE_TABLE` in `tools/ddl_run.py`, which the files under `hosts/*/agents/` must match. Section ownership, retirement and the commands' marks: [Notebook](../../protocol/notebook.md).

## Model table

Only DDL's Watch builds the model table ([English](../model-table.md), [日本語](../ja/model-table.md)), through the resource list's Keyless project; other projects read it.

1. `python3 tools/ddl_gate.py table plan` shows the pairs not measured and an estimate; ask once. All walk at `xhigh`.
2. `table walk --limit <tokens>` walks them, or `--pairs <model>[:<way>],…` those again. The limit holds between pairs, not inside a day; pairs may walk side by side.
3. A day is the experience, the build and two corrections (one names something on the page, one asks for samples). Codex runs step by step in a real conversation's sandbox (`.git` read-only, approval on request); Claude in one conversation with this Mac's sign-in and the copy's own home, writing only there.
4. A step past its window or 3 lines is judged from the record by the other host: it goes on, takes one counted line, or ends; unjudged, the day is not measured.
5. A cell states a fact: works (all four steps ended), stopped partway, not measured. A model of each host, never the walked one, gives an opinion, shown apart (`table show`). `table read`: stored days (`--plan`: calls).
6. Open one Card per DDL cause; once fixed, walk again only the pairs it failed.
7. `table publish` (`--seen`: observations) writes both sheets, `docs/benchmarks/results-page/` and `experience/benchmark.html`, no quote.

## Runtime boundaries

Host hooks inspect dispatched tool calls. A report stays pending (a prepared report or Git review in the record, a question with its ID, or line-initial `+++DDL_REPORT`) until a human answer, typed message or approved plan. Non-human input keeps the wait and question open; the ledger's `prompt` line names the rule. Claude excludes other-session or agent prompts (`<cross-session-message`, `<agent-message`, `<teammate-message`), worker notifications and scheduled prompts. Codex excludes child-agent prompts (`agent_id`) and turns started by `codex exec` or `resume`, identified from that turn's `task_started` row (`turn_attribution.turn_trigger` `exec`, by turn ID alone). If uncertain, input remains human; a reply envelope in such a turn never answers.

While waiting, only exact known read tools, report preparation, the prepared question, input-free polling (Codex `sleep` with only whole-number `duration_ms` from 1 to 43,200,000) and bounded literal shell reads pass. The gate denies unknown tools, worker follow-ups, scripts, unsupported shell forms and questions that lack the pending ID or differ from the prepared question. After a resume or compaction, the gate rejects earlier preparations even if the question and ID still match.

Child calls use the parent's pending decision. Claude names the parent's record in the payload. Codex finds it by `session_id` from the child's forked record. A Codex child cannot create a mandate. The gate reads no thinking blocks or reasoning items.

This static guardrail is not complete STOP enforcement or a sandbox; general STOP errors fail open with a warning. See [Approval](../../protocol/approval.md) and [Native question observations](#native-question-observations).

### Project detection

The hook acts only in a DDL project: its instruction file (`CLAUDE.md`, `.claude/CLAUDE.md` or `AGENTS.md`, searched from the working directory up to the repository root or `$HOME`) contains the line `→ DDL-PROTOCOL`; `design.md` is not the criterion. Elsewhere no STOP state, Git review or outline: the hook only starts that copy. The decision is cached per session, recomputed at each prompt and start; the non-DDL path targets 30 ms.

One line says what a project runs as: `→ DDL-SONATA` or `→ DDL-SYMPHONY` in the file with the marker, and Symphony when it has neither. An Aria folder's file has `→ DDL-ARIA` and no marker, which ends the search whatever a parent holds: the gate says and writes nothing there (no ledger, no outline).

`python3 ddl_gate.py status` and `bin/doctor.sh` print whether the directory is a DDL project and which file and line decided, then a line per mandate that still holds, `Runs as: Sonata` (or Symphony) where the file says, `Watch: off` where an instruction file says `→ DDL-WATCH: off`, and for each host without its own instruction file an `Instruction file: none for …` line; an Aria folder prints `DDL project: no`, then `Runs as: Aria`. At a start of a host in that state the hook adds one notice of at most 420 bytes saying the file is missing and the principal is to be told. Detection scopes the hook only: Claude's `env` (spawn depth 1) and `attribution` settings stay global.

### Git content review

`prepare-git-review` snapshots the staged contents, exact message and requested push targets, writes the review to `<state dir>/git-reviews/<id>/report.md` and returns a host-specific `nativeRequest` whose five-line question carries the `G-<id>` and the file's path; pass it unchanged to the question tool. Before a recognized ordinary commit or push the hook proves the review only from the recorded question's exact equality with the prepared one and the principal's answer choosing to execute it, never from the chat report, and compares the live Git state with the prepared set, even while STOP is open and under `never`. Nothing else authorizes. A queued review (`queue: true`, pushes of the form `<sha>:refs/heads/<branch>` only) opens no pending state. The supported forms and the rules are in [Git review](../../protocol/git-review.md).

Unprovable reviews, and all but reads undecided at 8 s, are denied; a hook that fails may fail open. Aliases, Git hooks that rewrite a commit and concurrent changes are not covered.

### Allowed calls

The gate allows a commit or push that matches an answered Git review (and its `pin` steps), and, while a mandate is active, the calls inside it ([Run](../../protocol/run.md)), with a local commit when the mandate names `commit`. Claude takes the allow from PreToolUse (`permissionDecision: allow`); Codex takes one there only with a new command, so its PreToolUse keeps every deny and a PermissionRequest hook answers `allow`. DDL installs no permission rule: on Claude a user's `deny` or `ask` rule still applies after the allow; on Codex, unchecked. A pending STOP is never lifted (a question that names the items it holds stops only those, their dependents and every exit); an internal error, an unreadable record or a call leaving the sandbox (but those `gate-rules.md` names) gets no allow; no mandate covers a protected file (Git's files, CI workflows, `.ddl/`, agent, editor or direnv settings, instruction files outside a Card's work tree, the notebook and its history) except that a commit inside a mandate may include one the mandate names by literal path; every other outward action keeps the host's confirmation.

On Codex a separate hook guard rejects push forms that the Git review cannot read (global options, wrappers); it rewrites nothing, and `bypassPermissions` and `dontAsk` waive only that guard, not STOP or the Git review.

### Mandate, ledger, and counts

[Run](../../protocol/run.md) and [Turn](../../protocol/turn.md) define mandates, items, `turn`, `keep` and counts.

- A mandate is recorded only when the record proves the principal submitted the first option of the unchanged prepared question; the agent never writes one. It belongs to the project its report was prepared in (the root the report's record holds; without one that still resolves there nothing is recorded, and the `grant-proof` warning says why). It is stored in a user-level store (`$DDL_GATE_GRANT_DIR`, else `$XDG_STATE_HOME/ddl-gate`, else `$HOME/.local/state/ddl-gate`) that only the gate creates. Active mandates form a union and end only at expiry; a mandate reaches only the asking conversation, the Run's lead and members or, with no Run, later leads of a Turn whose lead asked it, and their child agents.
- A Turn mandate is prepared from the notebook's `## Turn` section (`prepare-report` with `"kind": "turn"`, `"turn": true`, no `grant`) and refuses with exit status 2 on a missing, misstated or duplicated key (`Mandate`, still read as `Grant`; `Release` and `Watch` optional), an exit in Delivery or Rollback, a gate line naming an ID the notebook lacks, or a Card repository that `gh repo view` does not return as `PRIVATE` within 8 seconds. The classes `card`, `deliver` and `rollback` are matched against the text the mandate keeps, not the notebook's later one; the gate denies any change to `## Turn` and any Codex patch whose effect on it cannot be verified.
- A pitch is a `card` report (a proposal) or a `pr` report (a build), with `number` and the pushed `head`; `project`, another project's root for one in the brief, takes no `grant`. The gate sets the options, refuses a proposal whose changed sentences are not whole on the Card, and records the answer bound to project, Card or pull request, and head (a Go with its `grant` is a plan's mandate); a merge passes only at that head. It refuses a draft pull request, and any for a proposal or unfinished items; after `decline` its holder closes it, and reopens it at a new head. A Turn's lead merges unasked only the fix of a Card in the principal's words (`turn card --new`), no notebook or instruction file changed, Turn gate and Impact review passed at that head, nothing `unwritten`; others wait for the build pitch. `pr` also allows `gh pr edit <N> --base <default branch>` (`retarget`); the gate refuses `--delete-branch` and a branch-deleting push while another open pull request targets it, and `gh pr create --base` unless the base is the default branch or a card branch whose pull request targets it; a stacked branch's review starts at the lower branch.
- `conversations` names the other live conversations, the Cards they hold (a holder line writes `owner`, a drop `let-go`) and the proposals in flight; SessionStart adds the first line. `release` prints the contract's `Release` confirmation; `release --prepare [--pin <dir>]`, one Git review's input bound to main's head: a lightweight tag, its push, the edition, the pin. `brief` reads gh, the store's `brief/` (writing only there) and, for its cost, `.ddl/weeks.json`, and marks stacked pull requests.
- `clock` prints the principal's time and when the day turns; `--morning [H:MM]` and `--zone <name>|machine` set them, in `brief/clock.json`.
- `setup <install|protect|key>…` prepares one question (an install, the public repository's secret scanning, the signing key); its click starts it once; `setup G-<id>` prints the end.
- `watch open --projects <a,b>` (outside DDL's source, its own only) records the project's one Watch (`watch/<W-id>.json` in the store, up to 7 days) for the conversation leading a plan mandate with `card` for its `## GitHub` repository; another's stands until 2 silent hours, then marked replaced; its opener closes it. `scan` reads the watched records, ledgers and a project's own new Field records. DDL's Watch also measures workers and seams (`watch/scan/<project key>.json`). `ask --to <host>-<session>` and `tell --project <dir>` (silent while its Watch is open) write to its `.ddl/messages/`, read as hook context, not human input; `watch --taken <project>` lists its Cards; a Watch's unreadable Card text is refused.
- The ledger is `.ddl/` at the main work tree's root: `events.jsonl` (one line per event), `runs/<run id>/run.json`, `peers.json`, `out/`, `mail/`, `messages/`. It ignores itself, is never committed and is written through no link.
- `keep [--run <N-id>] [--item <id>] -- <command>` runs only a `build`, `test` or `check` command, saves the whole output, records a `kept` event and prints a digest of at most 8,000 bytes with the exit status, the counts the output states, seconds, bytes, path and hash. Every other subcommand of `tools/ddl_run.py` prints at most its row of `OUTPUT_LIMITS` (8,000 bytes at most; `runner`: each line; `validate` and `remote` cut their own); a longer one is saved whole in `out/` and printed cut. Printed whole: `release --prepare`, `remarks`, `watch live|scan|public --read`, `context --seam --json`, anything outside a DDL project, and the subcommands of `ddl_gate_core.py` (`status`, `prepare-report`, …).
- `report` prints counts, `--kinds` the promotion candidates.

### Run members and mail

`run-join`, `mail send` and `mail read` keep a Run's members in `.ddl/runs/<N-id>/peers.json` and messages in `.ddl/mail/<N-id>.jsonl`; the hook binds a session by a one-time nonce, hands a member's main conversation its unread mail as hook context, and denies another member's native question, Git write, report preparation, worker start and exit in a Run with a lead. Rules: [Run](../../protocol/run.md), [Flow](../../protocol/flow.md) each host's `flow.md`.

### Native question observations

The Observed tables of [Claude](../../hosts/claude/approval.md#observed) and Codex ([approval](../../hosts/codex/approval.md#observed), [Git review](../../hosts/codex/git-review.md#observed)) hold them.

## Validation

Checks run through the gate's `validate`, skipping one whose inputs (its scopes' files, those its command names or Python read) match its last result; `--all` reruns all before a release and names a result its record contradicts. `--on <machine>` runs the heavy ones as one job of a queue ([rules](../../tools/fixtures/rulings/checks-on-a-batch-machine.md)). Each command below passes at exit 0.

| Command | Covers | Expected |
|---|---|---|
| `python3 -I tools/check_ddl.py source` | The sources: commands, Phase 0 lines, directives, the entry and Reading map, the fixed sections of operations and implementations, literal strings, tool names outside `hosts/`, repeated sentences, this repo's seam sizes, the role files' settings against `ROLE_TABLE`, `OUTPUT_LIMITS` (its rows present, none above `keep`'s digest), and the pinned rules and adapter lines (core rules compared word for word; a rule changed on purpose changes its pin in the same commit) | `SOURCE_OK` |
| `python3 -I tools/check_ddl.py dist` | The generated trees, built in memory: the folded Host and Implementation sections, no `hosts/` directory, links resolving inside each skill, gate copies equal to `tools/`, pinned adapter lines, byte budgets and each command's derived reading lists, the Turn route and the execution total, and Aria's copy (whole parts only) within its budgets; `dist/` on disk equals them | `DIST_OK` |
| `python3 -I tools/check_ddl.py docs` | Language pairs, current names and paths, the sentences that define DDL alike wherever they stand and no form the glossary rules out, also in commands, figures and gate messages (`STAYS` lists what may stay, with its reason), byte budgets, links and pictures (`README.md` too), each cited work's kind and date, the figures (next row); in published files, labels and private patterns | `DOCUMENTS_OK` |
| `python3 tools/figures/build.py --check` | `assets/philosophy/` and the extended guides' tables equal what `experience/philosophy.html` generates | exit 0 |
| `python3 tools/pages/build.py --check` | The pages equal their sources in `tools/pages/`: guide, figures, benchmark (`hosts.py`: host support), phone pages (`phone/`) | exit 0 |
| `python3 -I tools/check_ddl.py page` | The pages under `experience/`: the previous row, links, both languages, colour and type only in the shared `dd-tokens` block, no notebook label; in `index.html` every scene title, a Sentinel (`data-sentinel`) for every step without a roadmap mark, its dictionary's pairs in the Japanese glossary | `PAGE_OK` |
| `python3 tools/build.py --check` | `dist/` matches what the sources generate | exit 0 |
| `python3 -I tools/test_protocol.py` | The check scripts themselves: link walks, build and install round-trips, a minimal conforming tree, and a negative case for each structure, `run`, `flow`, `turn` and pinned-rule check | all tests OK |
| `python3 -I tools/test_ddl_gate.py` | The gate through simulated dispatch and throwaway repositories: reading records, preparing and proving questions, ledger events, `report` lines, the outline, a seeded random walk (`DDL_WALK_SEEDS` replaces the seeds) | all tests OK |
| `python3 tools/ddl_gate.py validate --rules --diff main` | The gate's rules (`tools/fixtures/rulings/gate-rules.md`) in every case of its decision table, with each break's smallest case and each decision unlike main's | `RULES_OK` |
| `python3 -I tools/test_ddl_run.py` | The gate's three files, its subcommands, the runner's peers and the start-up limits | all tests OK |
| `python3 -I tools/test_ddl_setup.py` | Rebuilds this `dist/` (live if installed), then install, settings kept, doctor and removal in isolated homes, with the Codex agent copies, doctor's lines and `--strict`, the mandate store's check; apart from doctor, which would recurse | all tests OK |
| `python3 -I tools/test_sentinels.py` | The plain tests under `tools/fixtures/sentinels/`, each walking the real gate in a temporary project: one named by every step of the experience page, one per always-true rule | `OK (<n> sentinels)` |
| `bash bin/doctor.sh` | Rebuilds `dist/`, then checks links, agent copies, merged settings and the gate's rules, probes saved hook commands in a disposable home, checks the mandate store's owner, prints the project-detection, Turn, Watch-off, `Seam:` (lead models' sizes) and `Prices:` (old table) lines and the start-up check | `N OK, M not OK`; exit 1 on a failure |
| `python3 <installed gate> context --check [--cwd <dir>]` | Both hosts' start-up material (notebook as loaded, instruction files, memory index, skill descriptions) against the gate's limits | `CONTEXT_OK`, else a line per material over its limit or unpaired fence |
| `python3 tools/ddl_gate.py context --swap --base main` | What left `design.md` is whole in the history, its carrier named | `SWAP_OK` |

Doctor's start-up section prints one line per material with its bytes and limit (`not measured` when it cannot be derived), counted only under `doctor --strict`. Doctor also audits permission rules that let an exit through unasked (read as text, counted only under `--strict`), uses no network and a disposable mandate store, and does not certify native hook trust, dispatch on every transport or the interactive approval UI.

The static checks do not show that content is complete or a model follows it. The pins and reading lists are a tripwire, not a proof: a contradicting sentence outside a closed section or a reworded reading sentence passes them, and shows in the reviewer's diff.

Confirm a change to a command, the protocol or the gate on both real hosts: `python3 tools/walk_hosts.py` types your lines there and records the result. Read [what they taught](real-hosts.md) before building and testing.

## Documentation and translation

Keep the English/Japanese philosophy pairs aligned in meaning, headings and examples. GitHub shows HTML as source: link to a page on the public DDL's Pages site (`main`, root; a release updates it). Each document links to its Git history, the public edition's (one commit per publication); do not repeat it. The sentences that define DDL and each command's one line stand in the glossary's [own section](../ja/GLOSSARY.md#ddlを決めている文): only the principal's decision changes one, and every other place carries it as it is. Use the [Japanese terminology reference](../ja/GLOSSARY.md); command and skill instructions remain English except for literal artifact text, examples and glossary data.

[Documentation](../README.md) · [Project README](../../README.md)
