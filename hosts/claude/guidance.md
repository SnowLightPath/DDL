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

## Protocol

→ DDL-PROTOCOL
→ Read the DDL protocol before executing any command, when it is not already in context, in this lookup order: the project's copy `.claude/skills/ddl-protocol/SKILL.md`, then the user-level copy `$HOME/.claude/skills/ddl-protocol/SKILL.md`

A project may add the line `→ DDL-NOTE: off` here: DDL then neither mentions nor sends a Field note from it.

## Notebook

@../.ddl/outline/design.md

The line above imports the notebook's outline, which the adapter's gate derives from `design.md` and keeps in that file, so the outline is in context from session start and after a compaction. A project with a root `CLAUDE.md` writes `@.ddl/outline/design.md`; a project whose notebook is another file (the protocol’s Notebook operation) writes that file's path from the project root after `.ddl/outline/`. A line that names the notebook itself (`@../design.md`) loads the whole notebook, the way back to it when the outline falls short. Claude reads the line of this file, not of another host's instruction file; without one nothing loads at start.

## Commands

| Command | Intent |
|---------|--------|
| `/ddl` | Start a project as Aria, Sonata or Symphony, then ask what experience is wanted |
| `/draft` | Put the experience people want into words first, with the decisions and outlook it depends on |
| `/realize` | Manifest the experience written in design.md as working code, then close the work with one Git review or pull request |
| `/reflect` | Detect where code or use has parted from the experience in design.md, then reconcile |
| `/validate` | Run the project's checks, to find what is broken before people use it |
| `/resonate` | Keep the documents saying the same in every language |
| `/commit` | Bring what the form tells back into the words, then record the verified changes (`/commit remote` also pushes) |
| `/docs` | Make the documents tell the experience as it is now |
| `/refactoring` | Improve the code without changing the experience |
| `/turn` | Make this conversation the project's Turn: what the principal notices in use is fixed, delivered as a small version, and used again |
| `/watch` | Make this conversation the project's Watch: it reads how the thing is used and raises what to fix as Cards (`/watch close` closes it) |
| `/ice` | Show what an intruder could take now, and what to do after a break-in |

## Structure

- `design.md` - The design: the experience of the person who uses the thing, and the decisions bound to it (Experience first, then Binding Decisions, and Direction and Acceptance Gates when drafted, beside the scopes, principles and validation — the protocol’s Notebook operation)
- `design-history.md` - The history beside the notebook (retired stages with their outcome, the principal's words, report IDs); not loaded at session start, read when a reason or a source is needed
- `.claude/skills/<name>/SKILL.md` - The DDL command skills and the protocol skill `ddl-protocol` (a command runs only on `/name`), when DDL is copied into the project; with the user-level install they live in `$HOME/.claude/skills/` and a project copy, when present, takes precedence
- `.claude/skills/ddl-protocol/` - The protocol skill: the entry `SKILL.md` with the instruction set, the reading map and the Host section (this host's part), and nine operations beside it; a command reads the entry in Phase 0 and one operation before each action, from the selected protocol
- `.claude/settings.json`, `.claude/agents/`, `.claude/hooks/` - The Claude adapter (the gate hook and its wiring, the `explorer` and `worker` definitions; the Host section of the protocol entry), when copied into the project; with the user-level install they live in `$HOME/.claude/`
- `.ddl/` - What the gate writes inside the project: the Run ledger (events and Runs) and, under `outline/`, the notebook's outline, generated output and not the notebook; it ignores itself and is never committed

## Detection Targets

Every command defines its own D-targets (D1, D2, …). Cross-cutting targets below apply globally.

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

1. This file is already in context: Claude loads `CLAUDE.md` or `.claude/CLAUDE.md` at session start and re-injects it after compaction. Do not read it again
2. The notebook's outline is in context from session start (Notebook above): read `design.md` only when neither it nor its outline is in context, and a section's body in the original before work that touches the section; a worker reads only the sections its prompt names. Extract scopes, principles, validation commands, and the Experience, Binding Decisions, Direction, and Acceptance Gates when present
3. The DDL protocol loads when a command runs (Phase 0, the project copy before the user-level copy), not at session start
4. Automatic memory is a recall layer: a decision found only there is a proposal until design.md records it
5. A `Left:` line at the notebook's end is work left unfixed: say each one first

### On any task

1. Identify which scopes (from `design.md`) are affected
2. Run the command's Phase sequence
3. Scan for Detection Targets at each phase boundary
4. In a project whose notebook has a `## Turn` section, only the principal's `turn` command makes a conversation the Turn; a finding the principal speaks in another conversation becomes a Queued Card, and that conversation goes on with its work: read the DDL protocol's entry and its Turn operation first.
5. There, only `/watch` opens the project's Watch, and 「見ていて」 (watch) asks the same question: read the same two first.

### On completion

1. Say of each Experience sentence the work served whether it holds and what shows it, then what changed (files, lines, scopes)
2. List any Detection Targets that fired
3. After a Close stage (the protocol’s Close operation), state that nothing remains; otherwise name a next command only when work this command cannot do remains, with the reason (`/draft` ends by naming `/realize`; `/realize` ends with Close)

## Constraints

+++NEVER: Hardcode paths or commands — scopes and validation come from design.md
+++NEVER: Auto-proceed past a +++STOP
+++NEVER: Spawn agents when a SWARM has fewer than 2 units (scopes, Direction lanes, files, document pairs, approved changes; the protocol’s Parallel work operation) — for 2+, follow +++SWARM semantics (mandatory when condition is true; only the lead fans out; the host mapping in the Parallel work operation's Implementation section)
+++NEVER: Hand the principal an edit or a command to type, also where a step is stopped or the host advises it (the protocol’s Approval operation)
+++NEVER: Add AI attribution to commits or generated code
