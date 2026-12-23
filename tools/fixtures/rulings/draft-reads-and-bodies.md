# Ruling: a draft lists pull requests, and a body is sent from the temporary directory it was written in

Under a `/draft` the person typed, or a mandate they approved, the conversation writes the Cards and the pull requests itself. The gate can go wrong in two ways. It can refuse a call that harms nothing: a list of the repository's pull requests that only reads, or a body the conversation wrote in its own temporary directory. Each costs the model one or two more calls and asks nothing of the person. Or it can let a call send what it should not: a body read from a place only the gate or the person writes (`.ddl/`, an adapter's or a Git directory, an instruction file, the notebook), or from anywhere else on the machine, would put on GitHub what nobody meant to send. So the gate widens a read under the /draft mandate, and the temporary directory for the calls that send a body of their own, under every mandate; every form that sends keeps its shape.

### a-draft-lists-pull-requests-without-naming-a-branch
- en: In every case where a conversation under the /draft mandate lists the pull requests of the mandate's repository with read options alone and names no branch, the gate lets it through.
- when: `gh pr list --repo <the notebook's ## GitHub repository>` alone in its command, with no option but the list's read options (`--state`, `--limit`, `--author`, `--json`, `--jq`, `--template`, `--web` and their short forms) and no `--head`; the conversation where the person typed `/draft` less than a day ago and typed no other command since; that repository private; Claude or Codex alike
- except: a child agent's call (the /draft mandate answers none); another option, another repository, a word that is not literal or a redirect to a file (refused for the call's form, as before)
- then: allowed, `DDL: inside the /draft mandate (pr)` (Codex: its confirmation step allows it); a list with `--head` is decided as before: a `card/<n>-<slug>` branch that changes nothing but the notebook and its history passes, any other branch is refused

### a-body-is-sent-from-the-temporary-directory-it-was-written-in
- en: In every case where a conversation that a mandate lets write a Card or a pull request gives the text with `--body-file` naming a file in its temporary directory outside the project, the gate reads that file as it reads a body file inside the project.
- when: `gh pr create` or `edit`, or `gh issue create`, `comment` or `edit`, on the mandate's repository (the /draft mandate's, a Run's, a Turn's or a Watch's), or the gate's `queue`, every other word as that mandate reads it; `--body-file <path>` resolves, links followed, to a regular file outside the project root and below `/tmp` or the hook's `TMPDIR`, unless that is the home directory or holds it; the lead's own conversation; Claude or Codex alike
- except: the file lies inside the project (it is read as before: allowed unless protected); it lies in neither the project nor the temporary directory; it is no regular file; a pull request a Git review creates, whose body file lies inside the project (its bytes are shown for the approval)
- then: the call is decided as it would be with the body file inside the project, and a Watch's text is read there for what it copies; a protected file inside the project gets `BODY_FILE_PROTECTED`, and a file anywhere else the call's form refusal naming `--body-file <path>`
- tolerable: a file below `/tmp` that another program wrote passes too: the hook cannot tell which conversation wrote it, and what it sends is the file the call names; so does a file of another project where the person set `TMPDIR` to a directory that holds their projects

| Case | Behaviour | Fixed by |
|---|---|---|
| `gh pr list --repo acme/app-prs --state open --limit 5 --json number,headRefName` under `/draft`, Claude or Codex | allowed | `test_a_draft_lists_pull_requests_and_sends_a_body_written_in_its_temporary_directory` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| `gh pr list --repo acme/app-prs --head card/12-args`, the proposal's branch | allowed, as before | the same test |
| `gh pr list --repo acme/app-prs --head main` | must stay refused | the same test |
| `gh pr create`, `gh issue create`, `gh issue comment` under `/draft` with a body file in the temporary directory | allowed | the same test |
| the same three with a body file outside the project and the temporary directory | must stay refused | the same test |
| the same three with a body file in `.ddl/`, a protected place | must stay refused | the same test |
| a Turn's or a plan's `gh pr create`, `gh pr edit`, `gh issue create`, `comment` and `edit` with a body file in the temporary directory | allowed | `test_a_body_written_in_the_temporary_directory_is_sent_under_every_mandate` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| the same with a body file elsewhere on the machine, or a link in the temporary directory that leads there | must stay refused | the same test |
| the same with a file of the person's in the home directory, where `TMPDIR` is set to it or to a directory that holds it | must stay refused | `test_a_temporary_directory_that_holds_the_home_directory_is_none` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| a push, `gh pr ready`, `gh pr merge` under `/draft` | as before: no form that sends is loosened | `test_a_draft_the_person_typed_lets_its_conversation_make_the_proposal_and_nothing_more` |

A fix acts only on the allowed rows: it never reads a body from a protected place or from outside the project and the temporary directory, and never refuses a list that only reads under the /draft mandate.
