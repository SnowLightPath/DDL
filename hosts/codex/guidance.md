# Project Name

## Protocol

→ DDL-PROTOCOL
→ Read the DDL protocol before executing any skill, when it is not already in context, in this lookup order: the project's copy `.agents/skills/ddl-protocol/SKILL.md`, then the user-level copy `$HOME/.codex/skills/ddl-protocol/SKILL.md`

A project may add the line `→ DDL-NOTE: off` here: DDL then neither mentions nor sends a Field note from it.

## Notebook

The notebook's outline, which the adapter's gate derives from `design.md`, is injected at session start and after a compaction by the adapter's SessionStart hook (Codex adapter; the Host section of the protocol entry), so the outline is in context without a read; when the hooks are not trusted, read `design.md` if it exists. A project whose notebook is another file (the protocol’s Notebook operation) writes here a line that is exactly `@.ddl/outline/` and that file's path from the project root; the line asks for the outline, and which file is the notebook stays what the project's deciding instruction file names, this file or another host's (that operation's Implementation). A line that names the notebook itself (`@design.md`) injects the whole notebook, the way back to it when the outline falls short (that operation's Implementation). Codex reads the line of this file, not of another host's instruction file; without one the hook injects the outline.

## Skills

| Skill | Intent |
|-------|--------|
| `$ddl` | Start a project as Aria, Sonata or Symphony, then ask what to make |
| `$draft` | Write the user-side experience first, with the decisions and outlook it depends on |
| `$realize` | Write code based on design principles and Binding Decisions, then close the work with one Git review or pull request |
| `$reflect` | Update documents based on implementation |
| `$validate` | Run mechanical validation per scope: the Validation block and the mechanical gates in Acceptance Gates |
| `$resonate` | Sync multilingual docs (en/ja) |
| `$commit` | Close the work and commit (`$commit remote` also pushes) |
| `$docs` | Audit and fix documentation |
| `$refactoring` | Audit and fix code quality |
| `$turn` | Make this conversation the project's Turn, which fixes and delivers what the principal says |
| `$watch` | Make this conversation the project's Watch (`$watch close` closes it) |

## Structure

- `design.md` - Project design document (scopes, principles, validation; Experience, Binding Decisions, Direction, Acceptance Gates when drafted — the protocol’s Notebook operation)
- `design-history.md` - The history beside the notebook (retired stages with their outcome, the human's words, report IDs); not loaded at session start, read when a reason or a source is needed — the protocol’s Notebook operation
- `.agents/skills/<name>/SKILL.md` with `agents/openai.yaml` - The DDL skills and the protocol skill `ddl-protocol`, when DDL is copied into the project (`openai.yaml` keeps Codex from starting a skill on its own; a skill runs on `$name`); with the user-level install they live in `$HOME/.codex/skills/` and a project copy, when present, takes precedence (the Host section of the protocol entry)
- `.agents/skills/ddl-protocol/` - The protocol skill a project receives: the entry `SKILL.md` with the instruction set, the reading map, and this host's start implementation in its Host section, and its nine operations flat beside it (Approval, Parallel work, Notebook, Close, Git review, Run, Flow, Turn, Command authoring), each with the same eight sections and one short example (the complete command template is the Example of Command authoring) and each carrying this host's implementation in its Implementation section, with the mapping, dated observations, and coverage; a skill reads the entry in Phase 0 and one operation before each action, from the selected protocol
- `.codex/` - The Codex adapter: `config.toml`, `agents/` (`explorer`, `worker`), `hooks.json` with `hooks/` (the gate hook; the Host section of the protocol entry), when copied into the project; with the user-level install `hooks/` is symlinked and the `agents/` files are copied under `$HOME/.codex/`, the hooks are merged into `$HOME/.codex/hooks.json`, and the `config.toml` cap is set by hand
- `.ddl/` - What the gate writes inside the project: the Run ledger (events and Runs) and, under `outline/`, the notebook's outline, generated output and not the notebook; it ignores itself and is never committed

## Detection Targets

Every skill defines its own D-targets (D1, D2, …). Cross-cutting targets below apply globally.

+++DETECT:
  G1: Vague Intent — Task description lacks measurable outcome
  G2: Scope Creep — Change touches files outside stated scope
  G3: Principle Violation — Action contradicts design.md principles
  G4: Missing Validation — No verification step after mutation
  G5: Leaked Specifics — Project-specific paths/commands hardcoded in framework files
  G6: Silent Failure — Error swallowed without user notification
  G7: Unreviewed Mutation — Shared artifact changed without +++STOP

## Behavior

### On session start

1. This file is already in context: Codex reads the `AGENTS.md` chain before any work. Read it again only when it is no longer in context (after a compaction)
2. The notebook's outline is in context from session start (Notebook above): read `design.md` only when neither it nor its outline is in context, and a section's body in the original before work that touches the section; a worker reads only the sections its prompt names. Extract scopes, principles, validation commands, and the Experience, Binding Decisions, Direction, and Acceptance Gates when present
3. The DDL protocol loads when a skill runs (Phase 0, the project copy before the user-level copy), not at session start
4. Memories are a recall layer: a decision found only there is a proposal until design.md records it
5. A `Left:` line at the notebook's end is work left unfixed: say each one first

### On any task

1. Identify which scopes (from `design.md`) are affected
2. Run the skill's Phase sequence
3. Scan for Detection Targets at each phase boundary
4. In a project whose notebook has a `## Turn` section, only the human's `turn` command makes a conversation the Turn; a finding the human speaks in another conversation becomes a Queued Card, and that conversation goes on with its work: read the DDL protocol's entry and its Turn operation first.
5. There, only `$watch` opens the project's Watch, and 「見ていて」 (watch) asks the same question: read the same two first.

### On completion

1. Summarize what changed (files, lines, scopes)
2. List any Detection Targets that fired
3. After a Close stage (the protocol’s Close operation), state that nothing remains; otherwise name a next skill only when work this skill cannot do remains, with the reason (`$draft` ends by naming `$realize`; `$realize` ends with Close)

## Constraints

+++NEVER: Hardcode paths or commands — scopes and validation come from design.md
+++NEVER: Auto-proceed past a +++STOP
+++NEVER: Spawn agents when a SWARM has fewer than 2 units (scopes, Direction lanes, files, document pairs, approved changes; the protocol’s Parallel work operation) — for 2+, follow +++SWARM semantics (mandatory when condition is true; only the lead fans out; the host mapping in the Parallel work operation's Implementation section)
+++NEVER: Add AI attribution to commits or generated code
+++NEVER: Skip emitting +++DDL_PHASE before mutation — Codex's execution-forward bias must be visibly checkpointed
+++NEVER: Output a +++STOP gate without +++DDL_REPORT, the decision report and its prepared decision question required by the protocol’s Approval operation
