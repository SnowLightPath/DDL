# Ruling: how a command that names gh is judged under a grant with `pr`

When the gate reads a shell command for a pull request or Card call, it can err in two directions: let a wrapped `gh pr merge` or `gh api` through to the host, or refuse a harmless command whose later words happen to read `gh api`. The person loses far less by a refusal (one retry, written differently) than by an agent merge or an API call, which leave the machine and cannot be taken back. So the gate errs toward refusing.

Exactly one merge form is allowed: `gh pr merge <N> --repo <R> --match-head-commit <head> --merge [--delete-branch]`, literal and alone, when the person answered Merge to that pull request at that head, or, from the lead conversation of a grant with `pr` for `<R>`, when another model's review left a verification record for that head and the pull request changes no notebook file. Every other merge form, and this one wrapped, stays refused.

| Command near the boundary | Behaviour | Fixed by |
|---|---|---|
| `gh pr merge` or `gh api` in any wrapped form (`command`, `env`, `sh -c`, a path, `xargs`, `find -exec`, an upper-case name) | refused | the wrapped-form tests beside `TurnPullRequestTest` in tools/test_ddl_gate.py |
| the one merge form above, literal and alone, after the answer Merge or with the verification record | allowed | the merge tests in `TurnPullRequestTest` |
| that merge form with another option, without `--match-head-commit`, or with `--squash` or `--rebase` | refused | the other-form merge tests in `TurnPullRequestTest` |
| a plain `gh pr create|edit|close|view|list --repo <the ## GitHub repository>` | judged as before | the allow tests in `TurnPullRequestTest` |
| a command whose later plain words read `gh api` or `gh pr merge` (for example `git add gh api` with files named so) | may be refused; not a regression | none: write it so those words are quoted or not separate words |

A fix acts only on the protected rows; it never loosens the scan to admit the last row, nor admits a second merge form.
