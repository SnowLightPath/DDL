# Close

## Read when

Read on entry to the Close stage of `/realize`, before the Close scan of `/commit` and before a Rolling close (Turn); the command or the Turn supplies the change set, the approved plan or `remote` argument, and its Binding Drift and validation detections.

## Syntax

The last row of Direction (writer: Notebook):

```
| Close | reflect, docs, resonate, validate, <Git review or pull request> of the whole change set | <the final diff with a summary of the design.md and documentation changes> | <Git review or the pitch's decision> |
```

## Operands

| Command | Authority for steps 1–3 | Git review |
|---|---|---|
| `/realize` | The approved plan's Close stage authorizes steps 1–3 in the working tree | The user sees and approves the result there (hold: Exceptions) |
| `/commit` | No plan: the invocation authorizes steps 1–3 in the working tree (none: Exceptions) | The Git review shows the whole change set, the Close changes included, in one answer |
| Rolling close (Turn) | The Turn mandate: step 1 per closed Card, steps 2–3 while the human is away, step 4 as the Turn gate per Card and the Background gate while away (the Release gate only at release), as local commits | Only the push, queued for the Exit gate |

## Operation

Run Close after the last implementation stage's gates are marked passed, in this order (a Turn closes continuously instead: Rolling close, Turn):

1. **Reflect:** Compare the code with design.md, read whole in the original, not its outline, as `/reflect` does in COMPARE: add the Experience the code revealed; check every Binding Decision; retire what passed into the history (Notebook step 6); correct Scopes and Validation entries that no longer match the repository. Write design.md and the history as they will read after the commit. A Binding Drift stops here (the command's Binding detection) for the user to resolve; in a Turn it becomes a Choose Card (Turn).
2. **Docs:** Audit the documents the change set touches as `/docs` does and fix them: replace, do not only add, and keep budgeted documents within budget.
3. **Resonate:** Align every changed document with its language counterpart as `/resonate` does, with dated Changelog rows where kept.
4. **Validate:** Run the gate's `validate` after the Close edits (the entry's Saved output); a failure stops (the command's validation detection).
5. **Git review:** Stage the whole change set (implementation, design.md, its history, documents); with `commit` in the mandate, commit the set inside it (Run) and, only with `remote`, prepare the review for the push alone (without, ask nothing: the final report lists the commits, their messages and file counts, and the commit to undo them to); else prepare it for the commit and, only with `remote` (Formats), the push after it; show its report with a summary of the design.md and documentation changes; its question names the report file holding the full diff. One native submission records the set in one commit, sends it, or both; no command chain. A Close that also publishes an edition reviews its push (`project`, Git review) after the commit in the same review, builds the edition after the commit, then pushes.
   - `/realize`, and `/commit` with `remote`, end in a pull request when the notebook's `## GitHub` names a private repository `<R>` (without one, the review above): commit the set on the branch `card/<issue>-<slug>` of its Card (made Queued, Building while the work runs), push it and open the pull request (body: Formats) or, when its Draft opened one, give it that body and mark it ready (`gh pr ready`), inside a mandate with `commit` and `pr` (Run), else in one Git review; judge what reviewers left on its lines (the gate's `remarks <N>`) and pitch the build before the close ends, for the morning brief (Turn), its page opened as it is asked (Git review's implementation), the Card labeled Choose, the question naming which branch goes into which and how many files (Approval: `pr`). The lead carries out the decision, a Draft's proposal pitch alike: Merge, Building until it is in, the pitched head as is (`gh pr merge <N> --repo <R> --match-head-commit <head> --merge`); Go, Building, built on the same branch; Revise, one line from the human, Building, fixed on the same branch, pitched again; Pass, the pull request closed, the branch deleted; Hold, nothing, not asked again until the human says so. A proposal merged on GitHub before its answer leaves its notebook on main: its holder reopens the Card, still asks the Go and pitches the build from a new pull request on the same branch. Merge and Pass take the label off, the Card's last comment the version and the reason. After a Merge, fast-forward the default branch to fetched main; a publishing Close sends the edition and the personal environment's pin from there in one Git review. A branch an open pull request targets is deleted only after that pull request moves: on a Merge, retarget it (`gh pr edit <N> --repo <R> --base main`), bring main in and check it, its decision standing unless its changes or Experience sentences change (then a line, pitched again); on a Pass, rebuild it on main and pitch it again if it stands alone, else close it, its Card Queued, a line on the Card saying which; on a Revise, bring its new commits in, the decision kept as on a Merge.

## Formats

- The final report after the commit ends with `nothing remains`, or names each item left as `left: <item> — <reason>`; no next command.
- The progress line of a Close scan that found nothing (`/commit`): `Close scan: nothing to change`, in the user's language, no `+++DDL_REPORT`.
- Pull request body: its Card named (`Closes #<issue>`; another repository's `Closes <owner>/<repo>#<issue>`), so a merge closes it; each Experience sentence the work serves, realized or not with its evidence; a way to try it in 5 minutes; the Lead's call (the choices made without asking); a summary of the design changes, which ride the same branch. A proposal's body opens with a line saying its pitch answers it, not a merge.
- The Close row's Gate cell takes `passed <date>` only after the actual Git approval or a Merge; a Close that commits inside the mandate without a push has no gate.
- `remote` — the word in the approved plan or the `/commit` argument that puts the push into the review; without it, no push but `/realize`'s pull request (step 5).

## Example

The final report of `/realize` after the commit:

```
+++DDL_REPORT
Outcome: recorded 4f2c9e1 on feature/search-states: the three screen states,
the S0–S1 outcomes in design-history.md, the README section "States".
Consequence: none; the branch holds the reviewed set, unpushed.
Review detail: every Binding Decision honored; S0, S1 retired with their
plan lines; `npm test` passed; no detection fired. Nothing remains.
Choices: none
```

## Exceptions

| Situation | Behavior |
|---|---|
| A Binding Drift is found in Reflect | A decision in the STOP report, never a silent edit to the row |
| The Close scan finds no change (`/commit`) | The progress line (Formats); continue to the Git review |
| Direction has no Close row, or the project has no Direction | `/realize` adds Close last in its plan and records it in `Approved plan (<date>)`; without Direction the work is one stage, then Close |
| Hold or revision at the Git review (its candidate may already retire Close's own row and plan) | Git review Exceptions (hold, revision); the Close row's Gate cell stays unmarked (Formats) |
| "commit yourself" or a request to skip the review | The Git review still runs (Git review step 3) |
| A plan gate to see the Close changes first ("review first") | Run it through Approval when its evidence is ready, before preparing the Git review; it approves no Git |
| The pull request `changed after the decision` | The gate refuses the merge; pitch the new head, its page opened again |
| Compaction or a restart during Close | Reconstruct (the entry's Interruption); rebuild the invalid Git preparation |
| Validate fails | Step 4 stops; rerun after every further Close edit |
| The plan or the argument names `remote` | Step 5 |
| The change set is documentation only | Close runs unchanged |
| The assistant cannot reconstruct the approved scope or the pending state | Report the uncertainty and stop; claim no gate passed, retire no unfinished gate |
| After the commit | The final report (Formats); `/draft` alone still ends by naming `/realize` |
| Where the human stops | Plan approval, the human gates in design.md, the Git review or the pitch only. `/reflect`, `/docs` and `/resonate` stay standalone, applying then reporting; Close fixes their order and authority (Operands) inside `/realize` and `/commit` |

## Implementation

Step 5 uses the Git review implementation: [{Host}](hosts/{host}/git-review.md). No adapter enforces steps 1–4 or the Reflect edits' content; the gate covers only the pending-STOP denial (Approval), a mandate's calls (Run) and step 5's commit, push and pull request (Git review).
