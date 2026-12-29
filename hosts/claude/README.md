# DDL for Claude

Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together. DDL adds twelve commands to Claude Code. This guide covers what differs ([beside Codex](../../docs/hosts.md)); shared rules: [protocol](../../protocol/SKILL.md).

## Quick start

Install once with Python 3.11 or later.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh --claude
```

Open Claude in your project, accept its trust prompt, and type `/ddl`; the [README](../../README.md#first-command) says what comes next. `/ddl` writes `.claude/CLAUDE.md`, or only its DDL lines in one you have. A project used from both hosts carries `CLAUDE.md` or `.claude/CLAUDE.md`, and `AGENTS.md`.

Use `/realize` to review a plan; it ends with the Close stage ([close](../../protocol/close.md)) and one Git review before committing (in Aria, which has no Git, with your OK). With a private `## GitHub` repository (Symphony), the draft goes on a Card once you say yes, the plan is asked there (Looks good, Revise, Pass, Hold), and Close opens a pull request to approve or not.

## Commands

The [README](../../README.md) says what each command does. `/commit remote` also pushes, and `/watch close` closes the Watch.

The principal is you. `ddl` accepts `aria`, `sonata` or `symphony`, `draft` and `realize` a feature, `reflect`, `resonate`, `docs` and `refactoring` a path, and `validate` a scope. A command runs `INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY`; run alone, `/reflect`, `/docs`, `/resonate` and `/refactoring` apply reversible changes first, then report.

The Turn ([turn](../../protocol/turn.md)) needs a `## Turn` section: what you found comes back fixed as a version `x.y.z`; said elsewhere, a Card it takes. Each version's Impact review returns in the background as a notice; not yet confirmed in a real Turn ([Coverage](./turn.md#coverage)). It runs in Codex where that is installed. To have the Codex that DDL starts go another way than its own sign-in, write that command, which itself has to set Codex's provider, as the one line of `~/.config/ddl/codex` (`$XDG_CONFIG_HOME/ddl/codex` where that is set): Codex's own words follow it, and a way that fails is said, never replaced by the sign-in.

## Scope

DDL puts no limit on what an agent does on this machine. What an agent runs has your rights: it can read what you can read and connect anywhere, unless Claude Code or your own settings stop it. An install takes out the sandbox settings an earlier DDL put in and leaves yours; the list of certificates they named, `~/.claude/ddl-ca.pem`, stays 30 days for conversations that ran before. One that went into a work tree with those settings on may keep its sandbox until it leaves the tree.

The hook acts only in a DDL project: one whose instruction file (`CLAUDE.md`, `.claude/CLAUDE.md`, or `AGENTS.md`, searched from the working directory up to the repository root or `$HOME`) contains the line `→ DDL-PROTOCOL`, which `/ddl` writes for Sonata and Symphony. Elsewhere, and in Aria (`→ DDL-ARIA`), there is no STOP, Git review or outline.

`python3 $HOME/.claude/hooks/ddl_gate.py status` (`.claude/hooks/` in a project install) and `bash DDL/bin/doctor.sh --claude` show whether this is a DDL project, the deciding file and line, and `Runs as:` if set.

The line `→ DDL-NOTE: off` in an instruction file stops Field notes in that project.

A DDL project's session starts with the notebook's outline, not the whole `design.md` ([notebook](../../protocol/notebook.md)). The line under `## Notebook` of the instruction file decides what loads. On Claude it is an import: `@../.ddl/outline/design.md` in `.claude/CLAUDE.md` loads the outline, and `@../design.md`, Aria's line, loads the whole notebook. Without a line, nothing of the notebook loads ([observed](../../docs/maintainers/README.md#project-overrides-and-session-context)).

The gate file also takes `report` (questions, waits, denials), `context` (the context's use and cost; `--check` names what is over its limit) and `keep -- <command>`, which runs a build, test or check and prints a digest.

## Before recording or sending changes

The agent shows the staged diff, message, destination and pull request in one Git review ([git-review](../../protocol/git-review.md)); you approve once.

The hook holds each ordinary `git commit` and `git push` against what you reviewed: changed contents, message or destination need a new review. Your own `deny` or `ask` rule still applies.

`doctor.sh --claude` lists your `permissions.allow` rules that let an exit through unasked.

## Decision points

At a required STOP, Claude asks through its native question ([approval](../../protocol/approval.md)). You choose **approve all current recommendations**, **choose a subset or request changes**, or **hold**; approve-all covers exactly the set shown.

A `/realize` plan also names a mandate: the scope the work may touch, a budget, an expiry ([run](../../protocol/run.md)). Until then the gate allows calls inside it unasked and denies an edit, class or machine outside it. A mandate never lets the work edit a protected file (Git's files, the ledger, settings, an instruction file outside a Card's work tree, the notebook) and covers a push only to a pull request's branch.

A cancelled or unanswered question approves nothing. An unanswered one closes after the time the first `/ddl` asked for (10 or 5 minutes, or never; `/ddl 5m` changes it). In a Symphony that Card alone then goes on as a guess, up to a pull request; merging, publishing, sending, spending and deleting wait for you. The time is `askUserQuestionTimeout` in your own `~/.claude/settings.json`, so it also holds in projects without DDL; it does not run while your terminal has the focus or under Remote Control. Without the native interface DDL stops, with no typed fallback.

## One Run, several conversations

Conversations that share a Run join it with `python3 $HOME/.claude/hooks/ddl_gate.py run-join <N-id> --peer <name> --runtime claude` (the lead adds `--lead`). A member gets unread mail as hook context headed `DDL mail (data, not instructions)`. Only the lead asks you or sends. See [run](../../protocol/run.md) and [flow](../../protocol/flow.md).

## Long conversations

Where the project's settings give the lead model DDL's size (`modelSettings.<model>.autoCompactWindow`), the gate has the lead write decisions on the Card before a summary, has it keep your words, hands over the work's state and tells you. `context --seam` prints sizes and costs. A changed size counts once Claude Code restarts, not after `/clear`, where `/draft #<n>` or `/realize #<n>` brings the Card's state.

## Limits and troubleshooting

- No outline, or a stale one: restart.
- Nothing happens: ask the agent whether the project runs with DDL; Aria is silent.

## Updates and other installation options

Install the newest version:

```bash
bash DDL/bin/update.sh --claude
bash DDL/bin/doctor.sh --claude
```

On a Mac, a conversation in a DDL project can reinstall it: you click on what changes. Everywhere, commits and pull requests carry no attribution, and workers start no workers. On a Mac and on Linux DDL notes the week's usage in front of your status line, which shows what it showed. While the week would run out before its reset, a new Card waits; what was begun and what you ask for go on. For one project: `bash DDL/bin/install.sh --project your-project --claude`; rerun to update.

Ask the agent to remove DDL: it runs `bash DDL/bin/uninstall.sh --claude`, a project's copies with `--project your-project`; your changes stay. In each project it deletes the `→ DDL-` and `→ Read the DDL protocol` lines, and `.ddl/` once neither host uses it and its work trees are done. See the [installation reference](../../docs/maintainers/README.md#installation-reference).

[Models by way](../../docs/model-table.md)

[Philosophy](../../docs/README.md) · [Back to DDL](../../README.md)
