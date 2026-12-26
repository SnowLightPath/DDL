---
name: validate
description: Run the project's checks, to find what is broken before people use it
argument-hint: "[scope]"
disable-model-invocation: true
metadata:
  short-description: Mechanical validation gate
---

# validate

Run the project's checks, to find what is broken before people use it.

## Usage

- `/validate` — Validate every scope in design.md
- `/validate <scope>` — Validate a single scope by name

## Phases

### Phase 0: INIT

A command run from a user-level install follows the project's own copy when one exists (`.claude/skills/<name>/SKILL.md`, or the file the project's instruction file names as the command's source): the project's version is the one that runs.

1. Read the DDL protocol when it is not already in context: the project's copy when present (`.claude/skills/ddl-protocol/SKILL.md`, or the file the project's instruction file names as the protocol); otherwise the user-level copy (`$HOME/.claude/skills/ddl-protocol/SKILL.md`). Follow its Start steps before continuing.
2. Read the project's guidance file when it is not already in context (the host loads `CLAUDE.md` or `.claude/CLAUDE.md` at session start), and any applicable command overlay.
3. Read `design.md` when neither it nor its outline is in context; before work that touches a section, read that section's body in the original (Notebook).
4. Extract scopes, the Validation block, and the mechanical gates (commands) listed in Acceptance Gates
5. If no `design.md` exists → refuse ("Declare scopes and a Validation block in design.md first")
6. If a scope is given, validate only that scope

When a STOP needs a decision, read the Approval operation and its implementation for the current host before presenting the decision.

### Phase 1: SCAN

Run the gate's `validate` (Saved output), with only that scope's check IDs when a scope is given: it runs, in parallel, the checks whose inputs changed since their last result and reports the others unchanged with that result. When a mandate with `remote-run` names a machine whose resource table entry has `batch`, add `--on <machine>`: the heavy checks run there as one job, within the week's points, and whatever does not pass there, or a line `# here: <why>` below its command keeps, runs here. Run each check it lists as not run yourself (Saved output). Build the PASS/FAIL matrix per scope from its lines: each check under the scopes its Validation heading names, and the mechanical gates from Acceptance Gates as named results.

Mark a check PASS only from an observed or recorded result: its exit code and, when declared, its expected output must match. An absent result leaves the check NOT RUN; report the blocker. Do not turn a host failure into a validation success.

+++DETECT:
  D1: Silenced Failure — A missing result, non-zero exit code, or output other than the expected value declared with the command is reported as PASS
  D2: Out-of-scope Validation — Validation touches files outside the declared scope
  D3: Design-Validation Drift — Validation command in design.md fails to execute (missing binary, invalid syntax)
  D4: Timeout Ignored — Validation hung or timed out without surfacing
  D5: Hardcoded Path — Validator embeds project paths instead of reading from design.md
  D6: Partial Coverage — A check declared for several interpreters or builds ran for only some of them

### Phase 2: REPORT

+++STOP: always

Emit `+++DDL_REPORT`, then report the results without auto-fixing. If a next action needs a decision, follow Approval before asking; an informational report still emits the marker and ends the turn without asking for approval.

+++Report:
Outcome: the overall PASS/FAIL result and every unresolved failure or blocker, without a full command inventory in the main report.
Recommendation: the next command selected below with a short reason, or, when every check passes, that nothing remains.
Consequence: choosing that command starts its workflow, not an automatic fix or a waiver of its approval gates; when nothing remains, no choice is offered.
Review detail: each scope or gate's check ID, Status (run or unchanged, and PASS, FAIL or NOT RUN), exit code and result line or saved path, with the corresponding detection code where applicable.
Choices: when next direction is needed, request it for the complete proposed next action through Approval, without per-check approval; otherwise none, and end the turn.

If any FAIL or detection target fired, list it explicitly with the corresponding D-code.
Choose the suggested next command before emitting the STOP report — `/validate` itself never edits:
lint / format / style failures → `/refactoring`; design-validation drift (D3) → `/reflect`;
validation references unimplemented design → `/realize`; all PASS → no next command: state that nothing remains.

## Constraints

+++NEVER: Edit files during /validate — it is read-only; only the declared commands write, and only their own caches and build output, and the gate the output it saves
+++NEVER: Hardcode validation commands — they come from design.md
+++NEVER: Auto-proceed past +++STOP — wait for the principal's direction, even when every check passes
