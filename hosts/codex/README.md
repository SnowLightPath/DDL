# DDL for Codex

Use DDL in the **Codex GUI** to describe what you want, review recommendations together, and keep the design aligned with the code.

> [!NOTE]
> **CLI notice:** The tested Codex CLI cannot accept approval choices after a response ends, and a prompt given to `codex exec` or `codex exec resume` does not end a pending STOP.
>
> Use the GUI for decisions that need approval: DDL keeps the response running there, with Codex's `sleep` tool, and waits in it for your answer. See [supported use and limitations](#host-limits).

## Quick start

Install once; Python 3 is required.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh --codex
```

If Codex asks about new hooks, review them in `/hooks` before relying on their enforcement.

For a project without an `AGENTS.md`, add the template:

```bash
cp DDL/hosts/codex/guidance.md your-project/AGENTS.md
```

If `AGENTS.md` already exists, merge the DDL guidance rather than overwriting it. A project used from both Codex and Claude Code carries both instruction files: `AGENTS.md`, and `.claude/CLAUDE.md` or `CLAUDE.md`. Open the project in your Codex GUI and invoke a skill in the prompt:

```text
$draft Search with a Retry button
```

Review the draft before saving it. Use `$realize` when you are ready to review an implementation plan; it ends with the Close stage, which reflects the result into the design, moves the finished stages with their outcome to the history file `design-history.md`, brings the documents up to date, validates, and asks for one Git review before committing. `$reflect` remains available on its own. Start with `$draft` rather than creating an empty `design.md`.

## Skills

| Skill | Use it to… |
|---|---|
| `$draft` | Describe the experience and review the design before saving |
| `$realize` | Implement an approved plan and close the work with one Git review |
| `$reflect` | Align the design with the implementation |
| `$validate` | Run project checks and mechanical acceptance gates |
| `$resonate` | Reconcile multilingual documents |
| `$docs` | Review and correct documentation |
| `$refactoring` | Review code quality and refactor |
| `$commit` | Close the work and commit verified changes; `$commit remote` also proposes a push |

`$reflect`, `$resonate`, `$docs`, and `$refactoring` take a snapshot, apply their reversible changes inside their own targets, then report what they applied and the snapshot that undoes it; a change to a Binding Decision, a principle or behavior stops for your choice first. `draft` and `realize` accept a feature; `reflect`, `resonate`, `docs`, and `refactoring` accept a path; `validate` accepts a scope. `ddl-protocol` may appear in the skill list; the command skills read it, and you do not invoke it yourself.

## Scope

The hook acts only in a DDL project: one whose instruction file (`AGENTS.md`, `CLAUDE.md`, or `.claude/CLAUDE.md`, searched from the working directory up to the repository root or `$HOME`) contains the line `→ DDL-PROTOCOL`. The template above carries that line; the presence of `design.md` decides nothing. In any other project the hook returns at once on every event: no STOP state, no Git review, no notebook outline written or injected, and `git commit` and `git push` run as usual. The decision is cached for the session and recomputed at each prompt and session start. `python3 .codex/hooks/ddl_gate.py status` (the same file sits under `$HOME/.codex/hooks/` with the environment install) prints one line saying whether the current directory is a DDL project and which file and line decided, followed by the grant's lines when one is recorded; `bash DDL/bin/doctor.sh --codex` prints the same lines. Where a DDL project has no instruction file for one of the hosts, the SessionStart hook tells that host's session, and `status` and doctor name the missing file on a line of this form: `Instruction file: none for codex (AGENTS.md); the marker is in .claude/CLAUDE.md:5`.

A session in a DDL project starts with the notebook's outline, not the whole `design.md`. The gate derives the outline from the notebook: a first line with the notebook's name, hash and size, the title, Intent, Direction and Acceptance Gates whole, each scene's heading and opening with the heading sentence of each item (an item is a numbered list item or a paragraph, and its heading sentence is the bold text it opens with), every line of the Binding Decisions (a table row loses only its last cell, the Source, and no decision is dropped or shortened), Scopes, the first sentence of each principle, and one list item naming each Validation check, each with the notebook's line numbers. Before work that touches a section, the agent reads its body in `design.md` at the lines the outline gives. A notebook in which no item under Experience opens with a bold sentence, or whose outline would be three quarters of its size or more, has no outline and is injected whole.

The line under `## Notebook` of the instruction file decides the form in which the notebook loads, and it means the same on every host: a path under `.ddl/outline/` asks for the outline, and a line that names the notebook itself loads the whole notebook, which is the way back to it when a session is found to have missed something by reading the outline. On Codex the SessionStart hook takes the form from the line of the project's `AGENTS.md` and injects the notebook in that form, as additional context at every SessionStart event, after a compaction too, when the hook is enabled and trusted: the outline derived at that moment, under the header `# <notebook> outline (injected by the DDL adapter; it stays in context)`, for a line such as `@.ddl/outline/design.md`, or the whole notebook for `@design.md`. Which file is the notebook stays what the project's deciding instruction file names, the first found that marks the DDL project, whichever host's it is. Codex takes the form from the line of `AGENTS.md`, never from the line of a `CLAUDE.md`; without that file or the line, which the template does not carry, the hook injects the outline of the notebook the project's deciding instruction file names, else of the nearest `design.md` at or above the working directory. Where the line names the notebook itself, `bash DDL/bin/doctor.sh --codex` says so on an information line. The gate also keeps the outline at `.ddl/outline/<the notebook's path>` at the root of the project's main work tree, for the host that imports it. Only the gate writes that file: at a session start, a prompt and a stop it rewrites the file when it is missing or its content differs from what the gate derives then, and it removes the file when the notebook the instruction file names does not exist.

In an untrusted project, with the hook disabled or on a host that runs no hooks, nothing is injected and each command reads `design.md` itself when it starts; a notebook changed during a session shows in what is injected at the next start or compaction. The [maintainer reference](../../docs/maintainers/README.md#project-overrides-and-session-context) records what was observed of this loading.

`report` on the same file prints four count lines for a session or a Run: the questions asked (approved, revised, timed out), the minutes the work waited for your answers (with the median and the longest wait), the gate's own denials, and the recorded grant with its expiry. For a Run the report adds the `Records`, `Mail`, `Flow`, `Context` and `Traffic` lines and the questions it still waits on; `report --kinds` counts the project's questions by kind, with the promotion and demotion candidates a plan shows. Select with `--run <N-id>`, `--session <id>`, or `--transcript <file> --runtime codex`; the labels are Japanese unless `--language en` is given, and a count that cannot be derived prints `not measured` (`未計測`), never an estimate. With `--run` or `--session`, run from inside the project, the counts come from the ledger the gate keeps in `.ddl/` at the root of the project's main work tree; with `--transcript` they come from that conversation record, and the denials read `not measured`. `.ddl/` ignores itself and is never committed; outside a DDL project the gate writes none.

`context` on the same file, with the same three selectors, prints one JSON object of how the context was used: the lead's requests and input (first, median, 95th percentile, largest; from the host's recorded usage), the share read from cache, each compaction, the workers' count and input, a Run's runner workers, and the traffic in bytes (shell output, file reads, what was written into commands, writes and worker prompts, and worker handoffs). It reads only and needs no grant, a value that cannot be derived prints `not measured` (on Codex the file reads and the worker handoffs among them), and `context --startup --runtime codex [--cwd <dir>]` prints the byte sizes of what a session in that project starts with (the notebook as it loads, the injection's header line included; the instruction files; the installed skills' descriptions, which count the skills your settings switch off, since the gate reads no settings file and says `"switchedOff": "not measured"`; the memory index is Claude's and prints `not measured` here), with the gate's limits and the names of those over their limit. Of the notebook it says `notebookLine` (what the line under `## Notebook` of `AGENTS.md` names: `outline`, `notebook` or `none`, and `none` still means the outline on Codex), `notebookForm` (what loads: `outline` or `whole`) and `notebookWhole` (the whole notebook's bytes), and for an outline over its limit `notebookSections` and `notebookScenes`, the bytes each section and each scene takes of it. `context --check [--cwd <dir>]` compares that material with the gate's limits for both hosts in one call: it prints `CONTEXT_OK` when nothing it measured is over its limit, else one line per material (`<host> <material>: <n> of <limit> B`) and exits 1, and it names a limited material it could not measure on a `not measured:` line; a notebook it could not measure is exit status 1 and never `CONTEXT_OK`.

`keep [--run <N-id>] -- <command>` on the same file runs a build, test or check command (it refuses any other), saves its whole output with a hash in the ledger (the Run's `out/` directory, else `.ddl/out/`) and prints a digest of at most 8,000 bytes: the exit status, the counts the output states, the saved file, the failures and warnings, and a last line saying what was left out. The call exits with the command's own status, and the hook decides it as it would decide the command alone. Use it for any build, test or check whose output may be long: the whole output is saved, and the model reads the digest instead of what the host would pass on.

## Before recording or sending changes

The agent shows the final staged diff, exact commit message, and any requested push destination in one Git review. Approve the ready set once through the native choices. A ready commit and its push share that approval; files and languages do not get separate questions. Before that review, the Close stage brings `design.md`, its history file, and the documents up to date, so the commit is the last step and no skill follows it.

The hook independently checks the actual contents and submitted choice before ordinary `git commit` and `git push` calls. A general reply or an earlier implementation approval supplies no Git permission. Changed contents, message, destination, or an unprovable answer stop the Git action. Git reads remain available. A native permission policy that shows no command prompt does not skip this content check. When Codex asks permission for the reviewed commit or push, the hook answers it, so Codex asks nothing more after your answer; DDL installs no Codex rule.

Doctor also audits the exits: `bash DDL/bin/doctor.sh --codex` names each allowing `prefix_rule` in `$HOME/.codex/rules/*.rules` that lets an exit through unasked (a push, a pull request or release command, a transfer to another machine, a branch-moving git command) or that wraps any command, and says when `$HOME/.codex/config.toml` never asks and sandboxes nothing. The audit reads the rules as text and runs nothing, and it reads only those files. A finding is information: the hook's review of `git commit` and `git push` holds either way; narrow or remove a listed rule if you want the host to ask (the `config.toml` remark is never counted). It is a separate tally and does not change doctor's result; with `--strict` its findings count as not OK.

## Decision points

At a required STOP, the report gives one overall recommendation and a visible numbered set of compatible actions with stable IDs. Material impacts, risks, and unknowns stay visible; the complete report, with the detailed evidence, is written to a file before the question. The native question itself carries five lines: what to decide, the recommendation and its reason, the consequence, a confirmation ID, and the absolute path of that report file. It alone is enough to decide, even where the chat text does not reach you. The whole displayed ready set is one review, even when it contains several proposals.

One native interaction offers **approve all current recommendations**, **choose a subset or request changes**, or **hold**, with optional free text. An explicit approve-all covers exactly the displayed ready set and its recommended resolutions, without another approval per file, item, or section. It covers no undisplayed or future work, later STOP, unconfirmed outward action, or silent change to a Binding Decision.

A `$realize` plan also names a grant: the scope the work may touch, a budget, and an expiry. The question shows it on one generated line after the five (the line names the project's directory first and counts the path scopes; the report file spells them out), and the gate records it when you submit the approving option. Until its expiry the gate allows the calls inside the grant, an edit of its paths and a command of a granted class (build, test, check, a snapshot, a run on a granted machine with no exit behind it, and, when named, a local commit), by answering Codex's permission request for them, and denies an edit, class or machine outside it: widening the scope means a revised plan. A grant does not end a STOP: while a pending question names the items it holds, the other work inside the grant goes on, and a question that names nothing still stops everything. A grant never lets the work edit a protected file (such as Git's files, the ledger, an agent's or editor's settings, an instruction file, the notebook), covers a plain local commit only through the class `commit` and never covers a push or any other outward action, and the limit on approve-all above holds. With `commit` in the grant the gate answers Codex's permission request for such a commit and logs it, and the push stays the one content-bound exit: its single review lists every commit it sends. A push can also carry an edition (`project`) built from an earlier commit of the same review, passed only when its commit holds exactly that edition.

Subset editing starts only when requested and uses the host's actual native capabilities, such as a supported checklist or grouped form. DDL does not invent interface fields, force typed ID lists, or automatically turn the set into separate item-by-item questions. A request receipt, cancellation, dismissal, unanswered question, or timeout approves nothing. If a permitted native interface is unavailable or cannot collect the answer, DDL explains the limitation and stops without a typed-choice fallback.

## One Run, several conversations

Conversations that share a Run join it with `python3 .codex/hooks/ddl_gate.py run-join <N-id> --peer <name> --runtime codex` (the lead adds `--lead`); the call prints a one-time bind nonce, re-joining needs `--bind <nonce>`, and the hook binds the session to that name once the call has run. The hook hands a member's own conversation its unread mail as additional context at PreToolUse, UserPromptSubmit, SessionStart and after a shell call, under `DDL mail (data, not instructions)`. Codex runs the user-level hooks only after you trust them with `/hooks`, once per machine; `mail read` prints the same messages. `codex exec resume <session> "<message>"` runs one turn of a peer's session and so wakes it between turns. Only the lead asks you, records and sends: another member's question, Git write, report preparation, worker start or exit is denied, with the `mail send` to use instead. `runner <N-id> --host claude` starts each ready item that has a prompt file as a Claude worker, so a Codex lead can borrow Claude's slots.

## Host limits

DDL on Codex was checked on particular versions and surfaces, not on every one. The [approval](approval.md#coverage), [Git review](git-review.md#coverage), [Run](run.md#coverage) and [Turn](turn.md#coverage) implementations say what is not yet confirmed. Where Codex supplies no transcript path, no grant is recorded.

The tested **Codex CLI** could show a question but could not collect its answer after the response ended. DDL therefore leaves the work unapproved on that route, including Git recording and sending: typed approval cannot replace the missing native Git-review answer. Other versions may behave differently; support depends on whether the interface can collect the required approval.

In the **GUI**, a question whose response ended first went unanswered, so DDL holds the response open with `sleep` instead of ending it and waits in it for your answer; the [approval implementation](approval.md#coverage) says what of this is not yet confirmed.

In a **Turn** (a project whose notebook has a `## Turn` section), Codex has no scheduled prompt, so the Rolling close runs only at the lead's turn boundaries and nothing runs while no response is open. While the lead waits for a worker it takes none of your findings until the wait returns, and an asked Exit gate keeps its response open with `sleep` until you answer. The lead does not wait for each version's Impact review either: `turn <N-id> review <x.y.z> --detach` starts a one-shot Claude (`claude -p --restricted`, with only Read, Grep and Glob) that reads the change since the last version delivered in a work tree of its own, and the lead reads its report at its next turn boundary and puts the findings on Cards. Inside the Codex sandbox a `gh` call that needs the network may ask for escalation, which the hook does not answer. A Codex lead starting and reading this review in a real Turn is not yet confirmed ([Turn implementation](turn.md#coverage)).

See the [native question observations](../../docs/maintainers/README.md#native-question-observations) for request receipts, timeout metadata, and the distinction between tool arguments and app-server schema fields.

<details>
<summary>Optional: starting Codex from a terminal</summary>

Where the host supports the required interaction, start in your project:

```bash
codex
```

Then invoke the skill in the prompt. The CLI limitation above still applies; starting the CLI does not make that approval route available.

</details>

## Updates and other installation options

After pulling updates in the DDL clone, rerun the installer: it rebuilds the generated layout and refreshes the merged settings fragment and the two copied agent files. Reinstalling is idempotent and keeps unrelated settings. Doctor rebuilds the layout first as well and says so on an `info` line (`build <path> (<n> files)`).

```bash
bash DDL/bin/install.sh --codex
bash DDL/bin/doctor.sh --codex
```

For a project-contained installation, use the same installer:

```bash
bash DDL/bin/install.sh --project your-project --codex
```

It builds `dist/codex/` and copies it into the project's root: `AGENTS.md` (kept when the project already has one), the adapter under `.codex/`, and the nine skills under `.agents/skills/`. Codex loads project configuration only for a trusted project; review and trust the hooks in `/hooks` when the host asks. Rerun the project install when updating copied files.

Preview with `--dry-run`, or remove DDL's links, its copied agent files and the settings fragment with `bash DDL/bin/uninstall.sh --codex`; an agent file you changed is kept and named. Uninstall names the grant store (`$HOME/.local/state/ddl-gate`, unless `DDL_GATE_GRANT_DIR` or `XDG_STATE_HOME` moves it) and leaves it in place, removing it only when it is empty; it does not touch a project's `.ddl/` ledger. Details and backup behavior are in the [maintainer reference](../../docs/maintainers/README.md#installation-reference).

<details>
<summary>Maintainer details: this directory, the generated layout, and the protocol</summary>

This directory holds everything that is specific to Codex: the seven protocol implementations, the instruction-file template, the adapter files, and this guide. Everything else DDL deploys is host-neutral and lives in `skills/`, `protocol/`, and the gate's three files in `tools/`.

```
hosts/codex/
├── start.md           Phase 0 after the entry: paths, hook events, markers, the `keep` and `snapshot` calls
├── approval.md        the choice tool, receipt and selector limits, mutating tools, permitted calls
├── parallel-work.md   type, spawn, background, completion on Codex subagents
├── git-review.md      the helper path, the native request, the hooks' decision
├── run.md             the grant record, the event record, answer times, the gate's subcommands for a Run
├── flow.md            the subcommands for mail, resources and the runner, how a machine and a service are reached, how mail arrives and wakes a peer
├── turn.md            the Card calls, the input boundary, the Rolling close at turn boundaries, the wait for workers, the Impact review and the Exit gate in a Turn
├── guidance.md        the instruction-file template, deployed as AGENTS.md
├── hooks.json         the adapter's hook wiring
├── config.toml        the agent cap that matches SWARM max: 5
├── agents/            explorer.toml and worker.toml
└── README.md          this guide (not deployed)
```

`python3 tools/build.py` generates the layout a project receives under `dist/codex/`; the environment installer links into it, except the two agent files, which it copies behind one marker comment line because Codex does not follow a symlinked agent file, and `--project` copies it into a project's root:

```
dist/codex/                       → a project's root
├── AGENTS.md                     from hosts/codex/guidance.md
├── .codex/
│   ├── config.toml               from hosts/codex/config.toml
│   ├── hooks.json                from hosts/codex/hooks.json
│   ├── hooks/                    ddl_gate.py, ddl_gate_core.py, ddl_run.py, from tools/
│   └── agents/                   explorer.toml and worker.toml
└── .agents/skills/
    ├── <name>/SKILL.md           the eight skills, from skills/<name>/SKILL.md with /name turned into $name
    ├── <name>/agents/openai.yaml no implicit invocation, generated for every skill
    └── ddl-protocol/
        ├── SKILL.md              entry: Start, the instruction set (ten directives), Pending STOP, Reading map, Interruption,
        │                         and Host, folded from hosts/codex/start.md
        ├── agents/openai.yaml    read in Phase 0, never invoked
        ├── approval.md           a STOP report or human gate: present, ask, wait, resume; Implementation folded from hosts/codex/approval.md
        ├── parallel-work.md      a +++SWARM of two or more units: roles, prompts, fallback; Implementation folded from hosts/codex/parallel-work.md
        ├── notebook.md           reading and writing design.md and its history: sections, marks, retirement
        ├── close.md              the Close stage: reflect, docs, resonate, validate, one Git review
        ├── git-review.md         the content review before any ordinary commit or push; Implementation folded from hosts/codex/git-review.md
        ├── run.md                a plan's grant and the Run it starts and reports; Implementation folded from hosts/codex/run.md
        ├── flow.md               a runner, a resource, a Run's mail and `restore`; Implementation folded from hosts/codex/flow.md
        ├── turn.md               a Turn: Cards, Delivery, Rolling close, Exit gate; Implementation folded from hosts/codex/turn.md
        └── command-authoring.md  writing a skill: grammar, checks, the template (Example)
```

The installed protocol has no `hosts/` directory: the generator folds this host's seven implementations into the entry and the operations, and the other host's implementations are absent.

The skill structure is defined by the shared [DDL protocol](../../protocol/SKILL.md), written as an instruction-set reference and rendered for Codex by the generator. Its entry `SKILL.md` has five sections: Start, Instruction set, Pending STOP, Reading map, and Interruption; the generated entry adds a Host section, folded from `hosts/codex/start.md`. The Instruction set table lists the ten directives a skill uses (`# header`, `## Usage`, `### Phase`, `+++DETECT`, `+++STOP`, `+++SWARM`, `+++NEVER`, `+++Report`, `+++DDL_PHASE`, `+++DDL_REPORT`) with syntax, count, placement, and rule. Phases follow the roles:

`INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY`

`+++DDL_PHASE` is required before a mutating phase (recommended in Claude) and `+++DDL_REPORT` heads the report at a STOP, once the report is prepared and before its question. Pending STOP and Interruption state the rules while a decision waits and after a compaction or restart; the adapter supplies mechanical guardrails on dispatched calls rather than complete STOP enforcement, opening a pending STOP from the prepared report, a question carrying its ID or the marker, never from a thinking block or reasoning item.

Nine operations beside the entry hold the rules: Approval, Parallel work, Notebook, Close, Git review, Run, Flow, Turn, and Command authoring. Each has the same eight sections in the same order: Read when, Syntax, Operands, Operation, Formats, Example, Exceptions, Implementation; the Example holds one short worked example, and the Example of Command authoring is the complete command template. The seven implementations under `hosts/codex/` have Read when, Mapping, Observed, and Coverage: `start.md` for the entry's Start and one for each operation with host-specific differences (`approval.md`, `parallel-work.md`, `git-review.md`, `run.md`, `flow.md`, `turn.md`), named after it; Close reads Git review's, and Notebook and Command authoring need only `start.md`, already read. Tool names appear only in the implementations under `hosts/`. Implementations refer to operations by name and carry no links. In the source, the Reading map names the implementation through `{host}` placeholders; the generated skill folds this host's seven into the files that read them, `start.md` as the entry's Host section and `approval.md`, `parallel-work.md`, `git-review.md`, `run.md`, `flow.md`, and `turn.md` as the Implementation section (Mapping, Observed, Coverage) of the operation of the same name, so each generated Reading map row points at an `#implementation` or `#host` fragment. No file under `hosts/codex/` or `hosts/claude/` is named `claude.md`, which Claude reads as a nested `CLAUDE.md` on a case-insensitive filesystem; the instruction-file template is therefore `guidance.md`, and no file in the protocol may ever be named `claude.md` or `CLAUDE.md`.

A skill reads one file in Phase 0, the entry with its Host section, and one file before each action, the operation with its Implementation section: Approval before a STOP report, Parallel work before fan-out, Notebook before writing `design.md`, Close on entering Close, Git review before a commit or push, Run before a plan states its grant and when its Run starts and reports, Flow before a plan names a machine, a service or a confirmation and before a runner, a resource's use, a Run's mail or a `restore`, Turn before `$draft` writes a `## Turn` section, and Command authoring when writing a skill. A skill reads only the operations its own actions need, when they are not already in context: `$reflect`, `$resonate`, `$docs`, and `$refactoring` make their snapshot by the entry's Snapshot rule and read neither Run nor Flow for it. These are files within the selected protocol, not additional `$` commands. Outside any skill, the instruction file's Turn line has the lead read the entry and Turn when a finding the human speaks starts or joins a Turn.

Checks: `python3 tools/check_ddl.py source` prints `SOURCE_OK` when the maintained skills, protocol, implementations, and templates have their required structure (the entry table, the fixed sections, the operand and section rows, the literal strings skills write such as `passed <date>`, the exception rows, the dated observations, no tool name outside `hosts/`, no sentence of 60 characters or more twice, and the template in the Example of `command-authoring.md`); `python3 tools/check_ddl.py dist` prints `DIST_OK` when the generated layouts match, each host's protocol folds only its own implementations into the entry and the operations and holds no `hosts/` directory, and the byte budgets hold: each skill's reading list (the entry, the operations its own reading sentences name, and its own file; `$realize` also up to its plan), the execution-time total, the generated `run.md`, the instruction-file template against the gate's start-up limit, and each role's agent definition, with every other way a skill names an operation (by its file, in a fence, in a negated or quoted reading sentence, or by its title outside a reading sentence and outside brackets) an error; `python3 tools/check_ddl.py docs` prints `DOCUMENTS_OK` for the documents; `tools/test_protocol.py` holds negative cases that must fail.

For source ownership, configuration, session loading, and verification, use the [maintainer reference](../../docs/maintainers/README.md).

</details>

[Read the philosophy](../../docs/README.md) · [Back to DDL](../../README.md)
