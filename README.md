# Design-Doc Loop

**People and AI, shaping a better experience together.**

Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together. Its core is one loop: Draft puts the experience people want into words first, Realize gives the words a form, and Reflect brings what use teaches and what the form tells back into words. The words stay in `design.md`, the design: not a spec for whoever codes it, but what the person who uses the thing sees, does and gets.

![You say what you want, the agent writes the experience, and what you agree to goes into design.md; it builds from an approved plan, fixes what bothers you, and your OK closes the work](./assets/loop.en.svg)

Pages: [workflow](https://snowlightpath.github.io/DDL/experience/index.html), [ideas](https://snowlightpath.github.io/DDL/experience/philosophy.html), [benchmark](https://snowlightpath.github.io/DDL/experience/benchmark.html).

## Install

Once per machine, with Python 3.11+; your settings stay.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh
```

Models per way: [English](./docs/model-table.md), [日本語](./docs/ja/model-table.md).

## First command

In a project or empty folder, type `/ddl` (Claude) or `$ddl` (Codex uses `$`).

1. **Pick one of three.** Aria (start here): a folder and its design. Sonata: Git, one draft to one commit. Symphony: GitHub, conversations side by side; step 4: Approve a pull request, a guess if you were away.
2. **Say what you want.** Correct the sentences and outlook. "Looks good" saves them.
3. **Say "build it"** (`/realize`). "Looks good" to the plan starts it.
4. **Open the file it names and use it.** Say what bothers you; "OK" ends it.

Silence is no yes. [Guide](https://snowlightpath.github.io/DDL/experience/guide.html#first). ICE keeps vulnerabilities out of your app.

| Command | What it does |
|---|---|
| `/ddl` | Start a project as Aria, Sonata or Symphony, then ask what experience is wanted |
| `/draft` | Put the experience people want into words first |
| `/realize` | Manifest the experience written in design.md as working code |
| `/reflect` | Detect where code or use has parted from the experience in design.md, then reconcile |
| `/turn` | Make this conversation the project's Turn: what the principal notices in use is fixed, delivered as a small version, and used again |
| `/watch` | Make this conversation the project's Watch: it reads how the thing is used and raises what to fix as Cards |
| `/ice` | Show what an intruder could take now, and what to do after a break-in |
| `/validate` | Run the project's checks, to find what is broken before people use it |
| `/resonate` | Keep the documents saying the same in every language |
| `/docs` | Make the documents tell the experience as it is now |
| `/refactoring` | Improve the code without changing the experience |
| `/commit` | Bring what the form tells back into the words, then record the verified changes |

You, the principal, say what you want and notice, and decide. [How Claude and Codex differ](./docs/hosts.md) ([日本語](./docs/ja/hosts.md)); guides: [Claude](./hosts/claude/README.md), [Codex](./hosts/codex/README.md), [OpenCode](./hosts/opencode/README.md) (Aria, Sonata).

## When DDL gets in your way

The mechanism is there for the loop, so the defect is DDL's. Say so in the conversation: DDL writes a Field note, with nothing from your project; you read it and choose whether to send it, a public issue in your name. Or use the [form](https://github.com/SnowLightPath/DDL/issues/new?template=field-note.yml).

- **Lighter**: `/ddl aria` keeps the design alone, once Cards and pull requests are closed.
- **Out**: ask the agent to uninstall DDL and its lines in each project. `design.md` stays yours.

## Read more

- [All documents](./docs/README.md)
- Guide: [English](./docs/en/design_philosophy.md) · [日本語](./docs/ja/design_philosophy.md)

## License

[CC BY 4.0 with a publishing restriction](./LICENSE).
