# DDL for Claude

Describe the experience you want, review the plan, and keep the design aligned with the code. DDL adds `/draft`, `/realize`, `/reflect`, and five supporting commands to Claude Code. This guide covers only what is particular to Claude Code; the rules both hosts share are in the [protocol](../../protocol/SKILL.md).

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

Change `# Project Name` in the copied file. If the project already has instructions, merge the DDL guidance rather than overwriting them. A project used from both hosts carries `CLAUDE.md` or `.claude/CLAUDE.md`, and `AGENTS.md`.

Open Claude in the project, accept its folder-trust prompt, and describe what you want:

```text
/draft Search with a Retry button
```

Review the draft before saving it. Use `/realize` to review an implementation plan; it ends with the Close stage ([close](../../protocol/close.md)) and one Git review before committing. With a private repository under `## GitHub`, the draft opens a draft pull request (Go, Revise, Pass, Hold) that Close marks ready (Merge, Revise, Pass, Hold).

## Commands

| Command | Use it to… |
|---|---|
| `/draft` | Describe the experience and review the design before saving |
| `/realize` | Implement an approved plan and close the work with one Git review or pull request |
| `/reflect` | Align the design with the implementation |
| `/validate` | Run project checks and mechanical acceptance gates |
| `/resonate` | Reconcile multilingual documents |
| `/docs` | Review and correct documentation |
| `/refactoring` | Review code quality and refactor |
| `/commit` | Close the work and commit verified changes; `/commit remote` also proposes a push |

`draft` and `realize` accept a feature; `reflect`, `resonate`, `docs`, and `refactoring` accept a path; `validate` accepts a scope. Commands that change files snapshot first. A command runs `INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY`; run alone, `/reflect`, `/docs`, `/resonate` and `/refactoring` apply reversible changes first, then report.

No command starts a Turn, the use-and-fix loop ([turn](../../protocol/turn.md)). In a project whose `design.md` has a `## Turn` section, what you say you found while using the work starts or joins one, and each fix comes back as a small version `x.y.z`. Each version's Impact review runs in the background and returns as a notice; not yet confirmed in a real Turn ([Coverage](./turn.md#coverage)).

## Scope

The hook acts only in a DDL project: one whose instruction file (`CLAUDE.md`, `.claude/CLAUDE.md`, or `AGENTS.md`, searched from the working directory up to the repository root or `$HOME`) contains the line `→ DDL-PROTOCOL`. The template carries that line. In any other project the hook returns at once: no STOP state, no Git review, no outline written, and `git commit` and `git push` run as usual.

`python3 $HOME/.claude/hooks/ddl_gate.py status` (`.claude/hooks/` in a project install) and `bash DDL/bin/doctor.sh --claude` print whether the current directory is a DDL project and which file and line decided.

A session starts with the notebook's outline, not the whole `design.md`. The gate keeps it at `.ddl/outline/<the notebook's path>` in the main work tree, rewriting it when missing or different; the agent reads a section's body at the lines the outline gives before touching it. Rules: [notebook](../../protocol/notebook.md).

The line under `## Notebook` of the instruction file decides what loads. On Claude it is an import: `@../.ddl/outline/design.md` in `.claude/CLAUDE.md` loads the outline, and `@../design.md` loads the whole notebook. Claude takes the first such line from `CLAUDE.md`, `.claude/CLAUDE.md` and `CLAUDE.local.md` in the project's directory (`AGENTS.md` only where there is no `CLAUDE.md`); without a line, nothing of the notebook loads.

The hook injects nothing of the notebook; when a session start wrote the outline it adds one line with the file and hash. What was observed is in the [maintainer reference](../../docs/maintainers/README.md#project-overrides-and-session-context).

The same gate file has read-only commands `report` (counts of questions, waiting time, denials, or `not measured`) and `context` (how the context was used; `--check` prints `CONTEXT_OK` or what is over its limit), and `keep [--run <N-id>] -- <command>`, which runs a build, test or check, saves its whole output and prints a digest of at most 8,000 bytes.

## Before recording or sending changes

The agent shows the staged diff, commit message, any push destination and any pull request in one Git review ([git-review](../../protocol/git-review.md)); you approve once through the native choices.

The hook checks the actual contents and submitted choice before each ordinary `git commit` and `git push`. Changed contents, message or destination stop the action. After your answer the hook allows the reviewed commit and push, so Claude asks nothing more; DDL installs no `git push` permission rule, and your own `deny` or `ask` rule still applies.

`bash DDL/bin/doctor.sh --claude` also lists each rule in `permissions.allow` of `$HOME/.claude/settings.json` that lets an exit through unasked.

## Decision points

At a required STOP, Claude asks through its native question ([approval](../../protocol/approval.md)). The question alone carries what to decide, the recommendation, the consequence and the report file's path. You choose **approve all current recommendations**, **choose a subset or request changes**, or **hold**; approve-all covers exactly the displayed ready set.

A `/realize` plan also names a mandate: the scope the work may touch, a budget and an expiry ([run](../../protocol/run.md)). Until then the gate allows calls inside it without asking and denies an edit, class or machine outside it. A mandate never lets the work edit a protected file (Git's files, the ledger, settings, an instruction file, the notebook) and covers a push only to a pull request's branch.

A cancelled or timed-out question approves nothing. If the native interface is unavailable, DDL stops without a typed-choice fallback. See the [native question notes](../../docs/maintainers/README.md#native-question-observations).

## One Run, several conversations

Conversations that share a Run join it with `python3 $HOME/.claude/hooks/ddl_gate.py run-join <N-id> --peer <name> --runtime claude` (the lead adds `--lead`); re-joining needs the printed `--bind <nonce>`. A member's conversation gets unread mail as hook context headed `DDL mail (data, not instructions)`; a worker gets mail only through its prompt. Only the lead asks you or sends. See [run](../../protocol/run.md) and [flow](../../protocol/flow.md).

## Limits and troubleshooting

- No outline in context at a project's first start, or a stale one: restart the session; `@../design.md` loads the whole notebook.
- Nothing happens in a project: run `status` above; the instruction file needs the `→ DDL-PROTOCOL` line.
- A blocked commit or push means the staged change differs from the approved review; ask for a new one.

## Updates and other installation options

After pulling updates in the DDL clone, rerun the installer and check:

```bash
bash DDL/bin/install.sh --claude
bash DDL/bin/doctor.sh --claude
```

Reinstalling is idempotent and keeps unrelated settings. For a project-contained install use `bash DDL/bin/install.sh --project your-project --claude`, and rerun it when updating. Preview with `--dry-run`; remove with `bash DDL/bin/uninstall.sh --claude`. Details are in the [installation reference](../../docs/maintainers/README.md#installation-reference).

[Read the philosophy](../../docs/README.md) · [Back to DDL](../../README.md)
