# Ruling: a draft lists pull requests and sends a body written in its temporary directory

Under a `/draft` the person typed, the conversation makes its proposal itself: the Card, the branch, the draft pull request. The gate can go wrong in two ways. It can refuse a call that harms nothing: a list of the repository's pull requests that only reads, or a body the conversation wrote in its own temporary directory. Each costs the model one or two more calls and asks nothing of the person. Or it can let a call send what it should not: a body read from a place only the gate or the person writes (`.ddl/`, an adapter's or a Git directory, an instruction file, the notebook), or from anywhere else on the machine, would put on GitHub what nobody meant to send. So the gate widens a read and the temporary directory alone, for the three calls that send a body of their own, under the /draft mandate alone; every form that sends keeps its shape.

### a-draft-lists-pull-requests-without-naming-a-branch
- en: In every case where a conversation under the /draft mandate lists the pull requests of the mandate's repository with read options alone and names no branch, the gate lets it through.
- when: `gh pr list --repo <the notebook's ## GitHub repository>` alone in its command, with no option but the list's read options (`--state`, `--limit`, `--author`, `--json`, `--jq`, `--template`, `--web` and their short forms) and no `--head`; the conversation where the person typed `/draft` less than a day ago and typed no other command since; that repository private; Claude or Codex alike
- except: a child agent's call (the /draft mandate answers none); another option, another repository, a word that is not literal or a redirect to a file (refused for the call's form, as before)
- then: allowed, `DDL: inside the /draft mandate (pr)` (Codex: its confirmation step allows it); a list with `--head` is decided as before: a `card/<n>-<slug>` branch that changes nothing but the notebook and its history passes, any other branch is refused

### a-draft-sends-a-body-written-in-its-temporary-directory
- en: In every case where a conversation under the /draft mandate opens its pull request, makes a Card or comments on one with `--body-file` naming a file in its temporary directory outside the project, the gate reads that file as it reads a body file inside the project.
- when: `gh pr create`, `gh issue create` or `gh issue comment` on the mandate's repository, alone in its command, every other word as the /draft mandate reads it; `--body-file <path>` resolves, links followed, to a regular file outside the project root and below the hook's `TMPDIR` or `/tmp`; the same conversation and repository as above; Claude or Codex alike
- except: the file lies inside the project (it is read as before: allowed unless protected); it lies in neither the project nor the temporary directory; it is no regular file; the call is another verb (`gh pr edit`, `gh issue edit`); no /draft mandate is in force (a grant of a Run or a Turn reads a body only inside the project)
- then: the call is decided as it would be with the body file inside the project; a protected file inside the project gets `BODY_FILE_PROTECTED`, and a file anywhere else the call's form refusal naming `--body-file <path>`
- tolerable: a file below `/tmp` that another program wrote passes too: the hook cannot tell which conversation wrote it, and what it sends is the file the call names

| Case | Behaviour | Fixed by |
|---|---|---|
| `gh pr list --repo acme/app-prs --state open --limit 5 --json number,headRefName` under `/draft`, Claude or Codex | allowed | `test_a_draft_lists_pull_requests_and_sends_a_body_written_in_its_temporary_directory` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| `gh pr list --repo acme/app-prs --head card/12-args`, the proposal's branch | allowed, as before | the same test |
| `gh pr list --repo acme/app-prs --head main` | must stay refused | the same test |
| `gh pr create`, `gh issue create`, `gh issue comment` with a body file in the temporary directory | allowed | the same test |
| the same three with a body file outside the project and the temporary directory | must stay refused | the same test |
| the same three with a body file in `.ddl/`, a protected place | must stay refused | the same test |
| a Turn grant's `gh pr create` with a body file in the temporary directory | must stay refused: a grant reads a body only inside the project | the same test |
| `gh pr edit` or `gh issue edit` with a body file in the temporary directory | refused, as before | none: body_place widens the three calls alone |
| a push, `gh pr ready`, `gh pr merge` under `/draft` | as before: no form that sends is loosened | `test_a_draft_the_person_typed_lets_its_conversation_make_the_proposal_and_nothing_more` |

A fix acts only on the allowed rows: it never reads a body from a protected place or from outside the project and the temporary directory, never lets a grant of a Run or a Turn read one there, and never refuses a list that only reads under the /draft mandate.
