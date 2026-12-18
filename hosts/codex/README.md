# DDL for Codex

Use DDL in the **Codex GUI** to describe what you want, review recommendations together, and keep the design aligned with the code.

> [!NOTE]
> **CLI notice:** The tested Codex CLI cannot accept approval choices after a response ends, and a prompt given to `codex exec` or `codex exec resume` does not end a pending STOP. Use the GUI for decisions that need approval: DDL keeps the response running there and waits for your answer. See [Host limits](#host-limits).

## Quick start

Install once; Python 3 is required.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh --codex
```

If Codex asks about new hooks, review them in `/hooks` before relying on their enforcement.

For a project without an `AGENTS.md`, add the template; if one exists, merge the DDL guidance into it rather than overwriting it:

```bash
cp DDL/hosts/codex/guidance.md your-project/AGENTS.md
```

A project used from both Codex and Claude Code carries both instruction files: `AGENTS.md`, and `.claude/CLAUDE.md` or `CLAUDE.md`. Open the project in the Codex GUI and invoke a skill in the prompt:

```text
$draft Search with a Retry button
```

Use `$realize` when you are ready to review an implementation plan; it ends with the Close stage, which brings `design.md`, its history and the documents up to date and asks for one Git review before committing, or, when `design.md` names a private repository under `## GitHub`, opens a pull request and asks you: Merge, Fix, Delete or Wait. Start with `$draft` rather than creating an empty `design.md`.

## Skills

| Skill | Use it to… |
|---|---|
| `$draft` | Describe the experience and review the design before saving |
| `$realize` | Implement an approved plan and close the work with one Git review or pull request |
| `$reflect` | Align the design with the implementation |
| `$validate` | Run project checks and mechanical acceptance gates |
| `$resonate` | Reconcile multilingual documents |
| `$docs` | Review and correct documentation |
| `$refactoring` | Review code quality and refactor |
| `$commit` | Close the work and commit verified changes; `$commit remote` also proposes a push |

`draft` and `realize` accept a feature; `reflect`, `resonate`, `docs` and `refactoring` accept a path; `validate` accepts a scope. `ddl-protocol` may appear in the skill list; the skills read it, you never invoke it. The notebook rules are in [notebook](../../protocol/notebook.md).

## Scope

The hook acts only in a DDL project: one whose instruction file (`AGENTS.md`, `CLAUDE.md` or `.claude/CLAUDE.md`, searched from the working directory up to the repository root or `$HOME`) contains the line `→ DDL-PROTOCOL`. The template carries that line; `design.md` alone decides nothing. In any other project the hook returns at once: no STOP state, no Git review, no notebook injected, and `git commit` and `git push` run as usual.

`python3 .codex/hooks/ddl_gate.py status` (the same file sits under `$HOME/.codex/hooks/` with the environment install) and `bash DDL/bin/doctor.sh --codex` print whether the current directory is a DDL project, which file and line decided, and any recorded grant.

### Where Codex reads the project

A session starts with the notebook's outline, not the whole `design.md`; the agent reads a section's body at the lines the outline gives before it works on it. The line under `## Notebook` in `AGENTS.md` picks the form: a path under `.ddl/outline/` (such as `@.ddl/outline/design.md`) loads the outline, and `@design.md` loads the whole notebook, the way back when a session missed something. The SessionStart hook injects it at each start and compaction once the hooks are trusted; otherwise each skill reads `design.md` itself. What was observed is in the [maintainer reference](../../docs/maintainers/README.md#project-overrides-and-session-context).

### Reports and checks

`ddl_gate.py report [--run <N-id> | --session <id>]` counts the questions, the waits for your answers, the gate's denials and the grant; `context` and `context --check` show how the context was used and compare a session's start with its limits. A value that cannot be derived prints `not measured`. `keep -- <command>` runs a build, test or check, saves its output in `.ddl/` (never committed) and prints a short digest.

A skill runs `INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY`; run alone, `$reflect`, `$docs`, `$resonate` and `$refactoring` apply reversible changes first, then report.

## Decisions and Git in Codex

At a required STOP the agent writes the full report to a file, then asks one native question: what to decide, the recommendation, the consequence, a confirmation ID and the report's path. You can approve all current recommendations, choose a subset or request changes, or hold. A dismissal, timeout or unanswered question approves nothing, and DDL does not fall back to typed choices. The rules are in [approval](../../protocol/approval.md); a `$realize` plan's grant and a Run's conversations are in [run](../../protocol/run.md), and Cards and versions in [turn](../../protocol/turn.md).

Before `git commit` or `git push` the agent shows the staged diff, the exact message, any destination and any pull request as one Git review, and the hook checks the real contents against your answer. When Codex asks permission for the reviewed command, the hook answers it; DDL installs no Codex rule. See [Git review](../../protocol/git-review.md). `doctor.sh --codex` also lists allowing rules in `$HOME/.codex/rules/*.rules` that let an exit through unasked; the hook's review holds either way.

Conversations that share a Run join it with `python3 .codex/hooks/ddl_gate.py run-join <N-id> --peer <name> --runtime codex` (the lead adds `--lead`). `codex exec resume <session> "<message>"` wakes a peer between turns, and `runner <N-id> --host claude` lets a Codex lead borrow Claude's slots.

## Host limits

DDL on Codex was checked on particular versions. The [approval](approval.md#coverage), [Git review](git-review.md#coverage), [Run](run.md#coverage) and [Turn](turn.md#coverage) notes say what is not yet confirmed. Where Codex supplies no transcript path, no grant is recorded.

- **CLI:** as the notice above says, the work stays unapproved there, Git recording and sending included.
- **GUI:** a question whose response ended first went unanswered, so DDL holds the response open with `sleep` and waits in it.
- **Turn:** Codex has no scheduled prompt, so the Rolling close runs only at the lead's turn boundaries. While the lead waits for a worker it takes none of your findings. Each version's Impact review runs detached in a read-only one-shot Claude and the lead reads its report at its next turn boundary; that a Codex lead starts and reads it in a real Turn is not yet confirmed ([Coverage](turn.md#coverage)).
- **Sandbox:** a push, pull request, merge or other `gh` call may ask you for network access, which no hook answers.

See the [native question observations](../../docs/maintainers/README.md#native-question-observations) for receipts and timeout metadata.

## Troubleshooting

- Hooks seem inactive: trust them in `/hooks`, then run `bash DDL/bin/doctor.sh --codex`.
- Nothing happens in a project: run `ddl_gate.py status`; the project needs the `→ DDL-PROTOCOL` line in `AGENTS.md`.
- A decision never arrives: use the GUI, not the CLI.

## Updating

After pulling the DDL clone, rerun the installer and doctor; reinstalling is idempotent and keeps unrelated settings.

```bash
bash DDL/bin/install.sh --codex
bash DDL/bin/doctor.sh --codex
```

For a project-contained install use `bash DDL/bin/install.sh --project your-project --codex` and rerun it to update. Preview with `--dry-run`; remove with `bash DDL/bin/uninstall.sh --codex`. Backups and the layout are in the [installation reference](../../docs/maintainers/README.md#installation-reference).

[Read the philosophy](../../docs/README.md) · [Back to DDL](../../README.md)
