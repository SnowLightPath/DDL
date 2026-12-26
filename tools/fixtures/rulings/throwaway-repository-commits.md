# Ruling: a commit skips its confirmation only where every Git write of the call stays in the throwaway repository

A worker makes a small repository in a scratch folder and commits there; it belongs to no project, so the gate asks nothing. The gate can go wrong in two ways. It can ask about a commit that touches no project: that costs one question. Or it can take a call that writes in the project, or in a repository whose submodule a release moves, for a throwaway one: then a change goes in that nobody confirmed. So where the call's text and the repository do not show that every Git write stays inside, the commit keeps its confirmation, and the plain forms go on without one. The same reading of `cd` decides what the gate advises: on Codex a `cd` does not carry to the next call, so a `cd` is never advised as a call of its own before a commit.

### a-throwaway-commit-stays-in-its-repository-whole
- en: In every case where a call's `git add`, its `cd`, or the repository's index leaves it uncertain that each Git write of the call stays inside the throwaway repository, the commit keeps its Git review.
- when: a commit in a repository outside every DDL project, without a remote, in one call with: a `git add` that runs in another directory than the commit names (`git add <file> && git -C <dir> commit`, or `--git-dir`); a `cd` that leaves a symbolic link by `..`, where the shell and the file system name two places; a submodule's pin anywhere in the whole index, wherever the commit runs; a nested repository at or below a path the `git add` names; Claude or Codex alike
- except: `git -C <dir> init`, `add` or `commit` alone, and `cd <dir> && git add <file>… && git commit -m <message>` with none of these: no question, as before
- then: refused with the Git review's text, as a commit of the project is; inside a grant the same two forms (`git add` and commit in two directories, `cd` out of a link) are refused for their form
- tolerable: a `git add` and a commit that name the same place in two spellings pass; a repository's own hook is not read. `git add .` before the commit in the same call keeps its Git review, as before: the gate reads an add that names its files

### a-call-that-makes-its-repository-commits-in-it-unasked
- en: In every case where each Git write to be seen in a call is a commit in a repository the call makes itself in a temporary folder outside every DDL project, and Git's other words that write run in such a repository too, no Git review is asked.
- when: `cd <temporary folder> && git init -q r1 && cd r1 && … && git commit …`, several repositories and several commits, files written and Git's other words between them; the folder in plain words or in a variable the call sets once; anything that only reads after it; Claude or Codex alike
- except: the call keeps its Git review where a commit, a `git add` or another word of Git's that writes runs in another repository or may do so: a `cd` or a `git init` not followed by `&&`, a `cd` after `||`, a commit after `;` or a line break that follows a `cd`, a `cd` back by `-`; a push, a clone, a remote, a submodule, a tag, a link (`ln`) or a work tree added or removed in the call; a here-document, a loop, a group, a subshell, `sh -c`, a function or a setting such as `GIT_DIR=`; a repository that lies there already with a remote or a submodule
- then: the host decides it, as outside a DDL project; where the call makes a repository and is refused inside a grant, the refusal says to make the repository in a call of its own and to send `git -C <dir> commit -m <message>` after it
- tolerable: a harmless call in one of the excepted forms is refused once, with the next step named; no commit in the project or in a repository with a remote passes for it. A repository the call makes inside the one it has just made may be committed there as a link: both are the call's own, and so is a pin or a setting it writes there, and an instruction file with DDL's marker, by which that repository becomes a project only after the call

### a-cd-before-a-commit-is-advised-in-the-same-call
- en: In every case where a commit inside a grant is refused because its `cd` is not followed by `&&` or does not write its directory out, the refusal gives the one call that passes on both hosts.
- when: `cd <dir>; git commit …`, `cd - && git commit …`, `cd ~/x && git commit …`, or a `cd` out of a symbolic link by `..`, inside a grant with `commit`; Claude or Codex alike
- except: any other part that left the form (each keeps its own sentence)
- then: refused, `Here `cd <dir>` is no `cd <dir> &&` with the directory's path written out: send the `cd` and the commit in one call, `cd <dir> && git commit -m <message>`.`

| Case | Behaviour | Fixed by |
|---|---|---|
| `git add design.md && git -C /tmp/probe commit -m init` in the project | keeps its Git review | `test_a_call_whose_git_writes_may_leave_the_scratch_repository_keeps_its_review` in `ScratchRepositoryCommitTest`, tools/test_ddl_gate.py |
| `cd link && cd .. && git commit -m x`, `link` leading into a throwaway repository | keeps its Git review | the same test |
| a commit from `part/` of a repository that pins a submodule at `other/pin`, with no `.gitmodules` | keeps its Git review | the same test |
| `git add deep && git commit -m x`, a repository nested at `deep/inner` | keeps its Git review | the same test |
| `git -C /tmp/probe init`, `git -C /tmp/probe add .`, `cd /tmp/probe && git add part && git commit -m x` | must go on without a question | the same test |
| `mkdir -p /tmp/p && cd /tmp/p && git init -q r1 && cd r1 && git commit --allow-empty -m a; git status` | must go on without a question | `test_a_call_that_makes_a_repository_in_a_temporary_place_commits_in_it_unasked` in `ScratchRepositoryCommitTest` |
| the same with `; git commit` after the `cd`, with a push, or with a commit in the project beside it | keeps its Git review | `test_a_call_that_makes_a_repository_keeps_its_review_where_a_commit_may_land_elsewhere` in `ScratchRepositoryCommitTest` |
| `cd tools; git commit -m x` inside a grant | refused, with `cd <dir> && git commit -m <message>` as one call | `test_a_commit_after_reads_or_a_git_add_of_files_passes_and_another_form_is_refused_for_its_form` in `CommitGrantTest` |

A fix acts only on what the call may write outside the throwaway repository and on the refusal's sentence: it never asks about a plain commit in a repository no project owns, and lets no commit pass that was refused before but those of a call that makes their repository itself.
