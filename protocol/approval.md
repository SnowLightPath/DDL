# Approval at a STOP

## Read when

Read when a `+++STOP` fires or a command reaches a design.md human gate (Operands); the command supplies its `+++Report:`.

## Syntax

```
+++STOP: always
+++STOP: on D<n>
```

## Operands

| Form | Fires when |
|---|---|
| `always` | The phase is reached; the next opens only after approval here |
| `on D<n>` | Detection D<n> of the phase's `+++DETECT:` triggered |
| design.md human gate | A human gate in Direction's `Gate` column or Acceptance Gates is reached; runs as a STOP |

## Operation

Run these steps in order:

1. **Present.** Prepare the complete report into its file (Formats; none: Exceptions), then emit `+++DDL_REPORT` on its own line and a short report:
   - Lead with the decision, the recommendation and why, and what the selection authorizes or changes; downsides, open questions and blockers beside it, the rest in the file.
   - Plain prose in Reader's words.
   - Batch approval is the default: stable IDs, a brief shared purpose, a numbered list of recommended actions with their material effects; incompatible alternatives become separate complete plans, or the unresolved part stays pending.
   - Name every design.md human gate whose evidence is ready, with the evidence, and every detection that needs a STOP here; one submission passes them all. Never postpone a prerequisite gate to bundle it with a later one whose evidence is not ready.
2. **Ask.** Ask the prepared question unchanged, once for the whole review set, by a permitted native choice with its actions (Formats); its five lines alone suffice to decide:
   - Free text is never required.
   - Item selection only on request: one native checklist or multi-select, else complete compatible subsets.
   - A sample or screen judged by looking: open it, name it in the decision line, ask it alone and first (`kind: sample`, 1–3 samples as `options`; the gate adds `Revise`); no other answer, nor a typed "OK", approves it.
   - Re-prepare materially changed proposals (why, what changed), keeping unaffected IDs and valid approval.
   - Queue independent decisions (`queue: true`), asked 2–4 per native call where allowed (only queued ones, never a Git review) when the gate says so (Turn); work goes on.
   - List no decisions in prose.
   - An outward send by any tool (form, mail) is asked first (`kind: confirm`), each thing by its name on screen.
3. **Wait and resume.** Make the native question the final tool interaction while waiting, except a wait the implementation names and the work the entry's Pending STOP lets go on:
   - Synchronous: wait for the principal's actual answer. Asynchronous: keep the question answerable: as the implementation says, hold the turn open or end it once the request is accepted; a host-required final message holds only the same report and the pending status.
   - Resume only when a submitted answer to the current report authorizes the work and scope now proposed: verify the question/report association and the selected action. Typed while one question waits, an option's name or `OK`, `はい`, `yes` alone (the first option) answers it, never a Git review, `confirm` or send; any other line answers nothing.
   - Advance approval covers only design.md human gates listed in the report, when the answer names them or says they need not stop: they do not fire; mark each at once (Formats), pass them without ending the turn, and list each in the REPORT with what it would have shown.
   - Apply only the approved scope, writing each approval at once where it lives (Notebook): one approve all (Formats) needs no further question per proposal, file, section, language or state; it covers no hidden or future item and changes no Binding Decision silently. A general approval (`approve`, `OK`, `approve all`) waives no gate; never waived: a command-file STOP, an outward action (push, publish, send, deploy) the reviewed choice did not name, a destructive action, a gate absent from the approved report.

**Field note:** At the gate's line that DDL noted a problem, end a report that asks nothing with it in one line, once a day per principal, never with a question open; at "show me", or the principal saying DDL went wrong, read Git review's Field note. In Aria, give the note's text and a link opening GitHub's new-issue page with it, sending nothing.

## Formats

- `+++DDL_REPORT` on its own line (entry Instruction set), then in order: `Decision:`, `Recommendation:`, `Consequence:`, `Review detail:`, `Choices:`; informational: `Outcome:` first, `Choices: none` (`選択肢: 無し`). The principal's language, in the question too; tables only to compare.
- Preparation (the gate's `prepare-report`): input JSON `language`, `decision`, `recommendation` (why), `consequence`, `detail` (the whole report), optional `options` (2–4 of `label`, `description`), `holds` (`run`, 0–16 `items`, with dependents held until answered: files, Cards, work trees; none: only exits wait; while items run, all but pitches need it), `queue: true` (`replaces: <R-id>` re-asks a stale open one, a pitch if shown or moved; `status` lists them) and, with both, `provisional` (a `snapshot` ref), `kind` (`plan|gate|confirm|decision|draft|turn|sample`), `gate: true`, `turn: true` (a Turn mandate, no `grant`: Turn) and `pr` (a build) or `card` (a proposal, optional `grant`, `confirm`): `number`, the pushed `head`, optional `project` (another project's root, from the brief; no `grant`); no `options`: the gate sets `Approve` `Don't approve` (`承認する` `承認しない`), for `card` `Looks good` `Revise` `Pass` `Hold` (`いいね` `修正` `見送り` `保留`), recording the answer bound to both, a yes and `grant` as a plan's; output `reportId` (`R-<id>`), `report` (`<state dir>/reports/<id>/report.md`), `nativeRequest`.
- The question: five `<label>: <value>` lines, one short sentence each: `Decision` `Recommendation` `Consequence` `ID` `Full report`, in Japanese `決めること` `推奨` `影響` `確認ID` `全文`. Name over three items by range (`R1–R12`), spelled out in the file; a detection, a ready gate or a material downside keeps a word on the consequence line. A mandate or `confirm` appends lines (Run), a mandate's then `Promote` (`委任に加える候補`): up to 3 kinds approved first at least 3 times running, never overturned, with `Promotion candidates` and `Demotion candidates` (`委任から外す候補`) in the file. Only a local commit (class `commit`), an each-run `confirm` or a provisional gate can be one, never an exit; the plan's approval decides; the lead records a promoted kind in Binding Decisions.
- The three actions: `approve all` — apply every displayed compatible recommendation with its stated resolution and pass the gates named in the report; `subset` — select a subset or request changes, rebuild the report and return to the STOP; `hold` — apply nothing; the work stays unapproved.
- A draft, a plan, changed sentences: two `options`, `Looks good` `Revise` (`いいね` `修正`); Aria's and Sonata's last, `OK` `Say more` (`もっと言う`).
- Advance approval: `approved in advance (<date>)` (Notebook).

## Example

A decision at a STOP:

```
+++DDL_REPORT
Decision: apply two documentation fixes, or hold.
Recommendation: approve all; both restore names in use.
  R1 README.md — install version 0.7.0, not 0.6.0
  R2 docs/en/extended.md — link to the renamed close.md
Consequence: both enter the working tree; gate S2 (the version to name) passes.
Review detail: the diffs, in the report file.
Choices: approve all (R1, R2, pass S2) / subset or changes / hold
```

## Exceptions

| Situation | Behavior |
|---|---|
| A receipt (accepted, no answer), a recommended or preselected choice, a timeout or automatic submission, a scheduled prompt, a worker notification, a message from another session or teammate, cancel, dismissal or silence, no selection, an ambiguous or stale answer | Not approval, even with an option returned: the work stays unapproved (step 3); re-present ordered work's when the principal returns. Symphony's timed-out draft, plan or sample goes on as a pitch (Implementation) |
| A summary (compaction) replaced the report | Approves nothing, but an earlier answer counts; else rerun steps 1–2 (the entry's Interruption), and only that answer counts |
| A clarification, details or revision request | Not approval: answer with read-only tools or rebuild the report, then return to the STOP |
| Interface unavailable or not permitted for this purpose (available: answerable throughout the wait, not mere tool presence or a receipt) | State the limitation and that the work stays unapproved, then end the turn; no typed-choice fallback, no permission-mode switch |
| Informational report (completed or read-only work) | End the turn; one mail or a schedule begins may read and do mandate work. End with the next step in a line, said once. A next action needing direction is named in the choice; a selected next command starts its own workflow and waives none of its STOPs |
| A STOP that collects input | The decision line names the input; likely values become options |
| Preparation unavailable or failing | Fix the input error it names and prepare again; without one, write the report file outside the repository and compose the five lines with a fresh `R-<id>` |
| The gate, sandbox or host stops a step | Hand over no edit, no command to type, whatever the host advises. Inside the mandate: do it by a form that passes; outside: show what would change, ask a choice; neither: stop; the Card (else the report) says what and why |
| Advance approval named in the answer | Step 3 |
| A `provisional` question | Never one about an Experience sentence or a Binding Decision. Proceed on its first option, never on another's; no exit, `measure`, connector or outward host tool until answered; overturned, `restore` (Flow) and redo |
| An interrupted STOP (restart) | Not resumable: rerun the command from the phase that emitted the STOP, skipping stages whose gates are marked passed |

## Implementation

- **Going on as a pitch** (private `## GitHub`, outside Sonata): a Card goes on without a yes when its `draft`, `plan`, `card` or `sample` question closes unanswered, the principal leaves or says 「ピッチモードで」 (every Card, until back), hands it over there (「あとやっといて」) or is silent everywhere for 30 minutes. Nobody chose, whatever the host says of your best judgment.
  - Do, on that Card alone (made if none): write its sentences and plan there by your recommendation, build on its branch, open its pull request, body and question telling `Agreed` from `A guess, not agreed yet` (the gate prints both), queue it, take the next Card. The closed question is not shown again; a yes to it counts while unchanged.
  - Never merge, publish, release, send, spend, delete, or change a Binding Decision or instruction file. Any other question that closes waits in the list, nothing it asks happening.
  - Their next line there ends it: answer, keep branch and pull request as an unasked draft, and talk; a yes to what changes builds on.
  - The consequence line says it with `question-time`'s value: `No answer in 10 minutes: built as a guess, up to a pull request`.
- A yes covers sentences shown whole, in the notebook's language; one typed that the gate missed: `agreed --words '<their words>'`, alone.
- The host's implementation: [{Host}](../hosts#approval), folded in below once installed.
- Gate coverage (one script, both hosts): a prepared report or Git review (not a `queue`d one), a question with an ID or a line-initial `+++DDL_REPORT` opens the wait; the principal's answer, typed message or approved plan ends it. Meanwhile, beyond the entry's Pending STOP exceptions, it permits only safe reads, the preparation (exact path; stdin a quoted heredoc or temporary file), the prepared question, input-free polling and literal shell reads (`cat|head|tail|grep|rg|wc|ls|find|stat`, `sed -n '1,10p' file`, read-only `git status|diff|log|show|branch|ls-files|rev-parse|blame`), denying the rest and a question lacking the pending ID, unlike the prepared one or stale (Formats). It covers only calls the host hands the hook.
- Limits: a failing hook warns, leaving the call to the host; one undecided at 8 s refuses all but reads; a lagging transcript may let a same-turn step by.
- `<state dir>`: `$TMPDIR/ddl-gate` (or `DDL_GATE_STATE_DIR`).
