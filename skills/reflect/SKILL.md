---
name: reflect
description: Detect where code or use has parted from the experience in design.md, then reconcile
argument-hint: "[path]"
disable-model-invocation: true
metadata:
  short-description: Code to Design
---

# reflect

Detect where code or use has parted from the experience in design.md, then reconcile.

## Usage

- `/reflect` — Check entire project alignment
- `/reflect <path>` — Check specific file/directory

## Phases

### Phase 0: INIT

A command run from a user-level install follows the project's own copy when one exists (`.claude/skills/<name>/SKILL.md`, or the file the project's instruction file names as the command's source): the project's version is the one that runs.

1. Read the DDL protocol when it is not already in context: the project's copy when present (`.claude/skills/ddl-protocol/SKILL.md`, or the file the project's instruction file names as the protocol); otherwise the user-level copy (`$HOME/.claude/skills/ddl-protocol/SKILL.md`). Follow its Start steps before continuing.
2. Read the project's guidance file when it is not already in context (the host loads `CLAUDE.md` or `.claude/CLAUDE.md` at session start), and any applicable command overlay.
3. Read `design.md` when neither it nor its outline is in context; before work that touches a section, read that section's body in the original (Notebook).
4. Extract scopes, principles, Experience, Binding Decisions, Direction, and Acceptance Gates (Notebook); this command reads these sections whole
5. If no `design.md` exists → refuse ("Nothing to reflect against")
6. If a path is given, work only on the scopes it covers

Read the Notebook operation for the section rules.

When a STOP needs a decision, read the Approval operation and its implementation for the current host before presenting the decision. When a SWARM fires, read the Parallel work operation and its implementation before fan-out.

### Phase 1: READ

+++SWARM: 2+ scopes in design.md

```
  team: reflect-read
  spawn: reader-{scope}
  type: Explore
  max: 5
  batch: auto
  each: |
    Scan {scope} for current implementation state,
    including the technology it uses (manifests, lockfiles, config, entry points).
    End with the handoff (Parallel work Formats), one `Needs` line per finding.
  collect: lead also inspects design.md for consistency
```

The lead alone reads what use taught, naming the period: the Field record (from the main work tree) for the days `## Turn` gives, the Cards of what was said in use, the fixes the principal said again (a Watch's reopening is use), and what they said here. With no record of use, say so (「使われたときの記録は無い」); ask for nothing new.

### Phase 2: COMPARE

The lead:

1. Compare each scope's implementation against the principles and Binding Decisions
2. Compare behavior and what use taught against Experience (D9)
3. Compare finished work against Direction and Acceptance Gates through their passed marks (Notebook; D7, D8), and which stages deviated
4. Compare Scopes and Validation against the repository (D4)
5. Classify divergences:
   - **Words outdated** — the code or use shows a better way to the same experience: correct the design
   - **Code left** — it violates a principle or a Binding Decision (D6), or does not deliver an Experience item: the next work (Phase 3), never rewritten here
   - **Undecided** (D12) — the principal chooses
   - **New pattern** (D2)
   - **Spent** (D7, D8) — retire them to the history, gates that keep running to Validation first (Notebook)
   - **Past kept** (D10) — move it to the history (Notebook)
   - **No room** — what must go in does not fit under a limit, or an earlier change used the room kept; swap (Notebook's Swap), never drop it
6. Where the project keeps its own headings for these sections (`Stack`, `Execution plan`), propose one mapping (Notebook Exceptions)
7. When a swap's order has nothing left to take out, propose the sentences to merge, before and after (D11)

+++DETECT:
  D1: Drift — Implementation contradicts a stated principle
  D2: New Pattern — Code has a pattern design.md lacks
  D3: Outdated Principle — Principle references removed/changed behavior
  D4: Stale Reference — a link or path of design.md no longer exists, or a Validation command cannot run
  D5: Self-Contradiction — Two principles conflict
  D6: Binding Drift — Code uses a technology that replaces, bypasses, or contradicts a Binding Decision, or the reason a Binding Decision gives no longer holds
  D7: Spent Direction — a stage whose gates are all marked passed, or the section after every stage is done
  D8: Spent Acceptance Gates — every gate is marked passed and the section remains
  D9: Experience Gap — code handles a state Experience does not describe, or does not deliver an Experience item
  D10: Past Kept — design.md holds a dated event, a finished stage's outcome, or a measurement of a past run outside the lines, marks and cells Notebook Formats define
  D11: Design Change — a proposal would add, change or remove a principle or a Binding Decision, remove or alter an Experience item, or add one with no source (Notebook's Swap)
  D12: Undecided — the words and the code differ, and neither the history nor what use taught tells which left

Only the principal resolves D6: make fixing the code the next work, or change the Binding Decision. D11 asks with options: apply the proposal, leave it unapplied, or revise it. D12 asks per place: correct the words, or make the code the next work; until then neither changes.

+++STOP: on D6
+++STOP: on D11
+++STOP: on D12

### Phase 3: APPLY

Make a snapshot (the entry's rule; the gate's `snapshot`) before the first change.

+++DETECT:
  D13: No Snapshot — the snapshot cannot be made (no gate, no Git repository, or a failure)

D13 asks with options: apply without a snapshot, or apply nothing.

+++STOP: on D13

Apply every proposal inside design.md and its history, swaps included, each added Experience sentence's source in the history alone (`- Added: <sentence> (said <date>: <words>)`, `(use: <date or #Card>)` or `(code: <place>)`), then run the gate's `context --swap` and have its pairs read (Notebook's Swap); apply a D6, D11 or D12 proposal only as its answer chose.

Code that left becomes the next work, one per place, saying where it left which sentence, not how to fix it, copying nothing from the Field record:

- With `## GitHub` or `## Turn`, in Symphony: read the open Cards there; name the one holding the place, else make a Queued Card by the gate's `queue --title <title> --body-file <temp file> --language <en|ja>`.
- Elsewhere, or if that fails: a report line, `/realize` with the words to give it.

+++SWARM: 2+ changes across scopes

```
  team: reflect-apply
  spawn: writer-{scope}
  type: general-purpose
  max: 5
  batch: auto
  each: |
    Apply to {scope} the changes listed here, nothing else.
    End with the handoff (Parallel work Formats).
  collect: lead summarizes changes
```

### Phase 4: REPORT

+++STOP: always

Ask nothing (Approval Exceptions: informational).

+++Report:
Outcome: the applied changes, numbered with stable IDs, each with its target (principle, Binding Decision, Direction stage or section) and effect, what went in, each added Experience sentence whole, by source, the code's alone under `Nobody said this` (「言われていない文」), or that none was added; what went out and its carrier, how many wait; the snapshot ref; the next work: each Card's number and how many, or its line.
Consequence: the changes stand uncommitted; an added sentence called wrong (「違う」) goes out, the history saying so (`- Dropped:`); the snapshot undoes all but a Card made here: say how to withdraw it (`queue`'s `change`).
Review detail: what was read of use and its period; each change's type, finding and file/line evidence; what each retirement moved to the history; each finding left unapplied and why; each changed document whose language counterpart needs syncing, and why (`/resonate`).
Choices: none. With no findings, state that nothing changed.

## Constraints

+++NEVER: Change a project file but design.md and its history (code is next work), or a Binding Decision, principle or behavior unasked
+++NEVER: Hardcode scopes — they come from design.md
+++NEVER: Skip meta-reflection (design.md itself)
+++NEVER: Add a Binding Decision row for a technology found only in code (an existing premise: Notebook Exceptions)
