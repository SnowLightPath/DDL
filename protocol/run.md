# Run

## Read when

Read before a `/realize` plan or a Turn (Turn) asks for its mandate, on first entry to the approved work and before the report that ends it; the command supplies the plan and its report ID.

## Syntax

The mandate block, as the gate writes it into the plan's report file:

```
Scope: <path globs>; commands <classes | none>; machines <names | none>; handed over <data | none>
Budget: <minutes> minutes; <n> fix attempts per failing check
Expiry: <timestamp>
```

## Operands

| Operand | Belongs to | Values |
|---|---|---|
| Scope | mandate | Path globs the work may edit (1–32, relative, no `..`); at most 8 each of command classes (Formats), machines and data handed over; with a resource table ([Flow](flow.md) Formats), its `compute` resources (services too) and data kinds each takes, no machine while it is invalid |
| Budget | mandate | Minutes (1–10080), shown, not counted (the gate enforces only the expiry), and fix attempts per failing check (0–10), binding the work as an instruction |
| Expiry | mandate | A timestamp with its UTC offset, still ahead when the report is prepared |
| Kind | item | What the item does (Formats) |
| Owner files | item | The files the item writes |
| Dependencies | item | The items that end before it starts |
| Status | item | Where the item stands (Formats) |

## Operation

A Run is one approved plan's or Turn's work, held as items in a ledger; its mandate is the scope, budget and expiry the plan or the Turn contract names.

1. **Mandate:** State the mandate in the plan's short report, not its detail (Syntax), and pass it as `grant` to each preparation ([Approval](approval.md) Formats); a Turn mandate passes `turn: true` instead (Turn).
   - The gate records it, and a `confirm`, for the project the report was prepared in, from the human's submitted answer to the unchanged prepared question if it is the latest human input; for one without `confirm` asked alone (not queued or batched), a typed prompt or mid-turn message may follow it if no later question closed (answer, rejection, timeout) before. A compaction or a session start (resume, fork, clear) voids it; the processor never writes a mandate.
   - Recorded mandates stay active until expiry and form a union; each applies only to the asking conversation, the members of the Run started from it (the runner's workers too) and their workers.
   - While the conversation record is readable, an active mandate authorizes what the gate then allows: a read anywhere; started inside the project root, an edit whose every target matches a path glob, or a shell command of reads, `cd` inside the root and its classes (Formats).
   - No glob covers a protected file: one of Git, CI, the ledger, an agent, an editor or direnv, an instruction file, the notebook or its history (a Turn's lead aside: Turn). The gate leaves it, a deletion, a sandbox escape and anything unclassified to the host.
   - The gate denies an edit, class or machine outside every active mandate (widening one is an exit: ask for a revised plan); no mandate covers an exit (Git review), a resource carrying `confirm` or a call passing `--confirmed`.
2. **Start:** On first entry to the approved work, start the plan's Run from its report ID (the gate's `run-start`); its items come only from the approved plan (a Turn's: Cards, added later, Turn); ask for a revised plan (step 1) before an `outside` item (Formats) starts. A plan may name a Run whose lead stopped (no call for 30 minutes): its Run carries that Run's unfinished items on (`takeover`); a lead still at work gets mail instead. Each session on it joins with the gate's `run-join`; only its lead asks the human, records and sends: the gate denies these to the other members, who mail them to it.
   - After a proposal's Go, start from that pitch's report ID: this conversation leads its mandate.
3. **Track:** The lead sets an item's status when it changes (the gate's `run-item`); the gate alone writes the ledger. An item's `done` is never a gate pass: gates pass by their marks ([Notebook](notebook.md)).
   - Take an `amend` (mail: Flow; design.md's writer: Notebook step 7) in at an item boundary: replan items not started, stop a running one there after a snapshot and rebuild it, add fix items for done ones; ask for the plan again only for a contract, flow or Binding Decision change.
4. **Report:** Read the counts before the final report and each hourly report of a Run (the gate's `report`, by the Run ID when one started) and write the count lines into it; a value that cannot be derived is written `not measured`, never estimated.

## Formats

- Input keys of the preparation: `grant`, an object with exactly `paths`, `commands`, `machines`, `handover` (the scope), `budget` (`minutes`, `fixAttempts`) and `expires`; `confirm` (Flow Formats). With either, its question takes one selection, the approving option first.
- Mandate labels: `Scope:`, `Budget:`, `Expiry:`; in Japanese `範囲`, `予算`, `期限`.
- Command classes, literal words and harmless redirects (`<p>`, tests, packages inside the root, other paths also in the temporary directory; only the options listed, a script any arguments; no word naming a protected file):
  - `build`: `python3 <p>/build.py`; `make` or `make all|build`; `npm run build`; `cargo build`; `go build`.
  - `test`: `python3 <p>/test_*.py` or `<p>/*_test.py`; `python3 -m unittest` (`-v -q -f -k`; `discover -s -p -t`) or `-m pytest`; `pytest` (`-q -v -x -s -k -m --maxfail`); `npm test`; `cargo test`; `go test`; `make test`.
  - `check`: `python3 <p>/check_*.py`; `bash -n <file>…`; `git diff --check`; `make check|lint`; a command of the notebook's Validation blocks, matched with each line's whitespace collapsed, never one with an exit word, a Git call beyond a plain read (configuration, an alias, a writing subcommand) or a command word the shell builds (an expansion, substitution, glob or brace, also in a `-c` string): the host asks about those.
  - `make` also takes `-j` up to 256; `cargo` `--release -p --workspace --all-features --lib --bins --tests`, then `--` and test names; `go` `-v -run -count -race -short -timeout -cover` and `./` packages.
  - The gate's `keep -- X` runs only a `build`, `test` or `check` `X` (else exit 2, nothing run) and is decided as `X` alone, mandate or none.
  - `snapshot`: the entry's Snapshot.
  - `commit`: `git commit` with `-m <message>` or `-F <file>` (and `--cleanup=verbatim`), nothing else, on a branch of this project's repository or its second git directory; a non-empty index whose every staged path a path glob covers (a protected file only by its literal path); the gate records a `commit` event and, once it ran, a `warn` for any path outside the mandate, which the next push review marks. With a commit hook in the repository, the question's `Mandate` line carries `commit goes to a Git review (commit hooks)` (`commit は hook があるため Git の確認`), with one in second git directories `commit in <dirs> goes to a Git review (commit hooks)` (`commit（<dirs>）は hook があるため Git の確認`), the report file a note after the mandate block.
  - `remote-run`: Flow Formats; `card`, `pr`, `deliver`, `rollback`: Turn Formats, Git review. A plan mandate takes `pr` and `card` only for the private repository `## GitHub` names (else the preparation refuses), stored with it; neither covers a push to the default branch. With it, a typed `/draft` is its conversation's mandate (no worker) for 24 hours or until another typed command: `card`, a `commit` of only the notebook and its history on a Card branch, its push, `gh pr create`, `edit`, `view`, `list` while it changes nothing else; typed `/turn`, `/watch`: Turn. Other gate subcommands need no class; the gate is the running one or that under `$HOME`.
- The question's extra lines (Approval Formats): `Mandate` (`委任`), which names that project's directory first (`Mandate: in <dir>, …`, `委任: <dir> で…`), then `Confirm` (`確認`).
- Run ID `N-<id>`: 12 hexadecimal characters.
- Ledger: `.ddl/events.jsonl` (one event per line; `run-item` adds `item`, its kind as `itemKind`; `keep` adds `kept`) and `.ddl/runs/<run id>/run.json` in the main work tree, the notes directory `.ddl/runs/<run id>/notes/` and `keep`'s logs in `out/` beside it or, without a Run, `.ddl/out/`; the directory ignores itself.
- Members, lead and cursors in `peers.json` beside `run.json`; `run-join` prints a one-time `bind` nonce (kept hashed) that binds the calling session, rejoining takes `--bind <nonce>`.
- Start input, one JSON object: `report` (the plan's report ID) and `items`, each with `id`, `kind` and, where it has them, `files` (owner files) and `after` (dependencies), and optionally `slots` (`think`, `run`; 5 and 0), `turn: true` (Turn; `items` may be empty) and `takeover` (1–4 Run IDs; adds `takenOver`); the gate prints `run` (the Run ID), `path` and `outside`, `[{"item", "files"}]`, owner files no active mandate's glob covers (absent when none). Kinds `write`, `verify`, `explore` (thinking slots), `compute` (run slots), `close` (the lead's commits and push); statuses `ready`, `running`, `done`, `failed`, `dropped`.
- Count lines, copied as printed (a Run prints its plan report's language; `--language` overrides), in order: `Questions` (approved, revised, timed out; `open <n>` (`未回答`) when nonzero; then plan, confirm, Git, other and any unknown), for a Run `Records` (`記録`: commits, those in the mandate, push reviews) and `Mail` (`メッセージ`: sent, delivered, unread, per kind), `Waiting` (the human's minutes; median and longest time to an answer), `Denials` (the gate's own, not the host's), `Mandate` (the report ID, its expiry, valid or expired; `none` without one); in Japanese `問い`, `待ち`, `拒否`, `委任`, and `未計測` for `not measured` (step 4). Then, for a Run, `Flow` (`稼働`): each slot kind's running time over capacity × wall time as `used/capacity (percent)`, and the ready items; `Context` (`コンテキスト`): the lead's median and largest input per request, its compactions, and the workers' count, median and largest; `Traffic` (`やりとり`): the output bytes and how many of them entered the conversation, the replies over the limit, the rereads of the same range; then `Questions waiting: <n>` (`待っていた問い <n> 件`), a line each, most held first: `[provisional]`, `[waiting]` or `[exit]`, decision, held items.

## Example

The mandate in a `/realize` plan report, then the count lines of its final report:

```
Scope: skills/**, protocol/**; commands build, test, check; machines none; handed over none
Budget: 360 minutes; 3 fix attempts per failing check
Expiry: 2026-12-23T00:00:00+09:00

Questions: 3 (approved 2, revised 1, timed out 0)
Waiting: human 12 min (median to answer 4 min, longest 7 min)
Denials: 2
Mandate: R-3f9c0a7d1e2b4c68 (expires 2026-12-23, valid)
```

## Exceptions

| Situation | Behavior |
|---|---|
| The plan asks for `no mandate` | It may: the plan says so, and the Run still starts and counts |
| A `typed approval`, an option other than the first, or the report-less fallback | The gate records no mandate: say so on entry to the work; Approval judges the approval. The fallback's ID starts no Run |
| A `revised plan` | Prepare it again with its mandate; the gate records only the approved report's |
| A `compaction` or a restart | Read the Run from the newest `run.json`, its mandate from the `Mandate` count line; never start a second Run for one plan |
| A count is `not measured` (no adapter, an unreadable record) | Step 4; name the cause once, after the lines |
| The mandate has `expired` | Report it as expired; the gate answers for nothing under it |
| An `older gate` that rejects the key `grant` or lacks the subcommands | Prepare without the key, start no Run, report the limitation |

## Implementation

The host's implementation, [{Host}](hosts/{host}/run.md), is folded in below once installed. Shared coverage (one decision for both hosts): the gate writes only in a DDL project, and a failed record changes no decision. It denies other recognized ledger writes in any letter case the file system ignores. It reads a Validation line word by word, not a command the line builds from data (input piped into `xargs`; code in `python3 -c`, `awk` or `perl -e` that composes and runs one): such a line still reads as a check: Validation is the human's approved text, whose changes pass a Git review.
