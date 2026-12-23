# Ruling: a renamed file counts under its old name, and a rule line ends a paragraph

Two readings missed what stood in front of them. GitHub lists a renamed file under its new name alone, so a pull request that renamed `CLAUDE.md` to `notes.md` looked like one that touches no instruction file, and the lead could merge it without asking. And the outline of the notebook read a paragraph on through a `***` line into the next paragraph, so one sentence appeared twice. Merging something the person should have decided costs more than one question, so where the old names cannot be read the pull request waits for the person.

### a-renamed-file-counts-under-its-old-name
- en: In every case where the gate decides from a pull request's files whether the lead may merge or close it without the person's answer, a file the pull request renames or deletes counts under its old name too; where the old names are needed and cannot be read, the pull request is not merged or closed unasked.
- when: a merge without an answer Merge (the notebook, the instruction files, the gate's rules file), or `gh pr close` under a grant with `pr` (the notebook); `gh pr view` marks a file as renamed, or an older `gh` gives no kind of change; the old names come from local Git, the files gone between where the head left the fetched default branch and the head, and for one built on another branch those gone since that branch too
- except: every file has a kind of change and none is a rename: GitHub's list is then complete and no Git read is made; a merge the person answered, which was asked with the change in view
- then: held as a change to that file. Unread: the merge waits for the build pitch and the close is refused, both saying to run `git fetch` and send the same call again
- tolerable: a pull request built on another one counts what the lower one renames too, since both are read from the default branch: one question more. The brief's reading of a pull request that changes the notebook alone still goes by GitHub's list: it only chooses which question the person gets, and never merges anything

### a-review-names-a-renamed-rules-file
- en: In every case where a review lists the files a change touches, a renamed file is listed under both names, so that a rename of the gate's rules file or deciding file still opens the check of the gate's verdicts.
- when: `turn review` of a delivered version
- then: both names in the list, and the check of the verdicts (or the line saying that it could not run)

### a-rule-line-ends-a-paragraph
- en: In every case where the outline reads a paragraph of the notebook, a thematic break (three or more `*`, `-` or `_`, blanks between them allowed, at most three blanks before them) ends it, and one that stands before the first paragraph is passed over.
- when: a scene's later paragraph, an item's bold opening that wraps, the first sentence of a scope's or a principle's section
- except: a line of `-` signs without blanks between them directly under a paragraph: Markdown reads it as a heading's underline, and the outline reads on through it as before
- then: the paragraph's own words, once, and the next paragraph on its own line
- tolerable: the first paragraph of any other section is carried as it stands up to a blank line, a rule line with it: nothing appears twice there

| Case | Behaviour | Fixed by |
|---|---|---|
| a pull request that renames `CLAUDE.md`, `design.md` or the gate's rules file, cleared by another model, Card said in the Turn | not merged unasked, naming what it changes | `test_a_renamed_file_counts_under_its_old_name_for_a_merge_or_close_unasked` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| the same with a rename of an ordinary file | merges as before | the same test |
| a rename whose commits are not in the local repository | not merged and not closed unasked, saying to fetch | the same test |
| `gh pr close` of a pull request that renames `design.md` | needs the answer Pass | the same test |
| a pull request without a rename, its head not fetched | must merge or close as before | `test_the_lead_merges_unasked_at_a_head_another_models_review_cleared`, `test_pass_lets_a_pull_request_that_changes_the_notebook_close_at_its_head` |
| a review of a change that renames the gate's rules file | lists both names | none: one Git option (`--no-renames`) |
| a paragraph without a full stop, then `***`, `* * *` or `___`, then a paragraph | two lines in the outline, one for each | `test_a_rule_line_ends_a_paragraph_of_the_outline` in `OutlineTest`, tools/test_ddl_gate.py |
| a paragraph, then `---`, then a paragraph | must stay as it was | the same test |

A fix never makes the gate ask about a pull request whose files GitHub lists completely, and never changes the outline of a notebook that has no rule line inside a paragraph.
