# Run

## Read when

Read before a `/realize` plan or a Turn asks for its mandate, on first entry to the approved work and before its final report.

## Syntax

The block the gate writes into the plan's report:

```
Scope: <path globs>; commands <classes | none>; machines <names | none>; handed over <data | none>
Budget: [<minutes> minutes (<basis>); ]<n> fix attempts per failing check
Expiry: <timestamp>
```

## Operands

| Operand | Belongs to | Values |
|---|---|---|
| Scope | mandate | Path globs the work may edit (1–32, relative, no `..`); at most 8 each of command classes, machines and data handed over; with a resource table ([Flow](flow.md) Formats), its `compute` resources (services too) and data kinds each takes, no machine while it is invalid |
| Budget | mandate | Fix attempts per failing check (0–10), an instruction; minutes (1–10080), shown only, from records itemized in `basis`, or none |
| Expiry | mandate | A timestamp with its UTC offset, still ahead at preparation |
| Kind | item | What the item does (Formats) |
| Owner files | item | The files the item writes |
| Dependencies | item | The items that end before it starts |
| Status | item | Where the item stands (Formats) |

## Operation

A Run is one approved plan's or Turn's work, held as items in a ledger; its mandate is the scope, budget and expiry the plan or the Turn contract names.

1. **Mandate:** State the mandate in the plan's short report, not its detail (Syntax), and pass it as `grant` to each preparation ([Approval](approval.md) Formats); a Turn mandate passes `turn: true` instead (Turn).
   - The gate records it, and a `confirm`, for the project the report was prepared in, from the principal's submitted answer to the unchanged prepared question if it is the latest input; for one without `confirm` asked alone (not queued or batched), a typed message may follow it if no later question closed (answer, rejection, timeout) before. Resume, fork, clear, or compaction before the answer, voids it (a pitch: Approval); the processor never writes a mandate.
   - Mandates form a union until expiry; each reaches only the asking conversation, its Run's members (the runner's workers too) or, with no Run, later leads of a Turn whose lead asked it, and their workers.
   - With a readable conversation record, an active mandate authorizes what the gate allows: a read anywhere; in its project (by directory, edit targets, first `cd`/`git -C`), an edit whose every target matches a path glob, or a shell command of reads, `cd` inside the root and its classes (Formats).
   - No glob covers a protected file: one of Git, CI, the ledger, an agent, an editor or direnv, an instruction file outside a Card's work tree (its `→ DDL-PROTOCOL` line kept), the notebook or its history (a Turn's lead aside: Turn). The gate leaves it, a deletion, a sandbox escape and anything unclassified to the host.
   - The gate denies an edit, class or machine outside every active mandate (widening one is an exit: ask for a revised plan); no mandate covers an exit (Git review), a resource carrying `confirm` (Flow) or a call passing `--confirmed`.
2. **Start:** On first entry to the approved work, start the plan's Run from its report ID (the gate's `run-start`); its items come only from the approved plan (a Turn's: Cards, added later, Turn); ask for a revised plan (step 1) before an `outside` item (Formats) starts. A plan naming a Run whose lead stopped (closed or idle 30 minutes) carries its unfinished items on (`takeover`); a lead at work gets mail instead. Each session on it joins with the gate's `run-join`; only its lead asks the principal, records and sends: the gate denies these to the other members, who mail them to it.
   - After a proposal's Go, start from its report ID, as its lead.
   - A conversation joins one open Run per project. A member leaves by `run-leave`, or once the principal types `/realize`, `/draft`, `/turn` or `/watch` there (unless it holds an unfinished item's Card); mailing the lead needs no joining.
3. **Track:** The lead sets an item's status when it changes (the gate's `run-item`); the gate alone writes the ledger. An item's `done` is never a gate pass: gates pass by their marks ([Notebook](notebook.md)).
   - Take an `amend` (mail: Flow; design.md's writer: Notebook step 7) in at an item boundary: replan items not started, stop a running one there after a snapshot and rebuild it, add fix items for done ones; re-ask the plan only for a contract, flow or Binding Decision change.
4. **Report:** Write the count lines of the gate's `report` (by Run ID once started) into the final report; one not derivable is `not measured`, never estimated. A lead waiting over 30 minutes wakes hourly (Implementation), saying unasked in a line: done, failed, tokens, time left (itemized from records, or none).

## Formats

- Input keys of the preparation: `grant`, an object with exactly `paths`, `commands`, `machines`, `handover` (the scope), `budget` (`fixAttempts`, optional `minutes` with `basis`) and `expires`; `confirm` (Flow Formats). With either, its question takes one selection, the approving option first.
- Mandate labels: `Scope:`, `Budget:`, `Expiry:`; Japanese `範囲`, `予算`, `期限`.
- Command classes, literal words and harmless redirects (`<p>`, tests, packages inside the root, other paths also in the temporary directory; only the options listed, a script any arguments; no word naming a protected file):
  - `build`: `python3 <p>/build.py`; `make` or `make all|build`; `npm run build`; `cargo build`; `go build`.
  - `test`: `python3 <p>/test_*.py` or `<p>/*_test.py`; `python3 -m unittest` (`-v -q -f -k`; `discover -s -p -t`) or `-m pytest`; `pytest` (`-q -v -x -s -k -m --maxfail`); `npm test`; `cargo test`; `go test`; `make test`.
  - `check`: `python3 <p>/check_*.py`; `bash -n <file>…`; `git diff --check`; `make check|lint`; a command of the notebook's Validation blocks, matched with each line's whitespace collapsed, never one with an exit word, a Git call beyond a plain read (configuration, an alias, a writing subcommand) or a command word the shell builds (an expansion, substitution, glob or brace, also in a `-c` string): the host asks about those.
  - `make` also takes `-j` up to 256; `cargo` `--release -p --workspace --all-features --lib --bins --tests`, then `--` and test names; `go` `-v -run -count -race -short -timeout -cover` and `./` packages.
  - The gate's `keep -- X` runs only a `build`, `test` or `check` `X` (else exit 2, nothing run) and is decided as `X` alone, mandate or none; its `validate`, as a `check`.
  - `snapshot`: the entry's Snapshot.
  - `commit`: `git commit` with `-m <message>` or `-F <file>` (`--cleanup=verbatim`, `-q`), nothing else, on a branch of this project's repository or second git directory; a non-empty index whose every staged path a glob covers (a protected file only literally, a Turn's history aside); the gate records a `commit` event, then a `warn` per path outside the mandate, which the next push review marks. With a commit hook (but Git LFS's own) in either, the question's `Mandate` line and the report say it goes to a Git review.
  - `remote-run`: Flow Formats; `card`, `pr`, `deliver`, `rollback`: Turn Formats, Git review. A plan mandate with `commit` and `pr` names the notebook and its history, and takes `pr` and `card` only for the private repository `## GitHub` names (else not prepared), stored with it; neither covers a push to the default branch. With it, a typed `/draft` is its conversation's mandate (no worker) for 24 hours or until another typed command: `card`, a `commit` of only those two on a Card branch, its push and, with nothing to build, its pull request, while it changes nothing else; typed `/turn`, `/watch`: Turn. Other gate subcommands need no class; the gate is the running one or `$HOME`'s.
- The question's extra lines (Approval Formats): `Mandate` (`委任`), which names that project's directory first (`Mandate: in <dir>, …`, `委任: <dir>で…`), then `Confirm` (`確認`).
- Run ID `N-<id>`: 12 hex digits.
- Ledger: `.ddl/events.jsonl` (one event per line; `run-item` adds `item`, its kind as `itemKind`; `keep` adds `kept`) and `.ddl/runs/<run id>/run.json` in the main work tree, notes `notes/` and `keep`'s logs `out/` beside it or, without a Run, `.ddl/out/`.
- Members, lead and cursors in `peers.json` beside `run.json`; `run-join` prints a one-time `bind` nonce (kept hashed) that binds the calling session, rejoining takes `--bind <nonce>`.
- Start input, one JSON object: `report` (the plan's report ID) and `items`, each with `id`, `kind` and, if any, `files` (owner files), `after` (dependencies), `card` (a restart finds the Run by it) and `serves` (its Experience sentences, word for word), optionally `slots` (`think`, `run`; 5 and 0), `turn: true` (Turn; `items` may be empty) and `takeover` (1–4 Run IDs; adds `takenOver`); the gate prints `run` (the Run ID), `path`, `join` (the lead's `run-join`), `outside`, `[{"item", "files"}]`, owner files no active mandate covers, and `unserved`, `write` and `verify` items without `serves`. Kinds `write`, `verify`, `explore` (thinking slots), `compute` (run slots), `close` (the lead's commits and push); statuses `ready`, `running`, `done`, `failed`, `dropped`.
- Count lines, copied as printed (in its plan report's language; `--language` overrides), in order: `Questions` (`質問`: approved, revised, timed out; `open <n>` (`未回答`) when nonzero; then plan, confirm, Git, other, unknown), for a Run `Records` (`記録`: commits, those in the mandate, push reviews), `Waiting` (`待ち`: the principal's minutes to an answer), `Denials` (`拒否`: the gate's, not the host's), `Mandate` (`委任`: report ID, expiry, validity, or `none`); `未計測` for `not measured` (step 4). Then, for a Run, `Flow` (`稼働`): per slot kind, running time over capacity × wall time, ready items; `Context` (`コンテキスト`): the lead's input per request and compactions, the workers' count and input; `Traffic` (`やりとり`): output, its part in the conversation, replies over the limit, rereads; `Cost` (`費用`): dollars, lead and workers; `Workers` (`ワーカー`), if any: count and dollars by role, model, effort; `Mail` (`メッセージ`): sent, delivered, unread, per kind; `Questions waiting: <n>` (`未回答の質問<n>件`), one a line, most held first: `[provisional]`, `[waiting]` or `[exit]`, decision, held items.

## Example

A mandate and a final report's count lines:

```
Scope: skills/**; commands build, test, check; machines none; handed over none
Budget: 53 minutes (walk 33 + 20 min); 3 fix attempts per failing check
Expiry: Wed 2026-12-23 00:00 +09:00

Questions: 3 (approved 2, revised 1, timed out 0)
Waiting: principal 12 min (median to answer 4 min, longest 7 min)
Denials: 2
Mandate: R-3f9c0a7d1e2b4c68 (expires Wed 2026-12-23 00:00 +09:00, in 2 d 3 h, valid)
```

## Exceptions

| Situation | Behavior |
|---|---|
| The plan asks for `no mandate` | It may: the plan says so, and the Run still starts and counts |
| A `typed approval` that is no answer (Approval), an option other than the first, or the report-less fallback | The gate records no mandate: say so on entry to the work. The fallback's ID starts no Run |
| A `revised plan` | Prepare it again with its mandate; the gate records only the approved report's |
| A `compaction` or a restart | Read the Run from the newest `run.json`, its mandate from the `Mandate` count line; never start a second Run for one plan |
| A count is `not measured` (no adapter, an unreadable record) | Step 4; name the cause once, after the lines |
| The mandate has `expired` | Report it as expired; the gate answers for nothing under it |
| An `older gate` that rejects the key `grant` or lacks the subcommands | Prepare without the key, start no Run, report the limitation |

## Implementation

The host's implementation: [{Host}](../hosts#run), folded in below once installed. Coverage for both hosts: the gate writes only in a DDL project, and a failed record changes no decision. It denies other recognized ledger writes in any letter case the file system ignores. It reads a Validation line word by word, not a command the line builds from data (input to `xargs`; code in `python3 -c`, `awk` or `perl -e`): that still reads as a check, the principal's approved text, whose changes pass a Git review.
