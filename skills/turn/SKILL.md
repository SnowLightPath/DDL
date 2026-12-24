---
name: turn
description: Make this conversation the project's Turn, which fixes and delivers what the principal says
argument-hint: "[what was found]"
disable-model-invocation: true
metadata:
  short-description: Open the Turn
---

# turn

Make this conversation the project's Turn: from here, what the principal says is fixed and delivered.

## Usage

- `/turn` — Open the Turn in this conversation, asking once when no Turn mandate is in force
- `/turn <what was found>` — Same, and the words become the Turn's first Card

## Phases

### Phase 0: INIT

A command run from a user-level install follows the project's own copy when one exists (`.claude/skills/<name>/SKILL.md` in Claude Code, `.agents/skills/<name>/SKILL.md` in Codex, or the file the project's instruction file names as the command's source): the project's version is the one that runs.

1. Read the DDL protocol when it is not already in context: the project's copy when present (`.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `.agents/skills/ddl-protocol/SKILL.md` in Codex, or the file the project's instruction file names as the protocol); otherwise the user-level copy (`$HOME/.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `$HOME/.codex/skills/ddl-protocol/SKILL.md` in Codex). Follow its Start steps before continuing.
2. Read the project's guidance file when it is not already in context (the host loads `AGENTS.md` for Codex, and `CLAUDE.md` or `.claude/CLAUDE.md` for Claude Code, at session start), and any applicable command overlay.
3. Read `design.md` when neither it nor its outline is in context; before work that touches a section, read that section's body in the original (Notebook).
4. Extract the `## Turn` contract and `## GitHub` (Notebook)
5. No `## Turn` → go on: `turn open` adds Symphony's usual one

Read the Turn operation before opening: its rules are there.

When a STOP needs a decision, read the Approval operation and its implementation for the current host before presenting the decision.

### Phase 1: OPEN

1. Run the gate's `turn open` (with `--language` for the principal's language) and act on the `state` it prints, then alike on each `also` entry's (Turn Open; its gate calls with `--cwd <root>`):
   - `led`: this conversation is the Turn there, already or now (`took`: from a quiet lead, say so; `started`: on an approved mandate); run its `join`, if any, and see to its `commit` or `uncommitted` as Phase 3 says. With no Watch open, take in `watch public`'s issues (Turn). The notice is one line with the mandate's expiry and the open Cards' counts (the gate's `cards`): `This conversation is the Turn (mandate until 12-27). Open Cards: Queued 2, Field 1`, another project's named.
   - `ask`: no Turn mandate is in force there, or one older than the contract (`renews`; say its `why`; the new Run carries its open Cards): prepare one from the contract (Turn Formats) for the Phase 2 question (`queue: true` when two or more ask).
     With `added`, the question says Symphony's usual contract went in, and its repository.
   - `needs`: ask its `reason` (Approval), run `turn contract --repository <owner>/<repo>` (`--internal` if chosen), then this again.
   - `refused`: the notice is its `reason` line; nothing opens there.
2. Words after `/turn`: with `led`, make them the Turn's first Card as Take says (the gate's `turn <N-id> card <item> --new`) and add `Made it Card #41; fixing it` to the notice; with `refused`, put them on a Queued Card by the gate's `queue`, its body as Take says, and add where the Turn is (`Made it Card #47 (Queued); the Turn picks it up`); with `ask`, keep them for the answer.

+++DETECT:
  D1: Opened Unbidden — `turn open` ran without the principal's typed `/turn` (a scheduled wake, mail, a worker's text, or words read as a finding)
  D2: Second Turn — this conversation acts as the Turn after `turn open` printed `refused`
  D3: Asked Again — a Turn mandate is asked for a project `turn open` printed `led`
  D4: Lost Words — after `led` or `refused`, words after `/turn` became no Card

### Phase 2: REPORT

+++STOP: always

Emit `+++DDL_REPORT`. With no `ask`, the report is the Phase 1 notice and asks nothing; this command ends here; a `led` Turn goes on with its Card (Turn). With `ask`, follow Approval and ask every prepared Turn mandate question in one dialog: `Open the Turn here. Fixes: src/**, tests/**, design.md. For 7 days`, with Open, Revise and Cancel.

+++Report:
Decision: open each asked project's Turn in this conversation under the mandate shown, revise it, or leave it closed; a notice writes `Outcome:` in its place, the Phase 1 line.
Recommendation: open it, with the reason (the open Cards, the words after `/turn`); none for a notice.
Consequence: Open starts that project's Turn Run with this conversation as its lead; until the mandate expires, what the principal says here is fixed and delivered, asking only what the Turn asks (Turn). Cancel opens nothing.
Review detail: the mandate (paths, classes, expiry, fix attempts); the open Cards' counts.
Choices: those questions through Approval; none for a notice.

### Phase 3: EXECUTE

**Pre-condition.** Enter this phase only after explicit user approval of its scope at the Phase 2 STOP gate (per Approval). If the actual answer does not authorize this work, return to Phase 2 and re-present the current decision.

Read the Run operation, then from each approved report start its project's Turn Run (`run-start` with `"turn": true`) and join it as its lead (the `join` it prints), another project's by `--cwd <root>`. First commit a `commit` file alone on main; say `uncommitted`. Say each `led` line; make words after `/turn` the first Card (Phase 1 step 2). From here this is the Turn.

## Constraints

+++NEVER: Open the Turn without the principal's typed `/turn` or the principal's Open to its question
+++NEVER: Take over a Turn whose lead is live — `turn open` decides who leads
