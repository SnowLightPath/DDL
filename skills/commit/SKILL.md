---
name: commit
description: Bring what the form tells back into the words, then record the verified changes
argument-hint: "[remote]"
disable-model-invocation: true
metadata:
  short-description: Verified git commit
---

# commit

Bring what the form tells back into the words, then record the verified changes.

## Usage

- `/commit` — Commit locally only
- `/commit remote` — Commit and push; with a private `## GitHub` repository, on the Card's branch, ending in its build pitch

## Phases

### Phase 0: INIT

A command run from a user-level install follows the project's own copy when one exists (`.claude/skills/<name>/SKILL.md`, or the file the project's instruction file names as the command's source): the project's version is the one that runs.

1. Read the DDL protocol when it is not already in context: the project's copy when present (`.claude/skills/ddl-protocol/SKILL.md`, or the file the project's instruction file names as the protocol); otherwise the user-level copy (`$HOME/.claude/skills/ddl-protocol/SKILL.md`). Follow its Start steps before continuing.
2. Read the project's guidance file when it is not already in context (the host loads `CLAUDE.md` or `.claude/CLAUDE.md` at session start), and any applicable command overlay.
3. Read `design.md` when neither it nor its outline is in context; before work that touches a section, read that section's body in the original (Notebook).
4. Extract scopes, validation commands, principles, Experience, Binding Decisions, Direction, and Acceptance Gates (the Close scan reads these sections whole)
5. If no `design.md` exists → skip the design.md checks and say so in the report
6. Run `git status` and `git diff --staged` to understand current state

When a STOP needs a decision, read the Approval operation and its implementation for the current host before presenting the decision.

### Phase 1: CLOSE

Read the Close operation and the Notebook operation before the Close scan.

Run the Close scan, then the verification checks:

1. Close scan (Close, steps 1–4): compare the change set, needed untracked files too, with `design.md` as `/reflect` does (Experience the code or use revealed, every Binding Decision, Direction stages and Acceptance Gates whose gates are all marked passed, Scopes and Validation), look for a hole and, unless a D8 waits, close it (Close step 2), then audit the documentation it touches, and check every changed document that has a language counterpart. The findings are D7; a Binding Drift, or a place where which left is unclear, is D8. No finding is dropped for want of room in `design.md`: swap (Notebook's Swap). When nothing is found, say so in one line, without `+++DDL_REPORT`, and continue
2. Once no D8 is pending, apply the Close changes (D7) to the working tree without a separate approval; they join the change set, and the Git review shows them
3. Run the gate's `validate`, the mechanical gates in Acceptance Gates included (Saved output)
4. Secret scan: check the files the commit would include (staged, unstaged, and the untracked files proposed for `Files`) for API keys, tokens, credentials
5. Check that no untracked file is missing

After those checks pass, prepare the final candidate set for review:

6. Read the Git review operation and its implementation for the current host, then stage only the proposed files. Preserve unrelated existing staged changes: include them in the complete review when justified, or leave them intact and resolve the scope before proceeding. Staging is reversible review preparation; it does not authorize a commit. State the staged set in the review detail.
7. Run the Git review helper (Git review Syntax; its path is in the implementation for the current host) to freeze the staged contents, exact message, and any explicitly requested push. The ordinary message form preserves the reviewed text verbatim. Group all compatible ready operations into one review; put a repository's planned commit before its push. A plan approved before the final diff existed supplies no Git approval. When an active mandate names `commit`, read the Run operation and record the commit inside it first: with a requested push, review the push alone, which lists every commit it sends; without one, ask nothing and end with an informational report of the commits (messages, file counts) and the commit to undo them to. With `remote` and a private `## GitHub` repository, commit on the Card's branch; the one Git review covers the commit (unless recorded inside the mandate), that branch's push and the pull request's creation, its body naming the Card (Git review; Close step 6).
8. If there are no commit candidates and no requested push, issue an informational report; do not invent an approval or empty commit.

+++DETECT:
  D1: Failing Check — A validation command from design.md exits non-zero, cannot run, or prints other than the expected value declared with it
  D2: Secret Leak — A file the commit would include contains an API key, token, or credential
  D3: Unrelated Change — The files the commit would include span unrelated scopes without justification; a closing commit that carries the implementation, design.md, and documentation of one change set is one unit
  D4: Missing File — A new file is referenced but not staged
  D5: AI Attribution — Commit message or code contains AI co-author tags
  D6: Git Review Mismatch — The prepared review, native submitted answer, staged contents, message, or destination cannot be matched
  D7: Close Change Needed — The Close scan found design.md or documentation changes that the change set requires
  D8: Binding Drift — The change set uses a technology that replaces, bypasses, or contradicts a Binding Decision, or the reason a Binding Decision gives no longer holds; or words and code differ and nothing tells which left; only the principal resolves it
  D9: Hole Left Open — The ICE step found a hole that stays, or that only a change of the experience closes

+++STOP: on D1
+++STOP: on D2
+++STOP: on D8
+++STOP: on D9

### Phase 2: REVIEW

+++STOP: always

+++Report:
Decision: create the proposed commit, revise it, or leave it uncommitted.
Recommendation: the commit's purpose and why the proposed files belong together; keep material detections visible.
Consequence: commit exactly `Files` with the exact `Message` (after a commit in the mandate, send exactly the listed commits); state whether `Push` is no or names the remote and branch, and any pull request it opens with the Card it names, and include any requested push in the selected action explicitly.
Review detail: the complete `Files` list and diff, affected `Scope`, exact `Message`, every material `Detection`, `Push`, and a summary of the documentation and design.md changes the Close scan applied: what went in (added sentences: Close), what went out and its carrier. The prepared question carries the review ID and the report file, which holds all of it before approval.
Choices: use the prepared native question and its exact action labels for one whole-set approval (Git review). Do not replace it with an arbitrary question or ask again per file. Approval of a different file set, message, or push target is not approval of this proposal.

### Phase 3: COMMIT

**Pre-condition.** Enter this phase only after the principal's explicit approval of its scope at the Phase 2 STOP gate (per Approval). If the actual answer does not authorize this work, return to Phase 2 and re-present the current decision.

1. Keep the reviewed index intact. Do not restage newer working-tree contents after approval.
2. Verify that the staged file set, contents, base, and message still match the prepared review. If they differ, do not commit; rebuild the review and return to Phase 2. The hook independently checks supported calls, including when no STOP is pending (Git review).
3. Re-run the secret scan against the exact staged content. If D2 fires, do not commit or edit; STOP below, and after approval correct the staged content and restart Phase 3.

+++STOP: on D2
+++STOP: on D6

4. Create the reviewed commit with the approved verbatim message using the supported ordinary form (Git review Operands), unless step 7 recorded it inside the mandate
5. Report the commit hash as progress. Do not emit a new STOP report between an approved commit and its approved push; finish the reviewed set before the final informational report, which says first what now works, by the Experience sentences the commit serves, then the commit, and that nothing remains or names what was left with its reason, then, with open Cards and no Turn open, a line like `Open Cards: Queued 2. No Turn is open; /turn opens it here`

### Phase 4: PUSH

Only if the principal specified `remote` or explicitly requested:

1. Verify the reviewed source commit, resolved remote, and destination branch; push only the reviewed operation. A changed or unapproved target returns to Phase 2. A single approval covers the ready commit and its stated push; do not ask again merely because the commit has now been created
2. On a Card's branch, open the reviewed pull request and pitch the build, its page opened when asked (Git review), the Card set Choose; carry out the answer (Close step 6)
3. Report push result and any pull request's state

## Constraints

+++NEVER: Add AI attribution to commit messages
+++NEVER: Skip +++STOP even for small changes
+++NEVER: Treat a normal reply or an assistant-authored approval claim as a Git review receipt
+++NEVER: Alter frozen review detail
+++NEVER: Bypass the guard with another transport
+++NEVER: Hardcode validation commands — they come from design.md
+++NEVER: Sync changes between repositories or machines by copying files; use the remote (branches, pushes, pulls, pull requests)
+++NEVER: Suggest a next command but `/turn` after recording — state that nothing remains, or name what was left with its reason
