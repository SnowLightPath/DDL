# DDL for OpenCode

Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together. In OpenCode it has Aria so far: a folder and its design, with no Git.

## Quick start

Install once with Python 3.11 or later.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh --opencode
```

Open a folder in OpenCode, type `/ddl aria` and say what experience you want.

| You type or choose | What happens |
|---|---|
| What you want, in your words | It comes back as numbered sentences, with what was assumed listed apart |
| `Looks good` | The sentences are saved in the folder's `design.md`. A few lines say what will be made |
| `Looks good` | It is built from the sentences, and run as its user would |
| What you notice in use | The sentences that change come back first, then the thing itself changes |
| `OK` | It is finished. A new conversation starts from `design.md` |

`/draft` puts another experience into words at any time, and `/realize` builds what `design.md` says, for instance the next day.

## Which model

The one OpenCode is set to. The commands are short, about 4 KB each, so that a model on your own machine reads them quickly.

Nothing in OpenCode refuses a write yet: a command asks the model to wait for your answer, and it is the model that waits. If one writes before you answered, say so, or choose another model.

## Good to know

- **Text by someone else:** OpenCode runs what stands between `` !` `` and `` ` `` in the words after a command, without asking. Send the command first and paste a mail or a page in your next message, where nothing of it runs.
- **Sonata and Symphony projects:** the commands say that the project goes on in Claude Code or Codex, and change nothing.
- **A configuration folder of its own:** the install writes four links into `~/.config/opencode`, or into `$XDG_CONFIG_HOME/opencode` where that is set, and changes no setting. A command of your own with the same name stays, and the install says so.
- **Windows:** not tried yet.

## Updating

```bash
bash DDL/bin/update.sh --opencode
bash DDL/bin/doctor.sh --opencode
```

Ask the agent to remove DDL: it runs `bash DDL/bin/uninstall.sh --opencode` and takes the lines from `# Project Name` on out of each folder's `AGENTS.md`. `design.md` stays yours.

[Philosophy](../../docs/README.md) · [Back to DDL](../../README.md)
