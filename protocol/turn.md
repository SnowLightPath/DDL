# Turn

## Read when

Read when the notebook has `## Turn` and the human speaks a finding outside a command, gives a Verdict or asks to release or watch, and before a Rolling close or any conversation's morning brief.

## Syntax

The notebook's `## Turn` (Notebook): English keys once each, Background gate, Release gate, Release, Labels (else role names), Rulings and Watch optional; Delivery, Rollback and Watch one backquoted command each; Mandate (or `Grant`) 1–7 days. Pull requests use the notebook's `## GitHub` (Notebook): one not private, or a `Pull requests` key here, refuses the mandate.

```
## Turn

- Card: GitHub issues, <owner>/<repo>
- Field record: <path> (<n> days)
- Delivery: `<command>`
- Rollback: `<command>`
- Turn gate: V<n>, … (<n> minutes)
- Background gate: V<n>, … (<n> minutes)
- Release gate: V<n>, …
- Release: <tag form>; <publish steps>
- Labels: Queued=<name>, Building=<name>, Try=<name>, Choose=<name>, Field=<name>, Away=<name>
- Sentinels: <path>/
- Rulings: <path>/
- Mandate: <path globs>; <n> days
- Watch: `<command>`
```

The gate refuses to prepare the mandate (exit 2) for a missing key, an exit word in Delivery or Rollback, a Card repository not confirmed private or a gate ID absent from Validation.

## Operands

| Operand | Belongs to | Values |
|---|---|---|
| Card | contract | A GitHub issue in a private repository: a symptom, a Run item; labeled Queued when made (a Turn, a Stage) or, one the human opens on GitHub, at the lead's next look: body kept, what becomes visible and the close condition commented |
| Field record | contract | What real use leaves, for the days given; the lead's and Watch's alone |
| Turn gate, Background gate, Release gate | contract | Checks before each Delivery in its minutes (default 3), after it, once per release (never rerun on a passed version) |
| Label | Card | Exactly one per open Card, its state and who moves next, no kind (bug): Queued (said, untouched: the lead's), Building (the lead making it), Try (the human tries and decides: a pitch, or a fix said again), Choose (choose before building), Field (watched in the Field record), Away (fixed while away). A close takes it off; one the human moved stands; a role label missing on GitHub is made first, described in the human's words |
| Card comment | Card | Per version: version, change (a line), Watch points (≤ 3, five minutes), Lead's call; the Verdict; at a close, last: version and reason (merged, closed unasked, Pass) |
| Pull request | Card | One per Card, from its branch `card/<issue>-<slug>`, sized to try and decide in 5 minutes: the lead splits a bigger proposal, the split on the original Card; small fixes leaving the notebook unchanged share one version, pull request and pitch. Body: `Closes #<issue>` per Card, its Card comment, Impact review findings, tokens used |

## Operation

A Turn answers findings with one small version, solved unless said again; no command starts it. A project has one Turn, led by one conversation (Run step 2), and one Watch: a second does not open, names the open one and queues what it was told as a Card. A conversation starts by pulling main in and saying the gate's `conversations` lines (the live conversations, their Cards, the proposals in flight); with `## GitHub` it works in its own work tree and branch, removed when its Card closes, and main changes only by a pull request merge. A Card's holder, one conversation, says so on it: `Owner: <kind> · <Host> "<name>"` (`持ち主: <kind> · <host>「<name>」`); others read it and add lines, the holder alone relabels it, holds its branch and pull request and closes it. Idle 30 minutes, it passes to the conversation the human tells to go on, which says so; a stopped one's work goes on by `/draft #<n>`, `/realize #<n>` or the next Turn.

1. **Open:** At a finding with no active Turn mandate, prepare one from the contract (Formats), ask once and, approved, start the Turn's Run (Run); its scope is not asked again before expiry. Only this, the Exit gate, pitches, Choose and said-again Cards ask the human (Morning brief).
   - At each break (a command's end, the human's return), fix label drift (an open Card with no label or two, or open with its pull request merged and not reopened since) in a line; with open Cards and no active Turn mandate, say their counts in a line and ask once; Wait: not again that day.
2. **Take:** Within minutes, a Card per symptom said (chat, voice, comment; many, unsorted): the human's words verbatim, evidence with made-up names and numbers, no Field record body or names. Take open Cards unasked, Queued to Building: what was just said, then defects, then small features.
   - Waiting pitches stop no lead (a Turn, a night, a Stage building a Go): it takes a Queued Card no one holds, writing the holder line and `Builds: <what>` (`作るもの:`), no question; past 6 pull requests waiting, stacked ones too, it takes none. With `## GitHub` (else only as a Run's items), Cards sharing no file or scope go side by side, each branched from main; one sharing a file with another or needing a waiting pull request's change stacks on it: cut from its branch, targeting it, 2 levels at most (beyond: wait, or an independent Card), reviewed from where it left that branch. Which Card, side by side or stacked, is Lead's call, the other way a line on the Card; much stacked work lost to a Pass: stack one level only.
3. **Fix:** Record, not reproduce: a failing test from the Field record, then the fix. Cards are the units of Parallel work. A Turn lasts 10–20 minutes, its longest Card's; a Card not fitting moves to the next Turn at once, reason and estimate on it.
   - Lead's call: decide build, tests, wording (Reader's words) and edge cases by the recommendation, a line on the Card, alternatives too where experiences diverge; a human "no" reverts it next Turn.
   - Choose: stop before building only to change a Binding Decision or an existing Experience sentence, or for the irreversible: label it Choose, queue its question holding that Card alone (Approval).
4. **Deliver:** Pass the Turn gate in its minutes, fixing first: never deliver a version known broken. Each version, numbered `x.y.z`, is one local commit; at the human's "back", Rollback restores the one before in seconds. During real use, no Delivery or change: read the Field record only. A failed Background gate is told in a line, the next Turn's first Card. Tell a version in a line.
   - Impact review, Delivery not waiting: a read-only verifier (Parallel work step 3) of the last delivered version, or main, to this one, findings on Cards. Fix only ordinary-use ones, a failing test confirming each first; rare ones, data loss too, stay Field Cards until the Field record shows them, then count as the human's, a Ruling first. Each fix enters a version only past its own Impact review.
5. **Solved:** Past the Turn gate and its Impact review, a version's Cards close unasked; silence answers for now. Said again, the same Card reopens (`again`), a Sentinel catching it first, label Try. A Verdict, when something bothers: OK closes, NG takes a word. At each Turn's start and Card close, write on the Card from the newest Field record, counted as the diagnosis was, whether the symptom returned and what newly broke. The maker never declares a fix: the human and the Field record decide the Essential, Sentinels the Mechanical; no Essential finding is dismissed as intended or rare. Two NGs or recurrences in a row on a Card: stop reworking, go back to its Experience sentence, ask in one line (Choose). A Reversal, two Impact reviews in a row pointing at one place in opposite directions: stop, write its Ruling (a table under Rulings, a failing test per cell; no Rulings key: recommend one), fix once.
   - A threshold, a value whose either side breaks something: both directions on one Field Card; the Ruling names the way it may err, where the person loses less, tests only the protected cells (others: no regression) and precedes the ordinary-use triage. Fixes act only on protected cases, never moving the threshold; a tolerated error in the Field record or the human's words gets a cue; a new protected side: Choose.
   - With `## GitHub`, the lead merges unasked only a pull request of fixes said in this Turn that changes no notebook file, once its Turn gate and Impact review pass (the gate needs that head's `turn review` with no ordinary-use finding left after triage), closes its Cards and tells it in a line. Others (Cards Watch raised, Away or said again; notebook changes) stop at the pull request, a build pitch for the next morning brief; its decision (Merge / Revise / Pass / Hold), carried out by the lead as Close step 5 does, labels too, is also its Cards' Verdict. A merge the person makes on GitHub stands, closing them too: the lead brings main in (Formats); a pull request closed as its target branch went, the lead opens again toward main from the same branch and head, asking again with the decision it had.
6. **Rolling close:** Per closed Card, in the background: a Sentinel per fixed finding (a plain test under Sentinels in the Field record's shape, made-up words; every Turn gate runs it), reflect (Close step 1; a choice that changed the experience with the human's words), a local commit. While the human is away: docs, resonate, the whole Background gate, Card upkeep, local commits told in the morning brief. A reflect that would change or remove an Experience sentence or touch a Binding Decision becomes a Choose Card.
7. **Exit gate:** Only push, publish, deploy and Release wait, enforced or not, each for a content-bound confirmation no mandate covers: pushes in a queued Git review (Git review Formats) naming the commits, each Card closed, reopened or waiting and the notebook and document changes, the rest in their own (Flow's `confirm`, else the host's). Never interrupting, ask at "release" or in the morning brief. Waiting holds only the release. A finding instead of an answer becomes a Card first and requeues the question; the answer must still be the latest human input.
   - With `## GitHub`, Card branches, pull requests and merges pass no Exit gate. A release, at the human's "release" (「リリースして」), is one confirmation: the gate's `release` prints the tag, its targets and the changes since the last release, `release --prepare` its Git review's input, bound to main's head: the tag, its push, then the contract's `Release` steps. Approved, the Release gate runs first; failed, nothing is released: say its checks, make a Card.
8. **Count:** The ledger keeps what a Turn's Run reports (Formats).

**Morning brief**, one per human for this machine's DDL projects, alike in any conversation: at a break with the human there (a return, the morning), say the gate's `brief`, open the pages it prints (each pull request's, or the Card's; the gate refuses opening once a question is prepared), prepare each pitch as `pr` from the number, head and project root it prints (a Choose with `kind: decision`, which the gate counts) and ask in one batch (Approval), at most 3 a day across projects, pushes aside, fewer while asks go unanswered, each naming its project, in order: said-again Cards, a pitch others build on, build pitches (ready pull requests), proposal pitches (draft), Choose, oldest first; the rest go to the next morning in a line. Then a line each: fixes solved unasked, Cards raised overnight, work in progress (Stage, Turn), held proposals by count; nothing to decide, say so. Without `## GitHub`, a project shows its name and Git reviews waiting; GitHub unreachable, what local records know, saying so. Pitches and Choose never interrupt: 「いま聞く」 (ask now) asks there, counted; a Hold is not asked again until the human says, uncounted. A decision on another project's pitch goes on its Card (with the head) and the user-level record bound to project, pull request and head; that project's conversation carries it out, now if open, else when next opened (say which). The gate writes that record (projects seen, the day's count); no resident program.

**Watch** reads and asks; it writes only its own project's Cards, touching nothing it watches. At 「見ていて」 (watch) the one approval is a mandate: a plan-kind report whose grant has `card` for the project's own `## GitHub` repository, and a Run started from it, joined as lead; `watch open` needs it. The Watch lasts until the earlier of 7 days and the mandate's expiry; `watch close` ends it (opener only). A project's Watch reads the Field record (the contract's `Watch` command fills it); DDL's, this machine's conversation records of the DDL projects named (default: those active in 14 days, asked), itself too, never one whose instruction file has `→ DDL-WATCH: off`. The host's schedule wakes it hourly and at the human's return; closed, it watches nothing, then reads the gap. Where `watch scan` shows something odd, wrong or interesting, it asks that project's running lead or Turn as many questions as it takes by `watch ask --to <session>`, handed over as mail is (Flow): the recipient answers briefly without stopping, and Watch reads the answer from its record; unanswered, not again. The hearing never reaches the human, the morning brief or its count; none running, none asked. Unsure whose fault: hear first.
- Its own product's fault (for DDL, one naming a DDL rule or mechanism) becomes a Queued Card for a Turn (Solved); seen again, a count line on it; fixed on main, none. DDL's Cards hold what happened, the DDL place and version, counts, the close condition and the human's words, with made-up names and no project content: the gate scans each Card and comment and refuses a watched project's name, repository, path or conversation text (post again with made-up names); each Card carries the mark `watch scan` gives (`<!-- ddl-watch key=… project=… -->`); `watch --taken <project>` lists what it took from one.
- A project's own trouble (stuck debugging, unintended behavior) goes to its Turn, now or next, by `watch tell --project <dir>`: that Turn makes the Card (`turn card --watch`) and builds its pull request unasked, stopping there (Solved).
- Its Card's fix delivered, it counts the finding 7 days: none, said on the Card; seen, the Card reopens as a recurrence.

## Formats

- Turn mandate: preparation `turn: true` (Approval Formats); from the contract the gate builds its paths, classes `build`, `test`, `check`, `snapshot`, `commit`, `card`, `deliver`, `rollback`, days × 1440 minutes, 3 fix attempts. The lead may edit a notebook file it covers, never `## Turn`.
- Classes (Run Formats): `card`: `gh issue create|comment|edit|close|reopen|view|list`, `gh label create|edit|list`, with `--repo <the contract's>`, a body by `--body-file <root path>` or `--body`, no `GH_REPO`, `GH_HOST` or `gh api`, the lead's own conversation only; `deliver`, `rollback`: the contract's command, whitespace collapsed. Other `gh` stays an exit.
- `pr`, with a private `## GitHub` repository `<R>`: pushing (scanned: Git review) or deleting `card/<issue>-<slug>` on its remote, `gh pr create|edit|ready|close|view|list --repo <R>` (`--base` main, or on `create` a Card branch whose pull request targets main), the merge (Solved), bringing main in (`git fetch`, `merge --ff-only` on main, `merge --no-edit` of main on a Card branch; with a commit or merge hook, the host asks), the lead's alone; a pitch closed or its branch deleted only after its Pass, never a branch an open pull request targets (`--delete-branch` too); `gh api` refused; while an Exit gate waits, `gh pr` goes on, a push waits.
- Run: `run-start` with `"turn": true` (Run Formats); the gate's `turn <N-id>` verbs write events: `card <item> (--new <title> --body-file <path> | --ref <issue>) [--files <glob>…] [--after <item>…] [--watch]` (`--new` makes the owner's Card, its pull request merged unasked; `--ref` takes one in, `--watch` marks Watch's: each waits for the pitch), `begin <item>…`, `version <x.y.z> <item>…`, `verdict <item> ok|ng|wait`, `again <item>` (ready again), `review <x.y.z>`, `finding <x.y.z> <F-id> true|false …`; a Rollback is an allowed `rollback` call.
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
| A non-local Delivery (deploy, publish) | An Exit gate: a passed one ends locally, Rollback undoing it |
| Away run (a Card pointed at, or Away) | Fixed alike past the Background gate, back as one version with Card comments, or as pull requests |
| A night, with `## GitHub` | The human labels Cards Away before sleep; the lead schedules its session, keeps the machine awake (host) and builds them, then Queued Cards as Away (defects first), what Watch told it and proposals decided Go no one holds, to pull requests, never merging or asking; past 6 waiting (Take), only bringing main into them and checking; then the morning brief |
| The mandate (or a Watch's) expired, or a path outside it | No new Card; ask once to renew; widening is an exit (Run) |
| A commit hook | Commits are asked (Run Formats): versions stay snapshots; at a break one ordinary, unqueued Git review records and sends them |
| Cards unreachable | Say so, go on in chat, copy onto Cards later |
| OK in a Card comment | A Verdict; approves no Exit gate |
| Direction work, or a Stage's Run open | A `/realize` Stage, beyond Turn rules; with a contract, versions by Delivery, findings as Cards: an open item's at its boundary (Run step 3), others a later Turn's |
| Too large for a Turn (a new scene or mode) | Say so; a `/draft` Stage the Card points to |
| Not a DDL project | Nothing happens |

## Implementation

The host's implementation, [{Host}](hosts/{host}/turn.md), is folded in below once installed. The gate records the Turn mandate, allows `card`, `pr`, `deliver` and `rollback` to the lead alone (relabeling, closing and pull requests to a Card's holder), starts one Turn and Watch per project, scans Watch's Cards, opens no pending state for a queued Exit gate and counts; the rest are instructions.
