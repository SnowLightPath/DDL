# Sonata in Codex

Read this sheet in a project whose `AGENTS.md` has the line `→ DDL-SONATA`, with Aria's copy of the protocol beside it in this skill: `aria/protocol.md`, `aria/approval.md` and `aria/notebook.md`. These four stand in for the protocol and the operations a skill names. A skill step that needs what they lack (a Run, a worker or verifier, a snapshot, `keep`, `validate`, staging or committing by hand) is replaced by this sheet, or skipped. In a folder with no Git repository, run `git init -b main` and ask nothing. What `$ddl` sets up gets no commit or Git review of its own: the first `show` takes it in.

## The loop

The principal says what they want. What they say first after `$ddl` is that too, even as "write it now, show me". You return it as the experience, in their words: what they see and do, with the empty, failure and boundary cases. Drop nothing they said. End your reply there and wait for their yes; then the save question names what they did not say, those cases included, as premises to correct.

## Three questions

The principal is asked three questions, each prepared; only the Git review comes again, after a correction:

1. Saving the agreed experience: `Looks good` or `Revise`.
2. The plan, at "build it": `Looks good` or `Revise`. It says what works first, what changes and how you check it; no Card, pull request, Turn or mandate.
3. The Git review of what you built: `OK` or `Say more`.

Prepare the first two as Approval says; `show` prepares the third. Ask each unchanged with the question tool, then wait for a click or, at the first two, a typed line Approval counts (step 3). A next command or other remark answers nothing: the question still waits. Something they say is wrong is a correction (below); at the first two questions it changes the words, and the same question is asked again before you build.

One more question comes only when an agreed sentence or decision cannot hold, the code may be right instead, what they ask goes against a decision, or a hole stays open: stop and ask a prepared question with the choices (`$reflect`'s own; else keep the sentence and build another way, change it, change the decision). Never pick one yourself.

## Show and record

Besides preparing a question, you type two gate calls, each alone:

    python3 "$HOME/.codex/hooks/ddl_gate.py" show -m '<commit message>' --language <en|ja>
    python3 "$HOME/.codex/hooks/ddl_gate.py" record <review ID>

With DDL copied into the project, it is `.codex/hooks/ddl_gate.py`. The language is the principal's. Once what you built meets the experience and `design.md` has what it taught, look for a hole as `closing.md` beside `$ice` says (again after each change; always report its one line), then run `show`: it runs the notebook's checks, gathers every change into a Git review of exactly that. It prints the checks, the five-line question, the next step, and on its last line the same JSON as a prepared Git review: `reviewId`, `report`, `nativeRequest`.

| What you see | What you do |
|---|---|
| `show` exits 1: a check failed, or staged content would be lost | Fix it or ask which to keep, then `show` again |
| `show`: nothing changed | Say so |
| `show`: the question and the JSON line | Ask `nativeRequest` unchanged with the question tool and wait |
| The answer `OK` | `record <review ID>`, outside the sandbox: it commits what was shown and prints the commit (if Git was busy, also how to refresh staging) |
| `record` exits 1: nothing committed, it says why | `show` again and ask the new question |
| Exit 2: refused, nothing committed, the reason on stderr (for `record`, no OK to this review) | Act on it; for `record`, wait for the answer |
| The answer `Say more` | Take it as a correction |

Never commit another way; type no `run-start`, `run-item`, `keep` or `validate`.

## A correction

1. Ask what differs if unsaid. Return the experience sentences that change, each before and after, and the sentences dropped; end your reply and wait for their yes. When none changes, say so in one line and fix it. Never change or drop an agreed sentence silently. Before a fix that undoes an earlier one they did not ask to undo, ask in one line which side loses less for the person who uses the thing and write the answer in design.md.
2. After the yes change the design, with their words whole in the history, then what you built, and report one line per experience sentence naming what satisfies it.
3. Look for a hole in what changed, then `show` again: its question says what changed since the one shown before.

```
Principal: The table has too many columns. Model and total are enough.
You: The experience changes.
  Before: The table shows five columns: model, effort, quality, time, tokens.
  After: The table shows two columns: model and total.
  Dropped: none.
  Is this right?
Principal: Yes.
You: change design.md, then the page.
```

## A question that waits

While your question waits, the gate keeps your reply from ending: wait for the answer with `sleep`, writing nothing new. After a set time the question closes and the gate says so in one line. When the principal comes back and says something else, answer that first, then say in one line that a question closed and ask whether to show it again; on yes, prepare it again (`show` for the Git review) and ask it. With nobody there (`codex exec`), nothing holds your reply: end it saying a question waits.
