# What OpenCode taught

For whoever changes DDL in OpenCode: read this before writing. Each line: what happens → what to do. Tried on 2026-12-28 with OpenCode 2.6.7 on macOS, typed on its screen, in configuration folders made for the try, with a stand-in model that gives fixed answers. *Read* means its documentation says so and nobody tried.

## Commands and what they carry

- `` !`…` `` in a command file runs before the text is sent, in the person's own shell and in the open folder; it passes no hook, and neither `ask` nor `deny` in the permissions stops it. In the words typed or pasted after the command it runs too, wherever the file puts them and also when it does not name them; in an ordinary message it does not → DDL has no command file: its plugin makes the commands (`ctx.command.transform`), runs `page.sh` itself and puts the typed words into the message as they are.
- *Read* (the source of 2.6.7): of two commands of one name the one registered later stays, and the files in `commands/` are registered after every plugin that is not OpenCode's own → a file there, in `command/`, in a project's `.opencode/` or under `commands` in the settings goes before the plugin's command of that name: `doctor` names each. A link there that leads nowhere is passed over → DDL's earlier ones stay, for the way back to that version.
- A command and a Claude Code skill of the same name in `~/.claude/skills`: the command runs. Of DDL's skills there OpenCode lists `ddl-protocol` alone to the model → each command says to read no other DDL file.
- A command typed with nothing after it: the first Enter picks it from the list, the second sends it → a script types Enter twice.

## Instructions

- An `AGENTS.md` written during a conversation reaches the model with its next request → nothing has to be opened again after `/ddl`.
- `AGENTS.md` of the open folder reaches the model. With one there, `CLAUDE.md` is not read (read) → the template tells the model to read it.
- With Claude Code on the machine, the person's own instructions and skills for it go into every first request: 57,965 bytes for a `hello` in an empty folder, 22,282 with `OPENCODE_DISABLE_CLAUDE_CODE=1` → start OpenCode with it where a model on that machine answers.
- Without anything of the person's, a request already carries about 22,000 characters, 12 tools among them → keep DDL's own part short: a model on the person's machine read about 90 tokens a second.

## Questions and refusals

- The `question` tool takes a header, a question and choices with a label and a description; the choice comes back to the model and to a plugin → two choices, the approving one first.
- An answer typed in the question's own field reaches the plugin as the same text a click gives → a typed label counts as the choice.
- A plugin refuses a tool by throwing in `tool.hook("execute.before")`, a subagent's call and a call inside `execute` too; nothing runs and the model reads the reason → the refusal says the next step.
- While a question is open the model can still call tools: a write sent beside it ran where no plugin refused it → hold every call that writes until the answer is there.
- `opencode --continue` opens the last conversation again: an open question is gone from the screen, the plugin starts anew, and the next request still carries all that was said → read back what a plugin needs from its own record, and prepare the question again.
- A question the person closes ends the reply: `form.cancelled` and `session.execution.interrupted` arrive, `execute.after` does not → take the question as unanswered.

## What a plugin sees

- A `.js` file reached through a link in `plugins/` loads, from `~/.config/opencode` and from `OPENCODE_CONFIG_DIR` → the install links it.
- `session.hook("prompt")` gets what was typed, for a command its whole page with the words put in → keep the command and the words, not the page.
- What a plugin adds to that text shows on the person's screen; what it adds in the `context` hook reaches the model alone → the gate's notes go there.
- The screen folds every tool call into one line (`4 edits, 4 thoughts`), an edit's diff too → what the person must see is a question, the model's own text, or a plugin's.
- `session.synthetic` with a `description` puts those words on the screen at once, several lines too, and its `text` before the model as a message, without starting it (`resume: false`); the `prompt` hook does not fire for it → which sentences of the design changed is shown so.
- A shell call moves to the background after 2 minutes, 10 at most when its `timeout` says so, and what it prints then reaches no `execute.after` → the plugin sets the longest wait for a `ddl` call.
- A model in doubt whether it may ask Git typed `which ddl; git status`, found no `ddl` and stopped → the page says what no commit holds, and the plugin answers a search for `ddl`.
- With everything built, the same `/realize` took 100 seconds once and 340 the next time: 83 of them went to whether it may ask Git, 174 to which choices to offer → the script counts what is built and prints the one next step.
- What a person answered to "What do you want to change?" was taken once for a correction and once for a new wish: the model weighed it for nearly three minutes, then asked before building → the script says that it is a correction.
- Told to run a line "with `sonata` for `aria`", the model typed `start.sh aria sonata`, and the person who asked for Sonata got Aria → the page says how the line ends, and the script goes by the last name.
- A subagent's session has a `parentID` → its calls are judged as the parent's.
- `shell.hook("create.before")` can set a variable for a command and runs for the person's own `!` line too → never throw there.
- What `execute.before` puts into a tool's input is what runs, a command's `workdir` and the paths in a patch too, and what `execute.after` puts into its result is what the model reads → a model types a relative path, or a question's ID alone, and the plugin fills in the rest.
- OpenAI's models write with `patch`, not with `write` or `edit` → the plugin hands it to the gate as Codex's `apply_patch`, whose files the gate reads.
- A summary of a long conversation replaces every message before it, the page of the typed command too: the next request holds the system's words and one message that begins with `<conversation-checkpoint>`; `session.hook("compaction")` runs just before → the plugin keeps the page's rules, the files no commit holds and the last step a call named, and adds them to that message, in the same words at every request.
- 12-29, 2.6.7, a stand-in model scripted to go on reading until a call is refused: `session.hook("compaction")` waits for the gate's answer, words added there stand in the next request, and a call refused with them reaches the model as that call's error → what must happen next can be held by refusing the rest. No real model has met it yet. Where the reply to its request for a summary is a tool call, the request comes once more, and the hook runs once.
- A plugin that fails to load says so in the log alone, and settings can switch plugins off → `doctor` reads the settings.

## Models

- A model on the person's machine wrote 13 to 17 tokens a second: with long pages the first question came after 17 minutes → short pages, one per command and folder.
- The same model asked its last question with no word before it: what it meant to say stood in its thoughts alone, and the person was asked for OK without knowing how to open the thing → the question itself says it.
- With one page of 2 KB and the next step in each answer it took a Card to its pull request in 9 minutes 21 seconds, one correction included: 16 requests, 16,300 tokens at most. The first question came after 5 minutes.
- It thought for 80 seconds about one line that could be read two ways, and one that said to stop unless something was agreed was passed over by two small models and obeyed by the strongest → one plain next step at a time, and what must hold is checked by the gate.
- Asked to say which sentences change before it changes them, it wrote that in its thoughts alone, twice, and went on to the tools → what must be seen is not left to the model: the plugin shows it.
- `/realize` in a new conversation with everything built read it all again and gave no answer in seven minutes → a line in `design.md` says what is built and how it is opened.
- It read 11,000 tokens of code that one page of explanation would have replaced, then thought up to its limit → name the few lines a task needs.
- Its conversation was summarized once at about 50,000 tokens; it went on with the work without reading its page again → the next step stands in what a call prints, not in the page alone.
- On a larger Card that happened four times in an afternoon: it no longer knew how `ddl show` is typed, looked for a file of that name for 15 minutes, and took finished work for work left → what the summary loses is given again, and it says that the summary is wrong where they differ.
- Checks failed in a Card's new folder because an installed part stands outside Git; with the part installed the old failure still stood, and it went looking for a cause in the code → `ddl take` names such parts, and `ddl show` runs again what failed.
- With the next step printed by each call in place of a longer page, a fast model took a Card to its pull request in 14 requests, not 19, and its conversation grew to 9,900 tokens, not 14,000 → put a step where it is reached.
- The same model spent nine minutes on one thought, up to its limit of 8,192 tokens, and looked for the form of a file outside the open folder → a page shows the form of what it asks for, and says to read nothing outside.
- In each of three days it made up every file in its thoughts first, was cut off at that limit after ten minutes and had written nothing → the page says to write at once, one file a call.
- To say how the thing is opened it wrote the command in backquotes, inside double quotes: the shell ran the server instead, and no question came → the plugin hands the texts of a `ddl` call on as they were written.
- It read the sentences of a long design and not its decisions, and wrote its commit in the Card's language where a decision asks for English → `ddl take` names the lines that bind it and shows the last commit's title.
- It searched twice for an `AGENTS.md` in a project whose instruction file is another → `ddl take` says the name that is there.
- A fast model made files to try things with and then removed them: the settings ask the person before each `rm`, and the day stood still → the pages send what is tried out to a new `mktemp -d` that is left there.
- A command typed alone was answered in English to a person of another language → the page says which language the computer speaks.
- 12-29, `gpt-6.1-terra`, Sonata, an app where another number in the address opened someone else's note: it typed `ddl show` with that still in the code, found it in the step the call printed, closed it and tried it as another person → a step the work must not miss is printed where the work has to pass. `gpt-6-luna` in Aria, which has the step on its page alone, closed it too; told to say what it could not look at "(known holes in a library)", it wrote that there were none → say when a line is due, and what it says.

## Trying it without a window

- `opencode run "/realize"` sends those words as they are: no command runs, and the model looks for one all over the home folder → send what the plugin sends, the page `page.sh realize` prints and the typed file below it.
- Without `--standalone` it reaches for the port of the person's own service → give it `--standalone`, and the four `XDG_…_HOME` and `DDL_GATE_GRANT_DIR` below a folder of the trial.
- A question there is cancelled at once → it shows the work up to the question, not what follows the answer.
