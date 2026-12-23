# Ruling: a Card's work tree is made inside the project

A Card's work is cut into its own work tree at `.ddl/trees/card-<n>`, below the project's main work tree, where the gate, the Cards stacked on it and the other conversations find it. The refusal can go wrong in two ways. It can refuse a work tree that was in its place: that costs the conversation one more call, and the refusal names the call to type. Or it can let a Card's work tree be made elsewhere (a temporary directory, a folder beside the project): then the Card's work lives where no other conversation and no later look finds it, and it is lost when that directory is cleared. So the gate refuses a Card branch's work tree outside `.ddl/trees/` wherever it can tell, asks Git and GitHub nothing, and lets everything else through as before.

### a-cards-work-tree-is-made-inside-the-project
- en: In every case where a conversation makes the work tree of a Card branch anywhere but below `.ddl/trees/` of the main work tree, in a project that runs as Symphony, the gate refuses it and names the call that makes it there.
- when: a shell call's `git worktree add`, wherever it stands in the command, whose branch is `card/<n>-…` (new with `-b` or `-B`, or checked out by its name); its path, read from the directory the call runs in (the call's own, a literal `cd`, Git's `-C`), lies outside `.ddl/trees/` of the main work tree, or holds a `$`, a backtick or a leading `~`; the instruction file names neither `→ DDL-ARIA` nor `→ DDL-SONATA`; Claude or Codex alike, any conversation, with or without a mandate
- except: the path lies below `.ddl/trees/`; the branch is no Card branch, or `--detach` checks none out; a `cd` or `-C` the gate cannot read leaves the directory unknown
- then: refused before any other answer, `A Card's work tree lives inside the project: git worktree add -b card/<n>-<slug> .ddl/trees/card-<n> <base>` with the call's own branch and base (`main` where it named none); a Card branch checked out by its name gets `git worktree add .ddl/trees/card-<n> card/<n>-<slug>`; from a directory other than the main work tree the call to type adds `-C <main work tree>`
- tolerable: a path the gate cannot read (`"$TMPDIR/card-7"`, `"$PWD/.ddl/trees/card-7"`) is refused even where it would land inside: the refusal names the literal call, and typing it costs one call

| Case | Behaviour | Fixed by |
|---|---|---|
| a conversation on Claude or on Codex makes the work tree of `card/7-fix-args` in a temporary directory or beside the project, with a mandate or none | refused with the call that makes it at `.ddl/trees/card-7` from the same base, `main` where it named none | `test_a_cards_work_tree_made_outside_the_project_is_refused_with_the_call_that_makes_it_inside` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| the existing `card/12-args` checked out by its name outside | refused with `git worktree add .ddl/trees/card-12 card/12-args` | the same test |
| the work tree at `.ddl/trees/card-7` | must not be refused | `test_a_work_tree_inside_the_project_of_no_card_or_in_sonata_is_made_as_before` |
| a stacked Card cut from the Card it waits on, at `.ddl/trees/card-8` | must not be refused | the same test |
| a branch that is no Card's, made anywhere | must not be refused | the same test |
| the same work tree outside, in a project that runs as Sonata | must not be refused | the same test |
| Aria, a project that is not a DDL project, any other Git command | answered as before | none: each is read before the refusal and ends it |

A fix acts only on the refused row: it never lets a Card branch's work tree be made outside `.ddl/trees/` where the call shows its place, and never refuses one made below it.

### a-merged-cards-work-tree-stays-while-a-shell-stands-in-it
- en: In every case where the gate would remove a closed Card's work tree and the call that brings the look runs in that tree, or the record of a conversation still open names it, or a directory in it, as its latest working directory, the tree and its branch stay until a later look finds no such conversation.
- when: the look at GitHub, or the one right after a merge, finds a Card branch main holds whose clean work tree lies below `.ddl/trees/`; the call's own directory is the one the host gives with it, or the one the shell call names; the other conversations are those the ledger names by a `session-start` line with a record
- except: a conversation with a `session-end` line since; a record not written to for 24 hours, on Codex for 30 minutes; a record that cannot be read
- then: nothing is removed and nothing is said; the tree goes at a later look
- tolerable: a conversation whose record its host never named (Codex may leave it out) is seen only in its own calls: another conversation's look may take the tree from under it. Codex writes no line when a conversation closes, so quiet for 30 minutes counts as closed there, as everywhere in the gate. A closed one keeps its tree up to 30 minutes longer, which costs nothing; one left open and quiet for longer may lose its tree, all of it in main, and its next command there says once that the directory is gone

| Case | Behaviour | Fixed by |
|---|---|---|
| a conversation merges from inside the Card's work tree | the tree stays; it goes once the conversation's record names another directory | `test_a_merged_cards_work_tree_stays_while_a_shell_stands_in_it` in `CardsSideBySideTest`, tools/test_ddl_run.py |
| the conversation that merges has no record the gate knows | the tree stays at that look | the same test |
| a Codex conversation stands in it, its record written within 30 minutes, then not | the tree stays, then goes | the same test |
| a pull request closed without merging | must keep its tree, as before | `test_a_pull_request_closed_without_merging_keeps_its_work_tree` in the same class |
