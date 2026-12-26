# Ruling: what reviewers leave on a pull request's lines is read before the principal answers

GitHub's Codex reviews each pull request and leaves its findings on the lines. `gh pr view` shows none of them, and the gate let no `gh api` through, so the lead could not read them and most pitches did not say so: 43 of 112 merged pull requests carried remarks nobody had marked resolved (2026-12-23). The gate can err in two ways here: it can ask the lead for a line about a remark that was settled long ago, or it can let the principal answer without knowing that something is unread. The first costs the lead a sentence; the second costs a defect in main. So the pitch waits for the sentence.

### a-pitch-says-what-reviewers-left
- en: In every case where reviewers left remarks on the lines of a pull request that GitHub does not show resolved, its pitch is prepared only with one line on what they came to, and the question carries their number and that line.
- when: `prepare-report` with `pr`, a build or a proposal; the threads as GitHub's GraphQL gives them at that moment, whoever wrote them and at whatever head
- except: GitHub does not tell: the pitch is prepared, and the output's `note` asks the lead to say so in the question's consequence
- then: refused with how many there are, the command that reads them (for another project's pull request with its `--cwd`) and the field that carries the line; a pull request with none, or with every thread resolved, is asked as before
- tolerable: a remark that was fixed stays counted until someone resolves it on GitHub: the line says that it was fixed. A review that ends after the pitch was prepared is not seen

### remarks-only-reads
- en: In every case `remarks <pull request>` only reads, a pull request of the project's own `## GitHub` repository alone, and prints each remark between fences as data.
- when: a call from any conversation of the project, alone, in literal words
- except: a project without `## GitHub`, or words it does not know: nothing is read (exit 2)
- then: a head line with the counts, then each thread with its file, line, author and time; exit 1 when GitHub cannot be read. Which remark is resolved only GraphQL tells, and `gh api graphql` stays refused under a mandate: it writes as easily as it reads. On Codex, whose sandbox has no network, the call leaves it unasked under a mandate, as `cards` and `brief` do
- tolerable: GitHub is asked for the first 100 threads: past them the output and the question count what is left and say that it is on the page, and the lead reads it there

| Case | Behaviour | Fixed by |
|---|---|---|
| #31 with two threads not resolved, pitched without `pr.remarks` | refused, naming both the count and `remarks 31`; with the line, the question ends with the count and the line | `test_a_pitch_says_what_reviewers_left_on_the_lines_and_is_refused_unread` in `TurnPullRequestTest`, tools/test_ddl_gate.py |
| every thread resolved, or none | must be asked as before | the same test |
| GitHub's answer holds no threads | prepared, with a `note` | the same test |
| a remark whose text holds a fence and a command | printed inside a longer fence, under the line that says it is data | `test_what_reviewers_left_on_a_pull_requests_lines_is_printed_as_data` in `BriefTest`, tools/test_ddl_run.py |
