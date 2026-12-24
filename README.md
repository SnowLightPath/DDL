# Design-Doc Loop

**Keep the design you agree on across sessions.**

Design-Doc Loop (DDL) gives people and coding agents a shared `design.md`: the experience to build, the decisions that bind it, and the checks that show it works. Use the loop wherever it helps; the commands are optional.

To see the whole workflow and a day of a project and of DDL, open [`experience/index.html`](./experience/index.html) in a browser on a computer; the page is not made for phone screens. To see where the ideas come from and how they became rules and mechanisms, open [`experience/philosophy.html`](./experience/philosophy.html), or read the [extended guide](./docs/en/design_philosophy_extended.md).

![Design-Doc Loop overview](./assets/main.webp)

## Install

Python 3.11 or later is required: run the installer with it, and the hooks use that same interpreter. Install once for the Claude or Codex environment on your machine; the installer keeps your existing settings.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh
```

In the Codex GUI, DDL keeps its question open and waits for your answer.

DDL's model table ([English](./docs/model-table.md), [日本語](./docs/ja/model-table.md)) says which models work as Aria, Sonata and Symphony; see [the pages they built](./docs/benchmarks/results-page/).

## First command

Open your project and type `/ddl` (Claude) or `$ddl` (Codex). Pick how the project runs, then say what to make:

- **Aria**: a folder and its design doc, no Git. Write, build, say what to fix.
- **Sonata**: Git. One lead takes one draft to one commit.
- **Symphony**: GitHub, Cards and pull requests, a Turn and a Watch, conversations side by side.

The flow is the same in all three: you see the draft before it is saved, the plan before it is built, and the result before it closes. Moving up later only adds. `/draft` in a folder with no design doc starts as Aria.

| Use it to… | Claude | Codex |
|---|---|---|
| Start a project as Aria, Sonata or Symphony | `/ddl` | `$ddl` |
| Draft the desired experience | `/draft` | `$draft` |
| Open the Turn that fixes what you find | `/turn` | `$turn` |
| Open the Watch that finds what to fix in your project (`/watch close` ends it) | `/watch` | `$watch` |
| Implement an approved plan | `/realize` | `$realize` |
| Align the design with what was built | `/reflect` | `$reflect` |
| Run the project's checks | `/validate` | `$validate` |
| Reconcile language versions | `/resonate` | `$resonate` |
| Review documentation | `/docs` | `$docs` |
| Review code quality | `/refactoring` | `$refactoring` |
| Commit verified changes | `/commit` | `$commit` |

## The loop

Draft the design, realize it with an approved plan, then try the result and say what to fix; OK closes the work (in Sonata, OK is the commit you saw as a diff and message). In Symphony, the Turn fixes what you find in ordinary use and delivers each fix as a small numbered version (x.y.z) you can accept or roll back ([turn](./protocol/turn.md)).

How approvals, mandates, Runs and the Git review work is in the host guides: [Claude](./hosts/claude/README.md) and [Codex](./hosts/codex/README.md).

## When DDL gets in your way

Say so in the conversation: DDL writes a Field note from its own records, with nothing from your project.
You read the whole text before anything is sent, as a public issue under your own GitHub account; DDL sends nothing else.
To write one by hand, use the [issue form](https://github.com/SnowLightPath/DDL/issues/new?template=field-note.yml).

## Read more

- [All documentation](./docs/README.md)
- The idea behind DDL: [English](./docs/en/design_philosophy.md) · [日本語](./docs/ja/design_philosophy.md)
- [Codex host limits](./hosts/codex/README.md#host-limits)
- [Maintainer reference](./docs/maintainers/README.md)

## License

[CC BY 4.0 with a publishing restriction](./LICENSE).
