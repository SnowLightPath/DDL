# Design-Doc Loop

**Keep the design you agree on across sessions.**

Design-Doc Loop (DDL) gives people and coding agents a shared `design.md`: the experience to build, the decisions that bind it, and the checks that show it works. Use the loop wherever it helps; the commands are optional.

![Design-Doc Loop overview](./assets/main.webp)

[Read in English](./docs/en/design_philosophy.md) · [日本語で読む](./docs/ja/design_philosophy.md) · [All documentation](./docs/README.md)

## Quick start

Install once for the Claude or Codex environment already on your machine. Python 3 is required.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh
```

Then follow the short project setup for [Codex](./hosts/codex/README.md#quick-start) or [Claude](./hosts/claude/README.md#quick-start). The installer keeps your existing settings and installs for each host it finds on your machine; `--codex` or `--claude` selects one.

Open your project in the **Codex GUI** or Claude and describe the experience you want with `$draft` or `/draft`. A typical loop is:

| Step | What you do | What you get |
|---|---|---|
| **Draft** | Describe how the result should feel and behave | A design to review before saving |
| **Realize** | Approve the proposed implementation plan and its grant once | Working code and verification results, including what each change could break that it did not mean to change, with no question for the work inside the grant (deletions, sandbox escapes and anything DDL cannot recognize go to the host, whose own rules decide) |
| **Reflect** | Compare the implementation with the design | The design updated to match, with a snapshot that undoes it |
| **Close** | Approve one Git review of the final diff (of the push alone when the grant's `commit` covers the commits) | design.md and the documents brought up to date, finished stages moved to `design-history.md`, and the reviewed commit, which the host does not ask about again (your own ask rules still apply); when the grant covered the commits and nothing is pushed, a report of the commits and the commit to go back to; nothing left to do |

Beside this Stage loop runs a second one, **Turn**: use and fix. It runs where the notebook has a `## Turn` section, a Turn contract that `/draft` writes and you approve, and it starts from your words: say what you find while using the work, many findings at once, in chat, by voice or in a Card comment. The lead makes each symptom a Card, fixes it from the Field record that real use left, and delivers a small numbered version once it passes the Turn gate; you answer with a one-word Verdict, and Rollback restores the version before. Within minutes of each delivery, an Impact review by the other host's model reads, without changing anything, what the version changed and says what it could break that it did not mean to change; you do not wait for it. The lead fixes only what ordinary use would hit, each fix past its own review before it enters a version, leaves rare findings on a Card to watch in the Field record, and judges every finding against what is written (the Experience, the Binding Decisions, the Sentinels and the Rulings, small tables of behavior fixed by tests), never against the version before alone; when two reviews in a row pull the same place in opposite directions (a Reversal), it writes a Ruling before fixing again. At a threshold, one value such as how loud a sound must be to count as a voice, no setting is right on both sides: the Ruling says which way the behavior may err, toward where you lose less, and only the other side is fixed, even when rare, without moving the threshold. Each version is a local commit unless the repository has a commit hook; with a commit hook, versions stay snapshots until you approve one Git review that commits and pushes them. As each Card closes, the lead reflects it in the notebook and adds a Sentinel for each fixed finding. Every later Turn gate runs those tests. While you are away, the lead runs docs and resonate (Rolling close). You are asked only for the Turn grant, when you first open a Turn or renew its grant, and at the Exit gate, before anything is sent (a Choose Card also asks before a change to a Binding Decision or an Experience sentence, or anything that cannot be undone). The [Turn operation](./protocol/turn.md) gives the rules.

> [!NOTE]
> **Make decisions in the Codex GUI.** When DDL asks you something there, it keeps the response open and waits in it for your answer.
>
> Where a Codex screen cannot take your answer, as in the tested Codex CLI and `codex exec`, DDL stops and approves nothing; the [Codex host limits](./hosts/codex/README.md#host-limits) say this and what is not yet confirmed.

## Two ways to use DDL

The environment install is the usual way, and `bash DDL/bin/doctor.sh` checks it; a project then needs only `design.md` and a short instruction file. To keep everything inside one project instead, run `bash DDL/bin/install.sh --project your-project --claude` (or `--codex`).

DDL acts only in a DDL project: one whose instruction file (`CLAUDE.md`, `.claude/CLAUDE.md` or `AGENTS.md`) carries the line `→ DDL-PROTOCOL`, as both templates do. A project used from both hosts carries both files. In any other project DDL's hook does nothing, so `git commit` and `git push` run as usual; the installed commands stay available there, and on Claude the installed settings (no attribution, one level of subagents) apply to every project. `bash DDL/bin/doctor.sh` says whether the current directory is a DDL project and why, and how much each host loads at a session's start.

A session starts with a short outline of `design.md` where the notebook allows one, and the agent reads a section in full before work that touches it. To load the whole notebook instead, name it on the line under `## Notebook` of your instruction file; the host guides show that line and when the outline is missing or whole ([Codex](./hosts/codex/README.md#scope), [Claude](./hosts/claude/README.md#scope)).

The repository's top-level folders:

```
DDL/
├── README.md    this overview
├── LICENSE
├── assets/      images
├── docs/        the philosophy in English and Japanese, the glossary, the maintainer reference
├── skills/      the eight commands
├── protocol/    the reference the commands follow
├── hosts/       what differs between Claude and Codex: setup guides, instruction templates, settings
├── bin/         install, uninstall and doctor
├── tools/       the build, the checks and the gate
└── dist/        built by the installer, not tracked
```

## Choose a command

| Use it to… | Claude | Codex |
|---|---|---|
| Draft the desired experience | `/draft` | `$draft` |
| Implement an approved plan | `/realize` | `$realize` |
| Align the design with what was built | `/reflect` | `$reflect` |
| Run the project's checks | `/validate` | `$validate` |
| Reconcile language versions | `/resonate` | `$resonate` |
| Review documentation | `/docs` | `$docs` |
| Review code quality | `/refactoring` | `$refactoring` |
| Commit verified changes | `/commit` | `$commit` |

Turn has no command: where the notebook has `## Turn`, it starts from a finding you say.

`/commit remote` and `$commit remote` also propose a push. You approve one Git review: the final diff, the exact message and where it goes, with a question naming the review and the file that holds it in full. Nothing is committed or pushed without that answer, unless a grant covers a local commit. Your answer covers exactly the reviewed contents and destination, and the host does not ask again for them (your own ask rules still apply, and a call that asks to leave the sandbox is still asked); changed contents need a new review. With `commit` in the grant, a local commit of files inside the grant needs no question unless the repository has a commit hook, and the push's one review lists every commit it sends. `/commit` brings `design.md` and the documents up to date first and suggests nothing after the commit.

## Review the recommendations together

At a required STOP, one concise report gives the overall recommendation and lists the compatible actions ready for approval with stable numbered IDs. Material impacts, risks, and unknowns stay visible; the complete report, with its detailed evidence, is written to a file before the question. Multiple proposals form one current review set.

One native approval interaction covers that set, with optional free text: **approve all current recommendations**, **choose a subset or request changes**, or **hold**. Its question carries five lines in your language: what to decide, the recommendation and its reason, the consequence, a confirmation ID, and the absolute path of the report file. The question alone is enough to decide, even where the chat text does not reach you. Approve-all authorizes exactly the displayed ready actions and recommended resolutions, without another approval per file, item, or section. It does not cover undisplayed or future work, later STOPs, unconfirmed outward actions, or silent changes to Binding Decisions. While every waiting question names the items it holds, the other work inside the grant goes on; a question that names none stops the work. Questions can be queued and asked together (two to four at once on Claude, one after another on Codex), and a provisional one lets the work go ahead on the recommendation after a snapshot: nothing leaves the machine before your answer, and a choice you overturn is undone to that snapshot.

A `/realize` plan also names a grant: what the work may touch, a budget and an expiry. Choosing the approving option of the plan's question approves the grant with it (a typed approval records no grant). Until the grant expires, the work inside it goes on without questions. Work outside it needs a revised plan, every push goes to a Git review, and an edit to the notebook, an instruction file or a settings file is never covered, so the host's own rules decide it (in a Turn the lead may edit the notebook files the contract names, never its `## Turn` section). In a Turn the grant comes from the notebook's `## Turn` contract and is asked once, for one to seven days. `/reflect`, `/docs`, `/resonate` and `/refactoring` save a snapshot, apply their changes and report them with the snapshot that undoes them; they ask first about a Binding Decision, a principle or a promised behavior, and when no snapshot can be made, whether to go on without one. The gate's `report` shows what a session or Run asked you, how long the work waited for you and what was refused, and for a Turn how often a fix broke something else; the host guides show how to run it ([Codex](./hosts/codex/README.md#scope), [Claude](./hosts/claude/README.md#scope)).

Several conversations on either host can share one Run. One leads: only the lead asks you, records and sends, and the others reach it by mail, which is data and never an approval. A `/draft` you approve in another conversation reaches the lead, which asks you again only for a change to a contract, the flow or a Binding Decision. A plan also shows which kinds of question you have always approved and could include, and which you have overturned; you decide when you approve it.

Other machines and services come from a resource table that you write, one file per user (`$XDG_CONFIG_HOME/ddl/resources.toml`, else `~/.config/ddl/resources.toml`); without one, a machine name is taken as an ssh alias. A grant names resources by the table's names. Agents stay on this machine: a remote machine runs only what it is handed and returns its output, and no agent, key, conversation or approval goes there. A resource the table marks `confirm = "each run"`, such as a paid cluster, is never covered by a grant: you confirm each run. The [Flow operation](./protocol/flow.md) gives the table's format.

Subset editing is optional and starts only when requested, using a supported native checklist or grouped form rather than an automatic item-by-item question loop or a forced typed ID list. A request receipt, cancellation, dismissal, unanswered question, or timeout approves nothing. If a permitted, answerable native interface is unavailable, DDL explains the limitation and stops instead of silently substituting typed choices.

The [protocol](./protocol/SKILL.md) is the reference the commands follow; you never call it. DDL's hooks stop the calls they see and are not a sandbox; the [maintainer reference](./docs/maintainers/README.md#runtime-boundaries) says where they stop.

## Learn more

- [The idea behind DDL](./docs/README.md): short and extended explanations in English and Japanese.
- [Codex setup and use](./hosts/codex/README.md): GUI first, with host limits explained.
- [Claude setup and use](./hosts/claude/README.md): install, start a project, and review decisions.
- [Maintainer reference](./docs/maintainers/README.md): installation details, adapters, source files, and validation.

## License

[CC BY 4.0 with a publishing restriction](./LICENSE).
