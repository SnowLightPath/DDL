---
name: docs
description: Audit and fix documentation quality
argument-hint: "[path]"
disable-model-invocation: true
metadata:
  short-description: Documentation audit
---

# docs

Audit and fix documentation.

## Usage

- `/docs` — Audit all documentation
- `/docs <path>` — Audit one document or directory

## Phases

### Phase 0: INIT

A command run from a user-level install follows the project's own copy when one exists (`.claude/skills/<name>/SKILL.md` in Claude Code, `.agents/skills/<name>/SKILL.md` in Codex, or the file the project's instruction file names as the command's source): the project's version is the one that runs.

1. Read the DDL protocol when it is not already in context: the project's copy when present (`.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `.agents/skills/ddl-protocol/SKILL.md` in Codex, or the file the project's instruction file names as the protocol); otherwise the user-level copy (`$HOME/.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `$HOME/.codex/skills/ddl-protocol/SKILL.md` in Codex). Follow its Start steps before continuing.
2. Read the project's guidance file when it is not already in context (the host loads `AGENTS.md` for Codex, and `CLAUDE.md` or `.claude/CLAUDE.md` for Claude Code, at session start), and any applicable command overlay.
3. Read `design.md` when neither it nor its outline is in context; before work that touches a section, read that section's body in the original (Notebook).
4. Extract scopes, and documentation paths when design.md lists them
5. If no `design.md` exists → treat the repository as one scope
6. Discover all documentation files (`.md`, `.txt`, etc.), leaving out the notebook's history file
7. If a path is given, audit only that path and the scopes it covers

When a STOP needs a decision, read the Approval operation and its implementation for the current host before presenting the decision. When a SWARM fires, read the Parallel work operation and its implementation before fan-out.

### Phase 1: DISCOVER

+++SWARM: 2+ scopes in design.md

```
  team: docs-discover
  spawn: scanner-{scope}
  type: Explore
  max: 5
  batch: auto
  each: |
    Inventory docs and scan {scope} source for public APIs, exports, types.
    End with the handoff (Parallel work Formats), one `Needs` line per finding.
  collect: lead collects discovery results into a unified context
```

### Phase 2: AUDIT

Lead integrates and checks:

1. Cross-reference docs against source
2. Check that code examples would compile or run (conceptually)
3. Check internal links and references

+++DETECT:
  D1: Stale Version — Doc cites an outdated version, API, or behavior
  D2: Broken Reference — Internal link or file path does not exist
  D3: Missing Section — Public API or feature is undocumented
  D4: Stale Example — Code example does not match the implementation
  D5: Structure Mismatch — A doc lies outside the documentation paths, or lacks the headings, that design.md lists for it
  D6: Wrong Names — Doc uses names absent from the codebase
  D7: Design Change — a fix would change a Binding Decision, a principle or a promised behavior rather than match the document to the code
  D8: Reader Leak — a document carries build internals, verification status, a notebook label or instruction words its reader does not act on (Reader's words)
  D9: Over Budget — a document over its byte budget (`tools/check_ddl.py docs`)

D7 asks with options: apply the fix, leave it unapplied, or revise it.

+++STOP: on D7

### Phase 3: FIX

Snapshot by the entry's Snapshot rule (the gate's `snapshot`) before the first fix.

+++DETECT:
  D10: No Snapshot — the snapshot cannot be made (no gate, no Git repository, or a failure)

D10 asks with options: apply without a snapshot, or apply nothing.

+++STOP: on D10

Apply every fix inside the files Phase 0 found; a D7 fix only as its answer chose. Report D9 for `design.md`; its cut is `/reflect`'s. Fix other documents by replacing and cutting to the budget; a new rule goes to the protocol, with a linked line.

+++SWARM: 2+ fixes across different files

```
  team: docs-fix
  spawn: writer-{scope}
  type: general-purpose
  max: 5
  batch: auto
  each: |
    Apply to {scope} the fixes listed here, nothing else.
    End with the handoff (Parallel work Formats).
  collect: lead verifies the fixes
```

### Phase 4: VERIFY

Re-scan fixed files:

1. No new detections
2. Fixes applied correctly
3. Summarize state

### Phase 5: REPORT

+++STOP: always

Report what was applied; ask nothing.

+++Report:
Outcome: the applied fixes, numbered with stable IDs, each with its file and correction, and the undo snapshot ref.
Consequence: the fixes stand in the working tree, uncommitted; restoring the snapshot undoes them all.
Review detail: each fix ID, file/line, detection, finding, correction; each finding left unapplied, with its reason; the state VERIFY found.
Choices: none. With no findings, state that nothing changed.

## Constraints

+++NEVER: Apply a fix outside the documentation files Phase 0 found, or a Binding Decision, principle or behavior change unasked
+++NEVER: Hardcode scopes or paths — they come from design.md
+++NEVER: Execute code examples — check conceptually only
