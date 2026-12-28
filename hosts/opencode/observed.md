# What OpenCode taught

For whoever changes DDL in OpenCode: read this before writing. Each line: what happens → what to do. Tried on 2026-12-28 with OpenCode 2.6.7 on macOS, typed on its screen, in configuration folders made for the try, with a stand-in model that gives fixed answers. *Read* means its documentation says so and nobody tried.

## Commands and what they carry

- A command file reached through a link is found and runs → the install links, it does not copy.
- `` !`…` `` in a command file runs before the text is sent, outside OpenCode's permissions, in the open folder; what it prints is not read for further blocks or for `$1` and `$ARGUMENTS` → a folder's state and `design.md` can go in with the command.
- `` !`…` `` in the words typed after a command runs too, wherever the file puts them and also when it does not name them. In an ordinary message it does not → never ask for text by others after a command.
- A command and a Claude Code skill of the same name in `~/.claude/skills`: the command runs. Of DDL's skills there OpenCode lists `ddl-protocol` alone to the model → each command says to read no other DDL file.
- A command typed with nothing after it: the first Enter picks it from the list, the second sends it → a script types Enter twice.

## Instructions

- `AGENTS.md` of the open folder reaches the model. With one there, `CLAUDE.md` is not read (read) → the template tells the model to read it.
- Without anything of the person's, a request already carries about 22,000 characters, 12 tools among them → keep DDL's own part short: a model on the person's machine read about 90 tokens a second.

## Questions and refusals

- The `question` tool takes a header, a question and choices with a label and a description; the choice comes back to the model and to a plugin → two choices, the approving one first.
- A plugin can refuse `write` and `shell` before they run, a subagent's too, and the reason reaches the model → what a gate for OpenCode would use. Aria has none: the text asks the model to wait.
