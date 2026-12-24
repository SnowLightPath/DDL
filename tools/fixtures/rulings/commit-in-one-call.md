# Ruling: a commit is judged with what stands beside it in its call

Inside a mandate a local `git commit` passes without asking when every path it stages lies in the mandate. Conversations write a file, add it and commit it in one call, or read the log right after, and the gate can go wrong there in two ways. It can refuse a call whose every part would pass alone: that costs one more call, and the refusal names the part. Or it can let a call through whose lines change what the gate looked at (a hook, a setting, an instruction file) or write what the mandate does not cover: the gate looks before the lines run and its allow is the whole call's, so the commit records, or the call changes, what the person did not approve. The second costs more. So a line passes beside a commit only where the gate can name every file it writes, each one the mandate covers and none of them one the commit is judged by, and whatever cannot be read stays refused as before.

### a-commit-with-nothing-staged-says-so
- en: In every case where a commit inside a mandate has nothing staged, the gate refuses it, names the work tree it looked at and what to type, and sends nobody to a Git review.
- when: a plain commit a mandate with `commit`, or a typed `/draft`, would let through but for its empty index; Claude or Codex alike
- except: `--amend`, `--allow-empty`, the end of a merge, a commit that a hook keeps out of the mandate, and a commit no mandate reaches: judged and told as before
- then: refused, `DDL Git review: nothing is staged in the work tree this commit runs in, <path>, so there is nothing to commit and nothing to review. … `git add <file>… && git commit …`.`; where other work trees of the repository have staged changes, the one of them whose index changed last is named, with `cd <path> && git commit …`
- tolerable: only the 20 work trees whose index changed last are asked, so staged changes in an older one are not named. Reading a tree's status can renew its index, so the tree named is not always the one where `git add` ran last

### lines-that-only-write-files-stand-before-a-commit
- en: In every case where the lines before a commit inside a mandate only write files that the mandate covers and the commit is not judged by, the call is judged as its `git add` and its commit alone.
- when: each such line is `cat` with one quoted here-document to one file named literally (`>` or `>>`), or `python3` with its code in one, where the code only reads, computes and writes files it names (a string, `Path(…)`, a `/` or an `os.path.join` of those, a name set to them, a loop over a written-out tuple or list); chained by a line break, `;` or `&&`, beside commands that only read and `cd <dir> &&`; then `git add <path>… &&` and the commit; Claude, and Codex in its confirmation step
- except: a line that writes in a Git directory, the hooks' directory, the ledger, the gate's state or its grant store, an adapter's directory, an instruction file, the notebook or its history, one of Git's own files (`.gitattributes`, `.gitignore`, `.gitmodules`) or one its settings name (`include.path`, `core.excludesFile`, `core.attributesFile`), the commit's message file (`-F`), a file no path of the mandate covers, or one a queued question holds; a line whose writes cannot be told
- then: refused in every excepted case, `Here `<the line>` runs before the commit and writes `<the file>`, …: send it as a call of its own, then the commit.`, or `… and may write: …` where the files cannot be told
- tolerable: Python that writes through a function's argument, finds its files or makes a directory is refused though it may do no harm, and so is a comment line, and Python that imports anything where the directory holds a file by a standard library's name. The history is refused by a line though a Turn's commit may stage it

### reads-after-a-commit-change-nothing
- en: In every case where every command after a commit inside a mandate only reads, the call is judged as if the commit stood alone.
- when: `git log`, `git status`, `echo`, `| head` and whatever else the gate reads as a read, chained by `&&`, `||`, `;`, a line break or `|`
- except: any command after it that may write or send, a redirect to a file, `&`
- then: refused in the excepted cases as before, the command after the commit named

### a-directory-is-added-by-its-files
- en: In every case where `git add <directory> &&` stands before a commit inside a mandate, every file Git would stage from it is checked against the mandate.
- when: Git lists the new, changed and deleted files below the directory, without what it ignores, when the gate looks
- except: a symbolic link leads to the directory; it holds a repository of its own; a line before the add writes in it; `git add -A`, `.` and `-u`
- then: one file outside the mandate keeps the commit out and is named; the excepted cases are refused as before, naming the add

| Case | Behaviour | Fixed by |
|---|---|---|
| `git commit -m x`, nothing staged | refused; the work tree, `git add <file>… && git commit …`, no Git review | `test_a_commit_with_nothing_staged_names_the_work_tree_looked_at_and_the_add_that_is_missing` in `CommitGrantTest`, tools/test_ddl_gate.py |
| the same with changes staged in two other work trees, and a third with a newer index and nothing staged | the one of the two whose index changed last is named, and the call given passes | `test_a_commit_with_nothing_staged_names_the_other_work_tree_whose_index_changed_last` |
| `--amend`, `--allow-empty`, the end of a merge that changes nothing, no mandate | must be told as before | the first test |
| `cat >> notes.md <<'EOF' …`, then `git add notes.md && git commit …`; two files; Python that names its files | allowed | `test_files_written_then_added_and_committed_in_one_call_are_judged_as_the_add_and_the_commit` |
| the same line with `git add` of a file outside the mandate | must stay refused, the file named | the same test |
| a line that writes `.git/config`, a hook, `.ddl/…`, `.claude/…`, `AGENTS.md`, `design.md`, `.gitignore`, a file Git's settings name, the message file, a link to one of them, a file outside the mandate | must be refused, the line and the file named | `test_a_line_that_writes_what_the_commit_is_judged_by_keeps_it_refused_and_is_named` |
| an unquoted here-document, a variable in the name, `sh <<'EOF'`, `sed -i`, Python that builds a path, moves or removes a file, changes directory, or may import a module a line wrote or one of the project's by a standard library's name | must be refused | `test_a_line_whose_writes_the_gate_cannot_tell_keeps_the_commit_refused` |
| a line that writes a file a queued question holds | must be refused | `test_a_line_before_the_commit_writes_no_file_a_queued_question_holds` |
| `git commit … && git log --oneline \| head -3`, `; git status` | allowed | `test_commands_after_the_commit_that_only_read_do_not_change_its_judgment` |
| `git commit … && git push`, `; rm …`, `&& git log > log.txt`, `& git log` | must be refused, the command named | the same test |
| `git add tools/deep && git commit …` with new, changed and deleted files, all in the mandate | allowed; one outside it is named | `test_a_directory_added_before_the_commit_is_judged_by_every_file_git_would_stage_from_it` |
| `git add -A`, `.`, `-u`; a directory with a repository of its own, behind a link, or written in by a line | must be refused, the add named | the same test |
| under a typed `/draft`: reads after the commit; nothing staged; a push after it, a line that writes the notebook | allowed; told; refused | `test_a_drafts_commit_is_judged_past_the_reads_after_it_and_told_when_nothing_is_staged` in `TurnPullRequestTest` |

A fix acts only on these rows: it never lets a line through whose files the gate did not name one by one, and a push is never read with a command beside it.
