# Ruling: which hooks keep a commit out of the mandate

A commit inside the mandate passes without a question because the gate read what it holds. A hook runs after that look and could stage, change or add to it, so a repository with a hook sends each commit to a Git review, and the merge that brings main in to the host's own question. Git LFS writes four hooks by itself and writes them back whenever it runs, so in a project that uses it every commit was asked, for good. It goes wrong the other way when a hook only looks like one of those four. So the four are told by their whole text, never by their names.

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
- then: the commit is made as it was shown, and nothing runs in place of the hook. A hook could change what the person saw and approved, and a signature may ask for a passphrase no one is there to give, so neither is run for them: the person decides with the line in view
- tolerable: a hook or a setting added between `show` and `record` is not said. Content another Git command stages while `record` makes the commit, and that is in no file, is lost with the staging area it refreshes: the commit and the files stay as shown

| Case | Behaviour | Fixed by |
|---|---|---|
| the four hooks as git-lfs 3.8.1 wrote them (their SHA-256 in the test); `git commit` inside the mandate | allowed | `test_git_lfs_own_hooks_leave_the_commit_in_the_mandate_and_one_byte_else_does_not` in `CommitGrantTest`, tools/test_ddl_gate.py |
| one byte more in one of them; its text as `pre-commit`; another hook beside them; `core.hooksPath` on a directory that holds them | must go to its review, the hook named | the same test |
| `show` and `record` with `core.hooksPath` on a directory that holds `pre-commit` and `commit-msg`, a `post-commit` that is no executable, a `pre-push`, and `commit.gpgsign` on | the two hooks and the signature named in the question, the report and after the commit; a project with neither: no such line | `test_codex_in_sonata_the_question_says_which_hooks_and_signature_the_record_leaves_out` in `CodexSonataTest` |

A fix acts only on these rows: it never lets a commit pass whose hook the gate did not know by its whole text.
