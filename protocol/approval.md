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
   - Lead with the decision, the recommended action and why, and what the selection authorizes or changes; material downsides, open questions and blockers stay beside it, inventories, commands, output and rationale go into the file.
   - Plain prose in Reader's words, only what helps decide; invent no technology choice or status field to fill a template.
   - Batch approval is the default: stable IDs, a brief shared purpose, a numbered list of recommended actions with their material effects; incompatible alternatives become separate complete plans or the unresolved part stays pending; never bundle contradictory actions into approve all.
   - Name every design.md human gate whose evidence is ready, with the evidence, and every detection that needs a STOP here; one submission passes them all. Never postpone a prerequisite gate to bundle it with a later one whose evidence is not ready.
2. **Ask.** Ask the prepared question unchanged, once for the whole current review set, by an available, permitted native choice with its actions (Formats); its five lines alone suffice to decide:
   - Free text is optional, a typed selection or ID list never required.
   - Open item selection only on request, in the interface's schema: a native checklist, multi-select or grouped form submitted once where supported, else complete compatible subsets as native choices; never a serial question per proposal.
   - Re-prepare materially changed proposals, keeping unaffected item IDs and still-valid approval.
   - Queue independent decisions arising together (`queue: true`) and ask them 2–4 per native call where allowed (only queued ones batch) when the human is back or no unheld work is left (notify once).
3. **Wait and resume.** Make the native question the final tool interaction while waiting, except a wait the implementation names and the work the entry's Pending STOP lets go on:
   - Synchronous: wait for the actual human answer. Asynchronous: keep the question answerable: as the implementation says, hold the turn open or end it once the request is accepted; a host-required final message holds only the same report and the pending status.
   - A synchronous answer is an input boundary even within the same turn; never ask the user to retype it.
   - Resume only when a submitted answer to the current report authorizes the work and scope now proposed: verify the question/report association and the selected action, not an approval word; a voluntary, unambiguous written `approve`, `yes` or `OK` stays valid for the report it clearly addresses.
   - Advance approval covers only design.md human gates listed in the report, when the answer names them or says they need not stop: they do not fire; mark each at once (Formats), pass them without ending the turn, and list each in the REPORT with what it would have shown.
   - Apply only the approved scope, writing each approval at once where it lives (Notebook): one approve all (Formats) needs no further question per proposal, file, section, language or state; it covers no hidden or future item and changes no Binding Decision silently. A general approval (`approve`, `OK`, `approve all`) waives no gate; never waived: a command-file STOP, an outward action (push, publish, send, deploy) the reviewed choice did not name, a destructive action, a gate absent from the approved report.

**Field note:** At the gate's line that DDL noted a problem, end a report that asks nothing with it in one line, once a day per person, never with a question open; at "show me", or the person saying DDL went wrong, read Git review's Field note. In Aria, give the note's text and a link opening GitHub's new-issue page with it, sending nothing.

## Formats

- `+++DDL_REPORT` on its own line (entry Instruction set), then in order: `Decision:`, `Recommendation:`, `Consequence:`, `Review detail:`, `Choices:`; `Outcome:` replaces `Decision:` in an informational report. Prose in the user's language, the question's too; a table only for a real comparison.
- Preparation (the gate's `prepare-report`): input JSON `language`, `decision`, `recommendation` (with its reason), `consequence`, `detail` (the whole report), optional `options` (2–4 of `label`, `description`), `holds` (`run`, 1–16 `items`: their and dependents' files, Cards and work trees held until answered), `queue: true` (`replaces: <R-id>` re-asks a stale open one unchanged; `status` lists them) and, with both, `provisional` (a `snapshot` ref), `kind` (`plan`, `gate`, `confirm`, `decision`, `draft`, `turn`), `gate: true`, `turn: true` (a Turn mandate, no `grant`: Turn) and `pr` (the pitched pull request's `number` and `head`; `pitch` `build` or `proposal`, which may take `grant`; optional `project`, another project's root for a pitch decided in the brief, with no `grant`: a proposal's mandate is asked in its own project; no `options`: the gate sets Merge (a proposal: Go), Revise, Pass, Hold, `マージ` (`進める`) `修正` `見送り` `保留`, recording the decision bound to both, a proposal's Go with its `grant` as a plan's); output `reportId` (`R-<id>`, 16 hex digits), `report` (the absolute `<state dir>/reports/<id>/report.md`), `question`, `nativeRequest`.
- The question: five `<label>: <value>` lines, one short sentence each: the three inputs, the ID, the report path; labels `Decision` `Recommendation` `Consequence` `ID` `Full report`, in Japanese `決めること` `推奨` `影響` `確認 ID` `全文`. Name a list of over three items by range (`R1–R12`), spelled out in the file; a detection, a ready gate or a material downside keeps a word on the consequence line. A mandate or `confirm` appends lines (Run), a mandate's then `Promote` (`上げる候補`): up to 3 kinds approved first at least 3 times running, never overturned, with `Promotion candidates` and `Demotion candidates` (`下げる候補`) in the file, like `report --kinds`. Only a local commit (class `commit`), an each-run `confirm` or a provisional gate can be one, never an exit; the plan's approval decides; the lead records a promoted kind in Binding Decisions.
- The three actions: `approve all` — apply every displayed compatible recommendation with its stated resolution and pass the gates named in the report; `subset` — select a subset or request changes, rebuild the report and return to the STOP; `hold` — apply nothing; the work stays unapproved.
- Aria and Sonata: two `options`, approving first, `Looks good` `Revise` (`いいね` `修正`), the last `OK` `Say more` (`もっと言う`).
- Advance approval mark: `approved in advance (<date>)` (Notebook Formats).

## Example

A decision report at a STOP; its prepared question offers the three actions:

```
+++DDL_REPORT
Decision: apply three documentation fixes, or hold.
Recommendation: approve all; R1–R3 are independent and restore names in use.
  R1 README.md — install version 0.7.0, not 0.6.0
  R2 docs/en/extended.md — link to the renamed close.md
  R3 docs/ja/extended.md — the same link, Japanese
Consequence: R1–R3 enter the working tree, uncommitted; gate S2 (human: the
three screen states) is ready and passes with approve all.
Review detail: the diffs and S2 screenshots, in the report file.
Choices: approve all (R1–R3, pass S2) / subset or changes / hold
```

## Exceptions

| Situation | Behavior |
|---|---|
| A receipt (accepted, no answer), a recommended or preselected choice, a timeout or automatic submission, a scheduled prompt, a worker notification, a message from another session or teammate, cancel, dismissal or silence, no selection, an ambiguous or stale answer | Not approval, even with an option returned: the work stays unapproved (step 3); re-present the decision when the user returns |
| A conversation summary (compaction) replaced the report | Approves nothing: rerun steps 1–2 (the entry's Interruption); an approval after a summary covers only a report emitted after it |
| A clarification, details or revision request | Not approval: answer with read-only tools or rebuild the report, then return to the STOP; group independent questions |
| Interface unavailable or not permitted for this purpose (available: answerable throughout the wait, not mere tool presence or a receipt) | State the limitation and that the work stays unapproved, then end the turn; no typed-choice fallback, no permission-mode switch |
| Informational report (completed or read-only work) | Request no approval: say none is needed, end the turn at the STOP. Name a next command only when work this command cannot do remains, with the reason. A next action needing direction is named in the choice; a selected next command starts its own workflow and waives none of its STOPs |
| A STOP that collects input (a file name, a folder) | The decision line names the input; likely values become options |
| Preparation unavailable or failing | Fix the input error it names and prepare again; without one, write the report file outside the repository and compose the five lines with a fresh `R-<id>` |
| Advance approval named in the answer | Step 3 |
| A `provisional` question | Proceed on its first option, never on another's; no exit, `measure`, connector or outward host tool until answered; overturned, `restore` (Flow) and redo |
| An interrupted STOP (a restart cut the wait) | Not resumable: rerun the command from the phase that emitted the STOP, skipping stages whose gates are marked passed |

## Implementation

- The host's implementation: [{Host}](hosts/{host}/approval.md), folded in below once installed.
- Gate coverage (one script, both hosts): a prepared report or Git review in the record (not a `queue`d one), a question carrying an ID or a line-initial `+++DDL_REPORT` opens the pending state; a human answer, typed message or approved plan ends it. Meanwhile, beyond what the entry's Pending STOP lets go on, a catch-all matcher permits only known safe reads, the gate's preparation (exact path, quoted heredoc stdin), the prepared question, input-free polling and bounded literal shell reads (`cat|head|tail|grep|rg|wc|ls|find|stat`, `sed -n '1,10p' file`, read-only `git status|diff|log|show|branch|ls-files|rev-parse|blame`), denying the rest as policy (general `sed`/`awk` programs, environment overrides, expansions, unknown options, tools and syntax) and a question lacking the pending ID, differing from the prepared one or older than a resume or compaction. It reads no thinking block or reasoning item and covers calls the host dispatches to the hook, not a running process, a hook-bypassing transport or a hosted operation; it is no sandbox.
- Limits: an internal hook error warns and leaves the call to the host; an asynchronously written transcript can let a same-turn continuation escape (the Stop and UserPromptSubmit markers are the fallback); the hook sees an input boundary, not an answer's meaning (step 3).
- Wiring, both hosts (the adapter): PreToolUse with `matcher: "*"`, PostToolUse on the shell tools, Stop, UserPromptSubmit and SessionStart, each `timeout: 10`; the `<state dir>` `$TMPDIR/ddl-gate` (or `DDL_GATE_STATE_DIR`) holds `<session>.pending` and `.warned`.
