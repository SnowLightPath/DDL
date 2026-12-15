# DDL for Claude

Describe the experience you want, review the plan, and keep the design aligned with the code. DDL adds `/draft`, `/realize`, `/reflect`, and five supporting commands to Claude.

## Quick start

Install once; Python 3 is required.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh --claude
```

For a project without a Claude instruction file, add the template:

```bash
mkdir -p your-project/.claude
cp DDL/hosts/claude/guidance.md your-project/.claude/CLAUDE.md
```

Change `# Project Name` in the copied file. If the project already has instructions, merge the DDL guidance rather than overwriting them. A project used from both Claude Code and Codex carries both instruction files: `.claude/CLAUDE.md` or `CLAUDE.md`, and `AGENTS.md`. The template imports the outline of `design.md` that the gate keeps at `.ddl/outline/design.md` ([Scope](#scope)); start with `/draft` to create the design instead of adding an empty file.

Open Claude in the project, complete its folder-trust prompt when shown, and describe what you want:

```text
/draft Search with a Retry button
```

Review the draft before saving it. Use `/realize` when you are ready to review an implementation plan; it ends with the Close stage, which reflects the result into the design, moves the finished stages with their outcome to the history file `design-history.md`, brings the documents up to date, validates, and asks for one Git review before committing. `/reflect` remains available on its own.

## Commands

| Command | Use it to… |
|---|---|
| `/draft` | Describe the experience and review the design before saving |
| `/realize` | Implement an approved plan and close the work with one Git review |
| `/reflect` | Align the design with the implementation |
| `/validate` | Run project checks and mechanical acceptance gates |
| `/resonate` | Reconcile multilingual documents |
| `/docs` | Review and correct documentation |
| `/refactoring` | Review code quality and refactor |
| `/commit` | Close the work and commit verified changes; `/commit remote` also proposes a push |

`/reflect`, `/resonate`, `/docs`, and `/refactoring` take a snapshot, apply their reversible changes inside their own targets, then report what they applied and the snapshot that undoes it; a change to a Binding Decision, a principle or behavior stops for your choice first. `draft` and `realize` accept a feature; `reflect`, `resonate`, `docs`, and `refactoring` accept a path; `validate` accepts a scope. You do not invoke `ddl-protocol` yourself.

No command starts a Turn, DDL's use-and-fix loop, either. In a project whose `design.md` has a `## Turn` section, which `/draft` writes, what you say you found while using the work starts or joins one, and each fix comes back as a small version numbered `x.y.z`, normally a local commit, told in a line. After each version Claude runs an Impact review in the background, which neither the delivery nor your conversation waits for: Codex (`codex exec --sandbox read-only`) reads, in a work tree of its own and without writing, the commits since the last version delivered, and says what they could break that they did not mean to change. Its report comes back to Claude as a notice, and its findings go on Cards. Claude fixes the ones ordinary use would hit, each first confirmed by a failing test, and leaves rare ones on Cards labelled Field, watched in real use. When two reviews in a row point at one place in opposite directions, Claude writes a Ruling, a small table fixed by tests, before fixing again; at a threshold, where either side of one value breaks something, the Ruling says which way the behavior may err, and only the side it protects is fixed, even when rare. This review in a real Turn is not yet confirmed ([Turn implementation](turn.md#coverage)).

## Scope

The hook acts only in a DDL project: one whose instruction file (`CLAUDE.md`, `.claude/CLAUDE.md`, or `AGENTS.md`, searched from the working directory up to the repository root or `$HOME`) contains the line `→ DDL-PROTOCOL`. The template above carries that line; the presence of `design.md` decides nothing. In any other project the hook returns at once on every event: no STOP state, no Git review, no notebook outline written, and `git commit` and `git push` run as usual. The decision is cached for the session and recomputed at each prompt and session start. `python3 .claude/hooks/ddl_gate.py status` (the same file sits under `$HOME/.claude/hooks/` with the environment install) prints one line saying whether the current directory is a DDL project and which file and line decided, followed by the grant's lines when one is recorded; `bash DDL/bin/doctor.sh --claude` prints the same lines. Where a DDL project has no instruction file for one of the hosts, the SessionStart hook tells that host's session, and `status` and doctor name the missing file on a line of this form: `Instruction file: none for claude (CLAUDE.md, .claude/CLAUDE.md); the marker is in AGENTS.md:<line>`.

A session in a DDL project starts with the notebook's outline, not the whole `design.md`. The gate derives the outline from the notebook: a first line with the notebook's name, hash and size, the title, Intent, Direction and Acceptance Gates whole, each scene's heading and opening with the heading sentence of each item (an item is a numbered list item or a paragraph, and its heading sentence is the bold text it opens with), every line of the Binding Decisions (a table row loses only its last cell, the Source, and no decision is dropped or shortened), Scopes, the first sentence of each principle, and one list item naming each Validation check, each with the notebook's line numbers. Before work that touches a section, the agent reads its body in `design.md` at the lines the outline gives. A notebook in which no item under Experience opens with a bold sentence, or whose outline would be three quarters of its size or more, has no outline and loads whole.

The gate keeps the outline at `.ddl/outline/<the notebook's path>` at the root of the project's main work tree. Only the gate writes that file: at a session start, a prompt and a stop it rewrites the file when it is missing or its content differs from what the gate derives then, and it removes the file when the notebook the instruction file names does not exist. The line under `## Notebook` of the instruction file decides what loads, and it means the same on every host: a path under `.ddl/outline/` asks for the outline, and a line that names the notebook itself loads the whole notebook, which is the way back to it when a session is found to have missed something by reading the outline. On Claude the line is an import. The template's line (`@../.ddl/outline/design.md` in `.claude/CLAUDE.md`, `@.ddl/outline/design.md` from a root `CLAUDE.md`) loads the outline file with the instruction file at session start, and `@../design.md` loads the whole notebook. Claude takes the line from the instruction files it loads from the project's directory: the first such line in `CLAUDE.md`, `.claude/CLAUDE.md` and `CLAUDE.local.md`, and in `AGENTS.md` only where the directory holds neither `CLAUDE.md` (Claude then loads `AGENTS.md` and follows its imports). A line inside a code fence is not the line, and the files of a directory above are not searched. Without a line, nothing of the notebook loads at start. Where the line names the notebook itself, `bash DDL/bin/doctor.sh --claude` says so on an information line.

The hook injects nothing of the notebook on Claude. When a session start wrote the outline file, the hook adds one line, `DDL: the notebook outline <file> was written at this start (sha256 <hash>). If the outline in context shows another hash or none, read that file.`, because the import is read before the hook rewrites the file; where no file can be kept (a linked work tree, a notebook outside the work tree) or the import names another file below `.ddl/` that the gate does not write, its line says at every start that no outline is kept here and to read the notebook. So at a project's first start no outline is in context, and when the notebook changed outside a session the outline in context lags behind it until the import is read again at a later start. The [maintainer reference](../../docs/maintainers/README.md#project-overrides-and-session-context) records what was observed of this loading.

`report` on the same file prints four count lines for a session or a Run: the questions asked (approved, revised, timed out), the minutes the work waited for your answers (with the median and the longest wait), the gate's own denials, and the recorded grant with its expiry. For a Run the report adds the `Records`, `Mail`, `Flow`, `Context` and `Traffic` lines and the questions it still waits on (a Turn's Run adds its own lines after `Records`, one of them counting the Impact reviews, their findings, the regressions per fix and the Reversals); `report --kinds` counts the project's questions by kind, with the promotion and demotion candidates a plan shows. Select with `--run <N-id>`, `--session <id>`, or `--transcript <file> --runtime claude`; the labels are Japanese unless `--language en` is given, and a count that cannot be derived prints `not measured` (`未計測`), never an estimate. With `--run` or `--session`, run from inside the project, the counts come from the ledger the gate keeps in `.ddl/` at the root of the project's main work tree; with `--transcript` they come from that conversation record, and the denials read `not measured`. `.ddl/` ignores itself and is never committed; outside a DDL project the gate writes none.

`context` on the same file, with the same three selectors, prints one JSON object of how the context was used: the lead's requests and input (first, median, 95th percentile, largest; from the host's recorded usage), the share read from cache, each compaction, the workers' count and input, a Run's runner workers, and the traffic in bytes (shell output, file reads, what was written into commands, writes and worker prompts, and worker handoffs). It reads only and needs no grant, a value that cannot be derived prints `not measured`, and `context --startup --runtime claude [--cwd <dir>]` prints the byte sizes of what a session in that project starts with (the notebook as it loads; the instruction files; the memory index; the installed skills' descriptions, which count the skills your settings switch off, since the gate reads no settings file and says `"switchedOff": "not measured"`), with the gate's limits and the names of those over their limit. Of the notebook it says `notebookLine` (what the line under `## Notebook` of Claude's own instruction file names: `outline`, `notebook` or `none`), `notebookForm` (what loads: `outline`, `whole`, or `none` with a size of 0 where there is no such line) and `notebookWhole` (the whole notebook's bytes), and for an outline over its limit `notebookSections` and `notebookScenes`, the bytes each section and each scene takes of it. `context --check [--cwd <dir>]` compares that material with the gate's limits for both hosts in one call: it prints `CONTEXT_OK` when nothing it measured is over its limit, else one line per material (`<host> <material>: <n> of <limit> B`) and exits 1, and it names a limited material it could not measure on a `not measured:` line; a notebook it could not measure is exit status 1 and never `CONTEXT_OK`.

`keep [--run <N-id>] -- <command>` on the same file runs a build, test or check command (it refuses any other), saves its whole output with a hash in the ledger (the Run's `out/` directory, else `.ddl/out/`) and prints a digest of at most 8,000 bytes: the exit status, the counts the output states, the saved file, the failures and warnings, and a last line saying what was left out. The call exits with the command's own status, and the hook decides it as it would decide the command alone. Use it for any build, test or check whose output may be long: the whole output is saved, and the model reads the digest instead of what the host would pass on.

## Before recording or sending changes

The agent shows the final staged diff, exact commit message, and any requested push destination in one Git review. Approve the ready set once through the native choices. A ready commit and its push share that approval; files and languages do not get separate questions. Before that review, the Close stage brings `design.md`, its history file, and the documents up to date, so the commit is the last step and no command follows it.

The hook independently checks the actual contents and submitted choice before ordinary `git commit` and `git push` calls. A general reply or an earlier implementation approval supplies no Git permission. Changed contents, message, destination, or an unprovable answer stop the Git action. Git reads remain available. A native permission policy that shows no command prompt does not skip this content check. Inside a DDL project the hook allows the reviewed commit and push, so Claude asks nothing more after your answer; DDL installs no `git push` permission rule, and your own `deny` or `ask` rule still applies.

Doctor also audits the exits: `bash DDL/bin/doctor.sh --claude` names each rule in `permissions.allow` of `$HOME/.claude/settings.json` that lets an exit through unasked (a push, a pull request or release command, a transfer to another machine, a branch-moving git command) or that wraps any command. The audit reads the rules as text and runs nothing, and it reads only that file, not project or local settings. A finding is information: the hook's review of `git commit` and `git push` holds either way; narrow or remove a listed rule if you want the host to ask. It is a separate tally and does not change doctor's result; with `--strict` its findings count as not OK.

## Decision points

At a required STOP, the report gives one overall recommendation and a visible numbered set of compatible actions with stable IDs. Material impacts, risks, and unknowns stay visible; the complete report, with the detailed evidence, is written to a file before the question. The native question itself carries five lines: what to decide, the recommendation and its reason, the consequence, a confirmation ID, and the absolute path of that report file. It alone is enough to decide, even where the chat text does not reach you. The whole displayed ready set is one review, even when it contains several proposals.

Claude asks once: **approve all current recommendations**, **choose a subset or request changes**, or **hold**. An explicit approve-all covers exactly that displayed ready set and its recommended resolutions, without another approval per file, item, or section. It covers no undisplayed or future work, later STOP, unconfirmed outward action, or silent change to a Binding Decision.

A `/realize` plan also names a grant: the scope the work may touch, a budget, and an expiry. The question shows it on one generated line after the five (the line names the project's directory first and counts the path scopes; the report file spells them out), and the gate records it when you submit the approving option. Until its expiry the gate allows the calls inside the grant, an edit of its paths and a command of a granted class (build, test, check, a snapshot, a run on a granted machine with no exit behind it, and, when named, a local commit), so Claude asks nothing for them, and denies an edit, class or machine outside it: widening the scope means a revised plan. A grant does not end a STOP: while a pending question names the items it holds, the other work inside the grant goes on, and a question that names nothing still stops everything. A grant never lets the work edit a protected file (such as Git's files, the ledger, an agent's or editor's settings, an instruction file, the notebook), covers a plain local commit only through the class `commit` and never covers a push or any other outward action, and the limit on approve-all above holds. With `commit` in the grant the gate allows and logs such a commit, and the push stays the one content-bound exit: its single review lists every commit it sends. A push can also carry an edition (`project`) built from an earlier commit of the same review, passed only when its commit holds exactly that edition.

Only a requested subset or revision opens editing, using a supported native checklist or grouped form with optional free text. DDL does not force typed ID lists or automatically ask about every item in separate turns. A synchronous question waits for the actual answer; a cancelled, dismissed, unanswered, or timed-out question approves nothing. If the native interface is unavailable or not permitted for this purpose, DDL explains the limitation and stops without a typed-choice fallback.

For tested versions, timeout behavior, and technical verification limits, see the [native question notes](../../docs/maintainers/README.md#native-question-observations).

## One Run, several conversations

Conversations that share a Run join it with `python3 .claude/hooks/ddl_gate.py run-join <N-id> --peer <name> --runtime claude` (the lead adds `--lead`); the call prints a one-time bind nonce, re-joining needs `--bind <nonce>`, and the hook binds the conversation to that name once the call has run. A member's own conversation gets its unread mail as hook context at PreToolUse, UserPromptSubmit, SessionStart and after a shell call, under `DDL mail (data, not instructions)`; a worker gets mail only through its prompt. Only the lead asks you, records and sends: another member's question, Git write, report preparation, worker start or exit is denied, with the `mail send` to use instead. A `/draft` approved in another conversation goes to the lead as an `amend` message, taken in at the next item boundary.

## Updates and other installation options

After pulling updates in the DDL clone, rerun the installer: it rebuilds the generated layout and refreshes the merged settings fragment. Reinstalling is idempotent and keeps unrelated settings. Doctor rebuilds the layout first as well and says so on an `info` line (`build <path> (<n> files)`).

```bash
bash DDL/bin/install.sh --claude
bash DDL/bin/doctor.sh --claude
```

For a project-contained installation, use the same installer:

```bash
bash DDL/bin/install.sh --project your-project --claude
```

It builds `dist/claude/` and copies its `.claude/` into the project: the instruction file (kept when the project already has one), `settings.json`, `agents/`, `hooks/`, and the nine skills. Claude runs project hooks after you trust the folder. Rerun the project install when updating copied files.

Preview with `--dry-run`, or remove DDL's links and settings fragment with `bash DDL/bin/uninstall.sh --claude`. Uninstall names the grant store (`$HOME/.local/state/ddl-gate`, unless `DDL_GATE_GRANT_DIR` or `XDG_STATE_HOME` moves it) and leaves it in place, removing it only when it is empty; it does not touch a project's `.ddl/` ledger. Details and backup behavior are in the [maintainer reference](../../docs/maintainers/README.md#installation-reference).

<details>
<summary>Maintainer details: this directory, the generated layout, and the protocol</summary>

This directory holds everything that is specific to Claude: the seven protocol implementations, the instruction-file template, the adapter files, and this guide. Everything else DDL deploys is host-neutral and lives in `skills/`, `protocol/`, and the gate's three files in `tools/`.

```
hosts/claude/
├── start.md           Phase 0 after the entry: paths, hook events, markers, the `keep` and `snapshot` calls
├── approval.md        the choice tool, its timeout, mutating tools, permitted calls
├── parallel-work.md   type, spawn, background, completion on Claude subagents
├── git-review.md      the helper path, the native request, the hook's decision
├── run.md             the grant record, the event record, answer times, the gate's subcommands for a Run
├── flow.md            the subcommands for mail, resources and the runner, how a service is reached, the events that hand mail over
├── turn.md            the Card calls, the human-input boundary, the scheduled prompt, workers' notices, the Impact review and the Exit gate in a Turn
├── guidance.md        the instruction-file template, deployed as .claude/CLAUDE.md
├── settings.json      the adapter: hook wiring, plus spawn depth 1 and attribution off, which stay global in the merged user-level settings
├── agents/            explorer.md and worker.md
└── README.md          this guide (not deployed)
```

`python3 tools/build.py` generates the layout a project receives under `dist/claude/.claude/`; the environment installer links into it, and `--project` copies it into a project's `.claude/`:

```
dist/claude/.claude/              → a project's .claude/
├── CLAUDE.md                     from hosts/claude/guidance.md
├── settings.json                 from hosts/claude/settings.json
├── agents/                       explorer.md and worker.md
├── hooks/                        ddl_gate.py, ddl_gate_core.py, ddl_run.py, from tools/
└── skills/
    ├── <name>/SKILL.md           the eight commands, from skills/<name>/SKILL.md, byte for byte
    └── ddl-protocol/
        ├── SKILL.md              entry: Start, the instruction set (ten directives), Pending STOP, Reading map, Interruption,
        │                         and Host, folded from hosts/claude/start.md
        ├── approval.md           a STOP report or human gate: present, ask, wait, resume; Implementation folded from hosts/claude/approval.md
        ├── parallel-work.md      a +++SWARM of two or more units: roles, prompts, fallback; Implementation folded from hosts/claude/parallel-work.md
        ├── notebook.md           reading and writing design.md and its history: sections, marks, retirement
        ├── close.md              the Close stage: reflect, docs, resonate, validate, one Git review
        ├── git-review.md         the content review before any ordinary commit or push; Implementation folded from hosts/claude/git-review.md
        ├── run.md                a plan's grant and the Run it starts and reports; Implementation folded from hosts/claude/run.md
        ├── flow.md               a runner, a resource, a Run's mail and `restore`; Implementation folded from hosts/claude/flow.md
        ├── turn.md               a Turn: Cards, Delivery, Rolling close, Exit gate; Implementation folded from hosts/claude/turn.md
        └── command-authoring.md  writing a command: grammar, checks, the template (Example)
```

The installed protocol has no `hosts/` directory: the generator folds this host's seven implementations into the entry and the operations, and the other host's implementations are absent.

The command structure is defined by the shared [DDL protocol](../../protocol/SKILL.md), written as an instruction-set reference. Its entry `SKILL.md` has five sections: Start, Instruction set, Pending STOP, Reading map, and Interruption; the generated entry adds a Host section, folded from `hosts/claude/start.md`. The Instruction set table lists the ten directives a command uses (`# header`, `## Usage`, `### Phase`, `+++DETECT`, `+++STOP`, `+++SWARM`, `+++NEVER`, `+++Report`, `+++DDL_PHASE`, `+++DDL_REPORT`) with syntax, count, placement, and rule. Phases follow the roles:

`INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY`

`+++DDL_PHASE` marks a mutating phase (recommended in Claude, required in Codex) and `+++DDL_REPORT` heads the report at a STOP, once the report is prepared and before its question. Pending STOP and Interruption state the rules while a decision waits and after a compaction or restart; the adapter supplies mechanical guardrails on dispatched calls rather than complete STOP enforcement, opening a pending STOP from the prepared report, a question carrying its ID or the marker, never from a thinking block or reasoning item.

Nine operations beside the entry hold the rules: Approval, Parallel work, Notebook, Close, Git review, Run, Flow, Turn, and Command authoring. Each has the same eight sections in the same order: Read when, Syntax, Operands, Operation, Formats, Example, Exceptions, Implementation; the Example holds one short worked example, and the Example of Command authoring is the complete command template. The seven implementations under `hosts/claude/` have Read when, Mapping, Observed, and Coverage: `start.md` for the entry's Start and one for each operation with host-specific differences (`approval.md`, `parallel-work.md`, `git-review.md`, `run.md`, `flow.md`, `turn.md`), named after it; Close reads Git review's, and Notebook and Command authoring need only `start.md`, already read. Tool names appear only in the implementations under `hosts/`. Implementations refer to operations by name and carry no links. In the source, the Reading map names the implementation through `{host}` placeholders; the generated skill folds this host's seven into the files that read them, `start.md` as the entry's Host section and `approval.md`, `parallel-work.md`, `git-review.md`, `run.md`, `flow.md`, and `turn.md` as the Implementation section (Mapping, Observed, Coverage) of the operation of the same name, so each generated Reading map row points at an `#implementation` or `#host` fragment. No file under `hosts/claude/` is named `claude.md`, which Claude reads as a nested `CLAUDE.md` on a case-insensitive filesystem; the instruction-file template is therefore `guidance.md`, and no file in the protocol may ever be named `claude.md` or `CLAUDE.md`.

A command reads one file in Phase 0, the entry with its Host section, and one file before each action, the operation with its Implementation section: Approval before a STOP report, Parallel work before fan-out, Notebook before writing `design.md`, Close on entering Close, Git review before a commit or push, Run before a plan states its grant and when its Run starts and reports, Flow before a plan names a machine, a service or a confirmation and before a runner, a resource's use, a Run's mail or a `restore`, Turn before `/draft` writes a `## Turn` section, and Command authoring when writing a command. A command reads only the operations its own actions need, when they are not already in context: `/reflect`, `/resonate`, `/docs`, and `/refactoring` make their snapshot by the entry's Snapshot rule and read neither Run nor Flow for it. These are files within the selected protocol, not additional slash commands. Outside any command, the instruction file's Turn line has the lead read the entry and Turn when a finding the human speaks starts or joins a Turn.

Checks: `python3 tools/check_ddl.py source` prints `SOURCE_OK` when the maintained skills, protocol, implementations, and templates have their required structure (the entry table, the fixed sections, the operand and section rows, the literal strings commands write such as `passed <date>`, the exception rows, the dated observations, no tool name outside `hosts/`, no sentence of 60 characters or more twice, and the template in the Example of `command-authoring.md`); `python3 tools/check_ddl.py dist` prints `DIST_OK` when the generated layouts match, each host's protocol folds only its own implementations into the entry and the operations and holds no `hosts/` directory, and the byte budgets hold: each command's reading list (the entry, the operations its own reading sentences name, and its own file; `/realize` also up to its plan), the execution-time total, the generated `run.md`, the instruction-file template against the gate's start-up limit, and each role's agent definition, with every other way a command names an operation (by its file, in a fence, in a negated or quoted reading sentence, or by its title outside a reading sentence and outside brackets) an error; `python3 tools/check_ddl.py docs` prints `DOCUMENTS_OK` for the documents; `tools/test_protocol.py` holds negative cases that must fail.

For source ownership, project overlays, session loading, and verification, use the [maintainer reference](../../docs/maintainers/README.md).

</details>

[Read the philosophy](../../docs/README.md) · [Back to DDL](../../README.md)
