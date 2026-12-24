# Ruling: how a command that names gh is judged under a grant with `pr`

When the gate reads a shell command for a pull request or Card call, it can err in two directions: let a wrapped `gh pr merge` or `gh api` through to the host, or refuse a harmless command whose later words happen to read `gh api`. The person loses far less by a refusal (one retry, written differently) than by an agent merge or an API call, which leave the machine and cannot be taken back. So the gate errs toward refusing.

Exactly one merge form is allowed: `gh pr merge <N> --repo <R> --match-head-commit <head> --merge [--delete-branch]`, literal and alone, when the person answered Merge to that pull request at that head, or, from the lead conversation of a grant with `pr` for `<R>`, when another model's review left a verification record for that head and the pull request changes no notebook file. Every other merge form, and this one wrapped, stays refused.

| Command near the boundary | Behaviour | Fixed by |
|---|---|---|
| `gh pr merge` or `gh api` in any wrapped form (`command`, `env`, `sh -c`, a path, `xargs`, `find -exec`, an upper-case name) | refused | the wrapped-form tests beside `TurnPullRequestTest` in tools/test_ddl_gate.py |
| the one merge form above, literal and alone, after the answer Merge or with the verification record | allowed | the merge tests in `TurnPullRequestTest` |
| that merge form with another option, without `--match-head-commit`, or with `--squash` or `--rebase` | refused | the other-form merge tests in `TurnPullRequestTest` |
| `gh pr view 12 --repo <another repository>`, `gh issue list --repo <another repository>`, also in a loop, a pipe or a substitution, from the lead or a child agent | the host decides, as without a mandate: it only reads | `test_a_read_of_another_repository_is_no_call_of_the_mandate_and_the_host_decides_it` in `TurnCardTest` |
| the same with `-R`, an address, two repositories or a word the shell builds; any write there; `gh issue view 3 --repo <DDL's public repository>` | refused | the same test and `test_a_card_call_of_another_shape_is_refused` |
| `gh issue list --repo <the Card repository> …; for f in a b; do tail -5 /tmp/$f.txt; done`: a read of Cards in literal words beside reads that take nothing from it and give it nothing | judged as the `gh` read alone | `test_a_read_of_cards_beside_reads_that_have_nothing_to_do_with_it_is_judged_alone` in `TurnCardTest` |
| that read beside any other work (`git fetch`, Python that counts, a loop that removes files), where the read alone would pass | the rest is judged as if it were sent without the read | the same test |
| the same with a word the shell builds in the `gh` call, a `gh` in the other parts, a function, an alias, or a setting of `PATH`, `GH_REPO` and their like | refused | the same test |
| a plain `gh pr create|edit|close|view|list --repo <the ## GitHub repository>` | judged as before | the allow tests in `TurnPullRequestTest` |
| a Card or pull request call whose double-quoted text holds `\$`, a backquote behind `\`, `\"` or `\\` | read as the shell reads it, the character itself, and judged as the same text in single quotes; an unescaped `$` or backquote is refused and named | `test_a_body_the_shell_would_expand_is_refused_with_the_word_and_the_way_to_write_it` in `TurnPullRequestTest` |
| a command whose later plain words read `gh api` or `gh pr merge` (for example `git add gh api` with files named so) | may be refused; not a regression | none: write it so those words are quoted or not separate words |

A fix acts only on the protected rows; it never loosens the scan to admit the last row, nor admits a second merge form.
