---
name: ddl
description: Start a project as Aria, Sonata or Symphony, then ask what experience is wanted
argument-hint: "[aria|sonata|symphony]"
disable-model-invocation: true
metadata:
  short-description: Start a DDL project
---

# ddl

Start a project as Aria, Sonata or Symphony, then ask what experience is wanted.

## Usage

- `/ddl` — Ask which of the three to start with, set it up and ask what experience is wanted; in a project, say what it runs as and offer the same three
- `/ddl <name>` — Same with `aria`, `sonata` or `symphony`, without the question
- `/ddl <time>` — Change how long a question stays open on this machine: `5m`, `10m` or `never`, said in any words

## Phases

### Phase 0: INIT

A command run from a user-level install follows the project's own copy when one exists (`.claude/skills/<name>/SKILL.md`, or the file the project's instruction file names as the command's source): the project's version is the one that runs.

1. Read the DDL protocol when it is not already in context: the project's copy when present (`.claude/skills/ddl-protocol/SKILL.md`, or the file the project's instruction file names as the protocol); otherwise the user-level copy (`$HOME/.claude/skills/ddl-protocol/SKILL.md`). Follow its Start steps before continuing.
2. Read the project's guidance file when it is not already in context (the host loads `CLAUDE.md` or `.claude/CLAUDE.md` at session start), and any applicable command overlay.
3. Read `design.md` when neither it nor its outline is in context; before work that touches a section, read that section's body in the original (Notebook).
4. Extract what the project runs as, its instruction file's `→ DDL-ARIA`, `→ DDL-SONATA` or `→ DDL-SYMPHONY` line: without one, a file with `→ DDL-PROTOCOL` runs as Symphony, and no such line or file is a new project
5. If no `design.md` exists → extract nothing more

When a STOP needs a decision, read the Approval operation and its implementation for the current host before presenting the decision. Read the Notebook operation before writing the instruction file: its Implementation says what the notebook line loads. Read the Git review operation and its implementation before a first commit.

### Phase 1: CHOOSE

1. Run the gate's `question-time`. When it says this machine was never asked, say in one line that on Claude Code the time holds in projects without DDL too, ask with the host's choice tool how long a question stays open, `10 minutes (Recommended)` `5 minutes` `Never closes` (`10分（推奨）` `5分` `閉じない`), and run `question-time 10m|5m|never` by the answer. It is asked once per machine. A time typed after `/ddl`: run that, say it in one line and end.
2. A name typed after `/ddl` is the answer: enter Phase 3 with it and ask nothing more.
3. Otherwise prepare one question, `Which do we start with?`, in the principal's language, with three choices:
   - Aria: a folder and its design, no Git and no gate. Write, build, and say what to fix
   - Sonata: Git. One lead takes one draft to one commit
   - Symphony: GitHub, Turn and Watch. Conversations side by side, better every day

   In a project, the question's first line says what it runs as (`This project runs as Sonata.`).

+++DETECT:
  D1: Down With Open Work — the choice is below what the project runs as (Aria, then Sonata, then Symphony) and a Card or pull request is open
  D2: Unasked Change — the instruction file's line changes with neither a name typed after `/ddl` nor an answer to the question
  D3: Built Before Approval — anything but what Phase 3 sets up is made before the yes `/draft` waits for

### Phase 2: REPORT

+++STOP: always

Follow Approval: emit `+++DDL_REPORT`, then ask the question with the three as its options.

+++Report:
Decision: what this project starts as or moves to: Aria, Sonata or Symphony.
Recommendation: the one that fits what the principal has said, with the reason; with nothing said, Aria for a new folder, else what it runs as now.
Consequence: the choice writes the instruction file, adds what Phase 3 says, and builds nothing.
Review detail: the three lines and what the project runs as.
Choices: the three, in one question.

### Phase 3: SET UP

**Pre-condition.** Enter this phase only after the principal's explicit approval of its scope at the Phase 2 STOP gate (per Approval), or from Phase 1 with a name typed after `/ddl`. If the actual answer does not authorize this work, return to Phase 2 and re-present the current decision.

1. What the project runs as already: change nothing and say so in one line, but Symphony gets step 3's contract when it has none, and Aria's instruction file, above its `## Protocol`, the five sentences and the three ways of working of `guidance.md` it lacks, word for word, the rest kept. Whatever the choice, of an older template's words its instruction files lose only those asking for a one-line check before a fix that reverses an agreed sentence, and `AGENTS.md`'s line on which questions to ask becomes `guidance.md`'s. Below what it runs as while a Card or pull request is open (D1): change nothing and say it waits until they close.
2. Write the host's instruction file (`.claude/CLAUDE.md` in Claude Code, `AGENTS.md` in Codex) from `guidance.md` beside this file, changing only these lines; in a project, change the same lines in each instruction file it has, from what it runs as to the choice, and keep the rest:
   - Aria: `→ DDL-PROTOCOL` becomes `→ DDL-ARIA`, `→ Read the DDL protocol before executing any` becomes `→ Read Aria's copy of the DDL protocol (it keeps only what Aria uses: skip a step that needs what it lacks) before executing any`, `ddl-protocol/SKILL.md` becomes `ddl/aria/protocol.md`, `@../.ddl/outline/design.md` becomes `@../design.md` and `when the hooks are not trusted, read` becomes `since no hook injects it here, at the start read` where the file has them; what step 1 puts into Aria's file goes in here too
   - Sonata or Symphony: `→ DDL-SONATA` or `→ DDL-SYMPHONY` goes on the line after `→ DDL-PROTOCOL`; up from Aria, each Aria change above goes back first (`→ DDL-ARIA` to `→ DDL-PROTOCOL`, the Read line, the protocol path, the notebook line)
3. Add what the choice needs and the project lacks, rewriting nothing in the notebook or its history:
   - Sonata or Symphony: the history `design-history.md` beside the notebook, its title line alone (Notebook)
   - Sonata or Symphony in a folder that is no Git repository: make one
   - Symphony: the gate's `turn contract` adds the usual `## GitHub` and `## Turn` to a notebook without them. At `needs`, ask its `reason` (Approval), run it with `--repository <owner>/<repo>` (`--internal` if chosen; if they chose to make it private, first `gh repo edit <owner>/<repo> --visibility private --accept-visibility-change-consequences`)
   - Sonata or Symphony: show what was set up, in a repository made here the whole folder, as one commit in a Git review
4. Say it in one line and ask for the experience (`Started as Aria. What experience do you want?`; Symphony: `/turn and /watch open now`). What the principal says next is drafted as `/draft` does, from its Phase 1 with the protocol the instruction file now names, the sentences returned first, saved only after the yes `/draft` waits for. Name no next command.

## Constraints

+++NEVER: Move a project below what it runs as while a Card or pull request is open
