# Turn

## Read when

Read when the notebook has `## Turn` and the human speaks a finding outside a command, gives a Verdict or asks to send, and before a Rolling close.

## Syntax

The notebook's `## Turn` (Notebook): English keys once each, Background gate, Release gate, Labels (else role names) and Rulings optional; Delivery and Rollback one backquoted command each; Grant 1–7 days. Pull requests use the notebook's `## GitHub` (Notebook): one not private, or a `Pull requests` key here, refuses the grant.

```
## Turn

- Card: GitHub issues, <owner>/<repo>
- Field record: <path> (<n> days)
- Delivery: `<command>`
- Rollback: `<command>`
- Turn gate: V<n>, … (<n> minutes)
- Background gate: V<n>, … (<n> minutes)
- Release gate: V<n>, …
- Labels: Try=<name>, Field=<name>, Choose=<name>, Away=<name>
- Sentinels: <path>/
- Rulings: <path>/
- Grant: <path globs>; <n> days
```

The gate refuses to prepare the grant (exit 2) for a missing key, an exit word in Delivery or Rollback, a Card repository not confirmed private or a gate ID absent from Validation.

## Operands

| Operand | Belongs to | Values |
|---|---|---|
| Card | contract | A GitHub issue in a private repository: a symptom, a Run item |
| Field record | contract | What real use leaves, for the days given; the lead's alone |
| Turn gate, Background gate, Release gate | contract | Checks before each Delivery in its minutes (default 3), after it, once per release (never rerun on a passed version) |
| Label | Card | One, the human's next move, no kind (bug): Try (said again: try the fix, in the human's slots), Field (the next Field record counts), Choose (choose before building), Away (fixed while away); none: the lead's |
| Card comment | Card | Per version: version, change (a line), Watch points (≤ 3, five minutes), Lead's call; the Verdict |
| Pull request | Card | One per Card, from its branch `card/<issue>-<slug>`, sized to try and answer in 5 minutes: the lead splits a bigger proposal, the split on the original Card; small fixes leaving the notebook unchanged share one version and one pull request. Body: its Card comment, Impact review findings, tokens used |

## Operation

A Turn answers findings with one small version, solved unless said again; no command starts it. One conversation leads it (Run step 2) and alone operates Cards.

1. **Open:** At a finding with no active Turn grant, prepare one from the contract (Formats), ask once and, approved, start the Turn's Run (Run); its scope is not asked again before expiry. Only this, the Exit gate, presentations, Choose and said-again Cards ask the human, in the human's slots: ≤ 3 a day, pushes aside, fewer while asks go unanswered.
2. **Take:** Within minutes, a Card per symptom said (chat, voice, comment; many, unsorted): the human's words verbatim, evidence with made-up names and numbers, no Field record body or names. Take open Cards unasked: what was just said, then defects, then small features.
3. **Fix:** Record, not reproduce: a failing test from the Field record, then the fix. Cards are the units of Parallel work. A Turn lasts 10–20 minutes, its longest Card's; a Card not fitting moves to the next Turn at once, reason and estimate on it.
   - Lead's call: decide build, tests, wording (Reader's words) and edge cases by the recommendation, a line on the Card, alternatives too where experiences diverge; a human "no" reverts it next Turn.
   - Choose: stop before building only to change a Binding Decision or an existing Experience sentence, or for the irreversible: label it Choose, queue its question holding that Card alone (Approval).
4. **Deliver:** Pass the Turn gate in its minutes, fixing first: never deliver a version known broken. Each version, numbered `x.y.z`, is one local commit; at the human's "back", Rollback restores the one before in seconds. During real use, no Delivery or change: read the Field record only. A failed Background gate is told in a line, the next Turn's first Card. Tell a version in a line.
   - Impact review, Delivery not waiting: a read-only verifier (Parallel work step 3) of the last delivered version's commit to this one's, findings on Cards. Fix only ordinary-use ones, a failing test confirming each first; rare ones, data loss too, stay Field Cards until the Field record shows them, then count as the human's, a Ruling first. Each fix enters a version only past its own Impact review.
5. **Solved:** Past the Turn gate and its Impact review, a version's Cards close unasked; silence answers for now. Said again, the same Card reopens (`again`), a Sentinel catching it first, label Try. A Verdict, when something bothers: OK closes, NG takes a word. At each Turn's start and Card close, write on the Card from the newest Field record, counted as the diagnosis was, whether the symptom returned and what newly broke. The maker never declares a fix: the human and the Field record decide the Essential, Sentinels the Mechanical; no Essential finding is dismissed as intended or rare. Two NGs or recurrences in a row on a Card: stop reworking, go back to its Experience sentence, ask in one line (Choose). A Reversal, two Impact reviews in a row pointing at one place in opposite directions: stop, write its Ruling (a table under Rulings, a failing test per cell; no Rulings key: recommend one), fix once.
   - A threshold, a value whose either side breaks something: both directions on one Field Card; the Ruling names the way it may err, where the person loses less, tests only the protected cells (others: no regression) and precedes the ordinary-use triage. Fixes act only on protected cases, never moving the threshold; a tolerated error in the Field record or the human's words gets a cue; a new protected side: Choose.
   - With `## GitHub`, the lead merges a pull request that changes no notebook file once its Turn gate and Impact review pass (the gate needs that head's `turn review` with no ordinary-use finding left after triage), closes its Cards unasked and tells it in a summary line. One that changes the notebook is a presentation; its answer (Merge / Fix / Delete / Wait), carried out by the lead as Close step 5 does, is also its Cards' Verdict. A merge the person makes on GitHub stands: the lead brings main in (Formats).
6. **Rolling close:** Per closed Card, in the background: a Sentinel per fixed finding (a plain test under Sentinels in the Field record's shape, made-up words; every Turn gate runs it), reflect (Close step 1; a choice that changed the experience with the human's words), a local commit. While the human is away: docs, resonate, the whole Background gate, Card upkeep, local commits told in the summary. A reflect that would change or remove an Experience sentence or touch a Binding Decision becomes a Choose Card.
7. **Exit gate:** Only push, publish, deploy and Release wait, enforced or not, each for a content-bound confirmation no grant covers: pushes in a queued Git review (Git review Formats) naming the commits, each Card closed, reopened or waiting and the notebook and document changes, the rest in their own (Flow's `confirm`, else the host's). Never interrupting, ask at "send" or in one summary at a break with the human there (a return, the morning): a line each of Cards closed unasked and in progress, then the queued questions the slots allow, said-again Cards first, then the most held, at most one Choose last; the rest stay queued. Waiting holds only the send. A finding instead of an answer becomes a Card first and requeues the question; the answer must still be the latest human input.
   - With `## GitHub`, Card branches, pull requests and merges pass no Exit gate; it is the send alone: publish, deploy, Release and a push to main, which stays a Git review.
8. **Count:** The ledger keeps what a Turn's Run reports (Formats).

## Formats

- Turn grant: preparation `turn: true` (Approval Formats); from the contract the gate builds Grant's paths, classes `build`, `test`, `check`, `snapshot`, `commit`, `card`, `deliver`, `rollback`, days × 1440 minutes, 3 fix attempts. The lead may edit a notebook file Grant names, never `## Turn`.
- Classes (Run Formats): `card`: `gh issue create|comment|edit|close|reopen|view|list`, `gh label create|edit|list`, with `--repo <the contract's>`, a body by `--body-file <root path>` or `--body`, no `GH_REPO`, `GH_HOST` or `gh api`, the lead's own conversation only; `deliver`, `rollback`: the contract's command, whitespace collapsed. Other `gh` stays an exit.
- `pr`, with a private `## GitHub` repository `<R>`: pushing (scanned: Git review) or deleting `card/<issue>-<slug>` on its remote, `gh pr create|edit|close|view|list --repo <R>`, the merge (Solved), bringing main in (`git fetch`, `merge --ff-only` on main, `merge --no-edit` of main on a Card branch; with a commit or merge hook, the host asks), the lead's alone; a presentation closed or its branch deleted only after its Delete; `gh api` refused; while an Exit gate waits, `gh pr` goes on, a push waits.
- Run: `run-start` with `"turn": true` (Run Formats); the gate's `turn <N-id>` verbs write events: `card <item> --ref <issue> [--files <glob>…] [--after <item>…]` (a `write` item), `begin <item>…`, `version <x.y.z> <item>…`, `verdict <item> ok|ng|wait`, `again <item>` (ready again), `review <x.y.z>`, `finding <x.y.z> <F-id> true|false …`; a Rollback is an allowed `rollback` call.
- Triage by `finding`: `true` if it holds, `--fixed <x.y.z>` (its fix's version) or `--kept <item>` (its Card), `--rare` if rare, `--reverses <x.y.z>:<F-id>` if it would undo the previous review's true, fixed finding (a Reversal); `false` if not or on the side a Ruling lets err, never a Reversal.
- Report lines after `Records`; calls stopped: the Run's calls denied while an Exit gate waited:

  ```
  Turns 13 · versions 14 · said→version median 24 min · version→closed median 40 min
  Cards opened 19, closed 14 (median 2.4 h, unasked 11) · said again 2 (14%) · NG 3 · Rollback 0
  Asked the human 7 (most in 24 h 3, answered 6) · Exit gate 6 (wait median 20 s, longest 13 min) · calls stopped by waiting 0
  Impact reviews 6 · findings 14 (true 9, fixed 4, kept 5) · regressions per fix 1.0 · Reversal 0
  ```

## Example

A finding said again (made up):

```
human  The practice answers in English.
lead   version 1.4.21 (#41)
#41    1.4.21 · Japanese practice answers in Japanese
       Watch points: one practice round aloud
       Lead's call: the Now line stays English
lead   #41 closed unasked
human  It answered in English again.
lead   #41 reopened, said again 1
```

## Exceptions

| Situation | Behavior |
|---|---|
| No `## Turn` | No Turn: Stages; suggest a contract by `/draft` in a line |
| A use left no Field record | Say so; the human's words and screenshots alone decide |
| A non-local Delivery (deploy, publish) | An Exit gate: a granted one ends locally, Rollback undoing it |
| Away run (a Card pointed at, or Away) | Fixed alike past the Background gate, back as one version with Card comments, or a pull request per Card |
| A night, with `## GitHub` | The person decides and labels Away before sleep; the lead schedules its session, keeps the machine awake while Away Cards remain (host), asks nothing and, when they run out, takes open Cards, defects first; one morning summary (Exit gate) |
| The grant expired, or a path outside it | No new Card; ask once to renew; widening is an exit (Run) |
| A commit hook | Commits are asked (Run Formats): versions stay snapshots; at a break one ordinary, unqueued Git review records and sends them |
| Cards unreachable | Say so, go on in chat, copy onto Cards later |
| OK in a Card comment | A Verdict; approves no Exit gate |
| Direction work, or a Stage's Run open | A `/realize` Stage, beyond Turn rules; with a contract, versions by Delivery, findings as Cards: an open item's at its boundary (Run step 3), others a later Turn's |
| Too large for a Turn (a new scene or mode) | Say so; a `/draft` Stage the Card points to |
| Not a DDL project | Nothing happens |

## Implementation

The host's implementation, [{Host}](hosts/{host}/turn.md), is folded in below once installed. The gate records the Turn grant, allows `card`, `pr`, `deliver` and `rollback` to the lead alone, opens no pending state for a queued Exit gate and counts; the rest are instructions.
