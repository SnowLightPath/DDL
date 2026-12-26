# DDL for Codex

Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together. Use it in the **Codex GUI**.

> [!NOTE]
> **CLI notice:** The tested Codex CLI cannot accept approval choices after a response ends, and a prompt given to `codex exec` or `codex exec resume` does not end a pending STOP. Use the GUI for decisions that need approval, commits and pushes included; see [Host limits](#host-limits).

## Quick start

Install once with Python 3.11 or later.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh --codex
```

If Codex asks about new hooks, review them in `/hooks` first.

Open the project in the Codex GUI and type `$ddl`: pick Aria, Sonata or Symphony, then say what experience you want (`$ddl sonata` skips the question). It writes `AGENTS.md` from the template, or changes only its DDL lines in one you have. A project used from both hosts also carries `.claude/CLAUDE.md` or `CLAUDE.md`.

Use `$realize` to review a plan; it ends with the Close stage ([close](../../protocol/close.md)) and one Git review before committing (in Aria, which has no Git, with your OK). With a private `## GitHub` repository (Symphony), the draft asks its proposal on a Card (Go, Revise, Pass, Hold), and Close opens a pull request to approve or not.

## Skills

The [README](../../README.md) says what each command does; here each starts with `$`. `$commit remote` also pushes, and `$watch close` closes the Watch.

The principal is you. `ddl` accepts `aria`, `sonata` or `symphony`, `draft` and `realize` a feature, `reflect`, `resonate`, `docs` and `refactoring` a path, and `validate` a scope. `ddl-protocol` is for the skills. The notebook rules are in [notebook](../../protocol/notebook.md).

## Scope

The hook acts only in a DDL project: one whose instruction file (`AGENTS.md`, `CLAUDE.md` or `.claude/CLAUDE.md`, searched from the working directory up to the repository root or `$HOME`) contains the line `→ DDL-PROTOCOL`, which `$ddl` writes for Sonata and Symphony. Elsewhere, an Aria folder (`→ DDL-ARIA`) included, the hook returns: no STOP state, no Git review, no notebook injected.

`python3 .codex/hooks/ddl_gate.py status` (`$HOME/.codex/hooks/` in the home install) and `bash DDL/bin/doctor.sh --codex` print whether the current directory is a DDL project, which file and line decided, `Runs as:` Aria, Sonata or Symphony when the file says, and any mandate that still holds.

The line `→ DDL-NOTE: off` in an instruction file stops Field notes in that project.

### Where Codex reads the project

A session starts with the notebook's outline, not the whole `design.md`; the agent reads a section's body at the lines the outline gives before working on it. The line under `## Notebook` in `AGENTS.md` picks the form: `@.ddl/outline/design.md` loads the outline, and `@design.md` the whole notebook. The SessionStart hook injects it at each start and compaction, except in a worker `runner` starts, once the hooks are trusted; otherwise, and in an Aria folder, each skill reads `design.md` itself. A Sonata project reads the `ddl` skill's Sonata sheet with Aria's copy, not the protocol. Observed: [maintainer reference](../../docs/maintainers/README.md#project-overrides-and-session-context).

### Reports and checks

`ddl_gate.py report [--run <N-id> | --session <id>]` counts questions, waits for your answers, denials and the mandate; `context` shows how the context was used and its cost in US dollars at list prices (a model without one: `unpriced`; `context --observe` and the report say `not measured`); `--check` compares a start with its limits. `keep -- <command>` runs a build, test or check, saves its output in `.ddl/` and prints a short digest.

A skill runs `INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY`; run alone, `$reflect`, `$docs`, `$resonate` and `$refactoring` apply reversible changes first, then report.

## Decisions and Git in Codex

At a required STOP the agent writes the full report to a file, then asks one native question: what to decide, the recommendation, the consequence, a confirmation ID and the report's path. You can approve all recommendations, choose a subset or request changes, or hold. A dismissal, timeout or unanswered question approves nothing; a typed line answers only where approval says so. The rules are in [approval](../../protocol/approval.md); a `$realize` plan's mandate and a Run's conversations are in [run](../../protocol/run.md), and Cards and versions in [turn](../../protocol/turn.md).

Before a commit or push the agent shows the staged diff, message, any destination and pull request as one Git review, and the hook checks the contents against your answer. When Codex asks permission for the reviewed command, the hook answers it, unless a Git hook would run too; DDL installs no Codex rule. See [Git review](../../protocol/git-review.md). `doctor.sh --codex` lists rules in `$HOME/.codex/rules/*.rules` that let an exit through unasked; the review holds either way.

Conversations that share a Run join it with `python3 .codex/hooks/ddl_gate.py run-join <N-id> --peer <name> --runtime codex` (the lead adds `--lead`). `codex exec resume <session> "<message>"` wakes a peer between turns, and `runner <N-id> --host claude` lets a Codex lead borrow Claude's slots.

## Long conversations

Codex's own summary takes no instruction. Where the project's `.claude/settings.json` holds DDL's size for a Claude lead model (`modelSettings.<model>.autoCompactWindow`: 400000, for `claude-opus-5-5`, `claude-opus-5-6`, `claude-sonnet-5-6` or `claude-fable-5-2`), the gate then hands over the work's state from its ledger and Git and tells you in one line at the end of that turn. In Symphony, `$draft #<n>` or `$realize #<n>` in a new or cleared conversation brings that Card's state at any setting.

## Host limits

The [approval](approval.md#coverage), [Git review](git-review.md#coverage), [Run](run.md#coverage) and [Turn](turn.md#coverage) notes say what the versions checked leave unconfirmed. Where Codex supplies no transcript path, no mandate is recorded.

- **GUI:** a question leaves the screen with its response, so the gate holds the response up to 30 minutes, then offers it again when you next write.
- **Turn:** with no scheduled prompt the Rolling close runs only at the lead's turn boundaries, a Claude conversation keeping the night's, morning's and hourly work. A lead waiting for a worker takes none of your findings. Each version's Impact review runs in a detached read-only Claude, read at the lead's next turn boundary; not yet confirmed in a real Turn.
- **Sandbox:** what your approval covers, a push, a pull request, an answered merge and its page among them, leaves the sandbox unasked; for anything else Codex may ask you.

See the [native question observations](../../docs/maintainers/README.md#native-question-observations).

## Troubleshooting

- Hooks seem inactive: trust them in `/hooks`, then run `bash DDL/bin/doctor.sh --codex`.
- Nothing happens in a project: run `ddl_gate.py status`; an Aria folder is silent by design.

## Updating

After pulling, rerun the installer and doctor; reinstalling keeps unrelated settings.

```bash
bash DDL/bin/install.sh --codex
bash DDL/bin/doctor.sh --codex
```

In projects without DDL the hooks are silent, but `explorer` and `worker` subagents get no skills list, memories, apps or plugins. For one project alone: `bash DDL/bin/install.sh --project your-project --codex`; rerun to update.

Remove DDL with `bash DDL/bin/uninstall.sh --codex`, a project's copies with `--project your-project`; what you changed stays, named. In each project, delete the `→ DDL-` and `→ Read the DDL protocol` lines, and `.ddl/` once its work trees are done. See the [installation reference](../../docs/maintainers/README.md#installation-reference).

[Models by way](../../docs/model-table.md)

[Philosophy](../../docs/README.md) · [Back to DDL](../../README.md)
