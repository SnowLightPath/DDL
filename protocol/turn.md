# Turn

## Read when

Read when the notebook has `## Turn` and the human speaks a finding outside a command, gives a Verdict or asks to send, and before a Rolling close.

## Syntax

The notebook's `## Turn` (Notebook): English keys once each, Background gate, Release gate, Labels (else role names) and Rulings optional; Delivery and Rollback one backquoted command each; Grant 1–7 days.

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
| Label | Card | One, the human's next move, no kind (bug): Try (try, give a Verdict), Field (nothing; the next Field record counts), Choose (choose before building), Away (fixed while away); none: the lead's |
| Card comment | Card | Per version: version, change (a line), Watch points (≤ 3, five minutes), Lead's call; the Verdict |

## Operation

A Turn answers findings with one small version and a one-word Verdict; no command starts it. One conversation leads it (Run step 2) and alone operates Cards.

1. **Open:** At a finding with no active Turn grant, prepare one from the contract (Formats), ask once and, approved, start the Turn's Run (Run); its scope is not asked again before expiry. Only this, the Exit gate and Choose ask the human.
2. **Take:** Within minutes, a Card per symptom said (chat, voice, comment; many, unsorted): the human's words verbatim, evidence with made-up names and numbers, no Field record body or names. Take open Cards unasked: what was just said, then defects, then small features.
3. **Fix:** Record, not reproduce: a failing test from the Field record, then the fix. Cards are the units of Parallel work. A Turn lasts 10–20 minutes, its longest Card's; a Card not fitting moves to the next Turn at once, reason and estimate on it.
   - Lead's call: decide build, tests, wording (Reader's words) and edge cases by the recommendation, a line on the Card; a human "no" reverts it next Turn. Where experiences diverge, ship the recommendation, alternatives on the Card.
   - Choose: stop before building only to change a Binding Decision or an existing Experience sentence, or for the irreversible: label it Choose, queue its question holding that Card alone (Approval); the rest go on.
4. **Deliver:** Pass the Turn gate in its minutes, fixing first: never deliver a version known broken. Each version, numbered `x.y.z`, is one local commit; at the human's "back", Rollback restores the one before in seconds. During real use, no Delivery or change: read the Field record only. A failed Background gate is told in a line, the next Turn's first Card. Tell a version in a line.
   - Impact review, Delivery not waiting: a read-only verifier (Parallel work step 3) of the last delivered version's commit to this one's, findings on Cards. Fix only ordinary-use ones, a failing test confirming each first; rare ones, data loss too, stay Field Cards until the Field record shows them, then count as the human's, a Ruling first. Each fix enters a version only past its own Impact review.
5. **Verdict:** OK closes the Card; NG takes a word. At each Turn's start and Verdict, write on the Card from the newest Field record, counted as the diagnosis was, whether the symptom returned and what newly broke. The maker never declares a fix: Verdict and Field record decide the Essential, Sentinels the Mechanical; no Essential finding is dismissed as intended or rare. Two NGs in a row on a Card: stop reworking, go back to its Experience sentence, ask in one line (Choose). A Reversal, two Impact reviews in a row pointing at one place in opposite directions: stop, write its Ruling (a table under Rulings, a failing test per cell; no Rulings key: recommend one), fix once.
   - A threshold, a value whose either side breaks something: both directions on one Field Card; the Ruling names the way it may err, where the person loses less, tests only the protected cells (others: no regression) and precedes the ordinary-use triage. Fixes act only on protected cases, never moving the threshold; a tolerated error in the Field record or the human's words gets a cue; a new protected side: Choose.
6. **Rolling close:** Per closed Card, in the background: a Sentinel per fixed finding (a plain test under Sentinels in the Field record's shape, made-up words; every Turn gate runs it), reflect (Close step 1; a choice that changed the experience with the human's words), a local commit. While the human is away: docs, resonate, the whole Background gate, Card upkeep, local commits told in a line on return. A reflect that would change or remove an Experience sentence or touch a Binding Decision becomes a Choose Card.
7. **Exit gate:** Only push, publish, deploy and Release wait, each for a content-bound confirmation no grant covers: pushes in a queued Git review (Git review Formats) naming the commits, each Card's Verdict (OK, waiting, NG) and the notebook and document changes, the rest in their own (Flow's `confirm`, else the host's); ask once at a break with the human there (after a Verdict, at "send"). Waiting holds only the send. A finding instead of an answer becomes a Card first and requeues the question; the answer must still be the latest human input.
8. **Count:** The ledger keeps what a Turn's Run reports (Formats).

## Formats

- Turn grant: preparation `turn: true` (Approval Formats); from the contract the gate builds Grant's paths, classes `build`, `test`, `check`, `snapshot`, `commit`, `card`, `deliver`, `rollback`, days × 1440 minutes, 3 fix attempts. The lead may edit a notebook file Grant names, never `## Turn`.
- Classes (Run Formats): `card`: `gh issue create|comment|edit|close|reopen|view|list`, `gh label create|edit|list`, with `--repo <the contract's>`, a body by `--body-file <root path>` or `--body`, no `GH_REPO`, `GH_HOST` or `gh api`, the lead's own conversation only; `deliver`, `rollback`: the contract's command, whitespace collapsed. Other `gh` stays an exit.
- Run: `run-start` with `"turn": true` (Run Formats); the gate's `turn <N-id>` verbs write events: `card <item> --ref <issue> [--files <glob>…] [--after <item>…]` (a `write` item), `begin <item>…`, `version <x.y.z> <item>…`, `verdict <item> ok|ng|wait`, `review <x.y.z>`, `finding <x.y.z> <F-id> true|false …`; a Rollback is an allowed `rollback` call.
- Report lines after `Records`; calls stopped: the Run's calls denied while an Exit gate waited:

  ```
  Turns 13 · versions 14 · said→version median 24 min · version→Verdict median 5 min
  Cards opened 19, closed 14 (median 2.4 h) · NG 3 · Rollback 0
  Exit gate 6 (wait median 20 s, longest 13 min) · calls stopped by waiting 0
  Impact reviews 6 · findings 14 (true 9, fixed 4, kept 5) · regressions per fix 1.0 · Reversal 0
  ```

## Example

A finding to a Verdict (made up):

```
human  The practice answers in English.
lead   version 1.4.21 (#41)
#41    1.4.21 · Japanese practice answers in Japanese
       Watch points: one practice round aloud
       Lead's call: the Now line stays English
human  #41 OK
```

## Exceptions

| Situation | Behavior |
|---|---|
| No `## Turn` | No Turn: Stages; suggest a contract by `/draft` in a line |
| A use left no Field record | Say so; use the human's words and screenshots; the Verdict alone decides |
| A non-local Delivery (deploy, publish) | An Exit gate: a granted one ends locally, Rollback undoing it |
| The human is away | Questions stay queued; go on with in-grant Cards; with none left, notify once and wait; ask on return |
| Away run (a Card pointed at, or Away) | Fixed alike past the Background gate, back as one version with Card comments |
| The grant expired, or a path outside it | No new Card; ask once to renew; widening is an exit (Run) |
| A commit hook | Commits are asked (Run Formats): versions stay snapshots; at a break one ordinary, unqueued Git review records and sends them |
| Cards unreachable | Say so, go on in chat, copy onto Cards later |
| A conversation outside the Run, the other host's too | The grant does not apply (Run) |
| OK in a Card comment | Closes the Card; approves no Exit gate |
| Direction work, or a Stage's Run open | A `/realize` Stage, beyond Turn rules; with a contract, versions by Delivery, findings as Cards: an open item's at its boundary (Run step 3), others a later Turn's |
| Too large for a Turn (a new scene or mode) | Say so; a `/draft` Stage the Card points to |
| No mechanism, or disabled | The rules bind as instructions; the Exit gate always holds |
| Not a DDL project | Nothing happens |

## Implementation

The host's implementation, [{Host}](hosts/{host}/turn.md), is folded in below once installed. The gate records the Turn grant, allows `card`, `deliver` and `rollback` to the lead alone, opens no pending state for a queued Exit gate and counts; the rest are instructions.
