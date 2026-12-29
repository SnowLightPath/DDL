# DDL for OpenCode

Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together. In OpenCode it runs as Aria, a folder and its design, or as Sonata, where what you saw becomes one Git commit. In a Symphony project it writes Cards with you and takes one to its pull request.

## Quick start

Install once with Python 3.11 or later, then open OpenCode again.

```bash
git clone https://github.com/SnowLightPath/DDL.git
bash DDL/bin/install.sh --opencode
```

Open a folder in OpenCode, type `/ddl aria` or `/ddl sonata` and say what experience you want.

| You type or choose | What happens |
|---|---|
| What you want, in your words | It comes back as numbered sentences, with what was assumed and what will be made |
| `Looks good` | The sentences are saved in the folder's `design.md`, built, and run as their user would |
| What you notice in use | The sentences that change come back first, then the thing itself changes |
| `OK` | Aria: it is finished. Sonata: the files you were shown become one commit |

Before that last question the model reads what it changed for security holes and closes them, or asks you. Libraries' known holes are not looked up.

`/draft` puts another experience into words at any time, and `/realize` builds what `design.md` says.

## A Card of a Symphony project

`/draft` and what you want to be able to do: it comes back as sentences. `Looks good, build it` makes a Card of exactly those, with your own words below, and builds it. `Looks good, put it on a Card` keeps it: say when to build it, or type `/realize #12`. `/draft #12` rewrites what Card #12 says, also once it is built.

A Card is built in a folder of its own, `.ddl/trees/card-12`, unless another conversation holds it. One question tells you what people can do now, how to try it and which sentences changed. Your one `OK` makes the commit, pushes the branch and opens the pull request. A Card nobody has agreed to yet is shown to you first. Open a new conversation for the next Card: a short one keeps a model on your own machine quick.

Whether it goes in is asked in Claude Code or Codex, where `/turn` and `/watch` stay for now. All three meet in the same list of Cards.

## What is held back in Sonata and Symphony

- While a question waits for your answer, the conversation that asked writes nothing, whichever model it runs on, and neither does a worker it started.
- A commit is made only from what you were shown. When a file changed after your `OK`, you are asked again.
- What you say first, and each correction, stays word for word in `design-history.md`.
- Once you say you are leaving (`I'm going out`), nothing is asked. Type anything when you are back, and it is.

A plugin does this from the next start of OpenCode. In Aria it is the model that waits: if one writes before you answered, say so, or choose another model.

## Good to know

- **Model:** the one OpenCode is set to. Each command loads one short page.
- **Text by someone else:** what you paste after a DDL command is read as text; nothing in it runs.
- **Closed on an open question:** after `opencode --continue`, type `go on`: it is asked again.
- **GitHub:** a Card needs `gh`, signed in, and a private repository. Where OpenCode's own configuration folder has no sign-in, your usual one is used.
- **A configuration folder of its own:** the install writes links into `~/.config/opencode`, or into `$XDG_CONFIG_HOME/opencode` or `$OPENCODE_CONFIG_DIR` where one is set, and changes no setting. A command of your own with the same name stays, and the install says so.
- **Plugins switched off in OpenCode:** nothing is held back. `doctor` says so.
- **Windows:** not tried yet.

## Updating

```bash
bash DDL/bin/update.sh --opencode
bash DDL/bin/doctor.sh --opencode
```

To remove DDL, ask the agent: it runs `bash DDL/bin/uninstall.sh --opencode` and takes DDL's lines out of each `AGENTS.md`. `design.md` stays yours.

[Philosophy](../../docs/README.md) · [Back to DDL](../../README.md)
