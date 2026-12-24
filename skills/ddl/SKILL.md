---
name: ddl
description: Start a project as Aria, Sonata or Symphony, then ask what to make
argument-hint: "[aria|sonata|symphony]"
disable-model-invocation: true
metadata:
  short-description: Start a DDL project
---

# ddl

Start a project as Aria, Sonata or Symphony, then ask what to make.

## Usage

- `/ddl` — Ask which of the three to start with, set it up and ask what to make; in a project, say what it runs as and offer the same three
- `/ddl <name>` — Same with `aria`, `sonata` or `symphony`, without the question

## Phases

### Phase 0: INIT

A command run from a user-level install follows the project's own copy when one exists (`.claude/skills/<name>/SKILL.md` in Claude Code, `.agents/skills/<name>/SKILL.md` in Codex, or the file the project's instruction file names as the command's source): the project's version is the one that runs.

1. Read the DDL protocol when it is not already in context: the project's copy when present (`.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `.agents/skills/ddl-protocol/SKILL.md` in Codex, or the file the project's instruction file names as the protocol); otherwise the user-level copy (`$HOME/.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `$HOME/.codex/skills/ddl-protocol/SKILL.md` in Codex). Follow its Start steps before continuing.
2. Read the project's guidance file when it is not already in context (the host loads `AGENTS.md` for Codex, and `CLAUDE.md` or `.claude/CLAUDE.md` for Claude Code, at session start), and any applicable command overlay.
3. Read `design.md` when neither it nor its outline is in context; before work that touches a section, read that section's body in the original (Notebook).
4. Extract what the project runs as, its instruction file's `→ DDL-ARIA`, `→ DDL-SONATA` or `→ DDL-SYMPHONY` line: without one, a file with `→ DDL-PROTOCOL` runs as Symphony, and no instruction file is a new project
5. If no `design.md` exists → extract nothing more; the project is new unless its instruction file says otherwise

When a STOP needs a decision, read the Approval operation and its implementation for the current host before presenting the decision. Read the Notebook operation before writing the instruction file: its Implementation says what the notebook line loads. Read the Git review operation and its implementation before a first commit.

### Phase 1: CHOOSE

1. A name typed after `/ddl` is the answer: enter Phase 3 with it and ask nothing.
2. Otherwise prepare one question, `Which do we start with?`, in the person's language, with three choices:
   - Aria: the notebook only, no Git and no gate. Write, build, and say what to fix
   - Sonata: Git. One lead takes the work to one commit
   - Symphony: GitHub, Turn and Watch. Conversations side by side, every day

   In a project, the question's first line says what it runs as (`This project runs as Sonata.`).

+++DETECT:
  D1: Down With Open Work — the choice is below what the project runs as (Aria, then Sonata, then Symphony) and a Card or pull request is open
  D2: Unasked Change — the instruction file's line changes with neither a name typed after `/ddl` nor an answer to the question
  D3: Built Before Approval — anything but what Phase 3 sets up is made before the draft's save question is answered

### Phase 2: REPORT

+++STOP: always

Follow Approval: emit `+++DDL_REPORT`, then ask the question with the three as its options.

+++Report:
Decision: what this project starts as or moves to: Aria, Sonata or Symphony.
Recommendation: the one that fits what the person has said, with the reason; with nothing said, Aria for a new folder, else what it runs as now.
Consequence: the choice writes the instruction file for it, adds what Phase 3 says, and builds nothing.
Review detail: the three lines and what the project runs as now.
Choices: Aria, Sonata and Symphony, in one question.

### Phase 3: SET UP

**Pre-condition.** Enter this phase only after explicit user approval of its scope at the Phase 2 STOP gate (per Approval), or from Phase 1 with a name typed after `/ddl`. If the actual answer does not authorize this work, return to Phase 2 and re-present the current decision.

1. What the project runs as already: change nothing and say so in one line, but Symphony gets step 3's contract when it has none. Below it while a Card or pull request is open (D1): change nothing and say it waits until they close.
2. Write the host's instruction file (`.claude/CLAUDE.md` in Claude Code, `AGENTS.md` in Codex) from `guidance.md` beside this file, changing only these lines; in a project, change the same lines in each instruction file it has, from what it runs as to the choice, and keep the rest:
   - Aria: `→ DDL-PROTOCOL` becomes `→ DDL-ARIA`, `→ Read the DDL protocol before executing any` becomes `→ Read Aria's copy of the DDL protocol (it keeps only what Aria uses: skip a step that needs what it lacks) before executing any`, `ddl-protocol/SKILL.md` becomes `ddl/aria/protocol.md`, `@../.ddl/outline/design.md` becomes `@../design.md` and `when the hooks are not trusted, read` becomes `since no hook injects it here, at the start read` where the file has them
   - Sonata or Symphony: `→ DDL-SONATA` or `→ DDL-SYMPHONY` goes on the line after `→ DDL-PROTOCOL`; up from Aria, each Aria change above goes back first (`→ DDL-ARIA` to `→ DDL-PROTOCOL`, the Read line, the protocol path, the notebook line)
3. Add what the choice needs, rewriting nothing in the notebook:
   - Up from Aria: the history `design-history.md` beside the notebook, its title line alone (Notebook)
   - Sonata or Symphony in a folder that is no Git repository: make one
   - Symphony: the gate's `turn contract` adds the usual `## GitHub` and `## Turn` to a notebook without them. At `needs`, ask its `reason` (Approval), run it with `--repository <owner>/<repo>` (`--internal` if chosen)
   - Sonata or Symphony: show what was set up, in a repository made here the whole folder, as one commit in a Git review
4. Say it in one line and ask what to make (`Started as Aria. What are we making?`; Symphony: `/turn and /watch open now`). What the person says next is drafted as `/draft` does, from its Phase 1 with the protocol the instruction file now names: the experience at once, or after talking; it is shown and saved only through draft's save question, and nothing is built before it. Name no next command.

## Constraints

+++NEVER: Move a project below what it runs as while a Card or pull request is open
