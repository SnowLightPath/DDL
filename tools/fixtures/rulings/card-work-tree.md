# Ruling: a Card's work tree is made inside the project

A Card's work is cut into its own work tree at `.ddl/trees/card-<n>`, below the project's main work tree, where the gate, the Cards stacked on it and the other conversations find it. The refusal can go wrong in two ways. It can refuse a work tree that was in its place: that costs the conversation one more call, and the refusal names the call to type. Or it can let a Card's work tree be made elsewhere (a temporary directory, a folder beside the project): then the Card's work lives where no other conversation and no later look finds it, and it is lost when that directory is cleared. So the gate refuses a Card branch's work tree outside `.ddl/trees/` wherever it can tell, asks Git and GitHub nothing, and lets everything else through as before.

### a-cards-work-tree-is-made-inside-the-project
- en: In every case where a conversation makes the work tree of a Card branch anywhere but below `.ddl/trees/` of the main work tree, in a project that runs as Symphony, the gate refuses it and names the call that makes it there.
- when: a shell call's `git worktree add`, wherever it stands in the command, whose branch is `card/<n>-…` (new with `-b` or `-B`, or checked out by its name); its path, read from the directory the call runs in (the call's own, a literal `cd`, Git's `-C`), lies outside `.ddl/trees/` of the main work tree, or holds a `$`, a backtick or a leading `~`; the instruction file names neither `→ DDL-ARIA` nor `→ DDL-SONATA`; Claude or Codex alike, any conversation, with or without a mandate
- except: the path lies below `.ddl/trees/`; the branch is no Card branch, or `--detach` checks none out; a `cd` or `-C` the gate cannot read leaves the directory unknown
- then: refused before any other answer, ``A Card's work tree lives inside the project: send `git worktree add -b card/<n>-<slug> .ddl/trees/card-<n> <base>` `` with the call's own branch and base (`main` where it named none); a Card branch checked out by its name gets `git worktree add .ddl/trees/card-<n> card/<n>-<slug>`; from a directory other than the main work tree the call to type adds `-C <main work tree>`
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

### the-delivery-command-in-a-cards-work-tree-builds-that-tree
- en: In every case where a call moves into a Card's work tree and runs the Turn's Delivery command there, and nothing in the call can take that command to the main work tree, the gate reads it as a build of that tree, whoever calls.
- when: the call's own directory is the work tree; or its first move is a `cd` into it, standing first, or by the tree's whole path (written out, or in a variable the call sets once) behind nothing but commands that only read, assignments, a quoted here-document written into the temporary directory, a `mkdir` there and a script that Python or a shell runs from there by its whole path; Claude or Codex alike, the lead, its child agent or another member
- except: a `cd` behind other commands that a `;` or a line end does not begin, unless `&&` ties every command from there on; a `cd` in a pipe, a loop, a test or a group; `&` behind it; behind other commands, a second move of any kind (`cd`, `pushd`, `popd`, an option of `env`, a program the shell builds) and the main work tree's own script named by its path; a function, an alias, `eval`, `source` or a setting of `PATH`, `CDPATH` and their like
- then: the build is decided by the rules for a build. Every excepted call is a Delivery: the lead's, and refused to anyone else, with the one form that passes: `cd <your work tree, its whole path> && <the Delivery command>` as a call of its own, with nothing before the `cd`
- tolerable: a harmless command that writes (`cp`, a script of the project) before the `cd` is refused too, and so is a second `cd` into the same tree: the form the refusal names needs neither

| Case | Behaviour | Fixed by |
|---|---|---|
| `cd <tree> && python3 tools/build.py`, `cd <tree>; … \| tail -1`, or the call made in the tree, from a child agent and from the lead | a build of the tree | `test_the_delivery_command_in_a_linked_work_tree_is_a_build_for_the_lead_and_a_worker` in `TurnCardTest`, tools/test_ddl_gate.py |
| `cat out.txt; cd <tree> && <build>`; `cat > /tmp/s/edit.py <<'EOF' …`, `python3 /tmp/s/edit.py; cd <tree> && <build>`; `T=<tree>`, `cd $T && <build>`; `ls && cd <tree> && <build> \| tail -1` | a build of the tree | the same test |
| the command alone in the main work tree; `ls; cd <main> && <build>`; `<build>; cd <tree> && <build>` | must stay refused to a child agent, naming the form that passes | the same test |
| `ls && cd <tree>; <build>`, `ls \| cd <tree> && <build>`, `cd <tree> & <build>`, `(cd <tree>); <build>`, `if true; then cd <tree>; fi; <build>` | must stay refused: the build may run where the call began | the same test |
| `ls; cd <tree>` and then `cd -`, `M=<main>; cd $M`, `env -C <main>`, `bash -c 'cd <main> && …'`, `python3 <main>/tools/build.py`, `keep --cwd <main>` | must stay refused: the build leaves the tree | the same test |
| `cp a b;`, `echo x > a.txt;`, `python3 tools/x.py;`, `python3 -c …;` before the `cd` | must stay refused, naming the form that passes | the same test |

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

### a-work-tree-leaves-its-path-whole-before-its-files-are-deleted
- en: In every case where the gate removes a closed Card's work tree, the tree leaves its path in one step and with every file, Git forgets it, and only then are its files deleted, under another name and within the hook's time.
- when: the look at GitHub, or the one right after a merge, finds a Card branch main holds whose tree lies below `.ddl/trees/`, held by no conversation and with none standing in it. Git is asked first, within the time: no change, no untracked file, whatever the settings hide, not locked, no submodule set up in it, no other work tree inside it. Files Git ignores go with the tree, as with `git worktree remove`
- except: Git does not answer in time; the rename fails, as on Windows while a program has a file of the tree open; the tree, `.ddl/trees` or `.ddl` is itself a link; the environment names another repository or index for Git (`GIT_DIR`, `GIT_INDEX_FILE`). The tree then stays at its path, whole
- then: the tree is renamed to `.ddl/trees/.removing-<file number>-<name>`, `git worktree remove` takes away what Git keeps of it, the one `tree-removed` line is written, `git branch -d` takes the branch, and the files are deleted for as long as the look may take: 4 seconds at most for setting trees aside, 2 for deleting, both over a second and a half before the hook answers. Each later look, whichever Card brings it, goes on with what is left; no program stays running. Deleted is only what carries its own file number in such a name, directly in the project's `.ddl/trees/`; a link in it goes as a link, and another volume is not entered
- tolerable: the gate errs towards leaving a tree, which costs a folder, since one removed wrongly loses work. So a tree whose tracked files are missing and nothing else stays, also when a removal by an earlier version left it so: a person who deleted files there, staged or not, leaves the same state, and nothing tells the two apart. A person removes it with `git worktree remove --force`. A tree Git cannot judge within the time stays until a look has more of it, and a file nobody can delete stays under the set-aside name

| Case | Behaviour | Fixed by |
|---|---|---|
| Git would be stopped in the middle of deleting a tree | nothing is left at the tree's path, and Git does not know the tree | `test_a_removal_that_is_cut_off_leaves_no_half_empty_tree_at_its_path` in `CardsSideBySideTest`, tools/test_ddl_run.py |
| the time is over after a few files | the rest stands under the set-aside name and goes with the next look, also when no Card branch and no question is left; one `tree-removed` line | `test_what_is_left_of_a_removed_tree_goes_with_the_next_look` in the same class |
| a change, staged or not; an untracked file, also one the settings hide; tracked files missing, by `rm` or `git rm`; a locked tree; another work tree inside; a submodule set up; a Card a conversation holds | must stay whole | `test_a_closed_cards_tree_with_anything_of_its_own_stays_whole` in the same class |
| links in the tree that point outside it; a folder that lets nobody write; a tree that is itself a link | the links go and what they point to stays; the folder goes; the linked tree stays | `test_a_link_is_removed_as_a_link_and_never_followed` in the same class |
| a folder made or copied under such a name, a link under one, a `.ddl/trees` that is a link | nothing in them is deleted | `test_only_what_the_gate_set_aside_is_deleted` in the same class |
| the rename fails; the environment gives Git another index | the tree stays whole, Git knows it, no line is written | `test_a_tree_that_cannot_be_renamed_or_judged_stays_whole` in the same class |
| a path with letters other than ASCII, of the tree or of another work tree inside it | the first goes as any other; the second keeps the outer one whole | `test_a_project_below_a_folder_with_other_letters_is_tidied_the_same` in the same class |
| the gate's process ends right after the rename, and by the next look something else is at the tree's path, or what Git keeps of the tree cannot be read | the tree stays set aside with every file until that is over | `test_a_tree_set_aside_keeps_its_files_when_something_else_is_at_its_path` in the same class |
| the gate's process ends between the rename and Git's forgetting; the tree is locked in that moment | it gets its path back and is judged anew | `test_a_tree_git_has_not_forgotten_gets_its_path_back` in the same class |
| little of the hook's time is left; Git takes too long to judge the tree | nothing is begun; the tree stays whole | `test_the_tidying_ends_before_the_hooks_time_does` in the same class |
| four closed Cards' trees | three go in one look, the fourth in the next | `test_a_look_removes_three_trees_at_most` in the same class |
