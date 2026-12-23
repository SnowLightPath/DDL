# Ruling: a pull request whose commits main holds is asked no more, and its lead closes it

When pull requests are stacked and the uppermost is merged, main holds every one of them. GitHub marks as merged those it shows on main, and leaves open the one it shows on a Card branch: the brief went on asking the Principal to merge what was in, GitHub refused to move it onto main (it has no new commits), and the gate refused to close it without the answer Pass, which nobody gives to a change they merged. Asking again costs the Principal a question; closing a pull request that still holds something would hide it from them. So what counts is the commit alone: the fetched default branch holds the head, or it does not.

### a-pull-request-main-holds-is-not-pitched
- en: In every case where the fetched default branch of the project's repository holds the head of an open pull request, the morning brief does not ask it, and one line names it for its conversation to close.
- when: `brief`, also with `--pr`; the head as gh lists it now, looked for in the local Git of the project
- except: a head or a default branch this Git never fetched: the pull request is asked as before
- then: no pitch, not counted as waiting, `Already in main: DDL #41. Its conversation closes it`; another pull request is not said to be stacked on it, and the question to merge one does not name it among those that come in; once closed it is not counted as dropped by Pass

### a-pull-request-main-holds-closes-unasked
- en: In every case where the lead closes a pull request under a mandate with `pr` and the fetched default branch of its repository holds the pull request's current head, the gate asks for no answer Pass, whatever files GitHub lists for it.
- when: `gh pr close <n> --repo <R>`, with or without `--comment` and `--delete-branch`
- except: the head moved on GitHub to a commit main does not hold; nothing fetched tells it; the calls a `/draft` alone lets through, which keep their Pass; a branch another open pull request is built on, which is never deleted
- then: allowed for the lead of the mandate, and refused to a child agent, as every close is
- tolerable: main fetched before the merge: the close is refused as before until `git fetch`. Main rewound on GitHub by a force push after the fetch still reads as holding the head: a closed pull request reopens, and its branch stays unless the call deletes it

| Case | Behaviour | Fixed by |
|---|---|---|
| #31, #33 and #32 stacked, #32 merged; #33, on a Card branch, is still open | not asked; named in one line; #35 above it is not said to bring it in | `test_a_pull_request_whose_commits_main_holds_is_named_for_its_lead_and_not_asked` in `BriefTest`, tools/test_ddl_run.py |
| the same pull request changes `design.md` | closes without an answer; a later head needs the answer Pass again | `test_a_pull_request_whose_head_main_holds_closes_without_an_answer` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| a pull request that changes the notebook, its head not in main | must still need the answer Pass | the same test; `test_pass_lets_a_pull_request_that_changes_the_notebook_close_at_its_head` |
| the question to merge a pull request built on one that is in main | does not name it | `test_a_merge_question_names_the_open_pull_requests_its_branch_would_bring_in` |

A fix never lets a pull request close unasked by the files or the title it shares with something merged: only main holding its head does.
