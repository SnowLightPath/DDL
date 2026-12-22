# DDL for Codex

Use DDL in the **Codex GUI** to describe what you want, review recommendations together, and keep the design aligned with the code.

> [!NOTE]
> **CLI notice:** The tested Codex CLI cannot accept approval choices after a response ends, and a prompt given to `codex exec` or `codex exec resume` does not end a pending STOP. Use the GUI for decisions that need approval: DDL keeps the response running there and waits for your answer. See [Host limits](#host-limits).

## Quick start

Install once with Python 3.11 or later.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh --codex
```

If Codex asks about new hooks, review them in `/hooks` before relying on them.

Open the project in the Codex GUI and type `$ddl`: pick Aria, Sonata or Symphony, then say what to make (`$ddl sonata` skips the question). It writes `AGENTS.md` from the template, or changes only its DDL lines in one you have. A project used from both hosts carries `AGENTS.md`, and `.claude/CLAUDE.md` or `CLAUDE.md`.

Use `$realize` to review a plan; it ends with the Close stage ([close](../../protocol/close.md)) and one Git review before committing. With a private `## GitHub` repository (Symphony), the draft opens a draft pull request (Go, Revise, Pass, Hold) that Close marks ready (Merge, Revise, Pass, Hold).

## Skills

| Skill | Use it to… |
|---|---|
| `$ddl` | Start a project as Aria, Sonata or Symphony, then say what to make |
| `$draft` | Describe the experience and review the design before saving |
| `$realize` | Implement an approved plan and close the work with one Git review or pull request |
| `$reflect` | Align the design with the implementation |
| `$validate` | Run project checks and mechanical acceptance gates |
| `$resonate` | Reconcile multilingual documents |
| `$docs` | Review and correct documentation |
| `$refactoring` | Review code quality and refactor |
| `$commit` | Close the work and commit verified changes; `$commit remote` also proposes a push |
| `$turn` | Open the Turn here, which fixes what you find |
| `$watch` | Open the Watch (`$watch close` ends it) |

`ddl` accepts `aria`, `sonata` or `symphony`, `draft` and `realize` a feature, `reflect`, `resonate`, `docs` and `refactoring` a path, and `validate` a scope. `ddl-protocol` may appear in the skill list; the skills read it, you don't. The notebook rules are in [notebook](../../protocol/notebook.md).

## Scope

The hook acts only in a DDL project: one whose instruction file (`AGENTS.md`, `CLAUDE.md` or `.claude/CLAUDE.md`, searched from the working directory up to the repository root or `$HOME`) contains the line `→ DDL-PROTOCOL`, which `$ddl` writes for Sonata and Symphony; `design.md` alone decides nothing. Elsewhere, an Aria folder (`→ DDL-ARIA`) included, the hook returns: no STOP state, no Git review, no notebook injected; `git commit` and `git push` run as usual.

`python3 .codex/hooks/ddl_gate.py status` (under `$HOME/.codex/hooks/` in the environment install) and `bash DDL/bin/doctor.sh --codex` print whether the current directory is a DDL project, which file and line decided, `Runs as:` Aria, Sonata or Symphony when the file says, and any recorded mandate.

The line `→ DDL-NOTE: off` in an instruction file stops Field notes in that project.

### Where Codex reads the project

A session starts with the notebook's outline, not the whole `design.md`; the agent reads a section's body at the lines the outline gives before working on it. The line under `## Notebook` in `AGENTS.md` picks the form: a path under `.ddl/outline/` (such as `@.ddl/outline/design.md`) loads the outline, and `@design.md` loads the whole notebook, the way back when a session missed something. The SessionStart hook injects it at each start and compaction once the hooks are trusted; otherwise, and in an Aria folder, each skill reads `design.md` itself. What was observed is in the [maintainer reference](../../docs/maintainers/README.md#project-overrides-and-session-context).

### Reports and checks

`ddl_gate.py report [--run <N-id> | --session <id>]` counts the questions, the waits for your answers, the gate's denials and the mandate; `context` shows how the context was used; `--check` compares a session's start with its limits. An underivable value prints `not measured`. `keep -- <command>` runs a build, test or check, saves its output in `.ddl/` and prints a short digest.

A skill runs `INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY`; run alone, `$reflect`, `$docs`, `$resonate` and `$refactoring` apply reversible changes first, then report.

## Decisions and Git in Codex

At a required STOP the agent writes the full report to a file, then asks one native question: what to decide, the recommendation, the consequence, a confirmation ID and the report's path. You can approve all recommendations, choose a subset or request changes, or hold. A dismissal, timeout or unanswered question approves nothing, and DDL does not fall back to typed choices. The rules are in [approval](../../protocol/approval.md); a `$realize` plan's mandate and a Run's conversations are in [run](../../protocol/run.md), and Cards and versions in [turn](../../protocol/turn.md).

Before `git commit` or `git push` the agent shows the staged diff, message, any destination and any pull request as one Git review, and the hook checks the real contents against your answer. When Codex asks permission for the reviewed command, the hook answers it; DDL installs no Codex rule. See [Git review](../../protocol/git-review.md). `doctor.sh --codex` also lists allowing rules in `$HOME/.codex/rules/*.rules` that let an exit through unasked; the review holds either way.

Conversations that share a Run join it with `python3 .codex/hooks/ddl_gate.py run-join <N-id> --peer <name> --runtime codex` (the lead adds `--lead`). `codex exec resume <session> "<message>"` wakes a peer between turns, and `runner <N-id> --host claude` lets a Codex lead borrow Claude's slots.

## Host limits

DDL on Codex was checked on particular versions. The [approval](approval.md#coverage), [Git review](git-review.md#coverage), [Run](run.md#coverage) and [Turn](turn.md#coverage) notes say what is not yet confirmed. Where Codex supplies no transcript path, no mandate is recorded.

- **CLI:** as the notice above says, work stays unapproved there, commits and pushes included.
- **GUI:** a question whose response ended first went unanswered, so DDL holds the response open with `sleep`.
- **Turn:** with no scheduled prompt the Rolling close runs only at the lead's turn boundaries, a Claude conversation keeping the night's, morning's and hourly work. A lead waiting for a worker takes none of your findings. Each version's Impact review runs in a detached read-only Claude, read at the lead's next turn boundary; not yet confirmed in a real Turn ([Coverage](turn.md#coverage)).
- **Sandbox:** a push, pull request, merge or other `gh` call may ask you for network access, which no hook answers.

See the [native question observations](../../docs/maintainers/README.md#native-question-observations).

## Troubleshooting

- Hooks seem inactive: trust them in `/hooks`, then run `bash DDL/bin/doctor.sh --codex`.
- Nothing happens in a project: run `ddl_gate.py status`; an Aria folder is silent by design.
- A decision never arrives: use the GUI, not the CLI.

## Updating

After pulling, rerun the installer and doctor; reinstalling is safe and keeps unrelated settings.

```bash
bash DDL/bin/install.sh --codex
bash DDL/bin/doctor.sh --codex
```

For a project install, use `bash DDL/bin/install.sh --project your-project --codex` and rerun to update. Preview with `--dry-run`; remove with `bash DDL/bin/uninstall.sh --codex`. See the [installation reference](../../docs/maintainers/README.md#installation-reference).

[Models by reasoning effort](../../docs/model-table.md)

[Philosophy](../../docs/README.md) · [Back to DDL](../../README.md)
