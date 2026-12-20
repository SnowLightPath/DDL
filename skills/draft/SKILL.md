---
name: draft
description: Write the ideal experience before implementation exists, with the technology decisions and outlook it depends on
argument-hint: "[#<n>] [feature] [technology or outlook]"
disable-model-invocation: true
metadata:
  short-description: Draft ideal experience
---

# draft

Write the ideal experience before implementation exists, together with the decisions and outlook that the experience cannot be separated from.

## Usage

- `/draft` — Ask what to build, then draft the usage
- `/draft <feature>` — Draft usage for specific feature
- `/draft <feature> <technology or outlook>` — Same, with a technology the experience depends on (framework, language, platform, software) or an outlook on the path to implementation; /draft sorts them into the right sections
- `/draft #<n>` — Draft for the existing Card `#<n>` (with `## GitHub`)

## Phases

### Phase 0: INIT

A command run from a user-level install follows the project's own copy when one exists (`.claude/skills/<name>/SKILL.md` in Claude Code, `.agents/skills/<name>/SKILL.md` in Codex, or the file the project's instruction file names as the command's source): the project's version is the one that runs.

1. Read the DDL protocol when it is not already in context: the project's copy when present (`.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `.agents/skills/ddl-protocol/SKILL.md` in Codex, or the file the project's instruction file names as the protocol); otherwise the user-level copy (`$HOME/.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `$HOME/.codex/skills/ddl-protocol/SKILL.md` in Codex). Follow its Start steps before continuing.
2. Read the project's guidance file when it is not already in context (the host loads `AGENTS.md` for Codex, and `CLAUDE.md` or `.claude/CLAUDE.md` for Claude Code, at session start), and any applicable command overlay.
3. Read `design.md` when neither it nor its outline is in context; before work that touches a section, read that section's body in the original (Notebook).
4. Extract scopes, existing principles, and any Experience, Binding Decisions, Direction, and Acceptance Gates (Notebook)
5. If no `design.md` exists → ask user to create one or proceed with defaults
6. In the Turn or Watch conversation → start nothing; say to type `/draft` in another one

Read the Notebook operation for the section rules. Read the Turn operation before writing a `## Turn` section.

When a STOP needs a decision, read the Approval operation and its implementation for the current host before presenting the decision. When a SWARM fires, read the Parallel work operation and its implementation before fan-out.

### Phase 1: UNDERSTAND

+++SWARM: 2+ scopes in design.md

```
  team: draft-understand
  spawn: survey-{scope}
  type: Explore
  max: 5
  batch: auto
  each: |
    Scan {scope} for existing behavior, APIs, user touchpoints,
    and the technology it already depends on (manifests, lockfiles, config, entry points).
    End with the handoff (Parallel work Formats), one `Needs` line per finding.
  collect: lead collects survey results into a unified context and lists existing technology as premises
```

### Phase 2: DRAFT

1. If the request does not already describe the experience, ask: "What experience do you want?"
2. Sort what the user said into the sections of Notebook, then ask only for what is missing. Experience is always needed, except in a draft of only a Turn contract; Binding Decisions, Direction, Acceptance Gates, Turn, and GitHub are optional, so ask about them only when the user's words point to them:
   - **Experience** — consumer-side usage with concrete inputs and outputs, including error, empty, and boundary states
   - **Binding Decisions** — a technology the user fixes because the experience depends on it, an external constraint requires it, or the user states a preference for it. Record the Decision, Why it binds, and the Source (the user's words with the date, or the user's approval of the report that listed it; Notebook). If the user gave no reason, ask once; without an answer, list it as Unbound (Notebook)
   - **Direction** — the user's outlook on the path to implementation: stage order, parallel lanes (named by Scope headings; each row says whether its stage may run beside another), what to show the user when, and human gates. Non-binding. A Direction always ends with the Close stage: write it as the last row even when the user did not mention it; read the Close operation before writing a Direction
   - **Acceptance Gates** — what must hold when done: mechanical gates (commands, each with its expected result when exit code alone cannot show failure) and human gates (approvals)
   - **Turn** — the Turn contract's lines: Card, Field record, Delivery, Rollback, Turn gate, Sentinels, Mandate (paths; ≤ 7 days); Background gate, Release gate, Labels, Rulings, Watch when named
   - **GitHub** — `- Repository: <owner>/<repo>`, the private repository for Card branches and pull requests: write it when the user names one; ask for it when the user wants work to go by pull requests
3. Write consumer-side code / usage examples together, in the language and on the platform the Binding Decisions name. For a library or SDK, the consumer-side language is part of the Experience: ask for it if the user did not name it, and record it as a Binding Decision
4. Show the technology found in Phase 1, and any decision found only in the harness's automatic memory, as existing premises; either becomes a Binding Decision only when the user gives a reason. When no technology was fixed or delegated, do not invent a technology comparison or an Unbound item merely because implementation will eventually need a choice
5. When the user delegates a choice, present 2–3 options with trade-offs and list them as Unbound (Notebook) until the user picks one, or until the user approves the choice in the `/realize` plan
6. Do NOT implement yet — experience, decisions, and outlook only
7. Iterate until it feels right

+++DETECT:
  D1: Vague Experience — Draft lacks concrete input/output examples
  D2: Implementation Leak — Experience describes internal mechanics, or the draft contains implementation code; a technology recorded in Binding Decisions, an `Unbound:` line, Direction, `## Turn`, or `## GitHub` is not a leak
  D3: Missing Edge Case — No error/empty/boundary states described
  D4: Principle Conflict — Draft contradicts existing design.md principle
  D5: Orphan Principle — Draft implies a principle not yet in design.md
  D6: Unanchored Binding — A Binding Decision lacks a reason (Experience item, external constraint, or stated preference) or a source (the user's words and date, or the approval of the report that listed it)
  D7: Binding Conflict — A Binding Decision contradicts the Experience or another Binding Decision, or contradicts the existing code and environment without a migration the user confirmed in Direction
  D8: Unscoped Lane — A Direction lane is no Scope heading, or names files outside every Scope; the report shows it as a proposed Scopes change
  D9: Incomplete Turn Contract — the `## Turn` section lacks a Field record or a Rollback line

For D7, present options: change the Binding Decision, change the Experience, or confirm a migration in Direction. Only the user chooses. For D9, name the missing lines; only the user supplies them or drops the section.

+++STOP: on D4
+++STOP: on D7
+++STOP: on D9

### Phase 3: REPORT

+++STOP: always

Following Approval, prepare the draft's report, emit `+++DDL_REPORT` and the report, and ask its prepared question for the decision to save it. If the host cannot receive a permitted native choice, state that limitation and leave the draft unsaved.

With a private `## GitHub`, the save is the proposal pitch, inside the `/draft` mandate (Run Formats): make the Card (Queued) or take `#<n>`; on `card/<n>-<slug>`, cut from main or from an unmerged proposal's branch it builds on (2 levels at most; retargeted to main or rebuilt before that branch goes: Close step 5), save as Phase 4 step 1 says, commit the notebook and its history alone, push, open a draft pull request (body: its Close Formats first line, the Card, the Experience sentences, Binding Decision changes, Direction and the mandate asked: paths, classes with `commit`, `pr` and `card`, expiry) and label the Card Try. Its question: `pr` with `pitch: proposal` and that mandate as `grant` (Approval Formats), queued for the morning brief unless the user said to ask now. Nothing to build (wording, a reason): opened ready, one build pitch.

+++Report:
Decision: save this draft to `design.md`, revise it, or leave it unsaved; for a proposal pitch, Go, Revise, Pass or Hold.
Recommendation: the proposed experience and why it answers the user's request; keep unresolved conflicts visible.
Consequence: saving records the approved design in `design.md` and this approval in the history (Notebook); it does not authorize implementation and opens no Turn (`/turn` opens it). A proposal's Go approves building it inside the mandate asked.
Review detail: the concrete Experience examples and states; each Binding Decision with reason and source; any Direction, Acceptance Gates, `## Turn`, `## GitHub`, Unbound items, and detections. Include only the sections the draft uses.
Choices: request one approval for the complete displayed draft through Approval: save all recommended sections, select or revise the draft, or leave it unsaved. Do not request approval again per section or state.

### Phase 4: EXECUTE

**Pre-condition.** Enter this phase only after explicit user approval of its scope at the Phase 3 STOP gate (per Approval). If the actual answer does not authorize this work, return to Phase 3 and re-present the current decision.

1. Save the approved draft as Notebook says, into `design.md` and the history: Experience, Binding Decisions, Direction (ending with its Close stage), Acceptance Gates, `## Turn`, and `## GitHub` under their own headings (omit the sections the draft does not use); principles from D5 go to the principles section. A Binding Decision row without quoted words takes Source `approved /draft report (<date>)`. While a Run is open (any Run in the ledger holds an item neither done nor dropped), a session that is not its lead writes nothing (Notebook), reads the Run operation and the Flow operation and mails the approved sections to the lead as an amendment (`mail send --kind amend --to lead`); the lead saves them and takes them in at the next item boundary. After a pitch, carry out its decision instead (Close step 5)
2. Suggest: "Run `/realize` to implement this experience" (`/realize #<n>` after Go), except after a draft of only the Turn contract
3. With open Cards and no Turn open, end with a line like `Open Cards: Queued 2. No Turn is open; /turn opens it here`

## Constraints

+++NEVER: Write implementation code during /draft
+++NEVER: Hardcode scopes — they come from design.md
+++NEVER: Save draft with unresolved principle conflict or Binding conflict
+++NEVER: Record a Binding Decision the user did not make — list it as Unbound instead (Notebook)
