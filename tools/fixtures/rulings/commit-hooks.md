# Ruling: which hooks keep a commit out of the mandate

A commit inside the mandate passes without a question because the gate read what it holds. A hook runs after that look and could stage, change or add to it, so a repository with a hook sends each commit to a Git review, and the merge that brings main in to the host's own question. Git LFS writes four hooks by itself and writes them back whenever it runs, so in a project that uses it every commit was asked, for good. It goes wrong the other way when a hook only looks like one of those four. So the four are told by their whole text, never by their names. On Codex a hook matters once more: a commit leaves the sandbox to be made, and its hook would leave with it.

### git-lfs-own-hooks-keep-no-commit-out
- en: In every case where the only hooks of a repository are those Git LFS writes itself, a commit and a merge are judged as in a repository without hooks.
- when: post-checkout, post-commit, post-merge and pre-push, any of them, in the repository's own hooks directory, each file's whole text the one git-lfs 3.8 writes for that name
- except: a text that differs by one byte; the same text under another name; any other executable file there that is no `.sample`; a `core.hooksPath` that leads to a hook, theirs too; a `hook.*` entry of the configuration; anything that cannot be read
- then: in every excepted case as before: the commit goes to a Git review, whose refusal names the hook, and the merge to the host
- tolerable: the text of another version of Git LFS is a hook like any other until the gate knows it. `git lfs pre-push` sends the files that the pushed pointers name, and the scan before a push reads the pointers only: what those files hold is not scanned, as it was not before

### the-commit-record-makes-says-which-hooks-it-leaves-out
- en: In every case where `record` makes the commit a Codex conversation of a Sonata project showed, and the project has a commit hook or asks for signed commits, the question, the report and `record`'s answer say that the hook does not run and the signature is missing.
- when: an executable `pre-commit`, `prepare-commit-msg`, `commit-msg` or `post-commit` in Git's effective hooks directory, a `hook.*` entry of the configuration, or `commit.gpgsign` on, as `show` finds them
- except: the hooks Git LFS writes itself; a hook that belongs to no commit (`pre-push`)
- then: the commit is made as it was shown, and nothing runs in place of the hook. A hook could change what the principal saw and approved, and a signature may ask for a passphrase no one is there to give, so neither is run for them: the principal decides with the line in view
- tolerable: a hook or a setting added between `show` and `record` is not said. Content another Git command stages while `record` makes the commit, and that is in no file, is lost with the staging area it refreshes: the commit and the files stay as shown

### codex-lets-what-the-person-approved-out-where-no-hook-runs-with-it
- en: In every case where a Codex call is exactly what the person approved in a Git review and asks only to leave the sandbox, the gate answers Codex's permission question for them, unless a hook of the repository would run with it.
- when: Codex closes `.git` and the network to its sandbox, so every commit, push, tag and `gh` call asks to leave it (`sandbox_permissions: require_escalated`, a `prefix_rule` or not); the call after the submitted answer, from the project or from the work tree its `workdir` names, in a conversation with a typed `$draft`, a mandate or neither; also after an attempt the sandbox stopped, which changed nothing the review compares and so uses nothing up
- except: a hook the commit, the push or the tag may run, as the mandate's commits read one (the hooks Git LFS writes itself are none); a call through a program that is no standard shell; one that asks for the network or another permission besides; Claude's `dangerouslyDisableSandbox`
- then: in every excepted case, and for a call that differs from the review, the gate gives no answer here, as before: Codex asks the person, and `codex exec` refuses. A commit differs once it is made, and a reply once gh says that it closed its issue, so one approval lets each out once
- tolerable: the person of a project with a hook of its own is asked once more for a commit they approved. A hook is often a file of the project that the sandbox lets a conversation write, and outside it that file could do what no review showed. The same push again sends nothing new and is let out again

| Case | Behaviour | Fixed by |
|---|---|---|
| the four hooks as git-lfs 3.8.1 wrote them (their SHA-256 in the test); `git commit` inside the mandate | allowed | `test_git_lfs_own_hooks_leave_the_commit_in_the_mandate_and_one_byte_else_does_not` in `CommitGrantTest`, tools/test_ddl_gate.py |
| one byte more in one of them; its text as `pre-commit`; another hook beside them; `core.hooksPath` on a directory that holds them | must go to its review, the hook named | the same test |
| `show` and `record` with `core.hooksPath` on a directory that holds `pre-commit` and `commit-msg`, a `post-commit` that is no executable, a `pre-push`, and `commit.gpgsign` on | the two hooks and the signature named in the question, the report and after the commit; a project with neither: no such line | `test_codex_in_sonata_the_question_says_which_hooks_and_signature_the_record_leaves_out` in `CodexSonataTest` |
| on Codex, the reviewed commit and then its push from a Card's work tree, each asking to leave the sandbox, with a typed `$draft` and without one; the commit again after the sandbox stopped it at `index.lock` | allowed | `test_codex_lets_exactly_the_reviewed_commit_and_push_leave_the_sandbox` in `GitReviewTest` |
| the same before the answer; with another message, place, contents or destination, a command beside it, a program for a shell, the network asked too; the commit a second time | must get no answer | the same test |
| the reviewed commit with an executable `pre-commit`, the reviewed push with a `pre-push`, in `core.hooksPath` | must get no answer outside the sandbox; allowed once the hook is gone | `test_codex_asks_the_person_where_a_hook_would_leave_the_sandbox_with_the_reviewed_commit` in `GitReviewTest` |
| the approved `gh issue close` with its reply, then with another reply, then after gh closed the issue | allowed; no answer; no answer | `test_codex_lets_the_approved_closing_reply_leave_the_sandbox_until_it_closed_the_issue` in `PushReviewTest` |

A fix acts only on these rows: it never lets a commit pass whose hook the gate did not know by its whole text.
