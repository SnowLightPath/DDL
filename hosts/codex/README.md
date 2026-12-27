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

Open the project in the Codex GUI and type `$ddl`: pick Aria, Sonata or Symphony, then say what experience you want (`$ddl sonata` skips the question). It writes `AGENTS.md`, or only its DDL lines in one you have. A project used from both hosts also carries `.claude/CLAUDE.md` or `CLAUDE.md`.

Use `$realize` to review a plan; it ends with the Close stage ([close](../../protocol/close.md)) and one Git review before committing (in Aria, which has no Git, with your OK). With a private `## GitHub` repository (Symphony), the draft asks its proposal on a Card (Go, Revise, Pass, Hold), and Close opens a pull request to approve or not.

## Skills

The [README](../../README.md) says what each command does; here each starts with `$`. `$commit remote` also pushes, and `$watch close` closes the Watch.

The principal is you. `ddl` accepts `aria`, `sonata` or `symphony`, `draft` and `realize` a feature, `reflect`, `resonate`, `docs` and `refactoring` a path, and `validate` a scope.

## Scope

Home installs also add a permission profile, `ddl`, in every project ([ICE](ice.toml)), keeping your choices in `config.toml`. What an agent runs cannot read your keys, or `.env` and `.env.local` at home and at the top of the open project, gets no variable whose name holds KEY, SECRET or TOKEN, and reaches only npm, PyPI and local servers. `gh`, git with a host `gh` is signed in to and the gate's own calls go on, each as a call of its own: the gate does them outside, from a fixed list, without a project's Git hooks (git-lfs aside), sends only what it or you approved, and says what you type.

- A `.env` in a subfolder or another project stays readable; the hidden one cannot be opened.
- `gcloud` and `ssh` run in your terminal.
- npm, uv and pip fetch into `~/.cache/ddl`; `open` shows pages and images. npm takes a release at 3 days, unless a project's `.npmrc` differs. Install copies your registry from `~/.npmrc`, no key.
- Not covered: Windows itself, remote tools, calls you let out of the sandbox, what you run of an agent's installs, browser pages, older clients, `sandbox_mode` or another profile. Where Codex could not start without it, uninstall stops and says so.

The rest of the hook looks for `→ DDL-PROTOCOL` in `AGENTS.md`, `CLAUDE.md` or `.claude/CLAUDE.md`, up to the repository root or `$HOME`. `$ddl` adds it for Sonata and Symphony. Else, or in Aria (`→ DDL-ARIA`): no STOP, Git review or notebook.

`python3 .codex/hooks/ddl_gate.py status` (`$HOME/.codex/hooks/` for home installs) and `bash DDL/bin/doctor.sh --codex` show DDL status, the deciding file and line, `Runs as:` if set, and any mandate that still holds.

The line `→ DDL-NOTE: off` in an instruction file stops Field notes in that project.

### Where Codex reads the project

A session starts with the notebook's outline, not the whole `design.md`; the line under `## Notebook` in `AGENTS.md` picks the form: `@.ddl/outline/design.md` loads the outline, and `@design.md` the whole notebook. The SessionStart hook injects it at each start and compaction, except in a worker `runner` starts, once the hooks are trusted; otherwise, and in an Aria folder, each skill reads `design.md` itself. Observed: [maintainer reference](../../docs/maintainers/README.md#project-overrides-and-session-context).

### Reports and checks

`ddl_gate.py report [--run <N-id> | --session <id>]` counts questions, waits, denials and the mandate; `context` shows the context's use and its cost in US dollars at list prices; `--check` compares a start with its limits. `keep -- <command>` runs a build, test or check, saves its output and prints a digest.

A skill runs `INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY`; run alone, `$reflect`, `$docs`, `$resonate` and `$refactoring` apply reversible changes first, then report.

## Decisions and Git in Codex

At a required STOP the agent writes the full report to a file, then asks one native question that names it. Approve all, choose a subset, request changes, or hold. A dismissal or timeout approves nothing; a typed line answers only where approval says so. The rules are in [approval](../../protocol/approval.md); a `$realize` plan's mandate and a Run's conversations are in [run](../../protocol/run.md), and Cards and versions in [turn](../../protocol/turn.md).

Before a commit or push the agent shows the staged diff, message, destination and pull request as one Git review, and the hook checks the contents against your answer. When Codex asks permission for the reviewed command, the hook answers it, unless a Git hook would run too. See [Git review](../../protocol/git-review.md). `doctor.sh --codex` lists your rules that let an exit through unasked; the review holds either way.

Conversations that share a Run join it with `python3 .codex/hooks/ddl_gate.py run-join <N-id> --peer <name> --runtime codex` (the lead adds `--lead`). `codex exec resume <session> "<message>"` wakes a peer between turns, and `runner <N-id> --host claude` lets a Codex lead borrow Claude's slots.

## Long conversations

Codex's own summary takes no instruction. Where the project's `.claude/settings.json` holds DDL's size for a Claude lead model (`modelSettings.<model>.autoCompactWindow`), the gate then hands over the work's state from its ledger and Git and tells you in one line at the end of that turn. In Symphony, `$draft #<n>` or `$realize #<n>` in a new or cleared conversation brings that Card's state at any setting.

## Host limits

The [approval](approval.md#coverage), [Git review](git-review.md#coverage), [Run](run.md#coverage) and [Turn](turn.md#coverage) notes say what the versions checked leave unconfirmed. Where Codex supplies no transcript path, no mandate is recorded.

- **In use:** [how Codex differs from Claude](../../docs/hosts.md) in its questions, its waits and what sets it going again.
- **Turn:** the Rolling close runs at the lead's turn boundaries and, in the desktop app, at its hourly wake. Each version's Impact review runs in a detached read-only Claude, read at the next boundary; neither is confirmed in a real Turn.
- **Sandbox:** what your approval covers, a push, a pull request, an answered merge and its page among them, goes out unasked; the rest Codex may ask.

## Troubleshooting

- Hooks seem inactive: trust them in `/hooks`, then run `bash DDL/bin/doctor.sh --codex`.
- Nothing happens in a project: run `ddl_gate.py status`; Aria is silent by design.

## Updating

Install the newest version. One without DDL's signature is refused:

```bash
bash DDL/bin/update.sh --codex
bash DDL/bin/doctor.sh --codex
```

On a Mac, a conversation in a DDL project can reinstall it too: you click on what changes. In projects without DDL, `explorer` and `worker` get no skills list, memories, apps or plugins. For one project alone: `bash DDL/bin/install.sh --project your-project --codex`; rerun to update.

Remove DDL with `bash DDL/bin/uninstall.sh --codex`, a project's copies with `--project your-project`; what you changed stays. In each project, delete the `→ DDL-` and `→ Read the DDL protocol` lines, and `.ddl/` once its work trees are done. See the [installation reference](../../docs/maintainers/README.md#installation-reference).

[Models by way](../../docs/model-table.md)

[Philosophy](../../docs/README.md) · [Back to DDL](../../README.md)
