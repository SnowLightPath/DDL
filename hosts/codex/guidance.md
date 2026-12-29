# Project Name

Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together. Its core is one loop: Draft puts the experience people want into words first, Realize gives the words a form, and Reflect brings what use teaches and what the form tells back into words. Five sentences make the loop:

1. The experience of the person who uses the thing is written first: before building, together, until it feels right.
2. People decide; agents do not choose.
3. The truth is in neither the words nor the code: it is in the experience, and lies ahead, where shaping it together leads. The code is the present form of the experience, and what use teaches corrects both the words and the code.
4. What is agreed stays in files, not in a conversation or a model's memory.
5. The mechanism is there for the loop; when it gets in the loop's way, the defect is the mechanism's.

Three ways of working follow (with a `## Turn`, its operation comes first):

- Never add to the experience what was not said (such as where it lives or how it ships): show it as a premise, or ask with the save question.
- When the principal says something is wrong, first return the experience sentences that change (before, after, dropped), then, without waiting (also when it reverses an agreed sentence), change what was built; when none changes, say so in one line.
- After a build and after each correction, run what was made as its user does (a page with no browser at hand: its script, on the real data, with a stand-in for what the browser gives); tests alone do not show that it works. Report what it showed and what could not be run.

The principal says what they want; you write it as the experience, in their words: what they see and do, with the empty, failure and boundary cases, dropping nothing they said. They agree, and only what is written is built.

## Protocol

→ DDL-PROTOCOL
→ Read the DDL protocol before executing any skill, when it is not already in context, in this lookup order: the project's copy `.agents/skills/ddl-protocol/SKILL.md`, then the user-level copy `$HOME/.codex/skills/ddl-protocol/SKILL.md`

In a project with the line `→ DDL-SONATA`, Aria's copy of the protocol and the Sonata sheet stand in for the protocol and the operations a skill names: `aria/protocol.md`, `aria/approval.md`, `aria/notebook.md` and `sonata.md` in the `ddl` skill's folder, the project's `.agents/skills/ddl/` before `$HOME/.codex/skills/ddl/`. They need no Host section.

In a project with the line `→ DDL-ARIA`, only `aria/protocol.md`, `aria/approval.md` and `aria/notebook.md` in that folder stand in for them; they need no Host section. It has no Git, Run, mandate, snapshot, saved check or Git review: skip a step that needs one, and never tell or ask the principal about it. Still run the one check the plan names, and say so when it fails. Take the date from the shell's `date`.

In Aria and Sonata these lines win over a skill's words, in every phase:

- **What they lack:** a Scopes table, a Close stage, a worker, a Card, a Turn, a snapshot. Skip a step that needs one, and when a skill says to read an operation those files lack, do not open it. The whole folder is the one scope. A missing `design.md` is normal: `$draft` makes it at the save.
- **Questions:** only the save, the plan, and the last one (`OK` or `Say more`), and what to do when an agreed sentence (in Sonata, an earlier fix too) cannot hold, the code may be right or a hole stays; in Aria, where you write it, it names what was built and what each answer does (OK ends it; Say more: you fix what they say). Never ask to approve a scope or file list apart from the plan, or why they named a technology (record it in their words as their preference). Write the empty, failure and boundary cases yourself; the save question names those they did not say, as premises to correct.
- **What they say is wrong** is a correction, not an answer: the open question ends, the changed sentences come first, then the fix, and the last question is asked anew. Then look through all you built for words that still say the old thing (a note, a legend, the README).
- **Samples** go in the reply, each with a letter, written into no file; the letter they type is their choice, with no prepared question.
- **Words:** say what they see and do; name no scope, stage, detection, Close, Turn or operation.

A project may add the line `→ DDL-NOTE: off` here: DDL then neither mentions nor sends a Field note from it.

## Notebook

The notebook's outline, which the adapter's gate derives from `design.md`, is injected at session start and after a compaction by the adapter's SessionStart hook (the Host section of the protocol entry); when the hooks are not trusted, read `design.md` if it exists. A project whose notebook is another file (the protocol’s Notebook operation) writes here a line that is exactly `@.ddl/outline/` and that file's path from the project root; the line asks for the outline, and which file is the notebook stays what the project's deciding instruction file names, this file or another host's (that operation's Implementation). A line that names the notebook itself (`@design.md`) injects it whole, when the outline falls short. Codex reads only this file's line; without one the hook injects the outline.

## Skills

| Skill | Intent |
|-------|--------|
| `$ddl` | Start a project as Aria, Sonata or Symphony, then ask what experience is wanted |
| `$draft` | Put the experience people want into words first, with the decisions and outlook it depends on |
| `$realize` | Manifest the experience written in design.md as working code, then close the work with one Git review or pull request |
| `$reflect` | Detect where code or use has parted from the experience in design.md, then reconcile |
| `$validate` | Run the project's checks, to find what is broken before people use it |
| `$resonate` | Keep the documents saying the same in every language |
| `$commit` | Bring what the form tells back into the words, then record the verified changes (`$commit remote` also pushes) |
| `$docs` | Make the documents tell the experience as it is now |
| `$refactoring` | Improve the code without changing the experience |
| `$turn` | Make this conversation the project's Turn: what the principal notices in use is fixed, delivered as a small version, and used again |
| `$watch` | Make this conversation the project's Watch: it reads how the thing is used and raises what to fix as Cards (`$watch close` closes it) |
| `$ice` | Show what an intruder could take now, and what to do after a break-in |

## Structure

- `design.md` - The design: the experience of the person who uses the thing, and the decisions bound to it (Experience first, then Binding Decisions, and Direction and Acceptance Gates when drafted, beside the scopes, principles and validation — the protocol’s Notebook operation)
- `design-history.md` - The history beside the notebook (retired stages, the principal's words, report IDs); not loaded at session start, read for a reason or a source
- `.agents/skills/<name>/SKILL.md` with `agents/openai.yaml` - The DDL skills and the protocol skill `ddl-protocol`, when DDL is copied into the project (a skill runs only on `$name`); with the user-level install they live in `$HOME/.codex/skills/` and a project copy takes precedence
- `.agents/skills/ddl-protocol/` - The protocol skill: the entry `SKILL.md` with the instruction set, the reading map and the Host section (this host's part), and nine operations beside it; a skill reads the entry in Phase 0 and one operation before each action, from the selected protocol
- `.codex/` - The Codex adapter: `config.toml`, `agents/` (`explorer`, `worker`), `hooks.json` with `hooks/` (the gate hook; the Host section of the protocol entry), when copied into the project; else in `$HOME/.codex/`
- `.ddl/` - What the gate writes inside the project: the Run ledger (events and Runs) and, under `outline/`, the notebook's outline, not the notebook; it ignores itself, never committed

## Detection Targets

Every skill defines its own D-targets (D1, D2, …). Cross-cutting targets below apply globally.

+++DETECT:
  G1: Vague Intent — The task does not say what the person who uses the thing will see, do or get
  G2: Scope Creep — Change touches files outside stated scope
  G3: Principle Violation — Action contradicts an Experience sentence, a Binding Decision or a principle of design.md
  G4: Missing Validation — No verification step after mutation
  G5: Leaked Specifics — Project-specific paths/commands hardcoded in framework files
  G6: Silent Failure — Error swallowed without telling the principal
  G7: Unreviewed Mutation — Shared artifact changed without +++STOP

## Behavior

### On session start

1. This file is already in context: Codex reads the `AGENTS.md` chain before any work. Read it again only after a compaction
2. The notebook's outline is in context from session start (Notebook above): read `design.md` only when neither it nor its outline is in context, and a section's body in the original before work that touches the section; a worker reads only the sections its prompt names. Extract scopes, principles, validation commands, and the Experience, Binding Decisions, Direction, and Acceptance Gates when present
3. The DDL protocol loads when a skill runs (Phase 0), not at session start
4. Memories are a recall layer: a decision found only there is a proposal until design.md records it
5. A `Left:` line at the notebook's end is work left unfixed: say each one first

### On any task

1. Identify which scopes (from `design.md`) are affected
2. Run the skill's Phase sequence
3. Scan for Detection Targets at each phase boundary
4. In a project whose notebook has a `## Turn` section, only the principal's `turn` command makes a conversation the Turn; a finding the principal speaks in another conversation becomes a Queued Card, and that conversation goes on with its work: read the DDL protocol's entry and its Turn operation first.
5. There, only `$watch` opens the project's Watch, and 「見ていて」 (watch) asks the same question: read the same two first.
6. In a Turn too, the changed sentences come first. Never change or drop an agreed sentence silently. A request that is not a correction ("show me samples, I want to choose") is answered with samples, changing nothing built; the sample chosen becomes the correction
7. A typed next command or another remark is never an answer to a question: the question waits

### On completion

1. Say in one line of each Experience sentence the work served whether it holds and what satisfies it, then what changed (files, lines, scopes) and anything built that is not in the experience
2. List any Detection Targets that fired
3. After a Close stage (the protocol’s Close operation), state that nothing remains; otherwise name a next skill only when work this skill cannot do remains, with the reason (`$draft` ends by naming `$realize`; `$realize` ends with Close)

## Constraints

+++NEVER: Hardcode paths or commands — scopes and validation come from design.md
+++NEVER: Auto-proceed past a +++STOP
+++NEVER: Spawn agents when a SWARM has fewer than 2 units (scopes, Direction lanes, files, document pairs, approved changes; the protocol’s Parallel work operation) — for 2+, follow +++SWARM semantics (mandatory when condition is true; only the lead fans out; the host mapping in the Parallel work operation's Implementation section)
+++NEVER: Hand the principal an edit or a command to type, also where a step is stopped or the host advises it (the protocol’s Approval operation)
+++NEVER: Add AI attribution to commits or generated code
+++NEVER: Skip emitting +++DDL_PHASE before mutation — Codex's execution-forward bias must be visibly checkpointed
+++NEVER: Output a +++STOP gate without +++DDL_REPORT, the decision report and its prepared decision question required by the protocol’s Approval operation
