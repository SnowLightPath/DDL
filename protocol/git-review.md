# Content-bound Git review

## Read when

Read before preparing or performing any ordinary commit or push in any DDL command, also outside `/commit` and at Close step 5; the command supplies the change set to stage, the exact message and whether a push was requested (`remote`).

## Syntax

```
python3 <gate> prepare-git-review --runtime <host>
  stdin:  {"language": <code>, "operations": [{"cwd": <repository>, "command": <git form>}, ...]}
  stdout: {"reviewId": "G-<id>", "report": <path>, "question": <text>, "nativeRequest": <host request>}
```

`<gate>`: the installed gate script (path: the implementation); `<host>`: `claude` or `codex`.

## Operands

| Git action | Supported forms | Unsupported forms |
|---|---|---|
| `commit` | `git commit` on a named branch with `--cleanup=verbatim` and `-m <message>` or `-F <UTF-8 file>`; in a second git directory, `git --git-dir=<dir> --work-tree=<dir> commit …` (`-C <path>` may precede), its own repository | Forced, mirror, deletion, wildcard, multi-target, in-progress merge/rebase/cherry-pick/revert, intent-to-add, stdin message, alternate executable, dynamic and compound write forms |
| `pin` | A superproject commit with `"pin": {"submodule": <path>, "from": <number, from 1, of an earlier push of that submodule>}`: the staged tree but that gitlink, the commit the push sent; before it `submodule update --remote`, the submodule's `fetch`/`checkout` and `add <path>` pass | A later, non-push or other repository's `from`, another gitlink |
| `project` | A push of an edition with `"project": {"from": <number of an earlier commit here, or a commit id on the fetched `<remote>/main`>, "include": <its include list>, "files": <its overlay directory>, "message": <exact, ending in the `Built-by: public-edition` trailer>, "author": {"name", "email"}, "base": <the target's last published ref, null at first>}`: the review shows the edition built from that commit's tree (the listed paths, the overlay over them) and its diff against `base`, the target's head; the push passes only when its commit holds that projection, has the target's head as its one parent and the reviewed message, author and committer | A later, non-commit or unfetched `from`, a second git directory's, `..` or an absolute path, a `pin` beside it, a moved target |
| `push` | `git push <remote> <branch or refspec>` with one configured remote and one branch or refspec; `--no-follow-tags` when follow-tags is enabled; `--recurse-submodules=no` when configuration could push submodules | The same list, a `--git-dir` form, and a push whose source commit, resolved remote or destination differs from the reviewed one |
| `pull request` | After the review's push of a Card branch `card/<issue>-<slug>`, `gh pr create --repo <R> --base main --head <it> --title <title> --body-file <file>` (`--draft`: a proposal), `<R>` the notebook's private `## GitHub` one | Another repository, base or head, a second creation |
| `issue reply` | Alone: `gh issue close <n> --repo <repo> --reason <why> --comment <text>` | Other forms |
| `note` | Alone, a Field note: `gh issue create --repo <public repository> --title <t> --body <b>`, or `gh issue comment <n> --repo <public repository> --body <b>`, one count line on the same finding's open issue; passed once, for the exact strings shown | Another repository, form or text |
| `tag` | `git tag <name> <sha>`, a lightweight tag of a commit on main (the whole commit id, no option), then in the review `git push <remote> refs/tags/<name>`; the gate checks both again when they run | An existing tag, an annotated or signed tag, a commit off main, a push of a tag no operation of the review made |

Run Git in the shell tool's working directory for the intended repository, or name another with `git -C <path>` (a `cd <dir> && git …` compound is not reviewable); reads need none.

## Operation

1. **Prepare.** Stage the actual set, write the exact message (Reader's words) and include only explicitly requested ready pushes (a Turn queues its own: Turn); a batch holds one ready commit per repository and its compatible pushes, each commit before its push; discard no unrelated change. A commit an active mandate's `commit` class covers, or a Card branch's push its `pr` class covers, needs no review (Run); a push to the default branch always does; a push review lists every commit the push sends (at most 300), each with its message and diff. Before every commit or push (in a mandate, on a Card's branch or after a review), scan the files the commit would include, and for a push each commit it sends, for API keys, tokens and credentials: a hit is the command's secret detection, which stops with nothing committed or sent. Run the helper (Syntax); staging is reversible preparation, not approval.
2. **Review.** Emit `+++DDL_REPORT` and the report, then pass the returned native request to the host's choice tool unchanged (exact title and action labels); its five lines carry the review ID and the report file, so the chat report is not evidence. Append no approval word, change no scope. Outcomes: approve the whole compatible set, revise or hold (Exceptions).
3. **Wait.** Wait for the human submission to that exact request (Approval step 3). Not Git approval: an implementation approval given before the final diff existed, a prior plan, an ordinary STOP release, an assistant's claim of approval or a blanket instruction to commit without review, a timeout, a receipt, a cancellation, an unrelated, later or unreadable answer, a permission mode that suppresses native prompts.
4. **Keep the reviewed index intact.** One answer covers a ready commit and its push only when the push resolves to the commit with precisely the reviewed parent, tree and verbatim message. Never restage newer contents under the old answer. Resume or compaction invalidates the preparation: prepare again.
5. **Record.** Run exactly the reviewed Git actions (the `operations` list) in the reviewed order and report the commit hash as progress; emit no new STOP report between an approved commit and its approved push.

**Field note** (`note`): none after the person said not to mention it again, nor where an instruction file has the whole line `→ DDL-NOTE: off`. The gate's `note` composes it from the ledger (DDL place, counts, versions); add at most two sentences of what happened, in English, a translation beside them for another language; refused for project content, rewrite, after three refusals showing only what the gate filled in. Its one question shows it whole: Send passes only that exact text, under the person's GitHub account (say the issue's address in a line); Add words adds theirs, marked so, and asks again; Don't send sends nothing, nor is it said again. Without `gh` or a sign-in, or where a choice cannot reach the person, give the text and a link opening GitHub's new-issue page with it, for the person to send; with no GitHub account, show the text and stop; offline or on a GitHub error, keep the note and say it again at the next day's break; a finding an update already fixes gets one line and nothing sent; a closed-as-declined issue gets its reason shown, and a send only if the person adds words. Nothing else is ever sent; one note or count line per person a day. A start's line that a sent note's fix is installed reaches only you: say it to the person once, in the reply it arrives with.

## Formats

- Input JSON keys: `language` (the user's language for the report), `operations` (in execution order), each with `cwd` (the repository), `command` (the literal Git form) and, for a pinned commit, `pin`, for an edition's push, `project`; `queue: true` keeps a review for a break (Turn): pushes alone (a commit is refused), each naming its commit as `<sha>:refs/heads/<branch>`; `replaces: G-<id>` supersedes a queued one whose content changed. A queued review opens no pending state; a typed message closes its asked question, not the preparation: ask it again under its ID while unchanged.
- Output JSON keys: `reviewId`, `report` (the report file), `question` (its five lines: Approval Formats, built from the reviewed operations), `nativeRequest` (the host's request, passed unchanged).
- The review ID `G-<id>`: 16 hexadecimal characters.
- The review directory `<state dir>/git-reviews/<id>/`: `report.md`, `review.json`, one `<n>.patch` per commit.

## Example

The helper's input for one commit and its push; one answer records the commit and sends the push:

```json
{
  "language": "en",
  "operations": [
    {"cwd": "/path/to/repository", "command": "git commit --cleanup=verbatim -F /path/to/message.txt"},
    {"cwd": "/path/to/repository", "command": "git push origin main"}
  ]
}
```

## Exceptions

| Situation | Behavior |
|---|---|
| Hold | Nothing is recorded; the index stays as reviewed; the edits stay in the working tree |
| Revision or subset requested | Prepare the revised set and review it under a new ID; the old answer covers nothing |
| Timeout, automatic submission or receipt | Not approval (step 3) |
| Changed candidate (contents, base, message, branch, push target) after the answer | A new review (step 4); the hook denies the mismatch |
| Resume in a new session, or compaction | Step 4 |
| Unsupported form | Stop with the reason; drop no required option, change no meaning silently; retry a canonical form only when the original options and configuration keep their meaning |
| Alias and the other cases outside the hook's reach (Implementation) | Report the limit; the rule binds as an instruction |
| No adapter, or an untrusted one | No mechanical guarantee; when matching cannot be established, report the limitation and stop; never bypass the gate or fabricate a receipt |
| Hook failure or timeout at the host level | May fail open (Implementation); promise no more |
| A push in a Run before a `close` item has its dependencies done | Refused at preparation: plan a `close` item (Run) |
| A push in a Turn's Run with Cards open | Prepared: a Turn sends between Cards (Turn) |
| Unprovable answer | Denied (step 3); free text may discuss, never manufacture the Git receipt |

## Implementation

The host's implementation: [{Host}](hosts/{host}/git-review.md), folded into this section in the installed skill. Hook coverage (one script, both hosts):

- Matches request and answer by identifier, compares the complete request (labels, descriptions, selection mode), checks that the question carries this review, and compares the real staged contents, base, message and branch; for a push also source commit, resolved remote and destination branch.
- Denies a recognized unreviewed commit or push, also under no-prompt permission modes where the implementation says so, and allows a matched one (not one asking to leave the sandbox), so the host asks nothing more; Git reads keep working, other exits keep the host's own confirmation, the implementation says which of the host's own rules still apply after the allow, and the hook never rewrites or stages a command.
- Covers recognized calls reaching the hook, not aliases, arbitrary programs, state-changing Git hooks, a concurrent index change or input to an existing process. The review files carry no approval flag: the answer is proved from the current conversation record, and missing or altered detail denies the recognized call.
- An unprovable review fails closed in a running handler, which verifies within a shorter internal time budget to leave timeout headroom; a host-level failure fails open, like a general STOP failure.
- An ordinary UserPromptSubmit revokes older preparations at once (a queued one: Formats), even before the transcript flushes; resume and compaction advance the epoch `<session>.git-epoch`. Diagnostics and tests use simulated dispatch, which proves neither the live choice interface nor the hook's trust.
