---
name: draft
description: Put the experience people want into words first, with the decisions and outlook it depends on
argument-hint: "[#<n>] [feature] [technology or outlook]"
disable-model-invocation: true
metadata:
  short-description: Draft ideal experience
---

# draft

Put the experience people want into words first, with the decisions and outlook it depends on.

## Usage

- `/draft` — Ask what experience is wanted, then draft
- `/draft <feature>` — Draft a feature's experience
- `/draft <feature> <technology or outlook>` — Same, with a technology or an outlook
- `/draft #<n>` — Draft for Card `#<n>` (`## GitHub`)

## Phases

### Phase 0: INIT

A command run from a user-level install follows the project's own copy when one exists (`.claude/skills/<name>/SKILL.md`, or the file the project's instruction file names as the command's source): the project's version is the one that runs.

1. Read the DDL protocol when it is not already in context: the project's copy when present (`.claude/skills/ddl-protocol/SKILL.md`, or the file the project's instruction file names as the protocol); otherwise the user-level copy (`$HOME/.claude/skills/ddl-protocol/SKILL.md`). Follow its Start steps before continuing.
2. Read the project's guidance file when it is not already in context (the host loads `CLAUDE.md` or `.claude/CLAUDE.md` at session start), and any applicable command overlay.
3. Read `design.md` when neither it nor its outline is in context; before work that touches a section, read that section's body in the original (Notebook).
4. Extract scopes, existing principles, and any Experience, Binding Decisions, Direction, and Acceptance Gates (Notebook)
5. If no `design.md` exists → with no instruction file either, set up Aria as `/ddl aria` does and follow the protocol it names; else ask the principal to create one or proceed with defaults
6. In the Turn or Watch conversation → start nothing; say to type `/draft` in another one
7. In Sonata with another conversation's Run open (Phase 4 step 1) → start nothing; say its work in a line: side by side is Symphony's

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
  collect: lead collects the results and lists existing technology as premises
```

### Phase 2: DRAFT

1. If the request describes no experience, ask: "What experience do you want?"
2. Sort what the principal said into Notebook's sections. After a few words alone, end the turn here: give back what you heard as Experience sentences and ask, in words, only for what is missing; no file or Card yet. They correct by words freely, which approves nothing. Told with its cases, or told to write it: write it, asking nothing. Experience is always needed, except in a draft of only a Turn contract; ask for the others only when their words point to them:
   - **Experience** — what the person who uses the thing sees, does and gets: concrete examples, with the failure, empty and boundary cases; an agreed sample's screens, look and lasting place
   - **Binding Decisions** — a technology the principal fixes because the experience depends on it, an external constraint requires it, or they prefer it. Record the Decision, Why it binds and the Source; with none given, ask once (Notebook Exceptions)
   - **Direction** — the principal's outlook on the path to implementation: stage order, parallel lanes (by Scope headings; each row says whether its stage may run beside another), what to show the principal when, and human gates. Non-binding. After an agreed sample the first stage shows all its screens by look, marking what does not work yet; each stage names those it makes work; a mechanism first only as agreed. The last row is always the Close stage: read Close first
   - **Acceptance Gates** — what must hold when done: mechanical gates (commands) and human gates (Notebook Formats)
   - **Turn** — the Turn contract's lines (Turn Syntax; Mandate ≤ 7 days); those that say `none yet`, once the draft makes something to run
   - **GitHub** — `- Repository: <owner>/<repo>`, the private repository for Card branches and pull requests: write it when named; ask when work is to go by pull requests
3. For a library, a CLI or an API, write the code or command its user types and what comes back, in the language and platform the Binding Decisions name, part of the Experience: ask if unnamed, and record it as a Binding Decision
4. Show Phase 1's technology and any decision only in automatic memory as premises (Notebook Exceptions). With none fixed or delegated, invent no comparison or Unbound item
5. Where people's data is kept, they sign in or a model is called, who lets them in, whose data each sees, where it may go are Experience: return what was said as sentences, ask only what changes what one sees or where a model's app sends; the rest, and if outsiders reach it, are premises
6. For a delegated choice, give 2–3 options with trade-offs and list them as Unbound (Notebook) until the principal picks one or approves it in the `/realize` plan
7. A sample or screen is asked before the save, by its prepared question (`kind: sample`; Approval step 2), never in words

+++DETECT:
  D1: Vague Experience — No concrete example of what the person sees, does and gets
  D2: Implementation Leak — Experience describes internals, or the draft has implementation code; a technology in Binding Decisions, an `Unbound:` line, Direction, `## Turn` or `## GitHub` is no leak
  D3: Missing Edge Case — No error, empty or boundary case
  D4: Principle Conflict — Draft contradicts a principle
  D5: Orphan Principle — Draft implies a principle absent from design.md
  D6: Unanchored Binding — A Binding Decision lacks a reason (Experience item, external constraint, or stated preference) or a source (the principal's words and date, or the approval of the report that listed it)
  D7: Binding Conflict — A Binding Decision contradicts the Experience or another Binding Decision, or the existing code and environment with no migration the principal confirmed in Direction
  D8: Unscoped Lane — A Direction lane is no Scope heading, or names files outside every Scope; the report proposes the Scopes change
  D9: Incomplete Turn Contract — the `## Turn` section lacks a Field record or a Rollback line

For D7, present options (change the Binding Decision or the Experience, or confirm a migration in Direction); only the principal chooses. For D9, name the missing lines, the principal's to supply or drop.

+++STOP: on D4
+++STOP: on D7
+++STOP: on D9

### Phase 3: REPORT

+++STOP: always

With a private `## GitHub` outside Sonata, save first, unasked, on a Card's branch, inside the `/draft` mandate (Run Formats). Make the Card (Queued) or take `#<n>`; in its work tree (Turn), on `card/<n>-<slug>` cut from main or an unmerged proposal's branch it builds on (2 levels at most; Close step 6), save (Phase 4 step 1) and commit only the notebook and its history. Then:

- Nothing to build (wording, a reason): check what changed, push, open one pull request with ICE's line, queue its pitch (Close step 6)
- Something to build: a proposal, asked on the Card, no pull request. Push, then:
  1. Comment it on the Card (`gh issue comment`): whole, each Experience sentence it adds, changes (before and after) or takes out (the gate compares them); Binding Decision changes; Direction; `Assumptions` (Close Formats); the mandate: paths with the notebook and its history, classes with `commit`, `pr` and `card`, expiry. Label the Card Choose
  2. Prepare its question: `card` with the pushed head and that mandate as `grant` (Approval Formats), `Assumptions` in its report too, after an agreed sample its consequence line naming the screens that will work and will not yet. Queue it for the morning brief or, when the principal said so, open the Card's page and ask now; never ask when to ask
  3. A refused Git call (work tree, branch, commit, push) ends no draft: do what the refusal says; refused still, do 1 and 2 all the same and ask now, `head` from `git rev-parse HEAD`

Without one, or in Sonata, prepare the draft's report (Approval), emit `+++DDL_REPORT` and it, and ask its prepared question.

+++Report:
Decision: save this draft to `design.md`, revise it, or leave it unsaved; for a proposal, Go, Revise, Pass or Hold.
Recommendation: the proposed experience and why it answers the request; keep open conflicts visible.
Consequence: saving records the design in `design.md`, the principal's words whole with this approval in the history (Aria makes none); it authorizes no implementation and opens no Turn (`/turn` does). A proposal's Go approves building it inside the mandate asked.
Review detail: the whole draft, each Binding Decision with reason and source, and detections.
Choices: one approval for the whole draft shown (Approval).

### Phase 4: EXECUTE

**Pre-condition.** Enter this phase only after the principal's explicit approval of its scope at the Phase 3 STOP gate (per Approval), or with any answer to a proposal or a build pitch, carried out as Close step 6 says in place of step 1. If the actual answer to a save does not authorize it, return to Phase 3 and re-present it.

1. Save the approved draft as Notebook says, into `design.md` and the history, which holds the principal's words whole (missing, it is made outside Aria): each section the draft uses under its own heading; principles from D5 go to the principles section. While a Run is open (any Run in the ledger holds an item neither done nor dropped), a session that is not its lead writes nothing (Notebook), reads the Run operation and the Flow operation and mails the approved sections, the principal's words whole and the report ID to the lead as an amendment (`mail send --kind amend --to lead`); the lead saves them and takes them in at the next item boundary.
2. After Go, save any unsaved draft and build here, as `/realize #<n>`. After a save, suggest: "Run `/realize` to build it", except after only a Turn contract
3. With open Cards and no Turn open, end with a line like `Open Cards: Queued 2. No Turn is open; /turn opens it here`

## Constraints

+++NEVER: Write implementation code before a Go
+++NEVER: Hardcode scopes — they come from design.md
+++NEVER: Save a draft with an unresolved principle or Binding conflict
+++NEVER: Record a Binding Decision the principal did not make — list it as Unbound instead (Notebook)
