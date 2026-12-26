# Ruling: a commit is judged with what stands beside it in its call

Inside a mandate a local `git commit` passes without asking when every path it stages lies in the mandate. Conversations write a file, add it and commit it in one call, or read the log right after, and the gate can go wrong there in two ways. It can refuse a call whose every part would pass alone: that costs one more call, and the refusal names the part. Or it can let a call through whose lines change what the gate looked at (a hook, a setting, an instruction file) or write what the mandate does not cover: the gate looks before the lines run and its allow is the whole call's, so the commit records, or the call changes, what the principal did not approve. The second costs more. So a line passes beside a commit only where the gate can name every file it writes, each one the mandate covers and none of them one the commit is judged by, and whatever cannot be read stays refused as before.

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

### a-commit-kept-out-by-a-file-gives-the-calls-that-pass
- en: In every case where files outside the mandate, or outside a typed `/draft`, are all that keep a commit out, the refusal names the files and gives the calls that commit the rest, each to be sent as it stands.
- when: the files are staged already, or named by the `git add` of the same call, or some of each; Claude or Codex alike
- except: a commit that ends a merge: its files are not to be unstaged, and the refusal says so (`merge-ends-a-card-branch.md`); a file staged before whose copy in the work tree differs, so that unstaging would lose what is staged: it is named, and the Git review is the one way given
- then: named by the call's own `git add`: nothing of the refused call ran, and the same call without those files, with the `cd` it had (under a typed `/draft` the add and the commit as two calls, since a draft's commit stands alone). Staged before: `git restore --staged <those files>`, then the commit, as two calls. Both ways end with the Git review that commits everything as it is
- tolerable: past five files a command holds `<each of them>` or `<files the mandate covers>` and is no longer sent as it stands: the first five are named, and `git diff --cached --name-only` lists the rest

### a-commit-or-push-into-another-project-gives-the-calls-that-pass-there
- en: In every case where a call read as made in one DDL project takes a commit, or a push of a Card's branch, into another whose mandate this conversation holds, the refusal says that the form is why and gives the calls to send, each as it stands.
- when: a later `cd <dir>`, or `git -C <dir>`, leads there from a call that begins with something else; a `cd` there by a relative path; on Codex, a call that names another `workdir`; the mandate there reads the same commit or push sent alone, `commit` for a commit, `pr` and the lead for a push; Claude or Codex alike
- except: no mandate of this conversation there, or one without that class; a child agent's push; a directory the shell builds, one that is not there, or one of two the command may stand in; a commit or push inside a condition or a loop; one whose own words are not the plain form (`--amend`, `-a`, `--force`, a second branch); a typed `/draft`, whose commits and pushes are told as before
- then: refused as before, `DDL Git review: this commit is refused for its form, not for where it goes: <dir> is in another DDL project, whose grant <R-…> this conversation holds, … Send what stands before it, `<its first line>`, as a call of its own, then `cd <dir> && git add <file>… && git commit -m <message>` as a call of its own.`; on Codex with `"workdir": "<dir>"` where the call named one; what may write after it is named as another call. In every excepted case, and where the words cannot be made out, the refusal is worded as before
- tolerable: the files are not looked at yet, since what stands before the commit has not run: one outside that mandate is named by the next refusal, with the call that leaves it out. A command that only reads after the commit goes unsaid

### an-answered-merge-is-told-where-it-passes
- en: In every case where the principal answered Approve to another project's pull request at that head and the merge is sent from this project, the refusal gives the call that passes there and asks for no second answer.
- when: the one merge form; the answer stands in that project's own record, given to this conversation, or in another project's; a grant with `pr` here refuses the merge; Claude or Codex alike
- except: no answer there, a later answer that is not Approve, another head or number, a child agent's call: told as any merge without an answer
- then: refused as before, `… for its form, not for want of an answer: … Send `cd <that project> && gh pr merge …` as a call of its own; do not ask again`; on Codex with `"workdir": "<that project>"` where the call named one
- tolerable: closing another project's pull request the principal did not approve is refused here as before; what follows that answer (pull-requests-ask-for-approval.md) names the call with its `cd`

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
| `cd <tree> && git add a b outside.html && git commit …`; `outside.html` staged before; one staged before and one in the add; a second Git directory's commit | the calls the refusal names, sent word for word, commit the rest on both hosts | `test_a_commit_kept_out_by_a_file_outside_the_mandate_passes_by_the_calls_its_refusal_names` in `CommitGrantTest` |
| `docs/x.md` staged, then changed or deleted in the work tree | must not say to unstage it | `test_a_file_whose_staged_content_stands_nowhere_else_is_not_to_be_unstaged` in `CommitGrantTest` |
| eight files outside, one of them protected | five named and how many more, and how to list them | `test_a_commit_with_staged_paths_outside_the_grant_names_them_and_the_ways_on` |
| the same under a typed `/draft`, and `git add design.md && git commit …` with nothing outside | the calls named pass one by one | `test_a_drafts_commit_refused_for_a_staged_file_names_it_and_what_the_draft_takes` in `TurnPullRequestTest` |
| from project A, `cat >> <file of B> <<'EOF' …`, then `cd <B's work tree> && git add … && git commit …`; `grep … \| tail -2; cd <B> && git push origin card/8-other 2>&1 \| tail -1`; `ls; git -C <B> push …`; a relative `cd` into B | refused; what stands before it and the call for B are named, and that call, sent word for word, is allowed on both hosts | `test_a_commit_or_push_into_another_led_project_names_the_calls_that_pass_there` in `TurnPullRequestTest` |
| the same commit with `\| tail -1 && git push …` after it, or with a read after it | the push is named as another call; the read goes unsaid | `test_what_follows_a_commit_into_another_led_project_is_named_as_a_call_after_it` |
| on Codex, `cd <B's work tree> && git add … && git commit …` with `workdir` in A | refused; the same call with B's work tree as `workdir` is named, and is allowed | `test_a_codex_call_that_names_its_working_directory_is_told_the_one_it_goes_into` |
| `cd <B> && make test && cd <A> && git commit …` from A | refused; the call for A is named, and is allowed | `test_a_call_that_begins_in_the_other_project_and_commits_in_this_one_names_the_call_that_passes_here` |
| B without a mandate of this conversation, a mandate there without `commit` (or without `pr`, for a push), a child agent's push, `cd "$THERE"`, a directory that is not there, `--amend`, `--force`, inside an `if`, or a failure while the words are made out | must be refused in the words it had | `test_a_commit_or_push_no_mandate_there_covers_keeps_the_git_reviews_text` |
| a push into B while A's own Turn mandate is older than its `## GitHub` | must not send the principal to `/turn` for A | `test_a_push_into_another_led_project_is_not_told_to_renew_this_projects_turn` |
| Approve answered for another project's pull request, sent from this one | refused, with the call that passes there; that call passes | `test_a_merge_answered_for_another_project_is_told_where_it_passes` in `TurnPullRequestTest` |

A fix acts only on these rows: it never lets a line through whose files the gate did not name one by one, and a push is never read with a command beside it.
