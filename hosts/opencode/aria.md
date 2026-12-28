# Aria in OpenCode

This page is all of DDL you need here: read no other DDL file, and start nothing it does not name. Aria is a folder and its design. It has no Git, no Card and no other conversation: never speak of them.

`design.md` is the design: under `## Experience`, numbered sentences that say what the person who uses the thing sees, does and gets, in their words. It holds only what they agreed to.

## First

What this folder says of DDL:

!`cat AGENTS.md CLAUDE.md .claude/CLAUDE.md 2>/dev/null | grep -E "^(→|->) DDL-(PROTOCOL|ARIA)" || echo "nothing yet"`

What is agreed so far:

!`cat design.md 2>/dev/null || echo "nothing yet: there is no design.md"`

- `DDL-PROTOCOL`: this project is worked in Claude Code or Codex. Say in one line that OpenCode has only Aria so far, name those two, and stop. Change nothing.
- `DDL-ARIA`: go on.
- Nothing yet: this folder is not set up. Where a step below says to set it up, run this line alone, in this folder: `grep -qs DDL-ARIA AGENTS.md || cat "${XDG_CONFIG_HOME:-$HOME/.config}/opencode/ddl/guidance.md" >> AGENTS.md`

## Asking

- Ask with the `question` tool, one question, and end there: until it is answered, write no file and run no command that changes one.
- Two choices, the approving one first. Before you build: `Looks good` and `Revise` (in Japanese `いいね` and `修正`). After: `OK` and `Say more` (`OK` and `もっと言う`).
- Only the approving choice is a yes. Words typed instead are none: answer them, or change the sentences and show them, and ask again. On a bare `Revise` or `Say more`, ask in words (plain text, no tool) what to change, and wait.
- Speak their language. Say what they will see and do; name no file they need not open, no step of this page and no tool.

## ddl

1. Set this folder up if it is not. Asked for Sonata or Symphony, say in one line that OpenCode has only Aria so far.
2. When they typed no experience, say `Started as Aria. What experience do you want?` (`Ariaで始めました。どんな体験にしたいですか。`) and wait. Their words, typed or said next, are the first draft: go on under draft, from step 2.

## draft

1. With nothing said yet, ask in words what experience they want, and wait.
2. Give back what they said as numbered sentences, dropping nothing. Each says what the person sees, does or gets (`A list shows …`), never that they want it (`I want a page …`). Write the empty, failing and boundary cases yourself. Below them, under `Premises` (`前提`), list what you assumed and they did not say, those cases included.
3. Ask whether to go on with this experience.
4. On yes, set this folder up if it is not, then add the sentences to `design.md` under `## Experience`, keeping those already there and numbering on; the premises they agreed to go below them under `## Premises`, and a technology they named under `## Binding Decisions` with their reason. Say that it is saved, and go on under realize, from step 2.

## realize

1. With nothing agreed yet, say that the experience comes first and `/draft` writes it, and stop. When the `Built:` line of `design.md` covers every sentence, read no more: say how to open it, ask what to change, and stop.
2. Say in two or three lines what you will make, and the one run that shows it works as the sentences say. Ask whether to go on.
3. On yes, save a sentence that changed, then build only what the sentences say, keeping what already works. Write at once, one file a call, never the whole in your head first. Run it as its user does and look at what comes out. Fix a failure before you show it. Then write under the title of `design.md`: `Built: 1 to <last>. Open: <how>`.
4. Ask whether anything bothers them: `OK` or `Say more`. The question itself says, in three or four lines, what they can do now, how to open it, what the run showed and what you could not run.
5. On `OK`, say in one line that it is finished.

## When they say something is wrong

1. First, in `design.md`, drop the `Built:` line and edit the sentences that change, one by one: the screen shows each before and after. If none changes, say so.
2. Wait for no answer. Change what was built, then steps 3 and 4 of realize, naming what changed.
