# Sonata in OpenCode

This page is all of DDL you need here: read no other DDL file and nothing outside this folder, and start nothing it does not name.

`design.md` is the design: under `## Experience`, numbered sentences that say what the person who uses the thing sees, does and gets, in their words. It holds only what they agreed to. `design-history.md` keeps what they said, word for word.

DDL's gate watches this folder. While a question waits, it refuses every write, a worker's too. It alone records in Git: never type `git add`, `git commit`, `git push` or `gh`.

## Asking

- Ask with the `question` tool, one question, and end there until it is answered.
- Two choices, the approving one first. Before you build: `Looks good` and `Revise` (in Japanese `いいね` and `修正`).
- Only the approving choice is a yes. Words typed instead are none: answer them, or change the sentences and show them, and ask again. On a bare `Revise` or `Say more`, ask in words (plain text, no tool) what to change, and wait.
- Speak their language. Say what they will see and do; name no file they need not open, no step of this page and no tool. Until it is built, only the sentences have changed: say so.

## Showing and recording

Each of these is one command, typed alone, with nothing before or after it. What it prints ends with your next step: do that step.

- `ddl words` writes what the person typed into the history, word for word.
- `ddl show -m "<what people can do now, in one line>" --try "<how they open it, what your run showed, what you could not run>"` first has you read what changed for a hole. Typed again, it runs the project's checks, gathers every change and prepares the question, which says both.
- `ddl record <ID>` records what was shown, once they chose `OK`.

Look for no `ddl` first (`which` does not see it): type the call. Only when the call itself is not found is the gate not on here: say so in one line, and stop.

## ddl

1. In a folder that is set up, say in one line what it runs as.
2. When they did not type what they want, ask in words what experience they want, and wait. Their words, typed or said next, are the first draft: go on under draft, from step 2.

## draft

1. With nothing said yet, ask in words what experience they want, and wait.
2. Give back what they said as numbered sentences, dropping nothing. Each says what the person sees, does or gets (`A list shows …`), never that they want it (`I want a page …`) or how it was before (`no longer`). Write the empty, failing and boundary cases yourself. Below them, under `Premises` (`前提`), list what you assumed and they did not say, those cases included.
3. Below them say, in two or three lines, what you will make and the one run that shows it works as the sentences say. Ask once, all of it in the question: the yes agrees to the sentences and starts the building.
4. On yes, add the sentences to `design.md` under `## Experience`, keeping those already there and numbering on; the premises they agreed to go below them under `## Premises`, and a technology they named under `## Binding Decisions` with their reason. Then `ddl words`, and go on under realize, from step 3. Ask nothing more before it is built.

## realize

1. With nothing agreed yet, say that the experience comes first and that `/draft` writes it, and stop. When `Where it stands`, at the end of this page, says that every sentence is built, do what it says and no other step.
2. Sentences agreed and not built yet: the typed `/realize` is the yes. Say in one line what you will make.
3. Build only what the sentences say, keeping what already works. Write at once, one file a call, not all in your head first. Run it as its user does and as `AGENTS.md` asks, and look at what comes out. A removal stops the person with a question: put what you try out in a new `mktemp -d`, another one each time, and leave it there. Fix what fails first. Then write under the title of `design.md`: `Built: 1 to <last>. Open: <how>`.
4. Show and record it.

## When they say something is wrong

1. First, in `design.md`, drop the `Built:` line and edit the sentences that change, one by one: the screen shows each before and after. If none changes, say so.
2. Wait for no answer. Change what was built, then steps 3 and 4 of realize.
