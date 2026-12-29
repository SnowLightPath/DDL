# Close

## Read when

Read on entry to the Close stage of `/realize`, before the Close scan of `/commit` and a Rolling close (Turn); the command or the Turn supplies the change set, the approved plan or `remote` argument, and its Binding Drift and validation detections.

## Syntax

The last row of Direction (writer: Notebook):

```
| Close | reflect, ICE, docs, resonate, validate, <Git review or pull request> of the whole change set | <the final diff with a summary of the design.md and documentation changes> | <Git review or the pitch's decision> |
```

## Operands

| Command | Authority for steps 1–4 | Git review |
|---|---|---|
| `/realize` | The approved plan's Close stage authorizes steps 1–4 in the working tree | The principal sees and approves the result there (hold: Exceptions) |
| `/commit` | No plan: the invocation authorizes steps 1–4 in the working tree (none: Exceptions) | The Git review shows the whole change set, the Close changes included, in one answer |
| Rolling close (Turn) | The Turn mandate: step 2 per Card before the Turn gate, step 1 per closed Card, steps 3–4 while the principal is away, step 5 as the Turn gate per Card and the Background gate while away (the Release gate only at release), as local commits | Only the push, queued for the Exit gate |

## Operation

Run Close after the last implementation stage's gates are marked passed, in this order (a Turn closes continuously instead: Rolling close, Turn):

1. **Reflect:** Compare the code and what use taught (the main work tree's Field record, Cards, fixes said again, this conversation; say the period, or none) with design.md whole, not its outline, as `/reflect` does in COMPARE: add the Experience they revealed, each sentence with its source (Notebook); code that left is built where the plan promised it, else is the next work (its open Card, else a Queued one, or report line); check every Binding Decision; retire what passed into the history (Notebook step 6); swap when full (Notebook); correct Scopes and Validation that no longer match the repository. Write design.md and the history as they will read after the commit. A Binding Drift (the command's Binding detection), a sentence with no source, or a place where which left is unclear, stops here for the principal; in a Turn it becomes a Choose Card (Turn).
2. **ICE:** Look for a hole in what the change set made, as `closing.md` beside `/ice`'s file says: reading only, before documents and checks. A hole is closed here and only that read again; closing one that changes the experience goes back to step 1 for the principal's pick; one left open stops the Close. With none, ask nothing and say it in one line.
3. **Docs:** Audit the documents the change set touches as `/docs` does and fix them: replace, do not only add, and keep to their budgets.
4. **Resonate:** Align every changed document with its language counterpart as `/resonate` does, with dated Changelog rows where kept.
5. **Validate:** Run the gate's `validate` after the Close edits (the entry's Saved output); a failure stops (the command's validation detection).
6. **Git review:** Stage the whole set (implementation, design.md, history, documents). With `commit` in the mandate commit it (Run), then with `remote` review the push alone. Otherwise ask nothing and list commits in the final report. Without `commit` review the commit and, with `remote`, the following push. Summarize design.md and documentation changes in the report, its file named in the question. One submission records, sends or both, no chain. Review an edition push (`project`, Git review) in that review, after the commit. Build then push the edition after committing.
   - With private `## GitHub` repository `<R>`, `/realize`, `/commit remote` and `/draft` with nothing to build end in a pull request. Commit on `card/<issue>-<slug>` (Card Queued then Building), push and only when finished open it (`gh pr create`, never `--draft`, body in Formats, stacked after the lower one) under `commit` and `pr` (Run), else one Git review. Judge line reviews (`remarks <N>`). Before Close ends queue its pitch (`queue: true`), go on with other work, ask when the gate says so (Turn). An open one can be approved: found wrong, its holder closes it (`--comment 'Rework: <what>'`) until fixed. Label Choose, open its page when asking (Git review). Start report and `decision` (as fits whole) with the body's opening sentences, then branches and file count (Approval `pr`). Unanswered builds stay listed. Close superseded ones with `--comment` naming the replacement number.
   - The lead acts on it. Approve (its guesses too): Building until it is in, the pitched head as is, later fixes to the next Card (`gh pr merge <N> --repo <R> --match-head-commit <head> --merge`; a merge that deploys, a Turn's too: `production.md` first), then fetch and fast-forward main; a publishing Close sends the edition and the personal environment's pin in one Git review. Don't approve: at once `gh pr close <N> --repo <R>`; what to fix, or to stop: as said with it, else ask once in a line (guesses: none stays; put the Card away or shape it anew?). Fix, or nothing said: Building, branch kept; only once something is fixed there, steps 1–5 again, pushed (never forced), `gh pr reopen <N> --repo <R>` (refused: a new one), body updated, pitched again. Stop: close the Card, then delete the branch.
   - A plan's on a Card (`/realize`): Looks good, Building, built on the same branch; Revise, Building, one line from the principal, rewritten there and in a new comment, asked again; Pass, as Stop; Hold, not asked again until the principal says so.
   - On Card close remove labels, comment version and reason last. Stacked holders (even before a pull request) bring in fixes below. On lower merge or stop, bring main in, remove stopped changes and retarget open pull requests (`gh pr edit <N> --repo <R> --base main`) before deleting the lower branch. Answers stand unless what they covered changed: say so and ask again. If dependent on stopped work, close the pull request with `--comment` naming that Card, requeue its own Card with reason, ask nothing.

## Formats

- The final report after the commit ends in one line: `nothing remains`, or each item left as `left: <item> — <reason>` (a pitch: `PR #<n> — your approval`), then what they can say next, plainly (what differs in use, a new wish).
- A Close scan that found nothing (`/commit`): the line `Close scan: nothing to change`, in the principal's language, no `+++DDL_REPORT`.
- Pull request body: its Card named (`Closes #<issue>`; elsewhere `Closes <owner>/<repo>#<issue>`), so a merge closes it; first, whole, each Experience sentence the work adds, changes (before and after) or takes out (the gate compares them), a guess under its mark (Approval), then each it serves, realized or not with its evidence; a way to try it in 5 minutes; the Lead's call (choices made unasked); the design changes, which ride the same branch: what went in, what went out and its carrier, how many wait. A proposal is a comment on its Card (`/draft`), what the lead added to the principal's words under `Assumptions` (`前提`), or `none` (`無し`).
- Added sentences, in that body, the Git review's report and the final report: those `context --swap --base <branch or commit the work started from>` lists, whole, by source, the code's alone under a line `Nobody said this` (「言われていない文」), or `Added: none`; agreed only once the principal sees them, taken out when called wrong (Notebook's Swap).
- ICE fixes: give the advisory source and explanation, dependency and exact version change in the diff, and observed result (e.g. moved 14:00 to 15:00 on the same day) with the opening sentence's evidence. Include them in the pitch. Use verified records to report merge, version in use and protection separately (`patches.py --evidence`, see `--help`). Show harm, continued use and unknowns.
- `remote` — the word in the approved plan or the `/commit` argument that puts the push into the review; without it, no push but a pull request's (step 6).

## Example

The final report of `/realize` after the commit:

```
+++DDL_REPORT
Outcome: a search shows a list, or "No results" with a way back; 4f2c9e1.
Consequence: none; the branch is unpushed.
Review detail: added: none; S0, S1 retired; `npm test` passed. Nothing remains.
Choices: none
```

## Exceptions

| Situation | Behavior |
|---|---|
| A Binding Drift is found in Reflect | A decision in the STOP report, never a silent edit to the row |
| The Close scan finds no change (`/commit`) | The progress line (Formats), then the Git review |
| No Close row in Direction, or no Direction | `/realize` adds Close last in its plan; without Direction the work is one stage, then Close |
| Hold or revision at the Git review | Git review Exceptions (hold, revision) |
| "commit yourself" or a request to skip the review | The Git review still runs (Git review step 3) |
| A plan gate to see the Close changes first ("review first") | Run it (Approval) before preparing the Git review; it approves no Git |
| The pull request `changed after the decision` | The gate refuses the merge; pitch the new head, its page opened again |
| Compaction or a restart during Close | The entry's Interruption; prepare the Git review again |
| Validate fails | Rerun after each Close edit |
| The plan or the argument names `remote` | Step 6 |
| The change set is documentation only | Close runs unchanged |
| The assistant cannot reconstruct the approved scope or the pending state | Report the uncertainty and stop; claim no gate passed, retire no unfinished gate |
| Where the principal stops | Plan approval, design.md's human gates, a hole left, the Git review or pitch |

## Implementation

Step 6 uses the Git review implementation: [{Host}](../hosts#git-review). No adapter enforces steps 1–5; the gate covers only the pending-STOP denial (Approval), a mandate's calls (Run) and step 6's commit, push and pull request (Git review).
