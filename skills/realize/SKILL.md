---
name: realize
description: Write code based on design principles and Binding Decisions in design.md, and close the work with one Git review or a pull request
argument-hint: "[feature]"
disable-model-invocation: true
metadata:
  short-description: Design to Code
---

# realize

Manifest design philosophy as working code.

## Usage

- `/realize` — Read `design.md`, discuss what to build
- `/realize <feature>` — Implement specific feature
- `/realize #<n>` — Build Card `#<n>` on its branch, from the notebook there

## Phases

### Phase 0: INIT

A command run from a user-level install follows the project's own copy when one exists (`.claude/skills/<name>/SKILL.md` in Claude Code, `.agents/skills/<name>/SKILL.md` in Codex, or the file the project's instruction file names as the command's source): the project's version is the one that runs.

1. Read the DDL protocol when it is not already in context: the project's copy when present (`.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `.agents/skills/ddl-protocol/SKILL.md` in Codex, or the file the project's instruction file names as the protocol); otherwise the user-level copy (`$HOME/.claude/skills/ddl-protocol/SKILL.md` in Claude Code, `$HOME/.codex/skills/ddl-protocol/SKILL.md` in Codex). Follow its Start steps before continuing.
2. Read the project's guidance file when it is not already in context (the host loads `AGENTS.md` for Codex, and `CLAUDE.md` or `.claude/CLAUDE.md` for Claude Code, at session start), and any applicable command overlay.
3. Read `design.md` when neither it nor its outline is in context; before work that touches a section, read that section's body in the original (Notebook).
4. Extract scopes, principles, validation commands, and the Experience, Binding Decisions, Direction, and Acceptance Gates for the feature (Notebook)
5. If no `design.md` exists → refuse ("Run `/draft` first")
6. In the Turn or Watch conversation → start nothing; say to type `/realize` in another one

Read the Notebook operation for the section rules.

When a STOP needs a decision, read the Approval operation and its implementation for the current host before presenting the decision. When a SWARM fires, read the Parallel work operation and its implementation before fan-out. Before the Phase 1 plan, read the Run operation, and the Flow operation when the plan names a machine, a service or a confirmation; when Direction lacks a Close stage, read the Close operation before the plan adds one.

### Phase 1: READ

+++SWARM: 2+ scopes in design.md

```
  team: realize-read
  spawn: reader-{scope}
  type: Explore
  max: 5
  batch: auto
  each: |
    Read {scope}, summarize its current state against the Experience items and principles this prompt names,
    and report whether the code already satisfies each Binding Decision for {scope}.
    End with the handoff (Parallel work Formats), one `Needs` line per finding and per Binding Decision.
  collect: lead collects read results into a unified context
```

+++STOP: always

Lead with the decision to implement the complete proposed plan, the recommended approach and reason, and what approval authorizes (Approval). Make the files to touch, each lane's owner files (one owner for a shared file; clear a Lane Overlap, D7, first), every contract the work changes with its shape and one example, principles applied, how each Binding Decision is honored, the Direction stage to start from and any planned deviation, and the gates to pass available as review detail before approval. For each `Unbound:` line marked delegated, state the choice and its reason. State the mandate the plan asks for (Run): its scope, budget and expiry, and pass it to the report's preparation. Group lines awaiting choice into compatible complete plan options, or leave the unresolved portion pending; do not start a serial approval sequence. An argument that names a technology different from a Binding Decision on the same topic is shown as a separately identified Binding Decision change with the D6 options; approving the plan does not approve that change unless the user explicitly selects an action naming it. Request one batch approval to implement all displayed recommendations, select or revise the plan, or hold; when `#<n>`'s proposal was decided Go, that Go approved this plan and its mandate: write the plan, the holder and `Builds:` lines (Turn) on the Card, start the Run from the proposal's report ID (Run step 2) and ask nothing more. After approval, do not ask again per file, task, or resolved choice; later STOPs still apply. Wait for actual approval before entering Phase 2 through Approval steps 2 and 3 (Ask; Wait and resume); request receipt never authorizes implementation. The plan ends with the Close stage (Close): when Direction lacks one, add it as the final stage, and state the commit and, when the user asked for it, the `remote` push that its Git review will cover; when `## GitHub` names a private repository, state instead the Card, Queued when made and Building while the work runs, its branch and the pull request the Close opens or marks ready (Close step 5), for which the mandate needs `commit`, `pr` and, to make or label the Card, `card`.

### Phase 2: IMPLEMENT

**Pre-condition.** Enter this phase only after explicit user approval at the STOP that preceded it: the Phase 1 plan (or its proposal's Go) on first entry, later a stage's human gate, a D1, D6 or D8 STOP, or a D12 STOP from Phase 3 (per Approval). If the actual answer does not authorize the proposed scope, return to the phase whose STOP is pending and re-present its current decision.

For planned equivalent alignment of Scopes or Validation before a stage gate, follow Notebook.

On first entry, move into `## Binding Decisions` only the delegated `Unbound:` lines whose choice the approved plan stated and the lines the user picked, with Source `approved in /realize plan (<date>)`; write the plan's durable parts under `## Direction` as `Approved plan (<date>)` (Notebook), including the Close stage when the plan added it. Then start the Run (Run) with the plan's lanes and stages cut into items of 10–30 minutes (Parallel work), each with its kind, owner files and dependencies; keep each item's status current until Phase 7, and at each item boundary read the Run's mail and take an amendment in as Run says. Read the Flow operation before the Run's mail, a runner or a resource. The Run's hourly report carries its count lines as progress (Run step 4); it is not a STOP report. Before lanes start, write the plan's contracts into the Run's notes (`.ddl/runs/<N-id>/notes/`). Whenever the user approves gates in advance, at the plan or at a later STOP, write `approved in advance (<date>)` after each such gate at once (Notebook).

+++SWARM: 2+ independent scopes or Direction lanes need changes

```
  team: realize-implement
  spawn: impl-{scope}
  type: general-purpose
  max: 5
  batch: none
  each: |
    Follow the approved plan in this prompt. Generate code honoring the principles and the Binding Decisions for {scope}.
    Work only on the Direction stage assigned to {scope}; do not start the next stage. Run {scope}'s checks after each change (Saved output).
    Write what a reader sees from the Experience and the reader's state, in their words; no notebook label, reason or instruction words in text, comments or names.
    If the work would violate a principle or a Binding Decision, stop and report it instead of working around it.
    End with the handoff (Parallel work Formats), one `Needs` line per deviation from Direction.
  collect: as each item finishes, lead starts the next ready one and an independent adversarial verifier for it, which also asks what the item could break that it did not mean to, against Rulings, marking ordinary use and data loss (Parallel work)
```

Work through the Direction stages in order unless the approved plan says otherwise; the lanes of the current stage count like scopes for SWARM (Parallel work). After each stage, run Phase 3 for its mechanical gates, then review all compatible human gates ready at that boundary in one STOP batch (Approval); after approval, return here for the next stage. After the last implementation stage, complete Phase 3's checks and include its ready human gates with those in Acceptance Gates in one review; then enter Phase 4 CLOSE. Its normal path ends with one Git review or pitch; a human gate explicitly written into the approved Close stage and any triggered detection STOP still apply. Mark each gate that passes in `design.md`, and keep the gates of a merged, skipped, or reordered stage, as Notebook says. Do not delay a prerequisite gate for evidence that belongs to a later stage.

For each change, verify against principles and Binding Decisions:
- Give a non-obvious reason in a comment, in words (Reader's words)
- Record every deviation from Direction (merged, reordered, or skipped stage) for the report
- Check meaning against the design.md sections the change serves; the number of live runs is not proof

+++DETECT:
  D1: Principle Violation — Code contradicts a design.md principle
  D2: Ungrounded Feature — Feature exists in code but not in design.md
  D3: Breaking Change — Public API or behavior changed without design update
  D4: Missing Check — New behavior has no executable check (a static check or a random walk where one fits, else a test), or the change builds machinery only for testing
  D5: Hardcoded Value — Magic numbers, secrets, or environment-specific values inline
  D6: Binding Violation — The implementation would replace, bypass, or contradict a Binding Decision, or the reason a Binding Decision gives no longer holds
  D7: Lane Overlap — Two lanes own one file, or a lane needs a file no scope gives it
  D8: Contract Change — A lane needs a contract the approved plan does not state
  D9: Stalled Lane — A lane's worker has shown no output for 25 minutes
  D10: Cross-Lane Edit — A worker changed a file its lane does not own
  D11: Reader Leak — a screen, message, document, comment, code or test name, or commit message carries notebook reasons, technologies, labels or instruction words the Experience does not show its reader (Reader's words)

For D8, stop holding only that lane (Approval, `holds`); for D9, wake, stop or restaff that lane only; for D10, the change goes back to the owning lane. Before a STOP that holds nothing, let each worker reach a safe point: its current call done, its work committed in the mandate or snapshotted. If D1 or D6 fires, stop before continuing implementation. For D6, present options: keep the decision and change the approach, change the environment, change the Experience, or change the Binding Decision. Only the user chooses, and only the user changes a Binding Decision.

+++STOP: on D1
+++STOP: on D6
+++STOP: on D8

### Phase 3: VALIDATE

After a stage, run that stage's mechanical gate and the validation commands of the scopes it changed (Saved output). After the last stage, run all validation commands in `design.md` and the mechanical gates in Acceptance Gates the same way, in parallel, and mark the gates that pass (Notebook). Then combine all compatible ready human gates from the last stage and Acceptance Gates into one named STOP review set (Approval), excluding gates approved in advance. One submitted batch approval passes the named gates; mark each approved gate passed and enter Phase 4 without per-gate questions. Without Direction, the work is a single stage followed by Close. While the mandate has fix attempts left for a failing check (Run), fix it within the approved scope and run it again without asking, one attempt each time; when D12 fires, STOP below; after approval, return to Phase 2 to fix what failed, then run this phase again.

+++DETECT:
  D12: Validation Failure — any validation command or mechanical gate from `design.md` exits non-zero, cannot run, prints other than the expected value declared with it, or reports an unresolved failure, and no mandate has a fix attempt left for it

+++STOP: on D12

### Phase 4: CLOSE

On entry, read the Close operation.

Enter this phase only when the approved plan includes the Close stage (approved at the Phase 1 STOP) and every earlier stage's gates are marked passed; a D1, D6, D8 or D12 STOP on the way returns to the phase whose decision is pending. Run the Close stage as Close defines, in order:

1. Reflect (Close step 1; retirement as Notebook says), this work's own stages included; Phase 5 is the gate that records the result. A Binding Drift is D6: stop as in Phase 2
2. Docs: audit and fix the documentation the change set touches
3. Resonate: align every changed document with its language counterpart, including dated Changelog rows where the project keeps them
4. Validate: run all validation commands in `design.md` and the mechanical gates in Acceptance Gates again (Saved output); D12 stops as in Phase 3
5. Read the Git review operation and its implementation for the current host, stage the whole change set (implementation, design.md and its history, documents) and scan it and any commit the push would send (Git review; a hit is D13), then, when `## GitHub` names a private repository, commit it on the Card's branch, push the branch and open the pull request (a Draft's: marked ready), its body naming the Card, inside the mandate (Run), or by one Git review of the three when it does not cover them, then open its page for the human (Git review) before preparing its pitch (Close step 5); without that repository, when the mandate names `commit`, record the commit inside it (Run) and prepare the Git review for the push alone, which lists every commit it sends, when the plan names `remote`, or else ask nothing and enter Phase 7; without `commit` in the mandate, prepare it for the commit and for the push when the plan names `remote`; a commit precedes its push in the review

Apply steps 1–3 with a SWARM shaped like Phase 2's, team `realize-close`, when 2+ scopes change; the lead performs the comparison, the validation, and the review preparation.

+++DETECT:
  D13: Secret Leak — the staged change set, or a commit the push would send, holds an API key, token, or credential

+++STOP: on D13

### Phase 5: REVIEW

+++STOP: always

+++Report:
Decision: record (or, after a commit in the mandate, send) the closed work as the prepared Git review, revise it, or hold; for a pull request, Merge, Revise, Pass or Hold.
Recommendation: the purpose of the change set and why its implementation, design.md, and documentation changes belong in one commit; keep material detections visible.
Consequence: commit exactly the staged set with the exact message (after a commit in the mandate, send exactly the listed commits); the push, when the plan named `remote`, is part of the same selected action. A hold or revision records or sends nothing more and leaves the Close edits for revision (a commit made in the mandate stays local). For a pull request, each decision does what Phase 6 says.
Review detail: the prepared review's report file with the diff, named with its ID in the question, or the pull request and what Close says it holds; the complete file list and scopes; the exact message; a summary of the design.md changes (Experience added, stages and gates retired, Validation updated) and of the documentation changes; every material detection.
Choices: use the prepared native question and its exact action labels for one whole-set approval (Git review), or the build pitch (`pr` with its number, head, `pitch: build`), naming which branch goes into which and how many files, the Card set Try (Approval; Close step 5). Approval of a different file set, message, push target or head is not approval of this proposal.

### Phase 6: RECORD

**Pre-condition.** Enter this phase only after explicit user approval at the Phase 5 STOP gate (per Approval). If the actual answer does not authorize this work, return to Phase 5 and re-present the current decision.

For a pull request, carry out the decision as Close step 5 says, then enter Phase 7; a Revise runs Phase 4 and Phase 5 again. Otherwise:

1. Keep the reviewed index intact; do not restage newer working-tree contents after approval
2. Verify that the staged set, contents, base, and message still match the prepared review; if they differ, rebuild the review and return to Phase 5
3. Re-run the secret scan against the exact staged content

+++DETECT:
  D14: Secret Leak — a file the commit would include contains an API key, token, or credential
  D15: Git Review Mismatch — the prepared review, native submitted answer, staged contents, message, or destination cannot be matched

+++STOP: on D14
+++STOP: on D15

4. Create the reviewed commit with the approved verbatim message in the supported ordinary form (Git review Operands), unless Phase 4 recorded it in the mandate, then push and open a pull request only as reviewed
5. Report the commit hash and the push result as progress; open the page of a pull request opened here and pitch it (Phase 5)

### Phase 7: REPORT

+++STOP: always

+++Report:
Outcome: the commit (and push) that closed the work (after commits in the mandate with no push: each commit's message and file count, and the commit to undo them to), or the pull request and its state, what now works, and either that nothing remains or what was left with its reason (such as a Binding Drift awaiting the user's choice); then, with open Cards and no Turn open, a line like `Open Cards: Queued 2. No Turn is open; /turn opens it here`.
Recommendation: none after a Close; name a next command only when work this command cannot do remains, with the reason (Approval).
Consequence: this report asks for no approval of the work; a named leftover starts its own workflow only when the user chooses it.
Review detail: implemented files/scopes and key decisions; Binding Decisions honored or explicitly changed; Direction stages and deviations; mechanical results and actual human gates passed; advance-approved gates and what each would have shown; the Close changes recorded; detections and their resolution; the Run's count and flow lines (Run Formats). Distinguish native checks from simulated checks and unverified behavior.
Choices: none; state that the work needs no approval and end the turn.

## Constraints

+++NEVER: Implement without reading design.md first
+++NEVER: Hardcode validation commands — they come from design.md
+++NEVER: Force code against the philosophy — if it is sound, the code follows naturally
+++NEVER: Change a Binding Decision without the user's approval
+++NEVER: Suggest a next command but `/turn` after the Close stage — state that nothing remains, or name what was left with its reason
