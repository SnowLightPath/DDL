# Design-Doc Loop

**Keep the design you agree on across sessions.**

Design-Doc Loop (DDL) gives people and coding agents a shared `design.md`: the experience to build, the decisions that bind it, and the checks that show it works. Use the loop wherever it helps; the commands are optional.

To see the whole workflow and a day of a project and of DDL, open [`experience/index.html`](./experience/index.html) in a browser on a computer; the page is not made for phone screens.

![Design-Doc Loop overview](./assets/main.webp)

## Install

Python 3.11 or later is required: run the installer with it, and the hooks use that same interpreter. Install once for the Claude or Codex environment on your machine; the installer keeps your existing settings.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh
```

Then follow the short project setup for [Claude](./hosts/claude/README.md#quick-start) or [Codex](./hosts/codex/README.md#quick-start). In the Codex GUI, DDL keeps its question open and waits for your answer.

## First command

Open your project and describe the experience you want with `/draft` (Claude) or `$draft` (Codex). You review the design before it is saved.

| Use it to… | Claude | Codex |
|---|---|---|
| Draft the desired experience | `/draft` | `$draft` |
| Open the Turn that fixes what you find | `/turn` | `$turn` |
| Open the Watch that reads the field (`/watch close` ends it) | `/watch` | `$watch` |
| Implement an approved plan | `/realize` | `$realize` |
| Align the design with what was built | `/reflect` | `$reflect` |
| Run the project's checks | `/validate` | `$validate` |
| Reconcile language versions | `/resonate` | `$resonate` |
| Review documentation | `/docs` | `$docs` |
| Review code quality | `/refactoring` | `$refactoring` |
| Commit verified changes | `/commit` | `$commit` |

## The loop

Draft the design, realize it with an approved plan, then close with one review of the final diff. After that, use the work and say what you find; in a project with a Turn section, DDL fixes the findings from ordinary use and delivers each as a small numbered version (x.y.z) you can accept or roll back ([turn](./protocol/turn.md)).

How approvals, mandates, Runs and the Git review work is in the host guides: [Claude](./hosts/claude/README.md) and [Codex](./hosts/codex/README.md).

## Read more

- [All documentation](./docs/README.md)
- The idea behind DDL: [English](./docs/en/design_philosophy.md) · [日本語](./docs/ja/design_philosophy.md)
- [Codex host limits](./hosts/codex/README.md#host-limits)
- [Maintainer reference](./docs/maintainers/README.md)

## License

[CC BY 4.0 with a publishing restriction](./LICENSE).
