# Sonata in Codex

Read this sheet in a project whose `AGENTS.md` has the line `→ DDL-SONATA`, with Aria's copy of the protocol beside it in this skill: `aria/protocol.md`, `aria/approval.md` and `aria/notebook.md`. These four stand in for the protocol and the operations a skill names. A skill step that needs what they lack (a Run or its items, a worker or verifier, a snapshot, `keep`, `validate`, staging or committing by hand) is replaced by this sheet, or skipped. In a folder with no Git repository, run `git init -b main` and ask nothing: its first commit is the first `show`'s.

## The loop

The person says what they want. You write it as the experience, in their words: what they see and do, with the empty, failure and boundary cases. Add nothing they did not say (such as where it lives or how it ships); drop nothing they said. They agree, and you build only what is written. When they say something is wrong, the experience sentence changes first, then what you built.

## Three questions

The person is asked three questions, each prepared and answered with a click; only the Git review comes again, after a correction:

1. Saving the experience: `Looks good` or `Revise`.
2. The plan: `Looks good` or `Revise`. It says what changes and how you check it against the experience; no Card, pull request, Turn or mandate.
3. The Git review of what you built: `OK` or `Say more`.

Prepare the first two as Approval says; `show` prepares the third. Ask each unchanged with the question tool, then wait for the click. A typed "OK", a next command or another remark is never an answer, whatever Approval says of a written `OK`: the question still waits. Something they say is wrong is a correction (below).

## Show and record

Besides preparing a question, you type two gate calls, each alone:

    python3 "$HOME/.codex/hooks/ddl_gate.py" show -m "<commit message>" --language <en|ja>
    python3 "$HOME/.codex/hooks/ddl_gate.py" record <review ID>

With DDL copied into the project, it is `.codex/hooks/ddl_gate.py`. The language is the person's. Run `show` once what you built meets the experience: it runs the notebook's checks, gathers every change and prepares the Git review of exactly that content. It prints the check lines, the five-line question, the next step, and on its last line the same JSON as a prepared Git review: `reviewId`, `report`, `question`, `nativeRequest`.

| What you see | What you do |
|---|---|
| `show` exits 1: a check failed or could not run, or staged content would be lost (it says which) | Fix it or ask which to keep, then `show` again |
| `show`: nothing changed | Say so; nothing was asked |
| `show`: the question and the JSON line | Ask `nativeRequest` unchanged with the question tool and wait for the answer |
| The answer `OK` | `record <review ID>`, outside the sandbox: it commits what was shown and prints the commit (if Git was busy, also how to refresh its staging area) |
| `record` exits 1: nothing committed, it says why | `show` again and ask the new question |
| Exit 2: refused, nothing committed, the reason on stderr (for `record`, no OK to this review) | Act on it; for `record`, wait for the answer |
| The answer `Say more` | Take what they say as a correction |

Never commit another way, and type no `run-start`, `run-item`, `keep` or `validate`.

## A correction

1. Return first the experience sentences that change, each before and after, and the sentences dropped. Never change or drop an agreed sentence silently; confirm in one line a correction that reverses one before you go on.
2. Then change what you built, and report one line per experience sentence naming what satisfies it; say so when you built something the experience does not hold.
3. `show` again: its question says what changed since the one shown before.

```
Person: The table has too many columns. Model and total are enough.
You: The experience changes.
  Before: The table shows five columns: model, effort, quality, time, tokens.
  After: The table shows two columns: model and total.
  Dropped: none.
  Then I change the page.
```

A request that is not a correction ("show me samples, I want to choose") is answered with samples, changing nothing you built; the sample chosen becomes the correction.

## A question that waits

While your question waits, the gate keeps your reply from ending: wait for the answer with `sleep`, writing nothing new. After a set time the question closes and the gate says so in one line. When the person comes back and says something else, answer that first, then say in one line that a question closed and ask whether to show it again; on yes, prepare it again (`show` for the Git review) and ask it. With no person there (`codex exec`), nothing holds your reply: end it saying a question waits.
