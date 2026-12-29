# How Claude and Codex differ in use

DDL goes the same way in Claude and in Codex. The experience is put into words before anything is built, you decide, and what you agree to stays in files. The commands, Cards, pull requests and checks are the same. In Symphony, a finished pull request waits silently in the morning brief on both while other work goes on. Everything that waits is asked together, when no work is left to go on with and when you become active. Claude shows the questions side by side, and Codex one after another.

What differs is how a conversation waits for you, what sets it going again, and how far a program the agent runs can reach. The table shows it from your side.

<!-- dd: hosts -->
| When | Claude | Codex |
|---|---|---|
| You start | Type `/ddl` in the terminal | Type `$ddl` in the desktop app; its list of commands shows it as “$DDL” |
| You are asked a question | The choices open, and the question stays in the conversation. With some settings it times out when left alone; a timeout is no answer | It holds its reply for up to 30 minutes, and the question stays on the screen that long. After that you are asked, when you next speak, whether to show it again |
| Permission is needed | Calls inside what you approved go on unasked. Others follow Claude Code’s own permission settings | Calls inside what you approved go on unasked. Codex may ask about others that leave its sandbox |
| A call goes outside what you approved | The gate refuses and names the next call | The gate refuses and names the next call, but does not run until you choose Trust when Codex asks about DDL’s hooks |
| The agent runs a program | DDL sets no limit. Unless you turn on Claude Code’s own sandbox with `/sandbox`, the program reads and writes files with your rights and connects anywhere | DDL sets no limit. Unless you change its settings, the sandbox Codex comes with limits writing to the working folder and temporary folders, and turns network access off |
| A long check runs | The check runs in the background, and the conversation goes on by itself when it ends. You can talk meanwhile | The reply goes on until the check has ended, sometimes for hours. It reads what you say when it moves to its next call |
| You write during the work | It reads your message at the next step | It reads your message at the next step. While it waits for a worker, it may read it only when the worker is done |
| It tells you how the work goes | In one short line | In two or three sentences, with what it found and why |
| It is your turn | The question shows in the conversation | The question shows in the conversation, and the desktop app’s “Up Next” says in one line what it waits for |
| The reply has ended | While the conversation is open it starts at a set time, at the end of a check and at another conversation’s message | In the desktop app, while work you approved is left, it wakes each hour, says how the work goes and goes on. With none left, and in a terminal, it does nothing until you write |
| Night work and the morning brief | It also does the night’s work and the morning brief; these two are not yet checked on the real host | A Claude Code conversation does the night’s work and the morning brief |
| The conversation gets long | Where the project sets DDL’s size for a summary, the summary keeps your words and the Card’s state is handed over | Where the project sets DDL’s size for a summary, the Card’s state is handed over. How it summarizes cannot be told, so your words may not stay |
<!-- /dd: hosts -->

## When you leave a Codex conversation

While work you approved is left, the desktop app wakes the conversation each hour, as long as the Mac and the app are on. DDL has it make that schedule when its reply ends and delete it when the work is done. Each time it says in a line or two how the work goes, takes in what changed on main and what other conversations wrote, and puts finished work on the list of what waits for you. Everything on the list is asked together, when no work is left to go on with and when you become active.

It asks for no permission at such a time, so what its sandbox stops waits for you, and it says so. If your version of Codex does not run DDL then, it says that in one line and deletes the schedule. A schedule you made in the app yourself is left as it is.

In the terminal, a conversation goes no further until you write to it. Work you want done meanwhile can go on a Card, which a Turn open in Claude takes. The morning brief opens when you write to start your day.

The guides say how each is installed and used: [Claude](../hosts/claude/README.md), [Codex](../hosts/codex/README.md). In OpenCode DDL runs as Aria or Sonata, and in a Symphony project `/draft` decides what a Card says and `/realize` takes it to its pull request, while `/turn`, `/watch` and the approval of a pull request stay in Claude Code and Codex: the [OpenCode guide](../hosts/opencode/README.md) says what happens there and what to look out for.

[All documents](./README.md) · [Back to DDL](../README.md)
