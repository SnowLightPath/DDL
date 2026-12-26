# Ruling: a mandate that commits and opens a pull request names the notebook and its history

The work of such a mandate ends by updating the notebook and its history, and a protected file is committed only where a path of the mandate names it word for word. Conversations left the two out, nobody said so, and the last commit was refused after the principal had approved the work: they were asked once more for what they thought they had approved. It could go wrong the other way too, if the gate covered both without a word: a mandate covers what its question showed. So the preparation says what is missing before the principal is asked, and the principal approves the two with the rest.

### a-mandate-with-commit-and-pr-names-the-notebook-and-its-history
- en: In every preparation of a plan's mandate that holds both `commit` and `pr`, the notebook and its history are named word for word in its paths, or the preparation is refused with the paths to add.
- when: `prepare-report` with a `grant`, a proposal's included, on Claude or Codex, in either language; the two paths are the ones the /draft mandate takes: the notebook the instruction file names and the history file it names, else `design-history.md` beside the notebook, also one that is not there yet
- except: a Turn's mandate; a mandate with one of the two classes or neither; a project that has no notebook; a file that an active mandate with `commit` of the conversation that prepares (the session its host names) names already; a grant recorded, or a report prepared, before this was asked: it is read, shown and used as it was written
- then: refused and nothing is prepared: `DDL STOP: grant.paths: a mandate with `commit` and `pr` names the notebook and its history, … add "design.md", "design-history.md" to grant.paths, exactly as written here, …`, with only the one that is missing where the other is named. A glob (`**`, `*.md`) names neither, and neither does `./design.md`, since the commit would be refused under each. A refusal about the `## GitHub` repository comes first
- tolerable: an active mandate counts though it may end before the new one: from then on the commit of the two is refused, as it was before. The question's line counts the paths and the report spells them out

### a-refusal-that-points-at-a-git-review-gives-the-commit-it-takes
- en: In every case where the gate refuses a commit and points at a Git review, it gives the commit in the form that review takes.
- when: a commit no mandate covers, or one that files staged outside the mandate or outside a typed `/draft` keep out; Claude or Codex alike
- except: a commit refused for its form or because nothing is staged: told as before, since neither needs a review. The files that keep out a commit that ends a merge are sent to no review: its own advice stays `git merge --abort`
- then: `… prepare-git-review (a commit as `git commit --cleanup=verbatim -m <message>`) …`, and after the staged files' names `… or prepare a Git review of `git commit --cleanup=verbatim -m <message>` to commit them as they are.`
- tolerable: a push's refusal says it too, since the two share the sentence. What the review reads stays as strict: a commit without `--cleanup=verbatim` is still refused there

| Case | Behaviour | Fixed by |
|---|---|---|
| `commit` and `pr` with `src/**`, `README.md`; with `**`; with `*.md`; with one of the two files | refused, the missing ones given; with them added as given, prepared, on both hosts and in both languages | `test_a_mandate_that_commits_and_opens_a_pull_request_names_the_notebook_and_its_history` in `PlanGitHubGrantTest`, tools/test_ddl_gate.py |
| a notebook and a history the instruction file puts elsewhere | those two paths are asked | `test_a_mandate_names_the_notebook_and_the_history_the_guidance_names` |
| `commit` without `pr`, `pr` without `commit`, neither, `card` alone; no notebook | must be prepared as before | `test_only_a_mandate_with_both_classes_needs_the_notebook_and_an_earlier_one_stays_valid` |
| a report prepared earlier without them, approved now | must load and be recorded | the same test |
| a narrower mandate while the conversation's first one, with `commit`, names both; the first ended, without `commit`, or another conversation's | prepared; refused | `test_a_second_mandate_of_the_conversation_whose_first_covers_the_notebook_needs_neither` |
| a Turn's mandate whose contract leaves the history out | must be prepared as before | `test_a_github_repository_is_checked_private_and_gives_the_turn_pr` in `TurnGrantTest` |
| a proposal's mandate, told, then approved with both: the work's commit and the notes' in the Card's work tree | allowed without a question | tools/fixtures/sentinels/test_proposal_names_the_notebook.py |
| each commit form a refusal names, with a message in its place, given to `prepare-git-review` | prepared the first time | `test_a_refusal_that_sends_a_commit_to_a_git_review_gives_the_form_the_review_takes` in `CommitGrantTest` |
| the refusal of a commit under a typed `/draft` with another file staged | must give the same form | `test_a_drafts_commit_refused_for_a_staged_file_names_it_and_what_the_draft_takes` in `TurnPullRequestTest` |

A fix acts only on what a preparation takes and what a refusal says: no commit passes that did not pass before, and other protected files (instruction files, CI, agent definitions) stay covered only where a path names them.
