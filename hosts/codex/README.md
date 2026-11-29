# DDL for Codex

Use DDL in the **Codex GUI** to describe what you want, review recommendations together, and keep the design aligned with the code.

> [!NOTE]
> **CLI notice:** The tested Codex CLI 0.166.0 Default cannot accept approval choices after a response ends.
>
> Use the GUI for decisions that need approval. See [supported use and limitations](#host-limits).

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

If `AGENTS.md` already exists, merge the DDL guidance rather than overwriting it. Open the project in your Codex GUI and invoke a skill in the prompt:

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

The hook acts only in a DDL project: one whose instruction file (`AGENTS.md`, `CLAUDE.md`, or `.claude/CLAUDE.md`, searched from the working directory up to the repository root or `$HOME`) contains the line `→ DDL-PROTOCOL`. The template above carries that line; the presence of `design.md` decides nothing. In any other project the hook returns at once on every event: no STOP state, no Git review, no notebook injection at session start (the file the instruction file names with an `@<file>` line under `## Notebook`, else the nearest `design.md` at or above the working directory), and `git commit` and `git push` run as usual. The decision is cached for the session and recomputed at each prompt and session start. `python3 .codex/hooks/ddl_gate.py status` (the same file sits under `$HOME/.codex/hooks/` with the environment install) prints one line saying whether the current directory is a DDL project and which file and line decided, followed by the grant's lines when one is recorded; `bash DDL/bin/doctor.sh --codex` prints the same lines.

`report` on the same file prints four count lines for a session or a Run: the questions asked (approved, revised, timed out), the minutes the work waited for your answers (with the median and the longest wait), the gate's own denials, and the recorded grant with its expiry. For a Run the report adds the `Records`, `Mail` and `Flow` lines and the questions it still waits on; `report --kinds` counts the project's questions by kind, with the promotion and demotion candidates a plan shows. Select with `--run <N-id>`, `--session <id>`, or `--transcript <file> --runtime codex`; the labels are Japanese unless `--language en` is given, and a count that cannot be derived prints `not measured` (`未計測`), never an estimate. With `--run` or `--session`, run from inside the project, the counts come from the ledger the gate keeps in `.ddl/` at the root of the project's main work tree; with `--transcript` they come from that conversation record, and the denials read `not measured`. `.ddl/` ignores itself and is never committed; outside a DDL project the gate writes none.

`context` on the same file, with the same three selectors, prints one JSON object of how the context was used: the lead's requests and input (first, median, 95th percentile, largest; from the host's recorded usage), the share read from cache, each compaction, the workers' count and input, a Run's runner workers, and the traffic in bytes (shell output, file reads, what was written into commands, writes and worker prompts, and worker handoffs). It reads only and needs no grant, a value that cannot be derived prints `not measured` (on Codex the file reads and the worker handoffs among them), and `context --startup --runtime codex [--cwd <dir>]` prints the byte sizes of what a session in that project starts with (the notebook, the instruction files, the installed skills' descriptions; the memory index is Claude's and prints `not measured` here).

`keep [--run <N-id>] -- <command>` on the same file runs a build, test or check command (it refuses any other), saves its whole output with a hash in the ledger (the Run's `out/` directory, else `.ddl/out/`) and prints a digest of at most 8,000 bytes: the exit status, the counts the output states, the saved file, the failures and warnings, and a last line saying what was left out. The call exits with the command's own status, and the hook decides it as it would decide the command alone. Without it, codex-cli 0.171.0 gave the model about 40,100 of a command's 50,000 characters, head and tail, and named no file (checked 2026-11-29).

## Before recording or sending changes

The agent shows the final staged diff, exact commit message, and any requested push destination in one Git review. Approve the ready set once through the native choices. A ready commit and its push share that approval; files and languages do not get separate questions. Before that review, the Close stage brings `design.md`, its history file, and the documents up to date, so the commit is the last step and no skill follows it.

The hook independently checks the actual contents and submitted choice before ordinary `git commit` and `git push` calls. A general reply or an earlier implementation approval supplies no Git permission. Changed contents, message, destination, or an unprovable answer stop the Git action. Git reads remain available. A native permission policy that shows no command prompt does not skip this content check. When Codex asks permission for the reviewed commit or push, the hook answers it, so Codex asks nothing more after your answer; DDL installs no Codex rule.

Doctor also audits the exits: `bash DDL/bin/doctor.sh --codex` names each allowing `prefix_rule` in `$HOME/.codex/rules/*.rules` that lets an exit through unasked (a push, a pull request or release command, a transfer to another machine, a branch-moving git command) or that wraps any command, and says when `$HOME/.codex/config.toml` never asks and sandboxes nothing. The audit reads the rules as text and runs nothing, and it reads only those files. A finding is information: the hook's review of `git commit` and `git push` holds either way; narrow or remove a listed rule if you want the host to ask (the `config.toml` remark is never counted). It is a separate tally and does not change doctor's result; with `--strict` its findings count as not OK.

## Decision points

At a required STOP, the report gives one overall recommendation and a visible numbered set of compatible actions with stable IDs. Material impacts, risks, and unknowns stay visible; the complete report, with the detailed evidence, is written to a file before the question. The native question itself carries five lines: what to decide, the recommendation and its reason, the consequence, a confirmation ID, and the absolute path of that report file. It alone is enough to decide, even where the chat text does not reach you. The whole displayed ready set is one review, even when it contains several proposals.

One native interaction offers **approve all current recommendations**, **choose a subset or request changes**, or **hold**, with optional free text. An explicit approve-all covers exactly the displayed ready set and its recommended resolutions, without another approval per file, item, or section. It covers no undisplayed or future work, later STOP, unconfirmed outward action, or silent change to a Binding Decision.

A `$realize` plan also names a grant: the scope the work may touch, a budget, and an expiry. The question shows it on one generated line after the five (the line counts the path scopes; the report file spells them out), and the gate records it when you submit the approving option. Until its expiry the gate allows the calls inside the grant, an edit of its paths and a command of a granted class (build, test, check, a snapshot, a run on a granted machine with no exit behind it, and, when named, a local commit), by answering Codex's permission request for them, and denies an edit, class or machine outside it: widening the scope means a revised plan. A grant does not end a STOP: while a pending question names the items it holds, the other work inside the grant goes on, and a question that names nothing still stops everything. A grant never lets the work edit a protected file (such as Git's files, the ledger, an agent's or editor's settings, an instruction file, the notebook), covers a plain local commit only through the class `commit` and never covers a push or any other outward action, and the limit on approve-all above holds. With `commit` in the grant the gate answers Codex's permission request for such a commit and logs it, and the push stays the one content-bound exit: its single review lists every commit it sends. A push can also carry an edition (`project`) built from an earlier commit of the same review, passed only when its commit holds exactly that edition.

Subset editing starts only when requested and uses the host's actual native capabilities, such as a supported checklist or grouped form. DDL does not invent interface fields, force typed ID lists, or automatically turn the set into separate item-by-item questions. A request receipt, cancellation, dismissal, unanswered question, or timeout approves nothing. If a permitted native interface is unavailable or cannot collect the answer, DDL explains the limitation and stops without a typed-choice fallback.

## One Run, several conversations

Conversations that share a Run join it with `python3 .codex/hooks/ddl_gate.py run-join <N-id> --peer <name> --runtime codex` (the lead adds `--lead`); the call prints a one-time bind nonce, re-joining needs `--bind <nonce>`, and the hook binds the session to that name once the call has run. The hook hands a member's own conversation its unread mail as additional context at PreToolUse, UserPromptSubmit, SessionStart and after a shell call, under `DDL mail (data, not instructions)`. In a live check (2026-11-25) the gate bound a joining Codex conversation, the lead's mail reached it without a command, and a non-lead Codex peer's Git review preparation was denied with the lead-only message. Codex runs the user-level hooks only after you trust them with `/hooks`, once per machine; `mail read` prints the same messages. `codex exec resume <session> "<message>"` runs one turn of a peer's session and so wakes it between turns. Only the lead asks you, records and sends: another member's question, Git write, report preparation, worker start or exit is denied, with the `mail send` to use instead. `runner <N-id> --host claude` starts each ready item that has a prompt file as a Claude worker, so a Codex lead can borrow Claude's slots.

## Host limits

The [approval implementation](approval.md#observed) and [Git review implementation](git-review.md#observed) record the tested desktop versions, dates and Coverage limits. These checks do not establish support for every Codex surface. The [Run implementation](run.md#coverage) lists what is unverified for the grant and the counts on Codex: whether a hook process can write the grant store; where the host supplies no transcript path, no grant is recorded. The [Git review implementation](git-review.md#coverage) adds that the hook's answer to a permission request is unchecked live, as is whether one of your own `prompt` rules still asks after it.

The tested **Codex CLI 0.166.0 Default** could show a question but could not collect its answer after the response ended. DDL therefore leaves the work unapproved on that route, including Git recording and sending: typed approval cannot replace the missing native Git-review answer. Other versions may behave differently; support depends on whether the interface can collect the required approval.

See the [native question observations](../../docs/maintainers/README.md#native-question-observations) for request receipts, timeout metadata, and the distinction between tool arguments and app-server schema fields.

<details>
<summary>Optional: starting Codex from a terminal</summary>

Where the host supports the required interaction, start in your project:

```bash
codex
```

Then invoke the skill in the prompt. The CLI limitation above still applies to version 0.166.0 Default; starting the CLI does not make that approval route available.

</details>

## Updates and other installation options

After pulling updates in the DDL clone, rerun the installer: it rebuilds the generated layout and refreshes the merged settings fragment. Reinstalling is idempotent and keeps unrelated settings. Doctor rebuilds the layout first as well and says so on an `info` line (`build <path> (<n> files)`).

```bash
bash DDL/bin/install.sh --codex
bash DDL/bin/doctor.sh --codex
```

For a project-contained installation, use the same installer:

```bash
bash DDL/bin/install.sh --project your-project --codex
```

It builds `dist/codex/` and copies it into the project's root: `AGENTS.md` (kept when the project already has one), the adapter under `.codex/`, and the nine skills under `.agents/skills/`. Codex loads project configuration only for a trusted project; review and trust the hooks in `/hooks` when the host asks. Rerun the project install when updating copied files.

Preview with `--dry-run`, or remove DDL's links and settings fragment with `bash DDL/bin/uninstall.sh --codex`. Uninstall names the grant store (`$HOME/.local/state/ddl-gate`, unless `DDL_GATE_GRANT_DIR` or `XDG_STATE_HOME` moves it) and leaves it in place, removing it only when it is empty; it does not touch a project's `.ddl/` ledger. Details and backup behavior are in the [maintainer reference](../../docs/maintainers/README.md#installation-reference).

<details>
<summary>Maintainer details: this directory, the generated layout, and the protocol</summary>

This directory holds everything that is specific to Codex: the five protocol implementations, the instruction-file template, the adapter files, and this guide. Everything else DDL deploys is host-neutral and lives in `skills/`, `protocol/`, and the gate's three files in `tools/`.

```
hosts/codex/
├── start.md           Phase 0 after the entry: paths, hook events, markers, the `keep` call
├── approval.md        the choice tool, receipt and selector limits, mutating tools, permitted calls
├── parallel-work.md   type, spawn, background, completion on Codex subagents
├── git-review.md      the helper path, the native request, the hooks' decision
├── run.md             the grant record, the event record, answer times, the gate's subcommands
├── guidance.md        the instruction-file template, deployed as AGENTS.md
├── hooks.json         the adapter's hook wiring
├── config.toml        the agent cap that matches SWARM max: 5
├── agents/            explorer.toml and worker.toml
└── README.md          this guide (not deployed)
```

`python3 tools/build.py` generates the layout a project receives under `dist/codex/`; the environment installer links into it, and `--project` copies it into a project's root:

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
        └── command-authoring.md  writing a skill: grammar, checks, the template (Example)
```

The installed protocol has no `hosts/` directory: the generator folds this host's five implementations into the entry and the operations, and the other host's implementations are absent.

The skill structure is defined by the shared [DDL protocol](../../protocol/SKILL.md), written as an instruction-set reference and rendered for Codex by the generator. Its entry `SKILL.md` has five sections: Start, Instruction set, Pending STOP, Reading map, and Interruption; the generated entry adds a Host section, folded from `hosts/codex/start.md`. The Instruction set table lists the ten directives a skill uses (`# header`, `## Usage`, `### Phase`, `+++DETECT`, `+++STOP`, `+++SWARM`, `+++NEVER`, `+++Report`, `+++DDL_PHASE`, `+++DDL_REPORT`) with syntax, count, placement, and rule. Phases follow the roles:

`INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY`

`+++DDL_PHASE` is required before a mutating phase (recommended in Claude) and `+++DDL_REPORT` heads the report at a STOP, once the report is prepared and before its question. Pending STOP and Interruption state the rules while a decision waits and after a compaction or restart; the adapter supplies mechanical guardrails on dispatched calls rather than complete STOP enforcement, opening a pending STOP from the prepared report, a question carrying its ID or the marker, never from a thinking block or reasoning item.

Seven operations beside the entry hold the rules: Approval, Parallel work, Notebook, Close, Git review, Run, and Command authoring. Each has the same eight sections in the same order: Read when, Syntax, Operands, Operation, Formats, Example, Exceptions, Implementation; the Example holds one short worked example, and the Example of Command authoring is the complete command template. The five implementations under `hosts/codex/` have Read when, Mapping, Observed, and Coverage: `start.md` for the entry's Start and one for each operation with host-specific differences (`approval.md`, `parallel-work.md`, `git-review.md`, `run.md`), named after it; Close reads Git review's, and Notebook and Command authoring need only `start.md`, already read. Tool names appear only in the implementations under `hosts/`. Implementations refer to operations by name and carry no links. In the source, the Reading map names the implementation through `{host}` placeholders; the generated skill folds this host's five into the files that read them, `start.md` as the entry's Host section and `approval.md`, `parallel-work.md`, `git-review.md`, and `run.md` as the Implementation section (Mapping, Observed, Coverage) of the operation of the same name, so each generated Reading map row points at an `#implementation` or `#host` fragment. No file under `hosts/codex/` or `hosts/claude/` is named `claude.md`, which Claude reads as a nested `CLAUDE.md` on a case-insensitive filesystem; the instruction-file template is therefore `guidance.md`, and no file in the protocol may ever be named `claude.md` or `CLAUDE.md`.

A skill reads one file in Phase 0, the entry with its Host section, and one file before each action, the operation with its Implementation section: Approval before a STOP report, Parallel work before fan-out, Notebook before writing `design.md`, Close on entering Close, Git review before a commit or push, Run before a plan states its grant and when its Run starts and reports, and Command authoring when writing a skill. These are files within the selected protocol, not additional `$` commands.

Checks: `python3 tools/check_ddl.py source` prints `SOURCE_OK` when the maintained skills, protocol, implementations, and templates have their required structure (the entry table, the fixed sections, the operand and section rows, the literal strings skills write such as `passed <date>`, the exception rows, the dated observations, no tool name outside `hosts/`, no sentence of 60 characters or more twice, and the template in the Example of `command-authoring.md`); `python3 tools/check_ddl.py dist` prints `DIST_OK` when the generated layouts match, each host's protocol folds only its own implementations into the entry and the operations and holds no `hosts/` directory, and the files read on each path and in total stay within their byte budgets; `python3 tools/check_ddl.py docs` prints `DOCUMENTS_OK` for the documents; `tools/test_protocol.py` holds negative cases that must fail.

For source ownership, configuration, session loading, and verification, use the [maintainer reference](../../docs/maintainers/README.md).

</details>

[Read the philosophy](../../docs/README.md) · [Back to DDL](../../README.md)
