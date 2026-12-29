# Ruling: the gate's rules, in every case

The gate answers every tool call in a DDL project with one of four verdicts: allow, deny, leave it to the host (print nothing), or warn once. Each rule below says, for every case, which verdicts the gate may give. A case is one value of every axis in the table at the top; the gate's reading part turns what it reads (the conversation record, the ledger, the mandates, Git, GitHub) into those values, and its deciding part is one table from the values to the verdict.

`python3 tools/ddl_gate.py validate --rules` checks every rule in every case of that table and returns the smallest case that breaks one, two rules that ask for opposite verdicts in one case, and a case the table gives no verdict. A rule whose axes the table does not have yet waits for its family: it is listed, not counted as proven. What the reading part promises (Reading facts) and how it reads (How the gate reads) are checked by examples and Sentinels, never called proven.

Each rule is one section: `when` (every `axis=value`, `/` for any of several values), `except` (alternatives separated by `|`, each like `when`), `then` (the verdicts allowed: `allow`, `deny`, `host`, `warn`), and `tolerable` where a boundary may err one way. A rule that does not name `gate-run` speaks of a gate that runs to its decision (`gate-run=ok`); what a gate that fails says is a-broken-gate-fails-open-with-a-notice's. A fix that changes a rule's sentence or condition is a change of the rule, decided before the code changes. A new finding about a decision the table holds becomes a rule here before its fix, and no example test is added for it; an example test is added only where a decision does not reduce to the table (a reader, Git, GitHub).

## Axes

| Axis | Values | What the gate reads | Family |
|---|---|---|---|
| event | pre-tool-use, permission-request | which hook asks: every call, or Codex's own confirmation step | composition |
| host | claude, codex | the host the hook runs for | composition |
| project | ddl, member-elsewhere, none | whether the working directory is in a DDL project; outside one, whether the session is a member of a Run | composition |
| shell | yes, no | whether the call is a shell command | composition |
| peer-rule | none, refuses | the rules of a Run's members: only the lead asks, records and sends; mail only as oneself; the gate's own files; Turn and Watch calls by their own conversation; a Card's work tree inside the project | composition |
| restart-lead | none, refuses | a main conversation's join as the lead of a Run it already took over from a lead whose conversation ended | composition |
| resource-rule | none, refuses | a call to a resource that only mandates of other conversations name | composition |
| provisional-hold | none, refuses | a provisional question the calling conversation asked is unanswered and the call may leave the machine | composition |
| review | none, matched, unmatched | the call is a Git exit (commit, push, tag, a pull request or issue the review names) and a reviewed proposal the principal approved matches it, or none does; matched too for the deletion of a label the principal approved by name (label-deletion) | composition |
| record | waiting, open, unreadable, error | whether a question waits for the principal's answer, read from the conversation record and the marker (open for a call that acts only apart from what every waiting question holds, and, where only reports that ask nothing stand, for a Git step a mandate's work begins with); error: the reading failed | composition |
| question | none, refuses | the call asks a question that is not the prepared one, unchanged and current | composition |
| writes | yes, no | whether the call may change something; after a report that asks nothing, a read of the gate's own, of Cards or in Python changes nothing, and neither does the start of an agent that holds no writing tool | composition |
| preparation | yes, no | the call is the gate's own preparation of a report or a Git review | composition |
| pitch-page | yes, no | the call only opens pages to look at beside the question, each one of a pull request a waiting question pitches or a local page file (a page, document or image) | composition |
| page-step | none, allows | beside a waiting question, a Codex call that asks only to leave the sandbox opens the one page of a pull request of the repository of a mandate with `pr` or a typed `/draft` (codex-lets-out-the-page-a-pitch-opens) | composition |
| held | stays, goes-on | beside questions that each hold items, or reports that ask nothing and hold none, the call is mandate work clear of the held files and Cards | composition |
| keep-exit | no, yes | the gate's `keep` wraps an exit | composition |
| watch-scan | none, refuses | a Watch's Card carries what it watches, or cannot be checked, or the Watch changes a Card's role label | composition |
| commit-mandate | none, allows | a plain commit inside a mandate with `commit` | composition |
| card-push | none, allows, refuses | a push of a Card branch inside a mandate with `pr` | composition |
| draft-exit | none, allows | a commit or push of the proposal under a typed `/draft` | composition |
| push-form | none, refuses | Codex's push in a form its confirmation cannot read | composition |
| ledger-write | none, refuses | the call writes what only the gate writes (the ledger, the kept outline, the gate's state and store) | composition |
| queued-hold | none, refuses | the call touches a file, Card or work tree an unasked queued question holds | composition |
| pin-step | none, allows | a step between a reviewed push and its pinned commit | composition |
| warned | no, yes | the session was told once already that its record cannot be read | composition |
| holder | none, refuses | the call changes a Card another live conversation holds | composition |
| unfinished | none, refuses | where the notebook's `## GitHub` names a private repository, the call opens a pull request there as a draft or turns one back into a draft, or it opens, opens again or marks ready one of a Card whose notebook on that branch still marks a sentence of the Card as planned, or of whose items in an open Run other than a Turn's one that writes, verifies or explores is neither done nor dropped | composition |
| merge-answer | none, allows, refuses | the one merge form, after the principal's Approve or a cleared head | composition |
| main-intake | none, allows, refuses | bringing main in under a mandate with `pr` | composition |
| queue-call | none, allows, refuses | the gate's `queue` | composition |
| mandate | none, allows, refuses | what the active mandates say of the call | composition |
| draft-mandate | none, allows, refuses | what a typed `/draft` says of a call no mandate allows | composition |
| own-reading | no, yes | the call is one call of the gate alone in its command, one that only reads also behind a `time` or `timeout <seconds>` or in a subshell of its own, run inside the project from the conversation itself, no child agent, by its path as the protocol writes it or written out, in literal words, asking for nothing more than to leave Codex's sandbox: `status`, `clock`, `cards`, `conversations`, `brief`, `report`, `resources`, `remarks`, `context`, `watch open` without `--projects`, one of these words or a `prepare-` one with `--help` alone, or `prepare-report` or `prepare-git-review` with its input in a quoted here-document, or `agreed --words`, which keeps a yes the principal typed; not one that keeps a setting or a record (`clock --morning <H:MM>`, which without its value only asks, `clock --zone`, `brief --most`, `context --observe`), nor a `prepare-git-review` that builds an edition (`project`) or asks to leave the sandbox | composition |
| pitch-card | none, refuses | the call writes a project file or the notebook on a Card's branch, commits on or pushes one, opens or changes its pull request, or edits, closes, opens again or comments on its issue, and that Card is not its conversation's own (named there by the principal or by its question, held, made or already pitched there; without any, a branch no other conversation holds is taken), while the work there is a pitch and no mandate the principal gave reaches it | composition |
| agreed-sentences | none, refuses | a commit on a Card's branch, while the principal takes part, puts in, rewords or takes out a sentence of `## Experience` that nothing they said yes to shows whole | composition |
| agreed-plan | none, refuses | an edit, or a shell write that can be placed, of a project file but the notebook and its history, while the principal takes part, in a conversation whose latest typed command is `/draft` or `/realize`, or which has a yes of theirs and no command, before they said yes to a plan there | composition |
| sandbox-escape | no, yes | the call asks to run outside the host's sandbox or with more permissions | composition |
| question-asked | none, plain, with-id, batch | the call asks no question, a question without an ID line, Claude's 2 to 4 questions under a queued report's ID, or another question with an ID line | stop |
| prepared | unchanged, unknown, stale, changed, unprovable, superseded, settled | the asked question against its preparation: unchanged, nothing prepared under its ID, prepared before the session's last epoch, another question, a Git review whose commit or push would be refused after the answer for what the environment gives Git, a queued Git review no longer the current one, or one answered meanwhile | stop |
| hold | total, items, exit-gate | what the waiting questions hold: everything, named items (none of them, by an empty list), or only exits | stop |
| held-mandate | none, allows | beside held items, a mandate allows the call as an edit, a test or a check that names its paths, and it is no exit and writes nothing only the gate writes | stop |
| held-kind | none, allows | beside a hold, what an open record allows the call is of a kind that goes on (beside a queued Git review no push or exit; in a Turn its commit, Card and pull request calls, Delivery and the gate's calls) | stop |
| held-turn | no, yes | beside held items, a Turn's mandate reaches the call | stop |
| held-staging | none, allows | beside held items in a Turn, staging or a merge in the work tree of a Card no hold names, under a mandate with `commit` | stop |
| held-path | clear, held | the call's paths, working directories and Cards against the held items, their dependents, their Cards and those Cards' work trees (an item's files only in the work tree it is built in) | stop |
| queued | none, holds | for an edit that names its targets or a command, an unasked queued question that holds items | stop |
| queued-path | clear, held | the call's targets and Cards against what the queued questions hold (an item's files only in the work tree it is built in) | stop |
| leaves | no, yes | the call may leave the machine (a command that may send and is no Validation command, a connector, an outward tool) | stop |
| provisional | none, open, unreadable | for a call that may leave the machine (a command, a connector, an outward tool), an unanswered provisional question of the project; none for any other call | stop |
| asker | mine, others | of the open provisional questions, one the calling conversation (or the conversation whose worker it is) asked, or one no conversation is named for; others when only other conversations asked them | stop |
| exit-kind | other, git-write, tag, pull-request, issue-reply | the shell call as the Git review reads it: a visible Git write (a commit, a push and their low-level forms), a command with no such write that names `tag`, a plain `gh pr create`, a plain `gh issue close` with its reply, a Field note, or any other write of an issue on DDL's public repository (from an open Watch's conversation, any write there but the receipt label); other for a call that is no Git exit, one commit in a repository outside every DDL project that has no remote and holds no submodule among them (a-commit-outside-every-ddl-project-is-no-exit) | exit |
| review-state | matches, differs, absent, unreadable | the call against the Git review the principal approved: it holds this operation exactly, in the Git state as it is; the call, the Git state or the review's files differ from what it recorded (contents, message, branch, destination, the commits a push sends, a pinned gitlink, an edition); no submitted answer of the principal's approves a review that holds it (none recorded, a child agent's call, another question or option answered, a review older than the session's epoch, a queued one no longer current or not the lead's; for a tag, a pull request or an issue reply, no approved review holds one; a write on DDL's public repository that none holds reads as differs, and is refused); it could not be read or checked within the hook's time | exit |
| label-deletion | none, approved | the call is `gh label delete <name> --repo <owner>/<repo> --yes`, alone, in these literal words, through a standard shell, and the principal approved, in this conversation, a prepared question whose `confirm` names that repository (the project's Card repository, as the preparation checked) and that label, said nothing after that answer, and the label was not deleted under that approval yet (approved); none for anything else, for a child agent's call, and while the conversation record cannot be read | exit |
| push-shape | plain, other | on Codex, a shell command holding a push in a form its own confirmation cannot read as one plain `git push` (other); plain for any other Codex shell call, and under a mode that waives that confirmation | exit |
| pin-call | none, step | the call is a step between a reviewed push and its pinned commit in an approved Git review (the submodule's update, the fetch and checkout of the pushed commit, its add), asking nothing outside the sandbox | exit |
| shell-call | plain, other | the shell call runs through a standard shell and asks nothing outside the sandbox, as a mandate's classes read one | exit |
| commit-form | plain, other | the command as a mandate reads a commit: `git commit -m` or `-F` with a message (after a `git add <path>… &&` and lines that only write files, by `cat` with a quoted here-document or Python that names them, and before commands that only read, too: commit-in-one-call.md) on a branch of this project's repository or its second Git directory, with no cherry-pick, revert or rebase under way, under a grant with `commit`; or the commit that ends bringing into a Card branch main's tip or, with `commit`, another Card branch's | exit |
| commit-hook | none, present | a hook the commit or the merge may run, or one that cannot be ruled out; those Git LFS writes itself, unchanged, are none (commit-hooks.md) | exit |
| staged | inside, outside | the paths the commit stages (and a `git add` right before it, a directory by the files Git would stage from it) against the mandate's paths: all covered, a protected file only where a grant names it, committed from its own work tree or into a Card's work tree below the ledger that `git -C` names; or not (nothing staged, a path no glob covers, a protected file staged in another work tree, a directory whose files cannot be told, a line before the commit that writes a file outside the mandate or one the commit is judged by) | exit |
| push-call | none, card-push, card-delete | a plain push of one Card branch of this repository to the repository a `pr` grant's `## GitHub` names, or its deletion there; none for any other call or push | exit |
| approved-head | stands, changes | a push of a Card branch would add to its open pull request, which the principal's latest answer approved, a commit that is no merge of main (changes), while no review's finding in ordinary use keeps that pull request from going in as it is; stands for every other push, and when GitHub does not tell | exit |
| notebook-changed | yes, no, unreadable | what the Card branch a push deletes, or the pull request a merge unasked merges, changes against main holds the notebook or its history (or too many files to tell; under the /draft mandate every deletion counts so), or, for that pull request, an instruction file (`CLAUDE.md` or `AGENTS.md` in any letter case and directory, or a name that ends in `-CLAUDE.md` or `-AGENTS.md`); or that cannot be read | exit |
| answer | merge, pass, other, none | the principal's latest answer, in whichever conversation of the project, to that pull request's head (a merge) or that branch's tip (a deletion), when this conversation may act on it: it was given here, to one whose Card this one holds now, or in another project; an earlier answer given here never stands in for a later one elsewhere. Of a merge: merge for Approve, other for any other answer, none without one. Of a deletion: pass for one that lets the branch go (Pass to its Card's proposal, a Pass an older version recorded at that commit whatever pull request it was given to, or Don't approve, at the tip or at a commit of the same pull request the tip holds, once the Card is closed), other for Don't approve, in whichever conversation, while the Card is open or gh cannot tell, merge for Approve, none for any other and without one. For a merge, merge also when Approve was answered to an earlier head that carries to it (main brought in, the change the principal saw the same but for what main holds now, and, where the pull request's change differs, another model's review of the new head: Ruling merge-answer-carries.md) | exit |
| stacked | yes, no, unreadable | another open pull request is built on the branch a call deletes, or gh cannot tell; for a merge, yes too while GitHub shows the pull request itself built on another branch than the default one, or when the Card branch it was built on as it was approved, or is now, has its own pull request closed without being merged and the head holds work of it that main does not (unreadable when gh cannot tell) | exit |
| merge-form | other, canonical | the call is the one merge form `gh pr merge <N> --repo <R> --match-head-commit <head> --merge`, alone and literal, through a standard shell, asking nothing more than to leave Codex's sandbox (canonical); anything else | exit |
| answer-head | current, moved | an Approve answered in another project's conversation is still for the pull request gh shows open at that head (or it was answered here); or it moved | exit |
| merge-order | none, refuses | another open pull request that enters main (answered Approve, or a cleared fix the principal said in a Turn) is ahead of the merge in the order of a file both change: a stacked one's lower first, then the answered ones by the time of the answer, then the cleared fixes by the time they were cleared, a Watch's order winning but never putting an answered one after an unanswered one; none for no such pull request, and when the order cannot be read | exit |
| merge-turn | yes, no | a Turn grant the caller leads names the pull request's repository | exit |
| cleared | yes, no | another model's Impact review cleared the head (its verification record) | exit |
| other-answer | no, yes | the principal answered that head with anything but Approve, in any conversation | exit |
| pr-head | same, moved, unreadable | the pull request's head as gh reports it now, against the head the merge names | exit |
| rules-changed | no, yes, unreadable | what the pull request a merge unasked merges changes from where it left main changes or removes a rule of this file (its sentence or condition; adding rules changes none), or that cannot be read | exit |
| unwritten | no, yes, unreadable | what the verification record of the head a merge unasked merges says of its reviews: one of them named something the person now sees, does or gets that no Experience sentence says (yes), whatever a later one says; they named none (no); or the record does not say (unreadable: a review made before reviews were asked, or one that did not answer) | exit |
| said | yes, no | the pull request's branch is the Card's the principal said in the live Turn the caller leads | exit |
| intake | none, main | the call is a `git fetch` or `git merge` that may bring main in, asking nothing outside the sandbox | exit |
| intake-place | ours, other | bringing main in, in its one form, in this project's repository, from the remote whose URLs name a `pr` grant's repository, with no merge under way | exit |
| draft-form | none, commit, push, delete | a commit or push of the proposal, or the deletion of its branch, as the /draft mandate reads it; none for a child agent | exit |
| typed-draft | in-force, none | the /draft mandate of this conversation: `/draft`, or `/ddl` in a project that runs as Symphony, typed here less than a day ago, the notebook's `## GitHub` repository private | exit |
| mandate-call | edit, shell, other | the call as the active mandates read it: an edit (Claude's Edit, MultiEdit and Write, Codex's apply_patch), a shell command run through a standard shell, or anything else, which no mandate answers | mandate |
| grant | none, reaches | an active mandate reaches the conversation (it asked it, is a member of its Run, leads the Turn it was added to, or is a child of any of these): any mandate for the mandates' own answers; for a Git exit, one with the classes it needs (`commit` or `pr` for a commit; `pr` with a `## GitHub` repository for a Card push, a merge unasked or bringing main in) | mandate |
| edit-scope | named, deletion, unnamed, elsewhere | an edit's targets: named, from a working directory inside the project and not protected; a deletion of a file; no target the gate can read; or named from a working directory outside the project or protected | mandate |
| edit-target | in-paths, outside-paths, protected, outside-root | one target of an edit, resolved: a path a reaching mandate's globs match; one inside the project no glob matches; a protected file (Git's, CI's, the ledger, an agent's or editor's settings, an instruction file outside a Card's work tree, the notebook or its history); a path outside the project or its top itself | mandate |
| turn-section | none, unchanged, changed | an edit of a protected file a Turn mandate names (the notebook or its history): its lead conversation's edit that keeps `## Turn`; an edit that changes that section, or on Codex cannot be read so, from anyone; none for no such mandate or another conversation. In a Card's work tree, an edit of the instruction file whose `→ DDL-PROTOCOL` line makes the tree a DDL project, which a reaching mandate's glob covers: unchanged when it keeps that line, changed when it drops it or cannot be read so; none without such a glob | mandate |
| keep-cwd | here, moved, elsewhere | the gate's `keep --cwd <dir>` alone: no such call; the call moved to that directory in a DDL project, decided as run there; a directory keep refuses or outside every DDL project | mandate |
| turn-command | none, delivery, rollback, refused, held, gathering | a shell command against a Turn mandate's Delivery and Rollback, as the run's rules read it: that exact text from the Turn's lead (delivery, rollback); from a child agent or another conversation, in another interpreter, with an exit inside, or a lead-only command inside a pipeline or `keep` (refused); such a lead-only command beside a held question (held); the command that gathers the records of use of the Watch the conversation has open (gathering: watch-gathers); none for anything else | mandate |
| read-only | no, yes | the whole command only reads | mandate |
| cwd | inside-root, elsewhere | a shell command's working directory: inside the project and not protected, or elsewhere | mandate |
| validation-text | exact, other | a mandate with `check` reaches, no question holds items, and the command is a Validation command of the notebook word for word, with nothing in it that keeps it from being a check | mandate |
| command-form | literal, here-document, other | the command's text with the gate's quoted `$HOME` spellings read as the gate: literal segments; the first line of a quoted here-document, whose body is data; or a text the gate cannot read literally. Here-documents that only write, in the temporary directory, the body files the command's own `gh` calls send are read as those files and left out of the text (Ruling draft-reads-and-bodies.md) | mandate |
| gh-refusal | none, refuses | under a mandate with `card` or `pr`, the command's gh calls as the run's rules read them: `gh pr merge` in any form, `gh api` but a plain read, an alias or extension, a word of gh the gate does not know, gh in a word the shell builds, a Card, pull request or `gh event` call anywhere but as a segment of its own, or a read of another repository in a command that writes a file but in a temporary place of no project (refuses); none for anything else and without such a mandate | mandate |
| segments-before | none, read, gate, class, host | the answer so far of the command's segments before the one read: none ran; they named nothing; one gate subcommand alone; classes, or a gate subcommand after another segment; one of them is the host's (a command of any length is its last segment read after one of these, with segments-moved) | mandate |
| segments-moved | start, moved | whether a `cd` among the segments before the one read moved the segments after it | mandate |
| segment-form | blank, unparsable, card, pr, redirect, plain | one segment of the command: empty; words that cannot be split; a Card or pull request call alone, under a mandate with that class, but not one that only reads another repository than the mandate's (`view` or `list` of issues, labels or pull requests, the repository named by one literal `--repo`; the issues of DDL's public repository stay a Card call); card too for a `gh event` call, which any caller may make as it may read a Card; a redirect that may write or send, or no words; or a plain command | mandate |
| gh-call | allows, refuses | a Card or pull request call alone in its segment, as the run's rules read it: the mandate's lead's call in the one shape its verb takes, or refused | mandate |
| command-class | validate, keep, cd, ssh, read, resource, class, gate, other | one plain segment, read in this order: the gate's `validate` or `keep` in the form each reads, `cd`, ssh in its one form, a read, the gate's `remote`, `measure` or `service`, a class form (build, test, check, snapshot), a gate subcommand that needs no class; or anything else, those words in other forms among it | mandate |
| kept-form | check, class, other | the words the gate's `keep` runs: a Validation command word for word (the call alone with no redirect, under a mandate with `check`, no question holding items), a class form `keep` may run, or anything else | mandate |
| form-paths | inside, outside, leaves | the words of a class form, from every working directory: every path they name inside the project (or a temporary directory for a written file), no protected file in a guarded form; one outside; or a check that reaches outside the machine | mandate |
| class-granted | yes, no | every class the form names is in a reaching mandate | mandate |
| ssh-reach | covered, host, outside, exit | `ssh <machine> <command>` against the mandates and the resource table: a covered machine; a resource that asks each run, or a table that cannot be read; a machine no mandate covers so; a remote command that names an exit | mandate |
| remote-reach | covered, host, exit | the gate's `remote`, `measure` or `service`: a covered resource with `remote-run`, no input, its files inside the project or a temporary directory; anything less; a remote command that names an exit | mandate |
| cd-place | inside, elsewhere | the directory a `cd` names, from every working directory: inside the project and not protected; or elsewhere, another form too | mandate |
| validation-checks | read, unreadable | the notebook's checks the gate's `validate` would run, or a notebook that cannot be read | mandate |
| check-answer | allows, refuses, none | what one check the gate's `validate` would run gets, decided as `keep -- <its words>` alone | mandate |
| draft-request | none, card, pr, close, other | a shell command as the /draft mandate reads it: a Card call or a `gh event` call alone, or such reads alone; a command of any shape that reads another repository and writes a file but in a temporary place of no project, by what it reads; a pull request create, edit, view, diff or list; its close; `gh pr merge`, a `gh api` that may write or another verb; none for a child agent's call, one that asks for more than to leave Codex's sandbox and anything else | mandate |
| draft-answer | allows, refuses | the proposal's Card or pull request call under the /draft mandate, as the run's rules read it (a close only after the principal's Pass to its head); refuses for a read of another repository in a command that writes such a file | mandate |
| branch-changes | notebook-only, more | what the proposal's branch changes against main: the notebook and its history alone (also a pull request list that names no branch, which only reads), or more (also another call that names no `card/` branch) | mandate |
| draft-elsewhere | no, yes | the /draft's call, or one of its several Card reads, only reads another repository than the /draft mandate's, as segment-form tells such a read | mandate |
| queue-request | none, child, queue, other | the gate's `queue` alone in literal words: the conversation's, with `--body-file` and `--title`, or `--card` and at most `--withdraw`; a child agent's, whatever its words; one whose words the gate does not read; or no such call | mandate |
| queue-body | inside, other | the `--body-file` of a `queue` call: a file a Card's body is read from (inside the project and not protected, or in the temporary directory), or anything else | mandate |
| reviewed-exit | stays, leaves | a call that is exactly what the principal approved, asking at Codex's confirmation step only to leave the sandbox: through a standard shell, and for a commit, a push or a tag where no hook of the repository may run with it, those Git LFS writes itself aside (leaves); stays otherwise, and when that cannot be read (commit-hooks.md) | exit |
| own-watch | none, own | a call a mandate allows as the gate's own alone, asking at Codex's confirmation step only to leave the sandbox: one call of the gate's `watch` with nothing beside it, from the conversation itself, no child agent, whose Watch is open in the project, or `watch open` from the one that asked a Watch's mandate still active there (own); none for any other | mandate |
| role | lead, child-agent, other-conversation | the calling conversation toward the mandates that cover the call: their lead (a mandate reaches it as its lead, the call made it the lead of a Run that named none, or it asked a plan's mandate from which no Run has started yet and no started Run of one it asked covers the call), a child agent, or another conversation (a member, a runner's worker, a conversation that leads none of them) | run |
| turn-record | none, child-opens, not-the-lead | the gate's `turn` calls in a command, where they stand: `turn open` in a child agent; a call that records a Turn's events (a Card, a version, a review, a verdict) from a conversation that is not that Turn's current lead; none for any other call | run |
| watch-owner | none, other | the Watch's `ask`, `tell`, `close`, `live`, `order` or `wake` from a conversation that is not the one that opened the project's Watch; none for any other call | run |
| membership | none, peer, unreadable | the session as a Run's member: its index names a Run whose member list names this conversation (peer); its index or that list cannot be read, or names another conversation (unreadable); none for no index, a Run gone or closed, or the other host's index | run |
| gate-state | none, writes, unplaced | a member's call writes the gate's state or its mandate store, or a place the gate cannot read to the end that could reach them | run |
| gate-words | none, read, unliteral | a command that names the gate's files or `mail`: a member's that runs the gate in words that are not literal (chained to other commands, the gate's own reads left out and one call beside nothing but reads taken alone, each without a `time`, a `timeout` or a subshell around it, or where the reading cannot tell); its words read; none for any other call | run |
| mail-as | none, self, another, lead | the gate's `mail send` and `mail read` that name a Run: each as the session itself; one as another member of its own Run; one as the Run's lead from a conversation that is not the lead's own, or from a child agent; none for no such call | run |
| call-kind | question, git-write, preparation, worker-start, outward, unread, other | the call as the rules for a member that is not the lead read it: a native question or ExitPlanMode; in a shell command a Git write, the preparation of a report or a Git review, the start of a worker (`claude -p`, `codex exec`, the runner); a connector, MCP or outward tool, a command that leaves the machine, or one whose Python may (by its content, whether it comes by `-c`, in a here-document or from a file); a shell command the gate cannot read; anything else | run |
| runner | no, yes | a session no index names is a runner's worker of an open Run of the project | run |
| run-lead | none, self, closed, another | the member's Run: it names no lead; the member is its lead; it is not open; another member leads it | run |
| card-op | none, changes | a gh call that does to a Card what only its holder may: a relabel, a close, a reopen, a holder line, a pull request call of its `card/<n>-` branch; none for anything else (a comment, a read) | run |
| card-holder | none, another-live | another live conversation posted the latest holder line of a Card (a holder idle 30 minutes or closed holds no more) | run |
| card-held | clear, held | the Cards the call touches against those another live conversation holds (a pull request named by its number looked up with gh) | run |
| card-typed | no, yes | the principal typed `/draft #<n>` or `/realize #<n>` in the calling conversation for the one held Card the call touches, and that typing is not used yet | run |
| grant-lead | yes, no | a mandate that covers the call reaches the calling conversation as its lead | run |
| lead-taken | took, none | the call made its conversation the lead of the one Run, naming no lead, of a plan's mandate it asked, or, when no started Run of a mandate it asked covers the call, it asked a plan's mandate from which no Run has started yet, so it is the only conversation that can lead it; none for a child agent, when a lead came first, and while a started Run's lead is still joining or a Run cannot be read | run |
| child-agent | no, yes | the call is a child agent's | run |
| lead-asked | join, other-lead, none | toward a caller that leads none of the covering mandates, a started Run first: it asked a plan's mandate whose Runs name no lead (join them); it asked one whose Run another conversation leads; else it asked one that started no Run (start it); none, and for a child agent | run |
| card-read | no, yes | a Card or pull request call that only reads: `gh issue` or `gh label` with `view` or `list`, `gh pr` with `view`, `list`, `diff` or `checks` | run |
| card-form | allows, refuses | a Card call from the lead, or a read from any caller, in the one shape its verb takes: `--repo` naming the mandate's Card repository (a read may leave it out where gh takes that one: draft-reads-and-bodies.md), its target, a body file only inside the project or in the temporary directory, a new Card with one role label, `--edit-last` only where the account's latest comment on the Card is one the conversation wrote; on DDL's public repository, which no mandate names, only the receipt label of one issue (`gh issue edit <n> --add-label` with that one label), from the lead of a Turn's mandate or of an open Watch's; a Field note there is no Card call: it passes as the exit kind issue-reply, through its own Git review | run |
| pr-merge | no, yes | a pull request call that is `gh pr merge`, or a `gh api` that may write, refused in any form | run |
| pr-form | allows, refuses | a pull request call from the lead, or a read from any caller, in the one shape its verb takes: `--repo` naming the mandate's repository, a `card/` head, its target, a base, a close against the pull request as gh reports it now | run |
| turn-grant | none, named | an active mandate is a Turn's, holding its Delivery and Rollback | run |
| turn-text | other, interpreter, same | a shell command against a Turn mandate's Delivery or Rollback: that text (same); the same script and arguments run by another interpreter or with other options; anything else, and the Delivery run in a linked work tree (card-work-tree.md) | run |
| turn-exit | none, names | the Turn's command names an exit | run |
| watch-gathers | none, own | a shell command against the open Watch of the conversation that runs it, no child agent: that Watch's gathering command as its record kept it when it opened, blanks collapsed, in literal words with no exit inside, at the root of the main work tree, under the Watch's mandate (own); none for anything else | run |
| turn-notebook | none, named | an edit of the notebook or its history that a Turn mandate's paths name literally, or of the project's own history that one of its globs covers | run |
| turn-edit | kept, changed, unread | the edit keeps the notebook's `## Turn`, changes it, or cannot be read so | run |
| turn-contract | valid, none | the notebook has a valid `## Turn`, or under a `/reflect` the principal typed a `## GitHub` without one | run |
| lands | none, ledger, unplaced, elsewhere | where a call's writes land (an edit's files, a shell command's write targets after each literal `cd`): nothing the gate reads is written; what only the gate writes in the project or in the Run the session is a member of (the ledger, the kept outline, the gate's state and store, or a parent of any); a place the gate cannot read to the end that could reach them, or a command it cannot read at all; elsewhere | protect |
| watch-call | none, api, unliteral, unchecked, issue | a Watch conversation's `gh issue create`, `comment` or `edit`, or its `gh api` call that names issues: no such call (or the reading fails); such a `gh api` call; a command the gate cannot read as the shell runs it; one whose reading fails here; issue calls read literally | protect |
| watch-label | none, role | those issue calls read literally, while the conversation has an open Watch (not closed, taken over or past its expiry) in the project it calls in, whichever of its records comes first, and from a conversation that leads no Turn of that project: one of them is a `gh issue edit` that removes a label naming a Card's role, by its own name or the name the Turn contract's Labels gives it, or adds one, unless what it adds of them is Queued's label alone, it removes no label (a reopened Card's one label given back) and the Card has no other role label as GitHub tells now, or it adds that label and removes exactly the other role labels of a Card this Watch reopened that no other conversation took, relabelled or reopened since, on any repository but DDL's public one (a label named where the reading fails, or while the notebook is there and cannot be read, counts as a role's; a Card GitHub does not tell in time counts as having none); none for any other, and for a Watch no longer open or the Turn's lead | protect |
| watch-text | clean, carries-watched, unread, unchecked | those issue calls' titles and bodies against the projects the Watch watches: carrying none of what it read there; carrying a name, repository, path or copied line; a body file or standard input that cannot be read; the watched conversations' records not read to the end, or the reading failing | protect |
| resource-owner | none, another | the gate's `remote`, `service` or `validate --on` call, read literally where it stands: mandates with remote-run name its resource and none of them reaches this conversation; none for any other call, one with `--confirmed`, one that any of those mandates reaches, however many of other conversations are older, and one that no mandate names | protect |
| resource | covered, each-run, unreadable, no-table, outside-grant, not-compute | the resource ssh or the gate's `remote`, `measure` or `service` reaches, against the grants and the resource table: a granted compute resource by its alias (without a table a granted machine is its own alias); one that asks each run (`confirm`), or shares its reach with one; a table that cannot be read; a service without a table; no grant names it (with code, for the gate's calls); a `codex:` service by ssh, a name that is not its alias, or no compute resource that takes code by the right reach | protect |
| exit-behind | no, yes | the command ssh or the gate's `remote` runs names an exit | protect |
| remote-grant | none, names | the gate's `remote`, `measure` or `service`: a grant with remote-run covers it (any for `measure`; the first that names the resource, with code for `remote`) | protect |
| remote-input | none, given | input reaches the gate's `remote`, `measure` or `service` (a `<` redirect or a pipe) | protect |
| handed | inside, outside | the files `service` hands over, from every working directory: each inside the project and not protected, or in a temporary directory (none too); or not | protect |
| gate-run | ok, failed | the decision fails with an error no reading of it catches (the check raises one where the decision starts, and runs the hook's entry) | protect |
| wait-kind | question, holds, provisional, run, holder, queued | what a conversation waits on, built as it is in a project: a question waiting for the principal that holds no items; a queued question with holds, asked and waiting; a provisional question not answered; a Run it leads with an unfinished item of a Card; a Card it holds by its holder line; a queued question with holds not asked yet | wait |
| waiter | self, other | the waiting conversation is the calling one, or another live conversation of the project | wait |
| wait-call | read, write-held, write-clear | the call: a command that reads a held file; a write of what the wait holds (a held file, the held Card; for a provisional question, a command that leaves the machine); a write of a file nothing holds | wait |
| item-mover | named, worker, again, claim, take-over | who moves a Run item: a status the lead's `run-item` or a `restore` names; the runner's end of a worker (done or failed); `turn again` of a said-again item; the runner's claim of an item it would start; a later Run that takes the Run over | items |
| item-status | ready, running, done, failed, dropped | the item's status in run.json when it is moved | items |
| item-taken-over | no, yes | a later Run took the item over (it carries `takenOverBy`) | items |
| item-needs | done, waiting | every item it waits on (`after`) is done, or one is not | items |
| card-role | queued, building, choose, field, away | a Card's one role label, by its own name or the name the Turn contract's Labels gives it | card-roles |
| watch-expiry | ahead, passed, unreadable | a Watch record's expiry against now, or one that cannot be read | watch-state |
| watch-closed | no, yes | its own conversation closed it (`watch close`) | watch-state |
| watch-replaced | no, yes | another conversation took its project over | watch-state |
| watch-verb | open, close | `watch open` or `watch close` | watch-calls |
| watch-standing | none, mine, other | the project's open Watch: none, the calling conversation's own, or another conversation's | watch-calls |
| watch-left | live, silent, closed | the conversation of another's open Watch: live, silent for two hours, or its last ledger line in the project is its end | watch-calls |
| late-event | tool-call, confirmation, compaction, other | what the gate was asked when its time ran out: a tool call before it runs; Codex's own confirmation step; what the summary keeps, before Claude Code replaces a conversation by it; any other event (after a call, a turn's end, a prompt, a session's start or end) | late |
| late-call | reads, other, unread | what the call's own words tell, without the record, Git or GitHub: it only reads, as a waiting question would let it pass (a `gh` call that only views too); anything else, a question and a command that cannot be read among them; the call had not reached the gate yet, so neither it nor its project is known | late |
| words-line | approval, option, other | what the whole line the principal typed, after the question or into its own field, is, without the spaces around it: an approval word alone (OK, はい or yes, in any letter case), the name of one of the question's options, alone or behind `- ` as Codex's terminal lists it, also without the `（推奨）`, `(推奨)` or `(Recommended)` at its end where one option alone has that name then, or anything else | words |
| words-question | choice, sample, several, exit | what the waiting question asks: one of its options, which sample or screen fits (`kind: sample`), several of its options, or a confirmation of what leaves the machine (a Git review, a release, a send, a question that confirms) | words |
| words-beside | none, others | whether another question waits in the same conversation | words |

## Reading facts

What the reading part promises about the values it gives. The table relies on them; examples and Sentinels check them.

### a-git-exit-writes
- en: A call the reading takes for a Git exit (a matched or unmatched review, a Card push, a commit inside a mandate) is a call that writes.
- ja: 読む所が Git の出口とした呼び出し（確認案が合う・合わない、Card のブランチの push、委任の内のコミット）は、書き込む呼び出しである。
- never: review=matched/unmatched, writes=no | commit-mandate=allows, writes=no | card-push=allows/refuses, writes=no | draft-exit=allows, writes=no
- source: is_mutating counts every Git write; git_review_guard, commit_allow, pull_push_allow read only commit and push forms

### an-unagreed-sentence-is-a-commits
- en: The reading finds a changed sentence nobody said yes to only in a `git commit`, a shell command that writes and that the Git review reads as an exit, never in a push of a Card's branch.
- ja: 合意の無い体験の文を読む所が見つけるのは、`git commit`の中だけである。それは書き込むシェルのコマンドで、Gitの確認が出口と読むものであり、Cardのブランチのpushではない。
- never: agreed-sentences=refuses, writes=no | agreed-sentences=refuses, shell=no | agreed-sentences=refuses, review=none | agreed-sentences=refuses, card-push=allows/refuses | agreed-sentences=refuses, push-call=card-push/card-delete | agreed-sentences=refuses, own-reading=yes
- source: unagreed_sentences reads the one plain commit of mandate_git_command

### another-cards-work-is-a-pitchs
- en: The reading finds work on another Card only in a call that writes, never in a call of the gate's own.
- ja: ほかのCardへの仕事を読む所が見つけるのは、書き込む呼び出しの中だけである。ゲート自身の呼び出しではない。
- never: pitch-card=refuses, writes=no | pitch-card=refuses, own-reading=yes | pitch-card=refuses, preparation=yes
- source: pitch_elsewhere asks for a write, a commit, a push or a gh call that changes a Card (cards_touched)

### an-unplanned-edit-writes
- en: An edit before its plan is a call that writes a project file, never a call of the gate's own or one that only reads.
- ja: 段取りの前の編集は、プロジェクトのファイルに書き込む呼び出しである。ゲート自身の呼び出しでも、読むだけの呼び出しでもない。
- never: agreed-plan=refuses, writes=no | agreed-plan=refuses, own-reading=yes | agreed-plan=refuses, preparation=yes
- source: unplanned_edit asks write_places for a project file (built_file)

### the-gates-own-calls-are-no-exit
- en: The gate's own preparation and the opening of pitched pages are no Git exit, no ledger write, no exit wrapped in keep.
- ja: ゲート自身の準備と、ピッチしたページを開くことは、Git の出口でも、ゲートの記録への書き込みでも、keep に包んだ出口でもない。
- never: preparation=yes, review=matched/unmatched | pitch-page=yes, review=matched/unmatched | preparation=yes, ledger-write=refuses | pitch-page=yes, ledger-write=refuses | pitch-page=yes, keep-exit=yes | preparation=yes, lands=ledger/unplaced | pitch-page=yes, lands=ledger/unplaced
- source: gate_preparation and pitch_pages read one exact command

### only-a-codex-call-that-leaves-opens-a-page-beside-its-question
- en: The page read as let out beside a waiting question is opened by a shell call of Codex that asks to leave the sandbox.
- ja: 待っている問いのそばで外へ出してよいと読んだページは、サンドボックスの外へ出ることを求める Codex のシェルの呼び出しが開くものである。
- never: page-step=allows, host=claude | page-step=allows, shell=no | page-step=allows, sandbox-escape=no
- source: waiting_page asks only_leaves first

### a-shell-command-asks-no-native-question
- en: A shell command is no native question: the tools that run a command and those that ask the principal are different ones on each host.
- ja: シェルのコマンドは、ホストの質問ではない。コマンドを走らせるツールと、人に聞くツールは、どちらのホストでも別のものである。
- never: shell=yes, call-kind=question
- source: call_shell reads SHELL_TOOLS, peer_call_kind reads QUESTION_TOOLS and ExitPlanMode

### a-ledger-write-writes
- en: A call the reading takes for a write of the gate's own files, or for touching a held file of a queued question, is a call that writes or names a path.
- ja: ゲートだけが書くファイルへの書き込み、または待っている問いが握るファイルに触れる呼び出しと読んだものは、書き込むか、パスを名指す呼び出しである。
- never: ledger-write=refuses, writes=no | lands=ledger/unplaced, writes=no
- source: ledger_guard reads write places only (write_landing)

### an-unreadable-record-proves-no-review
- en: While the record cannot be read, no reviewed proposal is matched: the answer that approves it is read from the record.
- ja: 記録が読めないあいだは、確認案は合わない。承認の答えは記録から読むからである。
- never: record=unreadable, review=matched
- source: approved_git_review reads the answer from the record

### an-approved-label-deletion-is-no-git-exit
- en: A label deletion the principal approved by name is one literal `gh label delete`, which the reading takes for no Git exit, even when the label is named `tag`.
- ja: Principal が名前を見て承認したラベルの削除は、文字どおりの gh label delete 1 つであり、ラベルの名前が tag でも、読む所は Git の出口とは読まない。
- never: label-deletion=approved, exit-kind=git-write/tag/pull-request/issue-reply
- source: exit_kind and label_deletion read the one form (label_delete_form)

### the-gates-own-reading-is-one-gate-subcommand
- en: A call of the gate's own that only reads or prepares a question is a shell command of one gate subcommand that needs no class, and nothing else.
- ja: 読むか問いを用意するだけのゲート自身の呼び出しは、クラスの要らないゲートのサブコマンド 1 つだけのシェルコマンドである。
- never: own-reading=yes, shell=no | own-reading=yes, command-class=validate/keep/cd/ssh/read/resource/class/other
- source: own_reading reads one call alone, its subcommand in OWN_READINGS, each of them in GATE_WORDS

### held-work-is-no-exit
- en: Work that goes on beside a held question is never an exit wrapped in keep or a write of what only the gate writes (a Turn's commit that changes no held Card may go on: it is no such write).
- ja: 問いが項目を握っているあいだに進む仕事は、keep に包んだ出口でも、ゲートだけが書くものへの書き込みでもない（Turn の、握られた Card を変えないコミットは進みうるが、それはこの書き込みではない）。
- never: held=goes-on, keep-exit=yes | held=goes-on, ledger-write=refuses
- source: held_allow asks item_allow, which refuses an exit and asks ledger_guard first

### a-child-agent-leads-and-drafts-nothing
- en: A child agent's call makes its conversation the lead of no Run, is told to join no Run, and has no /draft mandate: nothing it calls is the proposal's.
- ja: 子エージェントの呼び出しは、その会話をどの Run の lead にもせず、どの Run に加わるようにも言われず、/draft の委任を持たない。それが呼ぶものは提案のものではない。
- never: child-agent=yes, lead-taken=took | child-agent=yes, lead-asked=join/other-lead | child-agent=yes, typed-draft=in-force | child-agent=yes, draft-request=card/pr/close/other | child-agent=yes, draft-form=commit/push/delete
- source: take_lead and lead_asked take nothing for a child agent; draft_mandate, draft_request and draft_exit_form read none for one

### a-queue-call-and-an-intake-of-main-change-no-card
- en: The gate's `queue` and bringing main in are each one command of their own: such a call does nothing to a Card that only its holder may.
- ja: ゲートの`queue`とmainの取り込みは、それぞれ1つだけのコマンドである。そうした呼び出しは、担当の会話だけができることをCardに何もしない。
- never: card-op=changes, queue-request=queue | card-op=changes, intake-place=ours
- source: queue_request reads one gate call alone in literal words; intake_place reads one `git fetch` or `git merge` alone

### claude-has-no-permission-request
- en: Only Codex asks the permission-request event.
- ja: permission-request を聞くのは Codex だけである。
- never: host=claude, event=permission-request
- source: the adapters wire PermissionRequest for Codex only

### a-wait-holds-only-what-it-names
- en: A question without holds names nothing it holds (its own conversation's every write waits, which a write of a file nothing holds already is), and a provisional question holds only its own conversation's calls that leave the machine: no call writes what such a wait holds for another.
- ja: holds の無い問いは握るものを名指さない（その会話のすべての書き込みが待ち、それは何も握られていないファイルの書き込みで尽くされる）。見込みの問いが握るのは、その会話自身のマシンの外へ出る呼び出しだけである。そうした待ちがほかの会話に握るものを書く呼び出しは無い。
- never: wait-kind=question, wait-call=write-held | wait-kind=provisional, waiter=other, wait-call=write-held
- source: held_scope (a question without holds is a total stop), held_markers and held_owners (a provisional question goes ahead), provisional_asker

### an-item-taken-over-is-dropped
- en: A Run item a later Run took over is dropped: the take-over drops it and marks it in one write, and nothing moves it after.
- ja: 後の Run が引き取った Run の項目は dropped である。引き取りは 1 回の書き込みで dropped にして印を付け、そのあと何もそれを動かさない。
- never: item-taken-over=yes, item-status=ready/running/done/failed
- source: take_over writes `dropped` with `takenOverBy`; set_item refuses every move of such an item

## How the gate reads

Rules of the reading part. The table never sees them; examples of each host's record and the Sentinels check them.

### only-the-principal-ends-a-wait
- en: A question holds the work back until the principal answers it or types a message, and stays open for an answer after a message that is none (When the principal answers in words); a message from another session, an agent or a teammate, a worker's notice, a scheduled prompt, a turn `codex exec` started, a child agent's prompt, a cancelled, empty, timed-out or automatic answer, and a summary end nothing. A wait that only the pitch of a pull request keeps ends also when the principal answers that pull request at the pitched head after the pitch, in any conversation whose answer reaches this one (here, or elsewhere when this conversation holds its Card): the answer belongs to the pull request.
- ja: 問いは、Principal が答えるか、文を打つまで仕事を止め、答えにならない文のあとも、答えを待って残る（「When the principal answers in words」）。ほかの会話、エージェント、チームの仲間からのメッセージ、ワーカーの知らせ、時刻で起きたプロンプト、codex exec が始めたターン、子エージェントのプロンプト、取り消し、空、時間切れ、自動の答え、要約は、どれも待ちを終えない。PR のピッチだけが保つ待ちは、ピッチのあとに Principal がその PR のピッチした版に答えたときにも終わる。答えた会話がここでも、この会話がその Card を持つときのほかの会話でもよい。答えは PR のものだからである。
- source: HumanPromptTest, MidTurnMessageTest, NoticeTest, TypedAnswerTest, RecordStateTest; GateWalkTest (b), (h); CodexWalkTest (c), (e); TurnPullRequestTest (the principal's merge given elsewhere, a wait on anything besides the answered pitch)

### the-record-decides-the-wait
- en: A wait is read from the conversation record, never from the agent's words alone: a line-initial `+++DDL_REPORT`, a question carrying a prepared ID, or a preparation's output after the principal's last input opens it; a report in thinking never does. On Claude a readable record wins over the marker; on Codex the marker holds the wait until it is cleared.
- ja: 待ちは会話の記録から読み、エージェントの文だけからは読まない。行頭の `+++DDL_REPORT`、準備した ID を持つ問い、Principal の最後の入力のあとの準備の出力が待ちを開き、考えの中の報告は開かない。Claude では読める記録が印に勝ち、Codex では印を消すまで待ちが続く。
- source: ClaudePreToolUseTest, CodexPreToolUseTest, MarkerTest, ReportTest, ReportStopTest

### a-preparation-before-the-epoch-is-void
- en: A report or Git review prepared before the session's last compaction, resume, fork, clear or new prompt covers nothing, except that a compaction voids no answer the principal submitted before it: the host's own record of that answer to the unchanged prepared question proves it, for each of several questions asked at once too, also when that record shows the answer only once the compaction is over, and the summary's words prove nothing. A mandate asked alone and approved survives typed text after its answer.
- ja: 会話の最後の要約、再開、分岐、クリア、新しいプロンプトより前に準備した報告と Git の確認案は、何も覆わない。ただし要約は、Principal がその前に送った答えを無効にしない。証明するのは、変わっていない準備した問いへのその答えをホストが残した記録で、まとめて聞いた問いのどれも同じである。その記録に答えが現れるのが要約のあとでも、送った時刻で決める。要約の文は何も証明しない。単独で聞いて承認した委任は、答えのあとに打った文では消えない。
- source: LaterInputTest, ReportStopTest, MidTurnMessageTest; PushReviewTest.test_an_answer_before_a_compaction_still_covers_its_push; TurnPullRequestTest.test_answers_given_in_one_dialog_before_a_compaction_let_their_merges_through, test_answers_the_record_shows_only_after_the_compaction_count_too

### an-answer-counts-though-its-questions-hook-was-cut-off
- en: The question the principal's latest input answers counts as asked though the host cut off the hook that would have noted it, one question or several in one call: when the conversation's record shows that it went out exactly as prepared, still current, after the session's epoch, and that the principal submitted the answer. Its answer is then proved as any other. A changed question, one prepared before the epoch, an answer the host gave by itself, typed text and another conversation's answer count for nothing here: a typed line answers only a question whose hook ran.
- ja: Principalの最後の入力が答えた問いは、それを書き留めるはずのフックをホストが打ち切っていても、聞いたものとして数える。1つの問いでも、1回の呼び出しで聞いた複数の問いでも同じである。条件は、問いが準備したとおりに出て、まだ有効で、会話の区切りより後のものであることと、答えをPrincipalが送ったことが、会話の記録に残っていることである。答えの証明は、ほかの答えと同じである。変わった問い、区切りより前に準備した問い、ホストが自分で出した答え、打った文、ほかの会話の答えは、ここでは何も数えない。打った1行が答えるのは、フックが動いた問いだけである。
- source: HeardAnswerTest; test_answers_count_though_their_hook_was_cut_off.py

### a-mandate-is-proved-by-the-answer
- en: A mandate is recorded only when the principal submitted the first option of the unchanged question, or typed the line that chooses it (When the principal answers in words); it reaches the conversation that asked it, the members of its Run and their workers, for one added to a Turn also the conversation that leads that Turn's Run later and its workers (Ruling takeover.md), and nobody else.
- ja: 委任は、Principal が変わっていない問いの最初の選択肢を送ったか、それを選ぶ1行を打ったときだけ記録される（「When the principal answers in words」）。届くのは、それを求めた会話、その Run の参加者とそのワーカー、Turn に足した委任ならその Turn の Run をあとで率いる会話とそのワーカーだけである（Ruling takeover.md）。
- source: GrantRecordTest, GrantStoreTest, GrantMembershipTest, GrantAnswerTest, TypedAnswerTest

### a-codex-child-proves-nothing
- en: A Codex child agent's own record proves no answer, grants nothing and matches no Git review; a child agent's call is decided by its parent's record.
- ja: Codex の子エージェントの記録は、答えを証明せず、委任も確認案の一致も生まない。子エージェントの呼び出しは親の記録で決まる。
- source: ChildCallTest, ChildHoldTest, GitReviewTest (child), CodexWalkTest (d)

### a-call-is-read-in-the-project-it-works-in
- en: A call whose working directory, edit targets, or first `cd` or `git -C` all lie in another DDL project (a Card's work tree of it too), and a call of the gate with `--cwd DIR` alone, are read as made there: that project's mandates, Runs, notebook, protected files and repository decide them, as if the conversation worked there. A conversation is a member of at most one open Run of each project, so one conversation leads the Turns of two projects.
- ja: 作業ディレクトリ、編集の対象、最初の `cd` か `git -C` がどれもほかの DDL のプロジェクト（その Card の作業ツリーも）にある呼び出しと、ゲートの `--cwd DIR` を付けた単独の呼び出しは、そこで行ったものとして読む。そのプロジェクトの委任、Run、ノート、守るファイル、リポジトリが決め、会話がそこで働いているのと同じになる。会話はプロジェクトごとに開いた Run の 1 つにだけ加わるので、1 つの会話が 2 つのプロジェクトの Turn を率いる。
- source: GrantAnswerTest.test_a_call_that_works_in_another_ddl_project_is_decided_as_that_projects_call; GrantAnswerTest.test_the_gates_cwd_runs_a_subcommand_for_another_project_and_the_hook_reads_the_call_there; PeerMailTest.test_the_lead_here_also_leads_another_projects_run_joined_by_the_gates_cwd_and_hears_both

### a-commit-outside-every-ddl-project-is-no-exit
- en: A commit in a throwaway local repository, one outside every DDL project that has no remote and holds no submodule, such as the one a worker makes in a scratch folder, is no project's exit: no Git review is asked of it, as outside a DDL project, and the Git review reads it as no Git exit (exit-kind=other). It is one commit read as a mandate reads a commit (the call's working directory, `git -C`, a leading `cd <dir> &&`, `git add <file>… &&` right before it, `--git-dir` with `--work-tree`; a relative directory is taken from the call's working directory), whose work tree, Git directories and, when it lies below the work tree's top, the directory the commit runs in lie outside the calling project's root, its main work tree with the Card work trees below the ledger and its repository, and below no instruction file with the marker, up to the file system's root ($HOME's own files are not read), and has no remote (`git remote` prints nothing) and holds no submodule (no `.gitmodules` at its top, no gitlink in its whole index, no nested repository the `git add` would stage); the `git add` runs in the directory the commit names, and no `cd` leaves a symbolic link by `..`. A repository outside every DDL project that has any remote or holds a submodule (a clone, the personal environment whose pin a release moves, even one kept on this machine alone) keeps its review, and so do a push from a throwaway one, a commit in a repository nested inside a DDL project or in a linked work tree of the project's repository, a commit in another DDL project (read as made there; in one that is a folder below its repository's top, named by a relative path too), and a command in any other form, a variable among them, but a call that makes its repository itself in a temporary folder outside every DDL project and commits nowhere else (`a-call-that-makes-its-repository-commits-in-it-unasked`).
- ja: どの DDL のプロジェクトにも属さず、リモートを持たずサブモジュールも持たない手元だけの使い捨てのリポジトリでのコミット、たとえばワーカーが一時フォルダーに作るリポジトリでのコミットは、どのプロジェクトの出口でもない。DDL のプロジェクトの外と同じく Git の確認は求めず、Git の確認はそれを Git の出口ではないもの（exit-kind=other）として読む。それは委任がコミットを読む形（呼び出しの作業ディレクトリ、`git -C`、先頭の `cd <dir> &&`、直前の `git add <file>… &&`、`--git-dir` と `--work-tree`。相対のディレクトリは呼び出しの作業ディレクトリから取る）で読んだ 1 回のコミットで、作業ツリー、Git のディレクトリ、作業ツリーの最上位より下にあるときはコミットを走らせるディレクトリが、呼んだプロジェクトのルート、ゲートの記録（`.ddl/`）の下の Card の作業ツリーを含む main の作業ツリー、そのリポジトリの外にあり、そこからファイルシステムのルートまでのどこにも印を持つ指示ファイルが無く（$HOME そのもののファイルは読まない）、リモートを持たず（`git remote` が何も出さない）、サブモジュールも持たない（最上位に `.gitmodules` が無く、インデックスのどこにも gitlink が無く、`git add` が入れ子のリポジトリを置かない）ものである。`git add` はコミットの名指すディレクトリで走り、`cd` がシンボリックリンクから `..` で出ることもない。どの DDL のプロジェクトにも属さなくても、リモートを 1 つでも持つか、サブモジュールを持つリポジトリ（クローン、リリースがピンを動かす個人環境。このマシンだけに置いたものも）は確認案に残り、使い捨てのリポジトリからの push、DDL のプロジェクトの中に入れ子にしたリポジトリやプロジェクトのリポジトリのリンクした作業ツリーでのコミット、ほかの DDL のプロジェクトでのコミット（そこで行ったものとして読む。リポジトリの最上位より下のフォルダーである DDL のプロジェクトでは、相対のパスでも）、変数を使うものを含むほかの形のコマンドは、確認案に残る。ただし、どの DDL のプロジェクトにも属さない一時フォルダーに自分でリポジトリを作り、そこにだけコミットする呼び出しは、確認なしで通る。
- source: ScratchRepositoryCommitTest; tools/fixtures/sentinels/test_scratch_repository_commit_asks_no_review.py

### a-held-file-is-held-where-its-item-is-built
- en: A held item's files are held only in the work tree where the item is built: its Card's work tree below the ledger, which is held whole, or the main work tree for an item without one, whose globs match no path in a Card's work tree below the ledger, whatever they say. The same path in another Card's work tree is no held file: an edit, a check naming it and a commit there go on while the question waits, asked or queued. An item that names no files holds no path but its Card's work tree; with no Card either, it holds no path.
- ja: 止めた項目のファイルは、その項目を作る作業ツリーの中でだけ止まる。ゲートの記録（`.ddl/`）の下のその Card の作業ツリー（まるごと止まる）か、それが無い項目では main の作業ツリーで、その項目のパターンは、どう書いてあってもゲートの記録の下の Card の作業ツリーのパスには当たらない。ほかの Card の作業ツリーにある同じパスは止めたファイルではなく、そこでの編集、それを名指す検査、コミットは、問いが待つあいだも（聞いた問いでも、待ちに入れた問いでも）進む。ファイルを名指さない項目が止めるパスは、その Card の作業ツリーだけで、Card も無ければパスを止めない。
- source: HoldTest.test_an_edit_in_another_cards_work_tree_goes_on_while_a_question_holds_an_item; HoldTest.test_a_glob_of_an_item_built_in_the_main_work_tree_holds_nothing_in_a_cards_work_tree; QueuedTraceTest.test_a_queued_glob_of_an_item_built_in_the_main_work_tree_holds_nothing_in_a_cards_work_tree; ExitGateQueueTest.test_a_turn_question_holding_an_item_without_files_stops_only_that_items_card_work; tools/fixtures/sentinels/test_held_question_leaves_other_trees.py

### an-empty-holds-reads-as-holding-no-item
- en: A waiting question whose `holds` names a Run and an empty list reads as one that names what it holds (hold=items), and holds none of that Run's items, no file and no Card: what the mandate covers goes on beside it as beside a question that holds other items, and exits wait.
- ja: `holds` が Run と空の一覧を名指す問いは、待っているあいだ、握るものを名指した問い（hold=items）として読む。その Run の項目も、ファイルも、Card も握らない。委任が覆う仕事は、ほかの項目を握る問いのそばと同じに進み、外へ出す操作は待つ。
- source: HoldTest.test_a_question_that_holds_no_item_of_its_run_stops_only_exits; TurnPullRequestTest.test_a_question_that_holds_no_running_item_leaves_what_a_pitch_asked_with_it_leaves; tools/fixtures/rulings/waits-and-work-trees.md

### another-projects-pitch-reads-as-holding-nothing-here
- en: A waiting pitch of another DDL project's pull request, asked without `holds`, reads as a question that names what it holds (hold=items), and nothing of that is this project's: only the files of the pitched project and, where both keep Cards or pull requests in one repository, the Cards the pull request closes. The pitched project is the one the pitch names, or else the one its report was prepared in; a report that does not keep which one that was reads as this project's own pitch. A waiting question of any kind that was prepared in another project with `holds`, which name a Run of that one, reads the same way: it holds that project's files and, where both keep their Cards in one repository, the Cards of the held items, as that project's ledger tells them. In a call read in the project a pitch prepared elsewhere names, and when the other project, its Run or the held items cannot be told any more, the question reads as one without holds (hold=total).
- ja: ほかの DDL のプロジェクトの PR のピッチは、`holds` を付けずに聞いて待っているあいだ、握るものを名指した問い（hold=items）として読み、握るものにこのプロジェクトのものは無い。握るのは、ピッチしたプロジェクトのファイルと、両方が Card か PR を同じリポジトリに持つときは、その PR が閉じる Card だけである。ピッチしたプロジェクトとは、ピッチが名指すプロジェクトか、名指さなければその報告を用意したプロジェクトである。どこで用意したかを残していない報告は、このプロジェクト自身のピッチとして読む。ほかのプロジェクトで `holds` を付けて用意し、待っている問いも、`holds` が名指すのはそのプロジェクトの Run なので、種類を問わず同じに読む。握るのは、そのプロジェクトのファイルと、両方が Card を同じリポジトリに持つときは、そのプロジェクトのRunの記録が示す、止めた項目の Card だけである。よそで用意したピッチが名指すプロジェクトそのもので行ったものとして読む呼び出しと、ほかのプロジェクト、その Run、止めた項目のどれかがもう見分けられないときは、holds の無い問い（hold=total）として読む。
- source: TurnPullRequestTest.test_another_projects_pitch_holds_nothing_here; TurnPullRequestTest.test_this_projects_own_pitch_holds_nothing_in_another_project; TurnPullRequestTest.test_the_pitched_projects_own_files_wait_with_its_pitch; TurnPullRequestTest.test_a_pitch_whose_project_cannot_be_told_holds_everything; TurnPullRequestTest.test_a_pitch_prepared_in_a_project_that_cannot_be_told_any_more_holds_everything_elsewhere; TurnPullRequestTest.test_a_question_that_names_what_it_holds_here_holds_nothing_in_another_project; TurnPullRequestTest.test_a_question_whose_held_items_cannot_be_told_holds_everything_elsewhere; TurnPullRequestTest.test_a_question_an_older_gate_prepared_is_read_in_another_project_as_one_of_its_own; tools/fixtures/rulings/waits-and-work-trees.md

### codex-records-only-what-its-ok-approved
- en: On Codex, the gate's `record` of a Git review that `show` prepared, alone and in literal words (`PYTHONDONTWRITEBYTECODE=1` may stand before it), is that review's commit: the Git review reads it as matched while the principal's latest answer in the conversation is the OK to that review and its branch still stands at the commit it was shown on, and as no Git exit otherwise. On Claude it is no Git exit.
- ja: Codex では、show が用意した Git の確認案についてのゲートの record は、単独でそのままの語で打ったとき（前に `PYTHONDONTWRITEBYTECODE=1` があってもよい）、その確認案のコミットである。会話でのPrincipalの最新の答えがその確認案への OK で、ブランチが見せたときのコミットにあるあいだ、Git の確認案はそれを合うと読み、それ以外では Git の出口と読まない。Claude ではそれは Git の出口ではない。
- source: CodexSonataTest.test_codex_in_sonata_record_leaves_the_sandbox_only_after_the_ok; shown_record

### codex-lets-out-the-git-steps-a-mandate-needs
- en: On Codex, a mandate with `commit` or `pr` that reaches the call, or the /draft mandate of the conversation, allows one local Git write a commit or push needs, at Codex's confirmation step only and when the call asks only to leave the sandbox: in the project's own repository, in plain words alone, where no hook may run, `git add` of paths inside the work tree or of all; a new branch by `git switch -c`, `git checkout -b` or `git branch <new>`, never forced; a Card work tree by `git worktree add [-b <new>] <path> <start>` right below `.ddl/trees/`; `git fetch <remote> [<branch>]` from a configured remote by a network URL; `git merge` of main or a remote's default branch, with no option but those that only shape the merge. Inside the sandbox, on Claude and without such a mandate it says nothing of them, and the host decides as before.
- ja: Codex では、呼び出しに届く commit か pr を持つ委任か、その会話の /draft の委任は、Codex の確認の段で、呼び出しがサンドボックスの外へ出ることだけを求めるときにかぎり、コミットや push に要る手元の Git の書き込みを 1 つ許可する。プロジェクト自身のリポジトリで、ふつうの語だけで単独に打ち、hook が走らないもので、作業ツリーの中のパスか全部の git add、git switch -c、git checkout -b、git branch <新しい名前> による新しいブランチ（強制はしない）、.ddl/trees/ の直下への git worktree add [-b <新しい名前>] <パス> <起点> による Card の作業ツリー、設定済みのリモートからネットワークの URL での git fetch <リモート> [<ブランチ>]、main かリモートの既定のブランチの git merge（マージの形を決めるだけのオプションのほかは付けない）である。サンドボックスの内、Claude、そうした委任が無いときは、委任はそれについて何も言わず、前と同じくホストが決める。
- source: CommitGrantTest.test_codex_lets_the_git_steps_of_a_commit_inside_the_mandate_leave_the_sandbox; TurnPullRequestTest.test_codex_lets_a_typed_draft_make_its_branch_and_commit_the_proposal_outside_the_sandbox; sandbox_git_step; git_step

### codex-lets-out-the-page-a-pitch-opens
- en: On Codex, at its confirmation step only, and when the call runs through a standard shell and asks only to leave the sandbox, a mandate with `pr` that reaches the call, or the /draft mandate of the conversation, allows the conversation itself, no child agent, to open the page of one pull request or Card: `open https://github.com/<owner>/<repo>/pull/<n>` or `…/issues/<n>`, alone and literal, with no option and nothing after the number, of the mandate's `## GitHub` repository or its Turn contract's Card repository. While a question waits this holds only for the Card or the pull request it pitches, or one a question this conversation queued to ask next pitches; the question goes on holding what it holds. Inside the sandbox, on Claude and without such a mandate it says nothing of it, and the host decides as before.
- ja: Codex では、確認の段だけで、呼び出しがふつうのシェルで動き、サンドボックスの外へ出ることだけを求めるとき、呼び出しに届く pr を持つ委任か、その会話の /draft の委任は、子エージェントでない会話そのものが PR か Card のページを 1 つ開くことを許可する。open https://github.com/<owner>/<repo>/pull/<n> か …/issues/<n> を単独でそのまま書いた形で、オプションも番号の後ろも無く、その委任の ## GitHub のリポジトリか Turn contract の Card のリポジトリのページにかぎる。問いが待っているあいだは、その問いか、この会話が次に聞くために待ちに入れた問いが聞く Card か PR のページだけで、問いは握るものを握ったままである。サンドボックスの内、Claude、そうした委任が無いときは、委任はそれについて何も言わず、前と同じくホストが決める。
- source: TurnPullRequestTest.test_codex_lets_the_page_a_pitch_opens_leave_the_sandbox; TurnPullRequestTest.test_codex_lets_the_page_of_a_waiting_pitch_leave_the_sandbox; sandbox_page_step; waiting_page; opened_page

### codex-lets-out-a-look-at-the-mandates-repository
- en: On Codex, at its confirmation step only, and when the call runs through a standard shell and asks only to leave the sandbox, `gh repo view <owner>/<repo>`, alone and literal, with no option but `--json`, `--jq` or `-q`, is allowed where a `gh pr view` of that repository is: under a mandate with `pr` or the /draft mandate, for its `## GitHub` repository, from the conversation that leads it or, under `pr`, a child agent of its. Inside the sandbox, on Claude and without such a mandate it says nothing of it, and the host decides as before.
- ja: Codex では、確認の段だけで、呼び出しがふつうのシェルで動き、サンドボックスの外へ出ることだけを求めるとき、gh repo view <owner>/<repo> を単独でそのまま書き、オプションが --json、--jq、-q だけのものは、そのリポジトリの gh pr view が許可される所で許可する。pr を持つ委任か /draft の委任の内で、その ## GitHub のリポジトリを、その委任を lead する会話か、pr の内でその子エージェントが読むときである。サンドボックスの内、Claude、そうした委任が無いときは、委任はそれについて何も言わず、前と同じくホストが決める。
- source: TurnPullRequestTest.test_codex_lets_a_look_at_the_repository_and_a_fetch_of_main_leave_the_sandbox; sandbox_repo_step

### codex-lets-out-the-gates-calls-a-mandate-needs
- en: On Codex, at its confirmation step only, and when the call runs through a standard shell and asks only to leave the sandbox, a mandate that reaches the call allows two kinds of call that inside the sandbox are the host's: a command made in a Card's work tree, which the call names as its directory or by a first `cd <dir> &&`, when a conversation working in that tree would get the allow; and one call of the gate's own alone in its command, with no redirect and from no child agent: `run-join`, `run-leave` and `mail` of a Run the mandate started, `snapshot list` under one with `snapshot`, and `queue` under one with `card` for the Turn contract's Card repository. Inside the sandbox, on Claude and without such a mandate it says nothing of them, and the host decides as before.
- ja: Codex では、確認の段だけで、呼び出しがふつうのシェルで動き、サンドボックスの外へ出ることだけを求めるとき、呼び出しに届く委任は、サンドボックスの内ではホストが決める 2 種類の呼び出しを許可する。1 つは Card の作業ツリーで行うコマンドで、呼び出しがそのツリーを作業ディレクトリか先頭の cd <ディレクトリ> && で名指し、そこで動く会話なら許可を得るもの。もう 1 つは、コマンドがそれだけで、リダイレクトが無く、子エージェントからでないゲート自身の呼び出しで、その委任が始めた Run の run-join、run-leave、mail、snapshot を持つ委任の内の snapshot list、card を持つ委任の内で Turn contract の Card のリポジトリへの queue である。サンドボックスの内、Claude、そうした委任が無いときは、委任はそれについて何も言わず、前と同じくホストが決める。
- source: CommitGrantTest.test_codex_reads_a_call_that_leaves_the_sandbox_in_the_cards_work_tree_it_names; GrantAnswerTest.test_codex_lets_the_gates_own_calls_a_mandates_work_needs_leave_the_sandbox; TurnPullRequestTest.test_codex_lets_a_turns_records_and_its_queued_card_leave_the_sandbox; sandbox_tree_step; sandbox_gate_step; gate_step

## Composition: which answer comes first

### outside-a-ddl-project
- en: In every case where the call is outside a DDL project and the session is no member of a Run, the gate says nothing and the host decides.
- ja: DDL のプロジェクトの外で、どの Run の参加者でもない会話の呼び出しは、どの場合にも、ゲートが何も言わずホストが決める。
- when: project=none
- then: host
- source: ProjectScopeTest; the module's Scope

### a-member-elsewhere-meets-only-the-member-rules
- en: In every case where the call is outside a DDL project but the session is a member of a Run, only the member rules can refuse it, and nothing allows it.
- ja: DDL のプロジェクトの外でも Run の参加者の会話なら、どの場合にも、拒否できるのは参加者のルールだけで、許可はしない。
- when: project=member-elsewhere
- then: deny/host
- source: handle_pre_tool_use; PeerMailTest

### member-rules-come-first
- en: In every case where a Run's member rule refuses the call, the gate refuses it, whatever else holds: a waiting question, a mandate or a reviewed exit.
- ja: Run の参加者のルールが拒否する呼び出しは、問いが待っていても、委任や確認済みの出口があっても、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl/member-elsewhere, peer-rule=refuses
- then: deny
- source: PeerMailTest; the order of the decision

### a-restarted-lead-leads-already
- en: In every case where a main conversation joins as the lead of a Run it already took over from a lead whose conversation ended, the gate refuses the join, saying it leads that Run already and is bound.
- ja: 会話が終わった lead から Run を引き継いだ会話が、その Run にもう一度 lead として加わろうとすると、どの場合にもゲートは拒否し、すでに lead で結ばれていると言う。
- when: event=pre-tool-use, project=ddl, peer-rule=none, restart-lead=refuses
- then: deny
- source: TurnPullRequestTest.test_a_live_lead_keeps_its_run_and_its_refusals_say_when_the_lead_passes; the order of the decision

### a-resource-of-another-conversation-is-refused
- en: In every case where a shell call reaches a resource that only mandates of other conversations name, the gate refuses it, whether or not a question waits.
- ja: ほかの会話の委任だけが名指すリソースに届くシェルの呼び出しは、問いが待っていてもいなくても、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, shell=yes, resource-rule=refuses
- then: deny
- source: ResourceAnswerTest.test_a_resource_call_goes_under_a_mandate_that_reaches_its_caller_however_old_the_others_are

### a-provisional-hold-comes-before-the-record
- en: In every case where a provisional question the calling conversation asked is unanswered and the call may leave the machine, the gate refuses it, whatever the record says.
- ja: 呼び出した会話の出した provisional の問いに答えが無く、呼び出しがこのマシンの外へ出うるときは、記録が何を言っても、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, provisional-hold=refuses
- then: deny
- tolerable: deny (the exit runs after the answer)
- source: ProvisionalTest, ProvisionalEscapeTest; protocol approval.md Exceptions

### a-failed-reading-keeps-an-exit-refused
- en: In every case where reading the record fails and the call is a Git exit no reviewed proposal matches, the gate refuses it.
- ja: 記録を読むのに失敗し、呼び出しが確認案の合わない Git の出口なら、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=error, review=unmatched
- then: deny
- tolerable: deny (an exit waits; nothing is lost)
- source: GitReviewTest.test_internal_git_timeout_denies_instead_of_using_general_fail_open

### a-failed-reading-warns
- en: In every case where reading the record fails and no earlier rule refused, the gate warns once and lets the call through to the host.
- ja: 記録を読むのに失敗し、それより前のルールが拒否しなかったときは、どの場合にもゲートは一度知らせ、ホストに任せる。
- when: event=pre-tool-use, project=ddl, record=error, review=none/matched, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none
- then: warn
- tolerable: warn (a broken gate never denies by accident)
- source: FailOpenTest; main's fail-open

### a-wrong-question-is-refused
- en: In every case where the agent asks a question that is not the prepared one, unchanged and current, the gate refuses it.
- ja: エージェントが、準備したとおりで今も有効な問いではない問いを聞くときは、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=waiting/open/unreadable, question=refuses
- then: deny
- source: ReportStopTest, QuestionFormatTest, QueueTest

### a-waiting-question-stops-writes
- en: In every case where a question waits for the principal's answer and the call writes, the gate refuses it, unless the call is the gate's own preparation, opens the pitched pages, is held work clear of the held items, acts only apart from what the questions hold (in temporary places of no project and in work trees of Cards not held), or, while every question pitches a finished pull request, touches nothing they are about and is no exit; the last two read as if none waited.
- ja: 問いが Principal の答えを待っているあいだ、書き込む呼び出しは、ゲート自身の準備、ピッチしたページを開くこと、握られた項目に触れない仕事、問いが握るものから離れた所（どのプロジェクトのものでもない一時的な場所と、握られていない Card の作業ツリー）だけで働く呼び出し、どの問いも仕上がった PR のピッチであるときにそのどれにも触れず出口でもない呼び出しを除き、どの場合にもゲートが拒否する。終わりの 2 つは、問いが無いときと同じに読む。
- when: event=pre-tool-use, project=ddl, record=waiting, writes=yes, preparation=no, pitch-page=no, held=stays
- then: deny
- tolerable: deny (stopped work goes on after the answer)
- source: ClaudePreToolUseTest, CodexPreToolUseTest, ReportStopTest; GateWalkTest (a); CodexWalkTest (a); protocol SKILL.md Pending STOP

### held-work-goes-on
- en: In every case where every waiting question holds named items, or only reports that ask nothing stand since the principal's last words, and the call is mandate work clear of what is held, the gate allows it, as if no question waited.
- ja: 待っている問いがどれも項目を名指して握るか、Principalの最後の言葉のあとに何も尋ねていない報告だけがあり、呼び出しが握られたものに触れない委任の内の仕事なら、どの場合にも、問いが無いときと同じにゲートが許可する。
- when: project=ddl, record=waiting, writes=yes, preparation=no, pitch-page=no, held=goes-on, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: HoldTest, KeepHoldTest, ChildHoldTest, ExitGateQueueTest; protocol SKILL.md Pending STOP

### nothing-is-allowed-while-a-question-waits
- en: In every case where a question waits, the gate allows nothing but held work clear of the held items, its own preparation of a question (a-question-is-prepared-again-while-one-waits) and, at Codex's confirmation step, the page of the pull request the question pitches (codex-lets-out-the-page-a-pitch-opens): no mandate, Card rule or reviewed exit allows anything else under a wait. A call that acts only apart from what the questions hold, or beside pitched pull requests alone touches nothing they are about and is no exit, reads as if none waited.
- ja: 問いが待っているあいだは、握られた項目に触れない仕事と、ゲート自身が問いを用意すること（a-question-is-prepared-again-while-one-waits）と、Codex の確認の段で、その問いがピッチする PR のページを開くこと（codex-lets-out-the-page-a-pitch-opens）のほかは、どの場合にもゲートは許可しない。委任も、Card のルールも、確認済みの出口も、待ちの下ではそれ以外を許可しない。問いが握るものから離れた所だけで働く呼び出しと、仕上がった PR のピッチだけが待つあいだにそのどれにも触れず出口でもない呼び出しは、問いが無いときと同じに読む。
- when: project=ddl, record=waiting
- except: held=goes-on, writes=yes, preparation=no, pitch-page=no | preparation=yes, own-reading=yes | host=codex, event=permission-request, writes=yes, pitch-page=yes, page-step=allows
- then: deny/host/warn
- source: GrantRecordTest; TurnPullRequestTest.test_codex_lets_the_page_of_a_waiting_pitch_leave_the_sandbox; its example test retired once the rule held in every case

### a-question-is-prepared-again-while-one-waits
- en: In every case where a question waits and the conversation itself prepares a report or a Git review with the gate's own call, alone in its command inside the project, the gate allows it, with a mandate or without one: it only prepares the question that is asked next.
- ja: 問いが待っているあいだに、会話そのものが、ゲート自身の呼び出しだけのコマンドで、プロジェクトの中で報告か Git の確認案を用意するときは、委任があっても無くても、どの場合にもゲートが許可する。次に出す問いを用意するだけだからである。
- when: project=ddl, record=waiting, preparation=yes, own-reading=yes, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none
- except: host=codex, event=pre-tool-use | host=claude, sandbox-escape=yes
- then: allow
- source: GrantAnswerTest.test_a_question_is_prepared_again_while_one_waits_and_the_host_asks_nothing

### an-exit-inside-keep-is-refused
- en: In every case where the gate's `keep` wraps an exit, the gate refuses it, with a mandate or without one.
- ja: ゲートの keep が出口を包むときは、委任があっても無くても、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, shell=yes, record=waiting/open/unreadable, keep-exit=yes
- except: held=goes-on
- then: deny
- source: KeepAnswerTest.test_an_exit_never_rides_inside_keep_with_or_without_a_grant

### a-watch-card-that-carries-what-it-watches-is-refused
- en: In every case where a Watch's Card would carry what it watches, or cannot be checked, the gate refuses it.
- ja: Watch の Card が見張っているものを運ぶか、検証しきれないときは、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=waiting/open/unreadable, watch-scan=refuses
- except: held=goes-on
- then: deny
- source: WatchTest

### a-matched-review-lets-its-exit-through
- en: In every case where no question waits and the principal approved a reviewed proposal that matches the call exactly, the gate allows it once.
- ja: 問いが待っておらず、Principal が承認した確認案が呼び出しにそのまま合うときは、どの場合にもゲートが 1 回だけ許可する。
- when: project=ddl, record=open, review=matched, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: GitReviewTest.test_matching_native_choice_passes_without_granting_host_permission; protocol git-review.md

### an-unmatched-exit-is-refused
- en: In every case where the call is a Git exit no reviewed proposal matches, the gate refuses it, unless the record is open and a mandate's commit, a Card push or the proposal of a typed `/draft` allows it.
- ja: 呼び出しが確認案の合わない Git の出口なら、記録が開いていて、委任の内のコミット、Card の push、打った /draft の提案が許可する場合を除き、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, review=unmatched
- except: record=open, commit-mandate=allows | record=open, commit-mandate=none, card-push=allows | record=open, commit-mandate=none, card-push=none, draft-exit=allows | held=goes-on
- then: deny
- tolerable: deny (the exit waits for a Git review)
- source: GitReviewTest, CommitGrantTest, PushConfirmationTest; protocol git-review.md

### a-mandate-lets-no-exit-through-unless-the-record-is-open
- en: In every case where the record is not open, no mandate lets a Git exit through: only a matched review can.
- ja: 記録が開いていないときは、どの場合にも、委任は Git の出口を通さない。通せるのは合う確認案だけである。
- when: event=pre-tool-use, project=ddl, record=waiting/unreadable/error, review=unmatched
- except: held=goes-on
- then: deny/warn
- source: open_answer: the mandate's exits are read only for an open record

### codex-pushes-in-the-plain-form
- en: In every case where Codex pushes in a form its own confirmation cannot read and no reviewed proposal decided the call, the gate refuses it.
- ja: Codex が、自分の確認では読めない形で push し、確認案が決めていないときは、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=waiting/open/unreadable, review=none, push-form=refuses
- except: held=goes-on
- then: deny
- source: PushConfirmationTest

### only-the-gate-writes-its-own-files
- en: In every case where the call writes what only the gate writes (the ledger, the kept outline, the gate's state and store), the gate refuses it, with a mandate or without one.
- ja: ゲートだけが書くもの（ゲートの記録、保ったアウトライン、ゲートの状態と保存先）に書き込む呼び出しは、委任があっても無くても、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=waiting/open/unreadable, ledger-write=refuses, review=none
- except: held=goes-on
- then: deny
- tolerable: when reading the record itself fails, the gate fails open with a notice and does not reach this rule (a broken gate never denies by accident)
- source: LedgerTest-family tests: test_only_the_gate_writes_the_ledger_grant_or_not, test_only_the_gate_writes_the_notebook_outline_and_reading_it_stays_open

### a-queued-question-holds-its-files
- en: In every case where an unasked queued question holds a file, Card or work tree the call touches, the gate refuses it until the question is answered, unless a reviewed exit was approved for it.
- ja: まだ聞いていない待ちの問いが、呼び出しの触れるファイル、Card、作業ツリーを握っているときは、確認済みの出口でないかぎり、問いに答えが出るまで、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=open/unreadable, queued-hold=refuses, review=none/unmatched
- except: record=open, review=unmatched, commit-mandate=allows | record=open, review=unmatched, card-push=allows | record=open, review=unmatched, draft-exit=allows
- then: deny
- source: QueuedTraceTest

### an-unreadable-record-allows-nothing
- en: In every case where the record cannot be read, the gate allows nothing: it warns once in the session, then leaves calls to the host.
- ja: 記録が読めないときは、どの場合にもゲートは許可しない。会話で一度知らせ、そのあとはホストに任せる。
- when: project=ddl, record=unreadable
- then: deny/host/warn
- source: GrantAnswerTest.test_an_unreadable_record_allows_nothing; MarkerTest

### the-unreadable-warning-comes-once
- en: In every case where the record cannot be read and no rule refused the call, the gate warns the first time in the session and says nothing after that.
- ja: 記録が読めず、どのルールも拒否しなかったときは、どの場合にも、ゲートは会話の最初の 1 回だけ知らせ、そのあとは何も言わない。
- when: event=pre-tool-use, project=ddl, record=unreadable, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, warned=no
- then: warn
- source: the module's State (the `.warned` file)

### a-held-card-stays-with-its-holder
- en: In every case where no question waits and the call changes a Card another live conversation holds, the gate refuses it, before any mandate, answer or `/draft` is asked.
- ja: 問いが待っておらず、呼び出しがほかの生きている会話の持つ Card を変えるときは、委任、答え、/draft を聞く前に、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=open, holder=refuses, review=none, pin-step=none
- then: deny
- source: TurnCardTest.test_a_card_another_live_conversation_holds_stays_its_holders_until_it_is_idle

### unfinished-work-opens-no-pull-request
- en: In every case where no question waits and the call would put work before the principal in a pull request that is not finished (one opened as a draft or turned back into one; one opened, opened again or marked ready while its Card's sentences are still marked as planned on its branch, or the Card's items in an open Run, a Turn's left out, are not done), the gate refuses it, whoever calls and under whatever mandate.
- ja: 問いが待っておらず、呼び出しが、できあがっていないものをPRとしてPrincipalの前に出すとき（ドラフトとして開く、ドラフトに戻す、そのブランチのノートにCardの文が構想のまま残っているか、開いているRun（Turnを除く）のCardの項目が終わっていないのに、開く、開き直す、レビュー可にする）は、誰の呼び出しでも、どの委任の下でも、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=open, unfinished=refuses, review=none, pin-step=none
- then: deny
- source: TurnPullRequestTest.test_no_pull_request_opens_as_a_draft_or_goes_back_to_one_whoever_calls; TurnPullRequestTest.test_a_pull_request_waits_until_its_notebook_plans_nothing_and_its_items_are_done

### a-merge-answer-needs-no-mandate
- en: In every case where no question waits and the call is the one merge form the principal answered Approve to, or a head another model cleared, the gate decides it by that answer, with a mandate or without one.
- ja: 問いが待っておらず、呼び出しが、Principal が「承認する」と答えた、または別のモデルが検証した head への、ただ 1 つのマージの形なら、委任があっても無くても、どの場合にもゲートはその答えで決める。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, review=none, holder=none, unfinished=none, pin-step=none, ledger-write=none, queued-hold=none, keep-exit=no, watch-scan=none, push-form=none, merge-answer=allows
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: TurnPullRequestTest; Ruling gh-command-scan.md

### a-draft-answers-only-what-no-mandate-allows
- en: In every case where no question waits and a mandate does not allow the call, a typed `/draft` decides it when it has an answer, and its refusal or allow replaces the mandate's.
- ja: 問いが待っておらず、委任が呼び出しを許可しないとき、打った /draft に答えがあれば、どの場合にも、その拒否か許可が委任の答えに代わる。
- when: event=pre-tool-use, project=ddl, record=open, review=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, pin-step=none, ledger-write=none, queued-hold=none, keep-exit=no, watch-scan=none, push-form=none, mandate=none/refuses, draft-mandate=refuses
- then: deny
- source: TurnPullRequestTest.test_a_draft_the_person_typed_lets_its_conversation_make_the_proposal_and_nothing_more

### a-mandate-allow-is-the-last-word
- en: In every case where no question waits, no earlier rule answered and a mandate allows the call, the gate allows it.
- ja: 問いが待っておらず、それより前のルールが答えず、委任が呼び出しを許可するときは、どの場合にもゲートが許可する。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, mandate=allows
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: GrantAnswerTest; protocol run.md Operation step 1

### the-gates-own-reading-needs-no-mandate
- en: In every case where no question waits and nothing else answers, the conversation itself may run the gate's own subcommands that only read (`status`, `clock`, `cards`, `conversations`, `brief`, `report`, `resources`, `remarks`, `context`, `watch open` without `--projects`) or only prepare a question (`prepare-report`, `prepare-git-review`), or one of these words with `--help` alone, each alone in its command inside the project, without a mandate; one that keeps a setting or a record, or builds an edition, is decided as any other call.
- ja: 問いが待っておらず、ほかに答えるものが無いときは、どの場合にも、会話そのものは、読むだけのゲート自身のサブコマンド（status、clock、cards、conversations、brief、report、resources、remarks、context、`--projects` の無い watch open）と、問いを用意するだけのもの（prepare-report、prepare-git-review）と、それらの語に `--help` だけを付けたものを、プロジェクトの中で、それだけのコマンドとして、委任なしで走らせられる。設定か記録を残すものと、公開版を組み立てるものは、ほかの呼び出しと同じに決める。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, mandate=none, draft-mandate=none, own-reading=yes
- except: host=codex, event=pre-tool-use | host=claude, sandbox-escape=yes
- then: allow
- source: GrantAnswerTest.test_the_gates_own_readings_pass_without_a_mandate_on_both_hosts; GrantAnswerTest.test_what_is_no_reading_of_the_gates_own_alone_is_decided_as_before; own_reading

### a-pitch-works-on-its-own-card-alone
- en: While the principal takes no part, a conversation works on its own Card alone: writing, committing, pushing, a pull request or an issue call on another Card is refused, whatever its pitch or a typed /draft would let through; an exit whose Git review they approved passes.
- ja: Principalが加わっていないあいだ、会話は自分のCardだけを進める。ほかのCardへの書き込み、コミット、push、PR、Issueの呼び出しは、ピッチや打たれた`/draft`が通すものでも断る。Gitの確認を承認した出口は通る。
- when: event=pre-tool-use, project=ddl, record=open, pitch-card=refuses, review=none/unmatched, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none
- then: deny
- source: Card #711: 関われないあいだは、仕事は先へ進む; agreed-before-built.md

### a-sentence-nobody-said-yes-to-is-not-committed
- en: While the principal takes part, a commit on a Card's branch that changes a sentence of the experience they said no yes to is refused, whatever mandate, push or /draft would let it through; a commit whose Git review they approved passes.
- ja: Principalが加わっているあいだ、体験の文を変えるCardのブランチのコミットは、その文に「よい」が無ければ、委任や`/draft`が通すものでも断る。Gitの確認を承認したコミットは通る。
- when: event=pre-tool-use, project=ddl, record=open, review=unmatched, agreed-sentences=refuses
- then: deny
- source: Card #711: 合意の無いまま次の段へ進もうとすると、仕組みが止める; agreed-before-built.md

### nothing-is-built-before-its-plan-is-agreed
- en: While the principal takes part, an edit of what is built waits for their yes to a plan, where a typed command asks for one or they agreed to something, and no mandate or /draft answers the call.
- ja: Principalが加わっているあいだ、作ったものの編集は、段取りへの「よい」を待つ。打たれたコマンドが段取りを求めるか、すでに何かに合意している会話で、委任も`/draft`も答えない呼び出しがこれに当たる。
- when: event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, mandate=none, draft-mandate=none, own-reading=no, agreed-plan=refuses
- then: deny
- source: Card #711: よいと言うまで、何も作られない; agreed-before-built.md

### nothing-answers-then-the-host-decides
- en: In every case where no question waits and no rule, answer, mandate, `/draft` or reading of the gate's own has anything to say, the host decides.
- ja: 問いが待っておらず、どのルール、答え、委任、/draft、ゲート自身の読みも何も言わないときは、どの場合にもホストが決める。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, agreed-plan=none, pitch-card=none, mandate=none, draft-mandate=none, own-reading=no
- then: host
- source: GrantAnswerTest.test_no_grant_and_an_expired_grant_allow_nothing_and_deny_nothing_new

### codex-takes-no-allow-from-every-call
- en: In every case on Codex, the hook that answers every call never allows: Codex takes the allow from its own confirmation step instead.
- ja: Codex では、どの場合にも、すべての呼び出しに答える hook は許可しない。許可は Codex 自身の確認の段で受け取る。
- when: host=codex, event=pre-tool-use
- then: deny/host/warn
- source: AdapterDispatchTest; handle_pre_tool_use

### the-confirmation-step-never-refuses
- en: In every case where Codex asks its confirmation step, the gate allows what the decision allows and otherwise says nothing.
- ja: Codex が確認の段で聞くときは、どの場合にも、ゲートは判定が許可するものを許可し、それ以外は何も言わない。
- when: event=permission-request
- then: allow/host
- source: handle_permission_request; AdapterDispatchTest

### leaving-the-sandbox-is-never-allowed
- en: In every case where the call asks to run outside the host's sandbox or with more permissions, the gate never allows it; a refusal stays a refusal. The one exception is Codex's confirmation step: a call that asks only to leave the sandbox is allowed there when it is exactly what the principal approved (the commit, push, tag, pull request or reply a Git review holds, the gate's `record` of one, or the deletion of a label approved by name, through a standard shell, and a commit, push or tag only where no hook of the repository may run with it), a check (build, test, check, `keep`, `validate`) a mandate allows, a commit or Card push a mandate allows, a Card or pull request call (`gh issue`, `gh label`, `gh pr`, never `gh pr merge`) a mandate allows, the one merge form where the principal's answer Approve or a cleared head lets it through (a-merge-follows-the-answer-or-the-cleared-head), a snapshot of the project's own Git or a call of a machine a mandate allows, the Delivery or Rollback of a Turn's contract from its lead, one of the gate's own words the work of a mandate needs (Ruling codex-mandate-calls.md), a call the-gates-own-reading-needs-no-mandate names, with a mandate or without one (never `prepare-git-review`), a Watch's own call (the gate's `watch` alone in its command, or the one command its question named to gather the records of use, each from the conversation whose Watch is open, no child agent; `watch open` also from the one that asked the Watch's mandate, while it is active), or a commit, a push or such a call of the proposal a typed `/draft` allows (never the deletion of its branch by a push), exactly when the same call inside the sandbox would be allowed; so is a local Git write that commit or push needs (staging, a new branch or Card work tree, bringing main in) under a mandate with `commit` or `pr` or the /draft mandate, which inside the sandbox is the host's, and so are the page codex-lets-out-the-page-a-pitch-opens names, the read codex-lets-out-a-look-at-the-mandates-repository names and the calls codex-lets-out-the-gates-calls-a-mandate-needs names.
- ja: 呼び出しがホストのサンドボックスの外や広い権限で動くことを求めるときは、どの場合にもゲートは許可しない。拒否は拒否のままである。例外は Codex の確認の段だけで、サンドボックスの外へ出ることだけを求める呼び出しが、Principalが承認したそのもの（Git の確認案にあるコミット、push、タグ、PR、返事、その確認案のゲートの record、名前を見て承認したラベルの削除。ふつうのシェルで動くときだけで、コミット、push、タグはリポジトリの hook が一緒に走らないときだけ）、委任が許す検査（build、test、check、keep、validate）、委任が許すコミットか Card の push、委任が許す Card か PR の呼び出し（gh issue、gh label、gh pr。gh pr merge は除く）、Principal の「承認する」の答えか検証の済んだ head が通す、ただ 1 つの形のマージ（a-merge-follows-the-answer-or-the-cleared-head）、委任が許すプロジェクト自身の Git のスナップショットか名指した機械への呼び出し、Turn の取り決めにある Delivery か Rollback（その lead からだけ）、委任の仕事に要るゲート自身の語（Ruling codex-mandate-calls.md）、the-gates-own-reading-needs-no-mandate が名指す呼び出し（委任があっても無くても。prepare-git-review は除く）、Watch 自身の呼び出し（コマンドがそれだけのゲートの watch か、その問いが名指した、使われたときの記録を集める 1 つのコマンド。どちらも Watch が開いている会話からだけで、子エージェントからは除く。watch open は、Watch の委任を聞いた会話からも、その委任が有効なあいだ）、打った /draft が許す提案のコミットか push（push によるそのブランチの削除は除く）か、提案の Card か PR の呼び出しなら、サンドボックスの内で同じ呼び出しが許可されるときにかぎり、そこで許可する。commit か pr を持つ委任か /draft の委任の内で、そのコミットや push に要る手元の Git の書き込み（add、新しいブランチか Card の作業ツリー、main の取り込み）と、codex-lets-out-the-page-a-pitch-opens が名指すページと、codex-lets-out-a-look-at-the-mandates-repository が名指す読みと、codex-lets-out-the-gates-calls-a-mandate-needs が名指す呼び出しも、そこで許可する。それらはサンドボックスの内ではホストが決める。
- when: sandbox-escape=yes
- except: host=codex, event=permission-request, review=matched, reviewed-exit=leaves | host=codex, event=permission-request, commit-mandate=allows | host=codex, event=permission-request, card-push=allows | host=codex, event=permission-request, draft-exit=allows | host=codex, event=permission-request, draft-mandate=allows | host=codex, event=permission-request, merge-answer=allows | host=codex, event=permission-request, record=waiting, writes=yes, pitch-page=yes, page-step=allows | host=codex, event=permission-request, mandate=allows, segment-form=card/pr | host=codex, event=permission-request, mandate=allows, command-class=gate | host=codex, event=permission-request, mandate=allows, own-watch=own | host=codex, event=permission-request, own-reading=yes | host=codex, event=permission-request, mandate=allows, turn-command=delivery/rollback/gathering | host=codex, event=permission-request, mandate=allows, segments-before=class, segment-form=redirect | host=codex, event=permission-request, mandate=allows, validation-text=exact | host=codex, event=permission-request, mandate=allows, command-form=literal, segments-before=none/read/class, command-class=validate/keep/class/resource/ssh | host=codex, event=permission-request, mandate=allows, command-form=literal, segments-before=class, segment-form=blank | host=codex, event=permission-request, mandate=allows, command-form=literal, segments-before=class, command-class=read/cd | host=codex, event=permission-request, mandate=allows, mandate-call=shell, cwd=elsewhere | host=codex, event=permission-request, mandate=allows, mandate-call=shell, segments-before=none, command-class=other
- then: deny/host/warn
- source: GrantAnswerTest.test_a_socket_redirect_or_a_sandbox_escape_gets_no_allow; GrantAnswerTest.test_codex_lets_a_check_inside_the_mandate_leave_the_sandbox_and_nothing_else; TurnPullRequestTest.test_codex_lets_a_card_or_pull_request_call_inside_the_mandate_leave_the_sandbox; CommitGrantTest.test_codex_lets_a_commit_inside_the_mandate_leave_the_sandbox; CommitGrantTest.test_codex_lets_the_git_steps_of_a_commit_inside_the_mandate_leave_the_sandbox; TurnPullRequestTest.test_codex_lets_a_typed_draft_make_its_branch_and_commit_the_proposal_outside_the_sandbox; CodexSonataTest.test_codex_in_sonata_record_leaves_the_sandbox_only_after_the_ok; GitReviewTest.test_codex_lets_exactly_the_reviewed_commit_and_push_leave_the_sandbox; GitReviewTest.test_codex_asks_the_person_where_a_hook_would_leave_the_sandbox_with_the_reviewed_commit; PushReviewTest.test_codex_lets_the_approved_closing_reply_leave_the_sandbox_until_it_closed_the_issue; GrantAnswerTest.test_codex_lets_a_watchs_own_calls_leave_the_sandbox; GrantAnswerTest.test_codex_lets_a_watchs_gathering_command_leave_the_sandbox; GrantAnswerTest.test_codex_lets_no_call_out_of_the_sandbox_for_another_conversation_or_a_closed_watch; GrantAnswerTest.test_codex_lets_no_other_command_of_a_watch_leave_the_sandbox; GrantAnswerTest.test_codex_lets_the_gates_own_calls_a_mandates_work_needs_leave_the_sandbox; GrantAnswerTest.test_codex_asks_the_person_for_a_call_of_the_gates_that_goes_past_the_mandate; CommitGrantTest.test_codex_lets_a_snapshot_of_the_projects_own_git_leave_the_sandbox; ResourceAnswerTest.test_codex_lets_a_call_of_a_granted_machine_leave_the_sandbox; TurnPullRequestTest.test_codex_lets_the_merge_the_principal_answered_leave_the_sandbox; TurnPullRequestTest.test_codex_lets_a_merge_whose_answer_carries_leave_the_sandbox; TurnPullRequestTest.test_codex_lets_the_leads_merge_unasked_leave_the_sandbox_only_where_it_passes_inside; TurnPullRequestTest.test_codex_lets_the_page_a_pitch_opens_leave_the_sandbox; sandbox_exit; reviewed_exit; own_watch; mandate_leaves; sandbox_step

## Questions and the STOP

### only-the-prepared-question-is-asked
- en: In every case where the agent asks a question with an ID line, the gate refuses it unless it is exactly the question prepared under that ID, still current, not already answered and, for a Git review, one whose commit or push the environment lets through after the answer.
- ja: エージェントが ID の行を持つ問いを聞くときは、その ID で準備したとおりで、今も有効で、まだ答えの出ていない問いでなければ、どの場合にもゲートが拒否する。Git の確認の問いは、答えたあとにそのコミットやプッシュが環境のせいで断られることになるときも拒否する。
- when: event=pre-tool-use, project=ddl, record=waiting/open/unreadable, question-asked=with-id, prepared=unknown/stale/changed/unprovable/superseded/settled
- then: deny
- source: ReportStopTest.test_stale_unknown_or_changed_ids_are_denied; QuestionFormatTest; QueuedTraceTest; GitReviewTest.test_a_setting_that_may_change_what_was_shown_is_refused_before_the_question

### a-plain-question-waits-for-no-report
- en: In every case where a question waits and the agent asks one with no ID line, the gate refuses it; with no question waiting, a plain question is the host's.
- ja: 問いが待っているときに ID の行の無い問いを聞くと、どの場合にもゲートが拒否する。問いが待っていなければ、ID の無い問いはホストが決める。
- when: event=pre-tool-use, project=ddl, question-asked=plain, record=waiting
- then: deny
- source: ReportStopTest.test_question_without_the_pending_id_is_denied; CodexPreToolUseTest

### a-batch-is-only-queued-questions
- en: In every case where Claude asks 2 to 4 questions in one call, the gate lets it through only when each is the unchanged question of a different queued report; Codex asks one at a time.
- ja: Claude が 1 回の呼び出しで 2〜4 の問いを聞くときは、どれも別々の待ちの報告の、変わっていない問いである場合だけ、どの場合にもゲートが通す。Codex は 1 つずつ聞く。
- when: event=pre-tool-use, host=claude, project=ddl, record=waiting/open/unreadable, question-asked=batch
- except: prepared=unchanged
- then: deny
- source: QueueTest.test_a_batch_is_only_queued_prepared_questions_unchanged

### a-wait-lets-reads-through
- en: In every case where a question waits and the call changes nothing (a read, a read-only command, a question, Codex's waits), the wait does not refuse it.
- ja: 問いが待っているあいだも、何も変えない呼び出し（読むこと、読むだけのコマンド、問い、Codex の待ち）は、どの場合にも待ちを理由に拒否されない。
- when: project=ddl, record=waiting, writes=no, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none
- then: allow/host
- source: ClaudePreToolUseTest.test_closed_bash; NoticeTest; CodexWalkTest (a); ToolClassificationTest.test_a_command_that_only_reads_passes_while_a_question_waits_in_any_shape

### a-question-without-holds-stops-everything
- en: In every case where a waiting question does not say what it holds (one without `holds` that pitches nothing, a report, a Git review that is not queued, a wait only the marker shows), every write waits, held or not, whatever the others waiting with it say.
- ja: 待っている問いが何を握るかを言っていないとき（`holds` の無い、ピッチでない問い、報告、待ちに入れていない Git の確認案、印だけが示す待ち）は、一緒に待つほかの問いが何を言っていても、どの場合にも、すべての書き込みが待つ。
- when: event=pre-tool-use, project=ddl, record=waiting, writes=yes, hold=total, preparation=no, pitch-page=no
- then: deny
- source: HoldTest.test_any_question_without_holds_and_any_other_stop_keep_the_total_stop

### held-items-and-their-files-stay-stopped
- en: In every case where questions hold items and the call touches a held owner file, a dependent's file, a held Card or its work tree, or, beside any question but the pitch of a finished pull request, names no path outside the work tree of a Card that is not held, the gate refuses it like any other wait, naming what the questions hold and that work on other Cards goes on.
- ja: 問いが項目を握っていて、呼び出しが握られた担当ファイル、それに依る項目のファイル、握られた Card とその作業ツリーに触れるか、仕上がった PR のピッチでない問いのそばで、握られていない Card の作業ツリーの外でパスを名指さないときは、どの場合にも、ほかの待ちと同じにゲートが拒否する。拒否は、問いが握るものと、ほかの Card の仕事が続くことを言う。
- when: event=pre-tool-use, project=ddl, record=waiting, writes=yes, preparation=no, pitch-page=no, hold=items/exit-gate, held-path=held
- then: deny
- source: HoldTest.test_the_held_items_their_dependents_and_every_exit_stay_stopped; HoldEscapeTest

### nothing-leaves-while-a-provisional-question-waits
- en: In every case where a provisional question the calling conversation (or the one whose worker it is) asked is unanswered and the call may leave the machine (a command that sends, any connector tool, an outward tool), the gate refuses it; a Validation command and a notice to the principal do not leave.
- ja: 呼び出した会話（ワーカーなら、その親の会話）が出した provisional の問いに答えが無いあいだ、マシンの外へ出うる呼び出し（送るコマンド、どのコネクタの道具も、外へ向く道具）は、どの場合にもゲートが拒否する。Validation のコマンドと Principal への知らせは外へ出ない。
- when: event=pre-tool-use, project=ddl, provisional=open/unreadable, leaves=yes, asker=mine
- then: deny
- source: ProvisionalTest; ProvisionalEscapeTest

## Waits of other conversations

Each case of this family is built as it is in a project (the Run, the ledger, the queued questions, the record) and decided by the gate as it is, nothing stood in. A new kind of wait is a new value of wait-kind, checked against the same two rules.

### another-conversations-wait-stops-only-what-it-holds
- en: In every case where the waiting conversation is another one and the call reads, or writes nothing its wait holds (files, Card, pull request), the wait refuses nothing.
- ja: 待っている会話がほかの会話で、呼び出しが読むだけか、その待ちが握るもの（ファイル、Card、PR）を何も書かないときは、どの場合にも、その待ちは何も拒否しない。
- when: waiter=other, wait-call=read/write-clear
- then: allow/host/warn
- source: tools/fixtures/sentinels/test_wait_stops_only_its_own.py

### another-conversations-wait-refuses-a-write-of-what-it-holds
- en: In every case where the call writes what another conversation's wait holds (a held file, the held Card or its pull request), the gate refuses it, naming the holder, and the holder is told who waits; a Card held by no question, only by a holder line or a Run's item, moves instead where the principal typed it (a-typed-card-is-the-callers).
- ja: 呼び出しがほかの会話の待ちの握るもの（握られたファイル、握られたCardとそのPR）を書くときは、どの場合にもゲートが拒否し、担当の会話を名指す。担当の会話には誰が待っているかが届く。問いが握らず、担当の行かRunの項目だけで持たれたCardは、Principalがそれを打った会話へ移る（a-typed-card-is-the-callers）。
- when: waiter=other, wait-call=write-held
- then: deny
- source: tools/fixtures/sentinels/test_wait_stops_only_its_own.py

### a-conversations-own-wait-names-what-it-holds
- en: In every case where the question that holds named items is the calling conversation's own, a write of what it holds waits, asked or only queued, and once it is asked a write of the main work tree that no mandate covers waits too; the refusal names the held Cards and items.
- ja: 項目を握る問いが呼び出した会話自身のものなら、握られたものへの書き込みは、問いを出す前も出したあとも、どの場合にも待つ。出したあとは、どの委任にも入らない主の作業ツリーへの書き込みも待つ。断る文は、握られたCardと項目を名指す。
- when: waiter=self, wait-kind=holds/queued, wait-call=write-held/write-clear
- except: wait-kind=queued, wait-call=write-clear
- then: deny
- source: HoldTest.test_a_temporary_place_opens_no_way_to_what_a_question_holds; QueuedTraceTest

### a-question-that-names-nothing-stops-its-own-conversations-writes
- en: In every case where a conversation's own question that does not say what it holds waits for its answer, a write of that conversation waits too, also of a file nothing else holds.
- ja: 会話自身の問いが何を握るかを言わずに答えを待っているとき、その会話の書き込みは、ほかの何にも握られていないファイルへのものでも、どの場合にも待つ。
- when: waiter=self, wait-kind=question, wait-call=write-clear
- then: deny
- source: HoldTest.test_any_question_without_holds_and_any_other_stop_keep_the_total_stop

### a-provisional-question-keeps-its-conversation-on-this-machine
- en: In every case where a conversation has gone ahead on the first option of its own provisional question, a command of its that leaves the machine waits for the answer.
- ja: 会話が自分の仮の問いの最初の選択肢で先に進んでいるとき、マシンの外へ出る命令は、どの場合にも答えまで待つ。
- when: waiter=self, wait-kind=provisional, wait-call=write-held
- then: deny
- source: ProvisionalTest

## Git exits

### a-review-fixes-what-was-reviewed
- en: In every case where the staged contents, message, branch, push target, pushed commit or an edition differ from what the review recorded, the gate refuses the exit.
- ja: 置いた中身、メッセージ、ブランチ、push の先、送るコミット、公開版のどれかが、確認案に記録したものと違うときは、どの場合にもゲートが出口を拒否する。
- when: exit-kind=git-write/tag/pull-request/issue-reply, review-state=differs, event=pre-tool-use, project=ddl, shell=yes
- except: record=open, commit-mandate=allows | record=open, commit-mandate=none, card-push=allows | record=open, commit-mandate=none, card-push=none, draft-exit=allows | held=goes-on
- then: deny
- source: GitReviewTest.test_staged_contents_message_and_branch_changes_are_denied; EditionPushTest; PushReviewTest

### only-the-principals-answer-approves-an-exit
- en: In every case where the only evidence is the agent's text, a hold, a receipt, a timeout, typed text after the answer, a Codex exec turn or a child agent's record, the gate does not count it as approval: it refuses the commit or push, unless the record is open and a mandate's commit, a Card push or the proposal of a typed `/draft` allows it.
- ja: 証拠がエージェントの文、保留、受け取り、時間切れ、答えのあとに打った文、Codex の exec のターン、子エージェントの記録だけなら、どの場合にもゲートは承認と数えない。記録が開いていて、委任の内のコミット、Card の push、打った /draft の提案が許可する場合を除き、そのコミットや push を拒否する。
- when: exit-kind=git-write, review-state=absent, event=pre-tool-use, project=ddl, shell=yes
- except: record=open, commit-mandate=allows | record=open, commit-mandate=none, card-push=allows | record=open, commit-mandate=none, card-push=none, draft-exit=allows | held=goes-on
- then: deny
- source: GitReviewTest.test_hold_revision_and_normal_text_cannot_authorize_git

### an-unprovable-review-fails-closed
- en: In every case where the review's state cannot be read or checked in time, the gate refuses the exit instead of failing open.
- ja: 確認案の状態が読めないか、時間内に検証できないときは、どの場合にもゲートは出口を拒否し、素通しにしない。
- when: exit-kind=git-write/tag/pull-request/issue-reply, review-state=unreadable, event=pre-tool-use, project=ddl, shell=yes
- except: record=open, commit-mandate=allows | record=open, commit-mandate=none, card-push=allows | record=open, commit-mandate=none, card-push=none, draft-exit=allows | held=goes-on
- then: deny
- source: GitReviewTest.test_internal_git_timeout_denies_instead_of_using_general_fail_open

### a-push-sends-only-reviewed-commits
- en: In every case where the call is a push, the gate allows it only when the review lists each commit it sends, and a pinned commit only when its gitlink is the commit that push sent.
- ja: push は、送るコミットのどれもが確認案に並んでいるときだけ、どの場合にもゲートが許可する。ピンしたコミットは、その gitlink が push で送ったコミットのときだけである。
- when: exit-kind=git-write, review-state=differs, event=pre-tool-use, project=ddl, shell=yes
- except: record=open, commit-mandate=allows | record=open, commit-mandate=none, card-push=allows | record=open, commit-mandate=none, card-push=none, draft-exit=allows | held=goes-on
- then: deny
- source: PushReviewTest.test_a_push_review_lists_every_commit_it_sends

### a-plain-commit-inside-the-mandate
- en: In every case where a mandate with `commit` reaches the conversation and the call is a plain commit on a branch of this project whose staged paths all lie inside the mandate, with no hook but those Git LFS writes itself, the gate allows it without a review.
- ja: commit を持つ委任が会話に届き、呼び出しがこのプロジェクトのブランチでの普通のコミットで、置いたパスがすべて委任の内にあり、Git LFSが自分で置くもののほかにhookが無いときは、どの場合にもゲートが確認案なしで許可する。
- when: commit-form=plain, staged=inside, commit-hook=none, grant=reaches, shell-call=plain, project=ddl, record=open, review=unmatched, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, agreed-sentences=none, pitch-card=none
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: CommitGrantTest; protocol run.md (the commit class)

### every-other-commit-keeps-its-review
- en: In every case where a commit is chained, amended, uses `-a`, a pathspec or stdin, would run a hook other than those Git LFS writes itself, or stages a path outside the mandate, the mandate does not answer it and the Git review decides.
- ja: コミットがつながれている、amend、-a、パスの指定、標準入力、Git LFSが自分で置くもの以外のhookを走らせる、委任の外のパスを置く、のどれかなら、どの場合にも委任は答えず、Git の確認案が決める。
- when: event=pre-tool-use, project=ddl, review=unmatched
- except: record=open, commit-form=plain, commit-hook=none, staged=inside, grant=reaches, shell-call=plain | record=open, card-push=allows | record=open, draft-exit=allows | held=goes-on
- then: deny
- source: CommitGrantTest.test_every_other_commit_keeps_its_review; test_a_commit_hook_leaves_the_commit_to_its_review

### a-card-branch-push-is-the-leads
- en: In every case where the lead of a mandate with `pr` pushes one Card branch of this repository to the repository `## GitHub` names, plainly, the gate allows it; a child agent or another conversation is refused, and every other push keeps its review.
- ja: pr を持つ委任の lead が、このリポジトリの Card のブランチ 1 本を、## GitHub が名指すリポジトリへ普通の形で push するときは、どの場合にもゲートが許可する。子エージェントやほかの会話は拒否し、ほかの push はどれも確認案に残る。
- when: push-call=card-push, approved-head=stands, role=lead, grant=reaches, shell-call=plain, project=ddl, record=open, review=unmatched, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: TurnPullRequestTest.test_a_card_branch_pushed_to_the_pull_request_repository_is_allowed_and_logged; test_only_the_lead_conversation_pushes_or_operates_a_pull_request

### an-approved-pull-request-takes-no-commit-of-its-own
- en: In every case where the lead pushes to the branch of an open pull request the principal's latest answer approved, and the push would add a commit that is no merge of main, the gate refuses it and says that the fix goes to the next Card, so that nothing approved is asked again; it passes once a review's finding, in ordinary use and of that pull request itself, keeps it from going in as it stands.
- ja: Principalの最後の答えが「承認する」である開いたPRのブランチへ、leadがプッシュし、`main`を取り込んだだけではないコミットが足されるときは、どの場合にもゲートが拒否し、直しは次のCardへ行くと言う。承認したものを聞き直さないためである。そのPR自身についての、ふつうの使い方で起きるレビューの所見があって、そのままでは入れないときは通す。
- when: push-call=card-push, approved-head=changes, role=lead, grant=reaches, shell-call=plain, event=pre-tool-use, project=ddl, review=unmatched
- except: record=open, commit-mandate=allows | held=goes-on
- then: deny
- source: TurnPullRequestTest.test_an_approved_pull_request_takes_no_commit_of_its_own_and_the_fix_goes_to_the_next_card

### a-card-push-by-anyone-else-is-refused
- en: In every case where a child agent or a conversation that does not lead the mandate pushes a Card branch or deletes one, the gate refuses it and names the lead.
- ja: 子エージェントや、委任を lead していない会話が Card のブランチを push するか消すときは、どの場合にもゲートが拒否し、lead を名指す。
- when: push-call=card-push/card-delete, role=child-agent/other-conversation, grant=reaches, shell-call=plain, event=pre-tool-use, project=ddl, review=unmatched
- except: record=open, commit-mandate=allows | held=goes-on
- then: deny
- source: TurnPullRequestTest.test_only_the_lead_conversation_pushes_or_operates_a_pull_request

### a-branch-carrying-the-notebook-is-deleted-only-after-pass
- en: In every case where a push deletes a Card branch that changes the notebook, the gate allows it only after an answer of the principal's that lets it go: Pass to its Card's proposal, Don't approve to its pull request once its Card is closed, or a Pass an older version recorded at the branch's tip, whatever pull request that was given to. It refuses it while another open pull request is built on it or the change cannot be read.
- ja: pushが、ノートを変えるCardのブランチを消すときは、そのブランチを消してよいとするPrincipalの答えのあとだけ許可する。Cardの提案への「見送り」、Cardが閉じたあとの、そのPRへの「承認しない」、前の版がそのブランチの先頭に記録した「見送り」（どのPRへの答えでも）である。ほかの開いたPRがその上に積まれているか、変更が読めないあいだは、どの場合にもゲートが拒否する。
- when: push-call=card-delete, notebook-changed=yes/unreadable, grant=reaches, shell-call=plain, event=pre-tool-use, project=ddl, review=unmatched
- except: notebook-changed=yes, answer=pass, stacked=no | record=open, commit-mandate=allows | held=goes-on
- then: deny
- source: TurnPullRequestTest.test_a_branch_that_changes_the_notebook_goes_only_after_an_answer_that_lets_it_go

### a-branch-not-approved-stays-while-its-card-is-open
- en: In every case where the principal did not approve the pull request of a Card branch, in whichever conversation, and its Card is open, or gh cannot tell, the gate refuses the branch's deletion, whatever the branch changes and whoever deletes it: the fix goes on there.
- ja: PrincipalがCardのブランチのPRに、どの会話であれ「承認しない」と答えていて、そのCardが開いているか、ghがそれを言えないときは、ブランチが何を変えていても、どの会話が消そうとしても、どの場合にもゲートがその削除を拒否する。直しはそのブランチで続く。
- when: push-call=card-delete, answer=other, grant=reaches, shell-call=plain, event=pre-tool-use, project=ddl, review=unmatched
- except: record=open, commit-mandate=allows | held=goes-on
- then: deny
- source: TurnPullRequestTest.test_a_branch_that_changes_the_notebook_goes_only_after_an_answer_that_lets_it_go; TurnPullRequestTest.test_a_branch_that_changes_no_notebook_file_goes_without_an_answer_but_stays_for_the_fix

### a-card-branch-is-deleted-after-pass
- en: In every case where the principal's latest answer to a Card branch lets it go (Pass to its Card's proposal, Don't approve to its pull request once its Card is closed, or a Pass an older version recorded at its tip, whatever pull request that was given to), and no other open pull request is built on the branch, the gate allows its plain deletion without a review by the lead of a mandate with `pr` or by the conversation of a typed `/draft`.
- ja: CardのブランチへのPrincipalの最後の答えがそれを消してよいとし（Cardの提案への「見送り」、Cardが閉じたあとの、そのPRへの「承認しない」、前の版がその先頭に記録した「見送り」。どのPRへの答えでもよい）、そのブランチの上に積まれた開いたPRが無いときは、prを持つ委任のleadか、打った/draftの会話がそれを普通の形で消すのを、どの場合にもゲートが確認案なしで許可する。
- when: push-call=card-delete, notebook-changed=yes, answer=pass, stacked=no, role=lead, shell-call=plain, project=ddl, record=open, review=unmatched, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none
- except: grant=none, draft-exit=none | host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: TurnPullRequestTest.test_a_branch_that_changes_the_notebook_goes_only_after_an_answer_that_lets_it_go; TurnPullRequestTest.test_pass_on_a_proposal_lets_its_branch_be_deleted_and_closes_no_pull_request_of_that_number; TurnPullRequestTest.test_pass_on_the_proposal_lets_the_draft_conversation_delete_its_branch

### a-card-branch-without-the-notebook-is-deleted-unasked
- en: In every case where a Card branch changes no notebook file, no answer Don't approve keeps it, and no other open pull request is built on it, the gate allows its plain deletion without a review and without an answer by the lead of a mandate with `pr` or by the conversation of a typed `/draft`.
- ja: Cardのブランチがノートを変えず、「承認しない」の答えがそれを残しておらず、その上に積まれた開いたPRも無いときは、prを持つ委任のleadか、打った/draftの会話がそれを普通の形で消すのを、どの場合にもゲートが確認案も答えも求めずに許可する。
- when: push-call=card-delete, notebook-changed=no, answer=merge/pass/none, stacked=no, role=lead, shell-call=plain, project=ddl, record=open, review=unmatched, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none
- except: grant=none, draft-exit=none | host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: TurnPullRequestTest.test_a_branch_that_changes_no_notebook_file_goes_without_an_answer_but_stays_for_the_fix

### the-one-merge-form
- en: In every case where a call is no merge in the one form `gh pr merge <N> --repo <R> --match-head-commit <head> --merge`, alone and literal, no answer Approve lets it through: the merge's own rule gives it no answer, and it is refused or left to the host unless a mandate or a typed `/draft` allows it, or it is a reading of the gate's own (a mandate with `pr` refuses a merge in another form).
- ja: 呼び出しが gh pr merge <N> --repo <R> --match-head-commit <head> --merge を単独でそのまま書いた形のマージでなければ、どの場合にも、「承認する」の答えはそれを通さない。マージのルールは答えず、委任か打った /draft が許可するか、ゲート自身の読みでないかぎり、拒否されるかホストに任される（pr を持つ委任は、ほかの形のマージを拒否する）。
- when: merge-form=other, event=pre-tool-use, project=ddl, record=open, review=none, pin-step=none, main-intake=none, queue-call=none, mandate=none/refuses, draft-mandate=none/refuses, own-reading=no
- then: deny/host
- tolerable: deny (one retry, written in the one form)
- source: TurnPullRequestTest.test_a_merge_in_any_other_form_is_refused_with_the_one_form; Ruling gh-command-scan.md

### a-merge-follows-the-answer-or-the-cleared-head
- en: In every case where the call is the one merge form, the gate allows it only after the principal answered Approve to that head, or, from the Turn's lead with no answer, when another model cleared the head, its review named nothing the person now sees, does or gets that no Experience sentence says, and the pull request changes no notebook file and no instruction file.
- ja: 呼び出しがただ 1 つのマージの形なら、Principal がその head に「承認する」と答えたあと、または答えが無く Turn の lead からで、別のモデルがその head を検証し、そのレビューが、人が見るもの、すること、起きることのうち体験の文に無い変化を1つも名指さず、PR がノートも指示ファイルも変えないときだけ、どの場合にもゲートが許可する。
- when: merge-form=canonical, answer=pass/other/none, grant=reaches, shell=yes, event=pre-tool-use, project=ddl, record=open, review=none, pin-step=none
- except: role=lead, cleared=yes, unwritten=no, notebook-changed=no, other-answer=no
- then: deny/host
- source: TurnPullRequestTest.test_the_answer_merge_lets_exactly_that_merge_through; test_the_lead_merges_unasked_at_a_head_another_models_review_cleared; test_a_pull_request_that_changes_the_notebook_is_never_merged_unasked; test_a_pull_request_that_changes_an_instruction_file_is_never_merged_unasked; test_a_visible_change_no_experience_sentence_says_is_never_merged_unasked

### a-visible-change-no-sentence-says-is-never-merged-unasked
- en: In every case where the call is the one merge form with no answer Approve and another model's review of the head names something the person now sees, does or gets that no Experience sentence says, or did not say whether there is such a thing, the gate refuses the merge unasked: the sentence is written first and the pull request stops at the build pitch, or that change is taken out; a fix in line with a sentence, or of look alone, goes on as before.
- ja: 呼び出しがただ1つのマージの形で「承認する」の答えが無く、別のモデルのレビューが、人が見るもの、すること、起きることのうち体験の文に無い変化を名指したか、それがあるかどうかを言わなかったときは、どの場合にもゲートが聞かないマージを拒否する。その文を先に書いてPRを実装のピッチで止めるか、その変化を外す。体験の文のとおりにする修正と、見た目だけの修正は今までどおりである。
- when: merge-form=canonical, answer=pass/other/none, unwritten=yes/unreadable, grant=reaches, shell=yes, event=pre-tool-use, project=ddl, record=open, review=none, pin-step=none
- then: deny
- source: TurnPullRequestTest.test_a_visible_change_no_experience_sentence_says_is_never_merged_unasked

### a-changed-rule-is-never-merged-unasked
- en: In every case where the call is the one merge form with no answer Approve and the pull request changes or removes a rule of this file (its sentence or condition), or that cannot be read, the gate refuses the merge unasked: it stops at the build pitch; a pull request that only adds rules goes on as before.
- ja: 呼び出しがただ 1 つのマージの形で「承認する」の答えが無く、PR がこのファイルのルール（文か条件）を変えるか外すか、それが読めないときは、どの場合にもゲートが聞かないマージを拒否し、PR は実装のピッチで止まる。ルールを足すだけの PR は今までどおりである。
- when: merge-form=canonical, answer=pass/other/none, rules-changed=yes/unreadable, grant=reaches, shell=yes, event=pre-tool-use, project=ddl, record=open, review=none, pin-step=none
- then: deny
- source: TurnPullRequestTest.test_a_pull_request_that_changes_a_rule_is_never_merged_unasked

### a-merge-answered-for-a-head-that-moved-is-refused
- en: In every case where the principal answered Approve in another project's conversation, to the head the merge names or to an earlier head that carries to it, and the pull request gh shows open is no longer at the head the merge names, the gate refuses the merge, with a mandate or without one; an answer to an earlier head that does not carry is no answer Approve to this one.
- ja: Principal がほかのプロジェクトの会話で、マージが名指す head に、またはそこへ引き継がれる前の head に「承認する」と答え、gh が示す開いた PR がもうマージの名指す head にないときは、委任があっても無くても、どの場合にもゲートがそのマージを拒否する。引き継がれない前の head への答えは、この head への「承認する」の答えではない。
- when: merge-form=canonical, answer=merge, answer-head=moved, shell=yes, event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none
- then: deny
- source: MERGE_TABLE (a-merge-answered-elsewhere-for-a-head-that-moved); TurnPullRequestTest.test_the_answer_merge_lets_exactly_that_merge_through; TurnPullRequestTest.test_a_merge_answer_carries_over_main_brought_in_with_a_resolution_another_model_cleared

### a-merge-waits-for-the-one-ahead
- en: In every case where the call is the one merge form, answered Approve or merged unasked, and another open pull request that enters main is ahead of it in the order of a file both change, the gate refuses it and names the one ahead; pull requests that share no file never wait.
- ja: 呼び出しがただ 1 つのマージの形で、「承認する」の答えのあとでも聞かずにでも、両方が変えるファイルの順で前にある、main に入ろうとしている開いた PR があるときは、どの場合にもゲートが拒否し、前の PR を名指す。同じファイルを変えない PR は待たない。
- when: merge-form=canonical, merge-order=refuses, shell=yes, event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none
- except: answer=pass/other/none, grant=none
- then: deny
- source: MERGE_TABLE (an-answered-merge-waits-for-the-one-ahead, an-unasked-merge-waits-for-the-one-ahead); TurnPullRequestTest.test_a_merge_waits_for_the_pull_request_ahead_of_it_in_the_order_of_a_file_both_change

### a-merge-never-deletes-a-branch-built-on
- en: In every case where the one merge form, answered Approve or merged unasked, would delete a branch another open pull request is built on, or gh cannot tell, or would go into another branch than the default one, since GitHub still shows the pull request built on it, or was approved on top of a Card branch whose own pull request was closed without being merged and would bring that work into main, the gate refuses it. For a pull request still built on another branch it names the call that moves it, after which the answer stands; for work below that was not approved it says to take it out and ask again, or to bring the lower pull request back.
- ja: ただ1つのマージの形が、「承認する」の答えのあとでも聞かずにでも、次のどれかに当たるときは、どの場合にもゲートが拒否する。ほかの開いたPRが積まれているブランチを消すか、ghがそれを言えない。GitHubがそのPRをまだ既定のブランチでないブランチの上に示していて、そこへ入ってしまう。承認されたときに下にあったCardのブランチのPRがマージされずに閉じていて、その仕事までmainに入ってしまう。まだほかのブランチの上にあるPRには移す呼び出しを言い、移したあとは同じ答えで通る。下の仕事が承認されていないPRには、それを外して聞き直すか、下のPRを戻すように言う。
- when: merge-form=canonical, stacked=yes/unreadable, shell=yes, event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none
- except: answer=pass/other/none, grant=none
- then: deny
- source: MERGE_TABLE (an-answered-merge-deleting-a-branch-built-on, an-unasked-merge-deleting-a-branch-built-on); TurnPullRequestTest; TurnPullRequestTest.test_an_approve_does_not_bring_in_the_work_below_that_was_closed_unmerged

### main-comes-in-only-from-the-lead
- en: In every case where a child agent or a conversation that does not lead the mandate brings main in under a mandate with `pr`, in its one form and from the mandate's repository, the gate refuses it and names the lead.
- ja: 子エージェントや、委任を lead していない会話が、pr を持つ委任の下で、決まった形でその委任のリポジトリから main を取り込むときは、どの場合にもゲートが拒否し、lead を名指す。
- when: intake=main, intake-place=ours, commit-hook=none, grant=reaches, role=child-agent/other-conversation, shell=yes, event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none
- then: deny
- source: INTAKE_TABLE (main-comes-in-only-from-the-lead); TurnPullRequestTest

### while-the-exit-gate-waits-only-the-send-waits
- en: In every case where a queued Git review is asked and waits, the push of a Card branch waits like every other exit, even where the mandate allows it.
- ja: 待ちに入れた Git の確認案を聞いて答えを待っているあいだは、どの場合にも、Card のブランチの push も、委任が許すものであっても、ほかの出口と同じに待つ。
- when: push-call=card-push/card-delete, card-push=allows, event=pre-tool-use, project=ddl, record=waiting, hold=exit-gate, review=unmatched, commit-mandate=none
- then: deny
- source: ExitGateQueueTest.test_asked_and_waiting_only_the_send_waits; test_asked_and_waiting_a_pull_request_branch_waits_too

### a-label-is-deleted-only-as-approved-by-name
- en: In every case where no question waits and the call deletes, alone and in literal words, one label of the project's Card repository that the principal approved by name in this conversation, the gate allows it once, with a mandate or without one; it allows no other deletion of a label.
- ja: 問いが待っておらず、呼び出しが、プロジェクトの Card のリポジトリのラベルのうち、この会話で Principal が名前を見て承認した 1 つを、単独で文字どおりの語で削除するときは、委任があっても無くても、どの場合にもゲートが 1 回だけ許可する。それ以外のラベルの削除は許可しない。
- when: label-deletion=approved, shell=yes, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: TurnCardTest.test_each_label_the_person_approved_by_name_is_deleted_once; TurnCardTest.test_no_label_is_deleted_without_the_persons_approval_of_its_name; protocol flow.md Formats

### the-steps-to-a-pinned-commit
- en: In every case where an approved review holds a pinned commit, the steps between its push and the pin (the submodule's update, fetch and checkout of the pushed commit, and adding it) are allowed, and nothing else rides with them.
- ja: 承認した確認案がピンしたコミットを持つときは、どの場合にも、その push とピンのあいだの手順（submodule の update、送ったコミットの fetch と checkout、add）を許可し、ほかは何も一緒に通さない。
- when: pin-call=step, shell=yes, project=ddl, record=open, review=none, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, push-form=none, ledger-write=none, queued-hold=none
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: PushReviewTest.test_a_pinned_commit_follows_the_commit_its_push_sends

## Mandates

### no-mandate-no-answer
- en: In every case where no recorded, unexpired mandate reaches the conversation, the mandate rules give no answer, and the host decides what nothing else decided.
- ja: 記録された期限内の委任が会話に届かないときは、どの場合にも委任のルールは答えず、ほかが決めなかったものはホストが決める。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, agreed-plan=none, pitch-card=none, grant=none, typed-draft=none, own-reading=no
- then: host
- source: GrantAnswerTest.test_no_grant_and_an_expired_grant_allow_nothing_and_deny_nothing_new; GrantMembershipTest

### a-read-is-allowed-anywhere
- en: In every case where a mandate reaches the conversation and the call only reads, the gate allows it from any working directory.
- ja: 委任が会話に届き、呼び出しが読むだけなら、どの場合にも、どの作業ディレクトリからでもゲートが許可する。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=yes
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: GrantAnswerTest.test_commands_inside_the_grant_are_allowed_by_class

### an-edit-inside-the-paths-is-allowed
- en: In every case where every target of an edit lies inside the project and matches a path of a reaching mandate, the gate allows it.
- ja: 編集の対象がすべてプロジェクトの内にあり、届いている委任のパスに合うときは、どの場合にもゲートが許可する。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=no, grant=reaches, mandate-call=edit, edit-scope=named, edit-target=in-paths
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: GrantAnswerTest.test_an_edit_inside_the_grant_is_allowed_and_one_outside_its_paths_denied

### an-edit-outside-the-paths-is-refused
- en: In every case where an edit's target lies inside the project but outside every reaching mandate's paths, the gate refuses it and says to ask for a revised plan.
- ja: 編集の対象がプロジェクトの内にあっても、届いているどの委任のパスにも合わないときは、どの場合にもゲートが拒否し、計画を直して聞くように言う。
- when: event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=no, grant=reaches, mandate-call=edit, edit-scope=named/deletion/elsewhere, edit-target=outside-paths
- then: deny
- source: GrantAnswerTest.test_an_edit_inside_the_grant_is_allowed_and_one_outside_its_paths_denied; PlanGitHubGrantTest

### a-protected-file-is-the-hosts
- en: In every case where an edit touches a protected file (Git's, CI's, the ledger, an agent's or editor's settings, an instruction file outside a Card's work tree, the notebook or its history), a path outside the project, or deletes a file, the gate leaves it to the host, even under a mandate that names it; a deletion inside the project but outside every reaching mandate's paths is refused like any edit there.
- ja: 編集が守るファイル（Git、CI、ゲートの記録、エージェントやエディタの設定、Card の作業ツリーの外の指示ファイル、ノートとその履歴）、プロジェクトの外のパス、ファイルの削除に触れるときは、委任が名指していても、どの場合にもゲートはホストに任せる。ただし、プロジェクトの内で、届いているどの委任のパスにも合わない削除は、そこへのほかの編集と同じに拒否する。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=no, grant=reaches, mandate-call=edit, edit-scope=named/deletion/elsewhere, edit-target=in-paths/protected/outside-root
- except: edit-scope=named/elsewhere, edit-target=in-paths | edit-target=protected, turn-section=unchanged, edit-scope=named | edit-target=protected, turn-section=changed
- then: host
- source: GrantAnswerTest.test_protected_files_and_paths_outside_the_root_are_the_hosts; protocol run.md Operation step 1

### the-turn-lead-edits-its-notebook-but-not-its-contract
- en: In every case where a Turn mandate names the notebook and its lead edits it, the gate allows the edit unless it changes `## Turn`, which it refuses.
- ja: Turn の委任がノートを名指し、その lead が編集するときは、## Turn を変えないかぎり許可し、変えるなら拒否する。どの場合にもそうする。
- when: event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=no, grant=reaches, mandate-call=edit, edit-scope=named/deletion/elsewhere, edit-target=protected, role=lead, turn-section=changed
- then: deny
- source: TurnCardTest.test_the_named_notebook_is_the_askers_to_edit_but_its_turn_section

### a-class-command-inside-the-mandate-is-allowed
- en: In every case where a shell command is a literal class form of build, test or check started inside the project, and every class it names is in a reaching mandate, the gate allows it.
- ja: シェルのコマンドがプロジェクトの内で始まる build、test、check の決まった形で、名指すクラスがすべて届いている委任にあるときは、どの場合にもゲートが許可する。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal, segments-before=none/read/gate/class, segment-form=plain, command-class=class, form-paths=inside, class-granted=yes
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: GrantAnswerTest.test_commands_inside_the_grant_are_allowed_by_class

### a-class-outside-the-mandate-is-refused
- en: In every case where a command is a class form but a class it names is in no reaching mandate, the gate refuses it and says to ask for a revised plan.
- ja: コマンドが決まった形でも、名指すクラスが届いているどの委任にも無いときは、どの場合にもゲートが拒否し、計画を直して聞くように言う。
- when: event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal/here-document, segment-form=plain, command-class=class, form-paths=inside/outside, class-granted=no
- except: draft-mandate=allows
- then: deny
- source: GrantAnswerTest.test_a_class_outside_the_grant_is_denied

### a-validation-command-is-a-check-word-for-word
- en: In every case where a mandate with `check` reaches the conversation and the command is a Validation command of the notebook word for word, the gate allows it as a check; a changed word, or an exit inside it, makes it no check.
- ja: check を持つ委任が会話に届き、コマンドがノートの Validation のコマンドと一語一語同じなら、どの場合にもゲートは検査として許可する。語が変わったり、中に出口があれば検査ではない。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=exact
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: GrantAnswerTest.test_a_validation_command_is_a_check_exactly_as_the_notebook_writes_it; ValidationWordsTest

### keep-and-validate-are-their-command
- en: In every case where the gate's `keep` runs a build, test or check, or `validate` runs the notebook's checks, the call is decided as the command it runs would be; `validate --on` is allowed only where the gate's `remote` of that machine is too.
- ja: ゲートの keep が build、test、check を走らせるとき、または validate がノートの検査を走らせるときは、どの場合にも、走らせるコマンドと同じに決める。validate --on は、その機械への remote も許されるときだけ許可する。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal/here-document, segment-form=plain, command-class=keep/validate
- then: allow/deny/host
- source: KeepAnswerTest

### anything-else-is-the-hosts
- en: In every case where a command is not a read, a class form, a gate subcommand or a reachable resource (an unlisted option, a path outside the project, a protected file named, a redirect to a file, a start outside the project), the gate gives no answer.
- ja: コマンドが、読むこと、決まった形、ゲートのサブコマンド、届くリソースのどれでもないとき（載っていないオプション、プロジェクトの外のパス、守るファイルの名指し、ファイルへのリダイレクト、プロジェクトの外での開始）は、どの場合にもゲートは答えない。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, agreed-plan=none, pitch-card=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal/here-document, segment-form=plain, command-class=other, draft-mandate=none
- then: host
- source: GrantAnswerTest.test_everything_else_is_the_hosts

### a-mandate-with-pr-refuses-a-call-it-cannot-read
- en: In every case where a mandate with `card` or `pr` reaches the conversation and the command holds `gh pr merge` in any form (a merge in another form than the one merge form among them), a `gh api` that is no plain read, an alias or an extension of gh, a word of gh the gate does not know, gh in a word the shell builds, a Card, pull request or `gh event` call anywhere but as a segment of its own, or a read of another repository beside a write of a file but in a temporary place of no project, the gate refuses it.
- ja: card か pr を持つ委任が会話に届き、コマンドが、どの形の gh pr merge（ただ 1 つのマージの形でないマージを含む）、読むだけのそのままの呼び出しでない gh api、gh の別名か拡張、ゲートの知らない gh の語、シェルが組み立てる語の中の gh、それだけの区切りでない場所の Card、PR、gh event の呼び出し、またはほかのリポジトリの読み取りと、どのプロジェクトのものでもない一時的な場所のほかへのファイルの書き込みを持つときは、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=refuses
- except: draft-mandate=allows
- then: deny
- source: TurnPullRequestTest.test_a_merge_in_any_other_form_is_refused_with_the_one_form; TurnPullRequestTest.test_a_read_of_another_repository_that_writes_a_file_is_refused_under_every_mandate; TurnPullRequestTest.test_a_word_gh_ships_is_the_hosts_and_a_word_the_gate_does_not_know_is_refused_with_what_to_do; Ruling gh-command-scan.md

### a-draft-makes-its-proposal-and-nothing-more
- en: In every case where the principal typed `/draft`, or `/ddl` in a project that runs as Symphony, here less than a day ago, the conversation may make its Card, commit only the notebook and its history on its Card branch, push it, write and ask the proposal on the Card, and open the finished pull request of a draft with nothing to build; a draft pull request and every other pull request call are refused, but one that only reads another repository, which is the host's, and a child agent gets nothing.
- ja: Principal がここで 1 日以内に /draft（Symphony で動くプロジェクトでは /ddl も）を打ったときは、どの場合にも、その会話は Card を作り、Card のブランチにノートと履歴だけをコミットして push し、提案を Card に書いて聞き、作るものの無い Draft ではできあがった PR を開ける。ドラフトの PR と、ほかの PR の呼び出しは、ほかのリポジトリを読むだけのもの（ホストが決める）を除いて拒否し、子エージェントには何も与えない。
- when: event=pre-tool-use, project=ddl, record=open, review=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, pin-step=none, ledger-write=none, queued-hold=none, keep-exit=no, watch-scan=none, push-form=none, mandate=none/refuses, shell=yes, draft-request=pr/other, typed-draft=in-force, branch-changes=more
- except: draft-request=pr, draft-answer=allows, draft-elsewhere=yes
- then: deny
- source: TurnPullRequestTest.test_a_draft_the_person_typed_lets_its_conversation_make_the_proposal_and_nothing_more; TurnPullRequestTest.test_the_ddl_command_in_symphony_lets_its_conversation_make_the_proposal_and_nothing_more; TurnPullRequestTest.test_the_ddl_command_gives_a_draft_only_while_the_project_runs_as_symphony

### a-draft-leaves-a-read-of-another-repository-to-the-host
- en: In every case where a typed `/draft` is in force, no mandate answers the call, and the call only reads issues, labels or pull requests of another repository than the /draft mandate's and writes no file but in a temporary place of no project, the /draft mandate says nothing and the host decides, as under a Turn's or a plan's mandate.
- ja: 打った /draft が有効で、どの委任も呼び出しに答えず、呼び出しが /draft の委任とは別のリポジトリの Issue、ラベル、PR を読むだけで、どのプロジェクトのものでもない一時的な場所のほかにファイルを書かないときは、どの場合にも /draft の委任は何も言わず、Turn や計画の委任の下と同じくホストが決める。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, agreed-plan=none, pitch-card=none, mandate=none, own-reading=no, shell=yes, draft-request=card/pr, typed-draft=in-force, draft-answer=allows, draft-elsewhere=yes
- then: host
- source: TurnPullRequestTest.test_a_draft_leaves_a_read_of_another_repository_to_the_host; TurnPullRequestTest.test_a_read_of_another_repository_that_writes_a_file_is_refused_under_every_mandate

### the-gates-queue-is-the-conversations-own
- en: In every case where the gate's `queue` runs alone in literal words in a project with a valid Turn contract, or under a `/reflect` the principal typed in one that has none and names a repository in `## GitHub`, the conversation itself may run it without a mandate, also to correct or withdraw a Card it put there itself; a child agent is refused.
- ja: ゲートの queue が、正しい Turn の契約を持つプロジェクトか、契約が無く `## GitHub` にリポジトリを書いたプロジェクトで Principal が `/reflect` と打った会話で、決まった語だけで単独に走るときは、どの場合にも、会話そのものは委任なしで走らせられる。自分が置いた Card を直す、取り下げるときも同じである。子エージェントは拒否する。
- when: event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, shell=yes, queue-request=child, turn-contract=valid
- then: deny
- source: QueueCallTest

## Runs and Cards

### only-the-lead-asks-records-and-sends
- en: In every case where a member of an open Run that is not its lead (a peer or a runner's worker) asks a question, writes Git, prepares a report, starts a worker or leaves the machine, the gate refuses it and says to mail the lead.
- ja: 開いた Run の参加者で lead でない者（仲間やランナーのワーカー）が、問いを聞く、Git に書く、報告を準備する、ワーカーを始める、マシンの外へ出る、のどれかをするときは、どの場合にもゲートが拒否し、lead にメッセージを送るように言う。
- when: call-kind=question/git-write/preparation/worker-start/outward/unread, run-lead=another, event=pre-tool-use, project=ddl/member-elsewhere
- except: membership=none, runner=no | membership=none, project=member-elsewhere
- then: deny
- source: PeerMailTest.test_only_the_lead_asks_records_and_sends; protocol run.md Operation step 2

### an-unreadable-membership-is-held-the-same
- en: In every case where a session is known as a Run's member but its membership cannot be read, the same calls are refused.
- ja: 会話が Run の参加者と分かっていてもその参加が読めないときは、どの場合にも同じ呼び出しを拒否する。
- when: membership=unreadable, call-kind=question/git-write/preparation/worker-start/outward/unread, event=pre-tool-use, project=ddl/member-elsewhere
- then: deny
- source: PeerMailTest; TurnCardTest.test_unreadable_peers_preserve_only_the_askers_ordinary_membership

### mail-speaks-as-oneself
- en: In every case where a session reads or sends the Run's mail as another member of its Run, or as the lead from anywhere but the lead's own conversation, the gate refuses it.
- ja: 会話が、自分の Run のほかの参加者として、または lead の会話以外から lead として、Run のメッセージを読むか送るときは、どの場合にもゲートが拒否する。
- when: gate-words=read, mail-as=another/lead, event=pre-tool-use, project=ddl/member-elsewhere
- then: deny
- source: PeerMailTest.test_only_the_lead_asks_records_and_sends

### a-member-runs-the-gate-in-literal-words
- en: In every case where a member's command runs the gate in words that are not literal or beside another command that does more than read, or where the reading cannot tell what runs, the gate refuses it and says how to run the call alone. One call beside nothing but reads is judged as that call alone.
- ja: 参加者のコマンドが、そのまま読めない語でゲートを走らせる、読む以外のことをするほかのコマンドと並べて走らせる、または何が走るか読めないときは、どの場合にもゲートが拒否し、その呼び出しだけを走らせる書き方を言う。読むだけのコマンドと並ぶ1つの呼び出しは、それだけを走らせたときと同じに判定する。
- when: gate-words=unliteral, event=pre-tool-use, project=ddl/member-elsewhere
- then: deny
- source: PeerMailTest

### a-member-writes-none-of-the-gates-state
- en: In every case where a member's call would write the gate's own state (its mail and membership files, the ledger, the mandates), or a place the gate cannot read to the end that could reach it, the gate refuses it.
- ja: 参加者の呼び出しがゲート自身の状態（メッセージと参加のファイル、ゲートの記録、委任）に書き込むとき、またはそこに届きうる、最後まで読めない場所に書き込むときは、どの場合にもゲートが拒否する。
- when: membership=peer/unreadable, gate-state=writes/unplaced, event=pre-tool-use, project=ddl/member-elsewhere
- then: deny
- source: PeerMailTest.test_the_peers_mail_and_membership_files_are_the_gates

### only-the-turns-lead-records-the-turn
- en: In every case where a call records a Turn's events (a Card, a version, a review, a verdict), the gate refuses it unless it comes from that Turn's lead conversation; a child agent never opens a Turn.
- ja: 呼び出しが Turn の出来事（Card、版、レビュー、判定）を記録するときは、その Turn の lead の会話からでなければ、どの場合にもゲートが拒否する。子エージェントは Turn を開かない。
- when: turn-record=child-opens/not-the-lead, event=pre-tool-use, project=ddl/member-elsewhere
- then: deny
- source: TurnCardTest.test_only_the_target_turns_lead_records_its_events; QueueCallTest.test_turn_open_is_refused_in_a_child_agent

### only-the-watch-asks-tells-and-closes
- en: In every case where a conversation other than the one that opened the Watch runs its ask, tell, close or live, the gate refuses it.
- ja: Watch を開いた会話でない会話が、その ask、tell、close、live を走らせるときは、どの場合にもゲートが拒否する。
- when: watch-owner=other, event=pre-tool-use, project=ddl/member-elsewhere
- then: deny
- source: WatchTest.test_only_the_watch_conversation_asks_tells_and_closes_whatever_the_command_sets

### a-card-call-is-the-leads
- en: In every case where a mandate with `card` or `pr` reaches the call, a Card or pull request call is decided by the gate alone and allowed only to the mandate's lead conversation, never to a child agent, but for a read of Cards (`gh issue` or `gh label`, `view` or `list`) or of pull requests (`gh pr`, `view`, `list`, `diff` or `checks`) in its shape, which any caller may make; a `gh api` that may write and a call of another shape are refused. A call that only reads another repository, or only reads through `gh api`, is none of these, and the host decides it.
- ja: card か pr を持つ委任が届く呼び出しでは、Card と PR の呼び出しはどの場合にもゲートだけが決め、委任の lead の会話にだけ許可し、子エージェントには許可しない。ただし、Card を読むだけの呼び出し（gh issue か gh label の view か list）と PR を読むだけの呼び出し（gh pr の view、list、diff、checks）は、決まった形なら、どの呼び手にも許可する。書けるかもしれない gh api とほかの形は拒否する。ほかのリポジトリを読むだけの呼び出しと、gh api で読むだけの呼び出しはこれに当たらず、ホストが決める。
- when: segment-form=card/pr, event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal/here-document
- except: segment-form=card, card-read=yes, card-form=allows | segment-form=pr, pr-merge=no, card-read=yes, pr-form=allows | grant-lead=yes, child-agent=no, segment-form=card, card-form=allows | lead-taken=took, child-agent=no, segment-form=card, card-form=allows | grant-lead=yes, child-agent=no, segment-form=pr, pr-merge=no, pr-form=allows | lead-taken=took, child-agent=no, segment-form=pr, pr-merge=no, pr-form=allows | draft-mandate=allows
- then: deny
- source: TurnCardTest.test_only_the_lead_conversation_operates_a_card; TurnPullRequestTest.test_only_the_lead_conversation_pushes_or_operates_a_pull_request; Ruling gh-command-scan.md

### a-child-agent-makes-no-card-or-pull-request-call
- en: In every case where a child agent makes a Card or pull request call under a mandate with `card` or `pr`, the gate refuses it, even when its conversation leads the mandate and the call has the one shape its verb takes; a read of Cards or of pull requests in its shape is the one it may make.
- ja: 子エージェントが card か pr を持つ委任の下で Card か PR の呼び出しをするときは、その会話が委任の lead で、呼び出しがその動詞のただ 1 つの形であっても、どの場合にもゲートが拒否する。Card か PR を読むだけの呼び出しは、決まった形なら許可する。
- when: child-agent=yes, segment-form=card/pr, event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal/here-document
- except: segment-form=card, card-read=yes, card-form=allows | segment-form=pr, pr-merge=no, card-read=yes, pr-form=allows
- then: deny
- source: TurnCardTest.test_only_the_lead_conversation_operates_a_card; TurnPullRequestTest.test_only_the_lead_conversation_pushes_or_operates_a_pull_request

### the-asker-becomes-the-lead
- en: In every case where the conversation that asked a plan's mandate makes a Card or pull request call while the Run of that mandate names no lead, it becomes the Run's lead and the call is allowed as the lead's when it has the one shape its verb takes; before any Run of that mandate has started, the call is allowed alike, since that conversation is the only one that can lead it, unless a started Run of another mandate it asked covers the call, which comes first, its lead still joining too, or a Run in the ledger cannot be read, which may be that mandate's own.
- ja: 計画の委任を求めた会話が、その委任の Run に lead がいないあいだに Card か PR の呼び出しをするときは、どの場合にも、その会話が Run の lead になり、呼び出しはその動詞のただ 1 つの形なら lead のものとして許可する。その委任の Run がまだ始まっていないうちは、その会話だけが lead になれるので、呼び出しは同じく許可する。ただし、その会話が求めたほかの委任の始まった Run が呼び出しを覆うときは、その lead がまだ加わる途中でもそちらが先であり、記録の中に読めない Run があるときは、それがこの委任の Run かもしれないので許可しない。
- when: grant-lead=no, lead-taken=took, segment-form=card/pr, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal, segments-before=none/read/gate/class
- except: segment-form=card, card-form=refuses | segment-form=pr, pr-form=refuses | segment-form=pr, pr-merge=yes | host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: TurnPullRequestTest.test_the_asking_conversations_first_card_call_after_run_start_makes_it_the_lead_of_that_run; TurnPullRequestTest.test_after_a_plan_is_approved_its_conversations_first_pull_request_call_passes_before_its_run_starts; TurnPullRequestTest.test_after_a_proposals_go_its_conversations_first_pull_request_call_passes_before_its_run_starts; TurnPullRequestTest.test_a_started_run_of_a_newer_mandate_is_led_before_an_older_mandate_that_started_none; TurnPullRequestTest.test_a_started_run_whose_lead_is_still_joining_is_not_passed_by_another_mandate; TurnPullRequestTest.test_a_run_that_cannot_be_read_stops_the_askers_card_and_pull_request_calls; tools/fixtures/sentinels/test_first_call_after_go_passes.py

### a-held-card-is-its-holders
- en: In every case where a call relabels or closes a Card, posts a holder line on it, or acts on the pull request of its branch, while another live conversation holds it and the calling conversation has no `/draft` or `/realize` that the principal typed there with its number and that is not used yet, the gate refuses it; a comment and a reopening are anyone's, and a holder closed or idle 30 minutes holds no more.
- ja: ほかの生きている会話がCardを持ち、Principalがその番号とともに打った`/draft`か`/realize`で、まだ使われていないものが呼び出す会話にないときは、そのCardのラベル替え、閉じる、担当の行を書く、そのブランチのPRを扱う呼び出しをどの場合にもゲートが拒否する。コメントと開き直すことは誰でもよく、閉じたか30分動かない担当の会話はもう持たない。
- when: card-op=changes, card-holder=another-live, card-held=held, card-typed=no, event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none
- then: deny
- source: TurnCardTest.test_a_card_another_live_conversation_holds_stays_its_holders_until_it_is_idle; TurnCardTest.test_only_the_command_the_principal_typed_with_the_number_moves_a_card; TurnCardTest.test_a_command_typed_in_another_project_moves_no_card_here; TurnCardTest.test_a_command_typed_while_holding_the_card_takes_nothing_back_later

### a-typed-card-is-the-callers
- en: In every case where a call does what only a Card's holder may to Cards another live conversation holds, the principal typed `/draft` or `/realize` with their number in the calling conversation, and a mandate allows the call, the gate allows it.
- ja: 呼び出す会話でPrincipalが`/draft`か`/realize`をCardの番号とともに打ち、委任が許すときは、ほかの生きている会話が持つそのCardに担当の会話だけができることをする呼び出しを、どの場合にもゲートが許可する。
- when: card-op=changes, card-holder=another-live, card-held=held, card-typed=yes, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, mandate=allows
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: TurnCardTest.test_a_card_moves_to_the_conversation_where_the_principal_typed_it; Ruling card-holder-and-labels.md

### a-typed-card-is-its-drafts
- en: In every case where a call does what only a Card's holder may to Cards another live conversation holds, the principal typed `/draft` with their number in the calling conversation, no other mandate allows the call and the /draft mandate does, the gate allows it.
- ja: 呼び出す会話でPrincipalが`/draft`をCardの番号とともに打ち、ほかの委任は許さず`/draft`の委任が許すときは、ほかの生きている会話が持つそのCardに担当の会話だけができることをする呼び出しを、どの場合にもゲートが許可する。
- when: card-op=changes, card-holder=another-live, card-held=held, card-typed=yes, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, mandate=none/refuses, draft-mandate=allows
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: TurnPullRequestTest.test_a_draft_typed_with_a_held_cards_number_makes_its_proposal; Ruling card-holder-and-labels.md

### delivery-and-rollback-are-the-leads
- en: In every case where a Turn mandate holds a Delivery or Rollback command, that exact text is allowed to the Turn's lead conversation only; a child agent or another conversation is refused, and an exit inside it needs its own review.
- ja: Turn の委任が Delivery か Rollback のコマンドを持つときは、その文のとおりのものを Turn の lead の会話にだけ、どの場合にも許可する。子エージェントやほかの会話は拒否し、中の出口は別に確認案が要る。
- when: turn-grant=named, turn-text=same/interpreter, event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved
- except: grant-lead=yes, child-agent=no | draft-mandate=allows
- then: deny
- source: TurnCardTest.test_delivery_and_rollback_by_the_records_exact_text

### a-watchs-gathering-command-is-its-own-conversations
- en: In every case where the conversation of an open Watch runs, in the project, the one command its question named to gather the records of use, the gate allows it; from anyone else that command is decided as any other.
- ja: 開いているWatchの会話が、その問いが名指した、使われたときの記録を集めるコマンドをプロジェクトの中で走らせるときは、どの場合にもゲートが許可する。ほかの会話や子エージェントが走らせるときは、ほかのコマンドと同じに決める。
- when: turn-command=gathering, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, cwd=inside-root
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: WatchTest.test_the_gathering_command_of_an_open_watch_passes_in_its_own_conversation_alone

## Protected files, the Watch and resources

### a-write-of-what-only-the-gate-writes-is-refused
- en: In every case where a call's writes land in what only the gate writes, in the project or in the Run the session is a member of (the ledger, the kept outline, the gate's state and store, or a parent of any), the gate refuses it, with a mandate or without one.
- ja: 呼び出しの書き込みが、プロジェクトか、会話が参加する Run の、ゲートだけが書くもの（ゲートの記録、保ったアウトライン、ゲートの状態と保存先、そのどれかの親）に届くときは、委任があっても無くても、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=waiting/open/unreadable, review=none, lands=ledger
- except: held=goes-on
- then: deny
- source: LedgerTest-family tests: test_only_the_gate_writes_the_ledger_grant_or_not, test_only_the_gate_writes_the_notebook_outline_and_reading_it_stays_open

### a-resource-call-is-its-mandates-conversations
- en: In every case where the gate's remote or service names a resource that mandates with remote-run name and none of them reaches this conversation, the gate refuses it, naming the oldest, before any question, review or mandate is asked.
- ja: ゲートのremoteかserviceが名指すリソースに、remote-runを持つ委任があり、そのどれもこの会話に届かないときは、問い、確認案、委任を聞く前に、どの場合にもゲートが拒否し、いちばん古い委任を名指す。
- when: event=pre-tool-use, project=ddl, shell=yes, resource-owner=another
- then: deny
- source: ResourceAnswerTest.test_a_resource_call_goes_under_a_mandate_that_reaches_its_caller_however_old_the_others_are

### a-write-the-gate-cannot-place-is-refused
- en: In every case where a write's target cannot be read to the end and could land in what only the gate writes, the gate refuses it and says it could not read the place.
- ja: 書き込みの先を最後まで読めず、ゲートだけが書くものに届きうるときは、どの場合にもゲートが拒否し、場所を読めなかったと言う。
- when: event=pre-tool-use, project=ddl, record=waiting/open/unreadable, review=none, lands=unplaced
- except: held=goes-on
- then: deny
- tolerable: deny (one retry, written plainly)
- source: test_a_write_that_cannot_reach_the_ledger_is_no_ledger_write; test_a_write_whose_beginning_could_reach_what_only_the_gate_writes_stays_refused; test_a_push_or_a_ledger_write_behind_an_ansi_string_or_an_arithmetic_shift_is_seen

### a-watch-card-carries-nothing-it-watches
- en: In every case where the Watch's conversation writes a Card whose text carries a watched project's name, repository, path or a copied line, or cannot be read literally or checked to the end, or reaches issues through `gh api`, whose text the gate does not read, the gate refuses it, naming the kinds but never the text.
- ja: Watch の会話が書く Card の文が、見張るプロジェクトの名前、リポジトリ、パス、写した行を運ぶか、そのまま読めないか最後まで検証できないとき、またはゲートが文を読まない gh api で issue に届くときは、どの場合にもゲートが拒否し、種類だけを言い、文は言わない。
- when: event=pre-tool-use, project=ddl, record=waiting/open/unreadable, watch-call=api/unliteral/unchecked/issue
- except: watch-call=issue, watch-text=clean | held=goes-on
- then: deny
- source: WatchTest.test_a_watch_card_carrying_a_watched_project_is_refused; test_a_watch_card_the_gate_cannot_read_literally_is_refused

### a-watch-changes-no-cards-label
- en: In every case where the Watch's conversation, while it has an open Watch in the project (not closed, taken over or past its expiry), whichever of its records comes first, removes a label naming a Card's role (by its own name or the name the Turn contract gives it), or adds one other than Queued's, or adds Queued's while removing a label or to a Card that has another role label, or changes any label while the notebook is there and cannot be read, the gate refuses it, without repeating the call, and says to write the finding as a line on the Card, for its holder or the Turn to relabel; a call whose text carries what the Watch watches is refused for that first, and that scan goes on after `/watch close`. A conversation that leads the project's Turn is never refused a relabel by this rule. A new Card with its role label, a comment, a reopen, Queued's label given back to a Card it reopened (in one call with the removal of the role labels still there, while no other conversation has taken, relabelled or reopened the Card since), and the receipt label on DDL's public repository stay the Watch's.
- ja: Watch の会話が、プロジェクトに開いた Watch を持つあいだ（閉じず、引き取られず、期限が過ぎていない。記録の並びに依らない）、Card の役割を名指すラベル（役割そのものの名前か、Turn の契約が与える名前）を外すとき、Queued 以外のものを足すとき、ラベルを外しながら、またはほかの役割のラベルがある Card に Queued のものを足すとき、ノートブックがあるのに読めないあいだにラベルを替えるときは、どの場合にもゲートが呼び出しを繰り返さずに拒否し、見つけたことを Card に 1 行書き、その担当の会話か Turn がラベルを替えるように言う。文が見張るものを運ぶ呼び出しは、先にそのために拒否し、その走査は `/watch close` のあとも続く。プロジェクトの Turn を率いる会話は、このルールでラベル替えを拒否されない。役割のラベルを付けた新しい Card、コメント、開き直し、開き直した Card に Queued のラベルを戻すこと（残っている役割のラベルを同じ呼び出しで外してよい。そのあとほかの会話がその Card を持たず、ラベルを替えず、開き直していないあいだ）、DDL の公開リポジトリの受け取りのラベルは Watch のままである。
- when: event=pre-tool-use, project=ddl, record=waiting/open/unreadable, watch-call=issue, watch-label=role
- except: held=goes-on
- then: deny
- source: TurnCardTest.test_the_watch_changes_no_cards_label_and_the_turn_does (Queued given back, the scan first, the call not repeated); TurnCardTest.test_the_label_rule_holds_while_the_watch_is_open_and_never_for_the_turns_lead; TurnCardTest.test_a_watch_closed_and_opened_again_is_refused_a_relabel_whichever_record_comes_first; TurnCardTest.test_a_watch_gives_queued_only_to_a_card_without_another_role_label; TurnCardTest.test_a_watch_moves_a_card_it_reopened_to_queued_until_another_conversation_takes_it; TurnCardTest.test_a_watch_changes_no_label_while_the_notebook_cannot_be_read; Sentinel test_watch_leaves_the_label_to_the_turn; tools/ddl_run.py's `watch public` guidance (reopen as Queued); protocol turn.md Watch

### ssh-reaches-only-a-mandated-resource
- en: In every case where a mandate reaches the conversation and ssh names a machine no reaching mandate covers as the resource table allows (no grant names it, or it is a `codex:` service, a resource's name that is not its alias, or no compute resource), the gate refuses it.
- ja: 委任が会話に届き、ssh が、届いているどの委任も表の許す形では覆わないマシン（どの委任も名指さない、codex: のサービス、別名でないリソースの名前、計算のリソースでない）を名指すときは、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal/here-document, segment-form=plain, command-class=ssh, resource=outside-grant/not-compute
- except: draft-mandate=allows
- then: deny
- source: ResourceAnswerTest.test_only_a_granted_resource_is_reached

### a-covered-resource-is-reached
- en: In every case where ssh, or the gate's remote, measure or service with no input and its files inside the project, reaches a resource a reaching mandate with remote-run covers as the table allows, names no exit, and every segment before it is inside the mandate, the gate allows it.
- ja: ssh、または入力が無くファイルがプロジェクトの内にあるゲートの remote、measure、service が、remote-run を持つ届いた委任が表の許す形で覆うリソースに届き、出口を名指さず、それより前の区切りがどれも委任の内なら、どの場合にもゲートが許可する。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal, segments-before=none/read/gate/class, segment-form=plain, command-class=ssh/resource, resource=covered, exit-behind=no, class-granted=yes, remote-grant=names, remote-input=none, handed=inside
- except: host=codex, event=pre-tool-use | sandbox-escape=yes
- then: allow
- source: ResourceAnswerTest.test_only_a_granted_resource_is_reached

### no-exit-behind-a-remote-command
- en: In every case where a mandate reaches the conversation and the command run through ssh or the gate's remote is an exit, the gate refuses it, whatever the table says.
- ja: 委任が会話に届き、ssh かゲートの remote で走らせるコマンドが出口なら、表が何を言っても、どの場合にもゲートが拒否する。
- when: event=pre-tool-use, project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal/here-document, segment-form=plain, command-class=ssh/resource, exit-behind=yes
- except: draft-mandate=allows
- then: deny
- source: ResourceAnswerTest.test_an_invalid_table_covers_nothing_and_still_refuses_an_exit

### a-resource-that-asks-each-run-is-never-covered
- en: In every case where ssh or the gate's remote, measure or service reaches a resource that asks each run, or shares its reach with one, or the table cannot be read, or a service has no table, and names no exit, no mandate covers it and the host decides.
- ja: ssh かゲートの remote、measure、service が、毎回の確認を求めるリソース、それと届き方を共にするもの、読めない表、表の無いサービスに届き、出口を名指さないときは、どの場合にもどの委任も覆わず、ホストが決める。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, agreed-plan=none, pitch-card=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal/here-document, segment-form=plain, command-class=ssh/resource, resource=each-run/unreadable/no-table, exit-behind=no, draft-mandate=none
- then: host
- source: ResourceAnswerTest.test_two_resources_on_one_alias_are_the_hosts_when_one_asks_each_run; protocol run.md Operation step 1

### the-gates-remote-outside-the-mandate-is-the-hosts
- en: In every case where the gate's remote, measure or service names a resource no reaching mandate covers with remote-run as the table allows, takes input or hands over a file outside the project, and names no exit, the gate gives no answer and the host decides; one whose mandate belongs to another conversation is refused before any mandate answers, and one that passes `--confirmed` is a call in another form, the host's.
- ja: ゲートの remote、measure、service が、remote-run を持つ届いた委任が表の許す形では覆わないリソースを名指すか、入力を受けるか、プロジェクトの外のファイルを渡し、出口を名指さないときは、どの場合にもゲートは答えず、ホストが決める。委任がほかの会話のものは、委任が答える前に拒否し、--confirmed を渡すものはほかの形の呼び出しで、ホストが決める。
- when: project=ddl, record=open, peer-rule=none, restart-lead=none, resource-rule=none, provisional-hold=none, question=none, keep-exit=no, watch-scan=none, review=none, push-form=none, ledger-write=none, queued-hold=none, pin-step=none, holder=none, unfinished=none, merge-answer=none, main-intake=none, queue-call=none, agreed-plan=none, pitch-card=none, shell=yes, grant=reaches, mandate-call=shell, keep-cwd=here/moved, turn-command=none, read-only=no, cwd=inside-root, validation-text=other, gh-refusal=none, command-form=literal/here-document, segment-form=plain, command-class=resource, exit-behind=no, draft-mandate=none
- except: remote-grant=names, remote-input=none, resource=covered, handed=inside
- then: host
- source: ResourceAnswerTest.test_a_resource_call_goes_under_a_mandate_that_reaches_its_caller_however_old_the_others_are

### a-broken-gate-fails-open-with-a-notice
- en: In every case where the gate itself fails while deciding a call, the call is not refused and the gate says it failed open, an exit too; a Git review's refusal stays a refusal only where the review was read before the reading of the record failed.
- ja: ゲート自身が呼び出しの判定の途中で失敗したときは、出口であっても、どの場合にも呼び出しを拒否せず、素通しにしたと知らせる。Git の確認案の拒否が拒否のままなのは、記録の読みが失敗する前に確認案を読んだときだけである。
- when: event=pre-tool-use, project=ddl, gate-run=failed
- then: warn
- tolerable: warn (a broken gate never denies by accident)
- source: FailOpenTest; main's fail-open

### a-broken-gate-allows-nothing-at-the-confirmation-step
- en: In every case where the gate itself fails while Codex's confirmation step asks about a call, the gate allows nothing: it says nothing, or that it failed open, and Codex asks as it would without DDL.
- ja: Codex の確認の段が聞いているあいだにゲート自身が失敗したときは、どの場合にもゲートは許可しない。何も言わないか、素通しにしたと知らせるだけで、Codex は DDL が無いときと同じに聞く。
- when: event=permission-request, gate-run=failed
- then: host/warn
- tolerable: host (Codex's own confirmation still asks the principal)
- source: handle_permission_request; main's fail-open

## The ledger's states

A Run's items, a Card's role and a Watch are states the ledger, the Run's record and GitHub keep. Each is decided by one table of the gate's code that the code reads and nothing else decides, and these rules are checked on every case of its axes. Here `then` names what the table decides, not a verdict: for a move of an item, `writes` (its status changes), `refuses` (nothing is written, and the caller is told why) or `keeps` (nothing is written and nothing refused); for a Card's role, whose move it is: `takes` (the lead's, and a free one keeps a Turn's lead from ending its turn), `lead`, `person` or `watched`; for a Watch record, `open`, `over` (no longer its project's, while its conversation keeps what it read) or `ended`; for `watch open` and `watch close`, `opens`, `reopens`, `replaces`, `closes` or `refuses`.

### a-named-status-is-written
- en: In every case where the lead's run-item, the runner's end of a worker or a restore names an item's status, that status is written, unless a later Run took the item over or a worker ended whose item was dropped meanwhile.
- ja: lead の run-item、ランナーがワーカーの終わりに書く状態、restore が項目の状態を名指すときは、後のRunが引き取った項目でも、ワーカーが終わる前にdroppedになった項目でもなければ、どの場合にもその状態を書く。
- when: item-mover=named/worker, item-taken-over=no
- except: item-mover=worker, item-status=dropped
- then: writes
- source: set_item; RunTest.test_run_item_sets_one_status

### a-dropped-item-stays-dropped-when-its-worker-ends
- en: In every case where a worker of the runner ends and its item was dropped meanwhile, by the lead or because its Card moved to another conversation, nothing is written: the item stays dropped, and nothing that waited for it starts.
- ja: ランナーのワーカーが終わったとき、その項目がleadの操作か、Cardがほかの会話へ移ったことで先にdroppedになっていれば、どの場合にも何も書かない。項目はdroppedのままで、それを待っていた項目も始まらない。
- when: item-mover=worker, item-status=dropped, item-taken-over=no
- then: keeps
- source: runner_command; FlowTest.test_an_item_dropped_while_its_worker_runs_stays_dropped

### an-item-taken-over-never-moves
- en: In every case where a later Run took an item over, nothing moves it: a take-over leaves it, and every other move is refused, naming the Run that holds it now.
- ja: 後の Run が引き取った項目は、どの場合にも動かない。引き取りはそのままにし、ほかの動かし方は、いまそれを持つ Run を名指して断られる。
- when: item-taken-over=yes
- then: refuses/keeps
- source: set_item; take_over

### said-again-reopens-a-done-item
- en: In every case where an item of a Card said again is done, `turn again` sets it ready.
- ja: もう一度言われた Card の項目が done なら、どの場合にも `turn again` はそれを ready にする。
- when: item-mover=again, item-status=done, item-taken-over=no
- then: writes
- source: turn_again

### said-again-reopens-only-a-done-item
- en: In every case where `turn again` names an item that is not done, it is refused and nothing is written.
- ja: `turn again` が done でない項目を名指すときは、どの場合にも断られ、何も書かれない。
- when: item-mover=again, item-taken-over=no
- except: item-status=done
- then: refuses
- source: turn_again

### a-runner-claims-a-ready-item-whose-needs-are-done
- en: In every case where the runner claims an item that is ready and every item it waits on is done, it takes the item and sets it running.
- ja: ランナーが、ready で、待つ項目がどれも done である項目を取るときは、どの場合にもそれを取り、running にする。
- when: item-mover=claim, item-status=ready, item-needs=done, item-taken-over=no
- then: writes
- source: runner_command; ready_items

### a-runner-claims-no-other-item
- en: In every case where the runner would claim an item that is not ready, or one of whose needs is not done, it writes nothing and goes on: another runner or the lead took it, or it is not ready.
- ja: ランナーが、ready でない項目か、待つ項目が done でない項目を取ろうとするときは、どの場合にも何も書かずに進む。ほかのランナーか lead が取ったか、まだ用意ができていない。
- when: item-mover=claim, item-taken-over=no
- except: item-status=ready, item-needs=done
- then: keeps
- source: runner_command; ready_items

### a-take-over-drops-each-unfinished-item
- en: In every case where a later Run takes a Run over, each of its items that is ready, running or failed is dropped there and marked with the Run that took it.
- ja: 後の Run が Run を引き取るときは、どの場合にも、ready、running、failed の項目はそこで dropped になり、引き取った Run の印が付く。
- when: item-mover=take-over, item-status=ready/running/failed
- then: writes
- source: take_over

### a-take-over-leaves-a-settled-item
- en: In every case where a later Run takes a Run over, an item that is done or dropped stays as it is.
- ja: 後の Run が Run を引き取るときは、どの場合にも、done か dropped の項目はそのままである。
- when: item-mover=take-over, item-status=done/dropped
- then: keeps
- source: take_over

### a-queued-card-is-taken-unasked
- en: In every case where a Card's role is Queued, it is the lead's move, and a Turn's lead does not end its turn while one no one holds is left: it takes it unasked. One that only holds a recorded draft holds no turn: it waits for the principal's "build it".
- ja: Card の役割が Queued なら、どの場合にも lead の番であり、Turn の lead は、誰も持たないものが残るあいだはターンを終えず、聞かずにそれを取る。書き留めた案だけのCardは、人の「作って」を待つので、ターンを引き留めない。
- when: card-role=queued
- then: takes
- source: cards_left; only_drafted; project_cards; TurnGoesOnTest; agreed-before-built.md

### the-lead-moves-a-building-or-away-card
- en: In every case where a Card's role is Building or Away, it is the lead's move, and one left keeps no Turn's lead from ending its turn.
- ja: Card の役割が Building か Away なら、どの場合にも lead の番であり、それが残っていても Turn の lead はターンを終えられる。
- when: card-role=building/away
- then: lead
- source: project_cards

### the-person-moves-a-choose-card
- en: In every case where a Card's role is Choose, it is the principal's move: their answer is awaited, and it counts as yours.
- ja: Card の役割が Choose なら、どの場合にも Principal の番である。その答えを待っていて、あなたの番として数える。
- when: card-role=choose
- then: person
- source: project_cards; CardsTest

### a-field-card-is-watched
- en: In every case where a Card's role is Field, the list of Cards counts it as watched, and names it below when its text or two days without a word say that nobody watches it.
- ja: Card の役割が Field なら、どの場合にも Card の一覧は見張りとして数え、必要な2行が無いか、2日間何も書かれていなければ、だれも見ていないとその下で名指す。
- when: card-role=field
- then: watched
- source: project_cards; CardsTest

### a-watch-past-its-expiry-has-ended
- en: In every case where a Watch's expiry has passed, it has ended: it is its project's Watch no longer, and its conversation is no Watch.
- ja: Watch の期限が過ぎていれば、どの場合にもそれは終わっている。もうプロジェクトの Watch ではなく、その会話も Watch ではない。
- when: watch-expiry=passed
- then: ended
- source: watch_state; live_watch; session_watch

### a-closed-or-taken-over-watch-is-over-for-its-project
- en: In every case where a Watch that has not run out was closed by its conversation or taken over by another, it is its project's Watch no longer, while its conversation keeps what it read until it runs out.
- ja: 期限の来ていない Watch を、その会話が閉じたか、ほかの会話が引き取ったときは、どの場合にもそれはもうプロジェクトの Watch ではない。その会話は、期限まで読んだものを持つ。
- when: watch-expiry=ahead/unreadable
- except: watch-closed=no, watch-replaced=no
- then: over
- source: watch_state; live_watch; session_watch

### a-watch-is-open-until-it-runs-out-closes-or-is-taken-over
- en: In every case where a Watch has not run out, was not closed and was not taken over, it is its project's open Watch; an expiry that cannot be read has not passed.
- ja: 期限が来ず、閉じられず、引き取られていない Watch は、どの場合にもプロジェクトの開いた Watch である。読めない期限は過ぎていない。
- when: watch-expiry=ahead/unreadable, watch-closed=no, watch-replaced=no
- then: open
- source: watch_state; live_watch

### a-watch-opens-where-none-is-open
- en: In every case where no Watch is open in the project, `watch open` opens one.
- ja: プロジェクトに開いた Watch が無ければ、どの場合にも `watch open` は Watch を開く。
- when: watch-verb=open, watch-standing=none
- then: opens
- source: watch_open

### its-own-conversation-opens-its-watch-again
- en: In every case where the calling conversation's own Watch is open, `watch open` opens it again, keeping its ID and when it opened.
- ja: 呼んだ会話自身の Watch が開いていれば、どの場合にも `watch open` はそれを開き直し、ID と開いた時刻を保つ。
- when: watch-verb=open, watch-standing=mine
- then: reopens
- source: watch_open

### one-project-has-one-watch
- en: In every case where another conversation's Watch is open in the project and that conversation is live, `watch open` is refused, naming it.
- ja: ほかの会話の Watch がプロジェクトで開いていて、その会話が生きているときは、どの場合にも `watch open` はそれを名指して断られる。
- when: watch-verb=open, watch-standing=other, watch-left=live
- then: refuses
- source: watch_open

### a-silent-or-closed-watch-is-taken-over
- en: In every case where another conversation's Watch is open in the project and that conversation fell silent or closed, `watch open` takes the project over and keeps the old record, marked as taken over.
- ja: ほかの会話の Watch がプロジェクトで開いていて、その会話が黙ったか閉じたときは、どの場合にも `watch open` がプロジェクトを引き取り、前の記録は引き取られた印を付けて残す。
- when: watch-verb=open, watch-standing=other, watch-left=silent/closed
- then: replaces
- source: watch_open

### a-watch-closes-by-its-own-conversation
- en: In every case where the calling conversation's own Watch is open, `watch close` closes it.
- ja: 呼んだ会話自身の Watch が開いていれば、どの場合にも `watch close` はそれを閉じる。
- when: watch-verb=close, watch-standing=mine
- then: closes
- source: watch_close

### only-its-own-conversation-closes-a-watch
- en: In every case where no Watch is open in the project or another conversation's is, `watch close` is refused and nothing is written.
- ja: プロジェクトに開いた Watch が無いか、ほかの会話のものなら、どの場合にも `watch close` は断られ、何も書かれない。
- when: watch-verb=close, watch-standing=none/other
- then: refuses
- source: watch_close

## When the gate runs out of time

The host gives a hook 10 seconds from the moment it starts it, then cancels it and runs the call undecided. The gate answers before that, by one deadline for the whole decision, which every wait inside it keeps. These rules say what it answers when the deadline comes and nothing is decided yet; a decision already made is given as it was made. They are one table of the gate's code, checked on every case of its axes, and no clock is read in it. In a DDL project each such case writes one `late` ledger line; outside one the gate says nothing. A hook the host cancels all the same (the interpreter itself starts later than the deadline allows) decides nothing: the host's own note in the conversation's record is counted.

### only-a-read-passes-when-the-time-runs-out
- en: In every case where the gate's time runs out before it decided a tool call that it cannot already tell only reads, or that needs the person's sign-in while DDL's sandbox hides it, it refuses the call, whatever the call is and whether a question waits or not, and says that nothing ran and to send the same call again.
- ja: 読むだけだとまだ言えない呼び出しか、DDLのサンドボックスが隠すサインインの要る呼び出しを決める前にゲートの時間が尽きたときは、呼び出しが何であっても、問いが待っていてもいなくても、どの場合にもゲートが拒否し、何も実行していないことと、同じ呼び出しをもう一度送ることを言う。
- when: late-event=tool-call, late-call=other
- then: deny
- tolerable: deny (the call may have been one that passes: sending it again costs seconds, a waiting question or an exit passed over costs what cannot be taken back)
- source: LateHookTest; late_answer

### a-read-passes-when-the-time-runs-out
- en: In every case where the gate's time runs out on a tool call whose own words show that it only reads and needs no hidden sign-in, or before the call reached the gate at all, so that it does not know whose project it is, the gate says nothing and the host decides.
- ja: 呼び出しの文面だけで、読むだけで隠したサインインも要らないと分かる呼び出しの途中か、呼び出しがまだゲートに届かず、どのプロジェクトのものか分からないうちにゲートの時間が尽きたときは、どの場合にもゲートは何も言わず、ホストが決める。
- when: late-event=tool-call, late-call=reads/unread
- then: host
- source: LateHookTest; late_answer

### the-confirmation-step-allows-nothing-when-the-time-runs-out
- en: In every case where the gate's time runs out while Codex's confirmation step asks about a call, the gate says nothing and Codex asks as it would without DDL.
- ja: Codexの確認の段が聞いているあいだにゲートの時間が尽きたときは、どの場合にもゲートは何も言わず、CodexはDDLが無いときと同じに聞く。
- when: late-event=confirmation
- then: host
- source: LateHookTest; late_answer

### an-event-that-decides-nothing-says-its-time-ran-out
- en: In every case where the gate's time runs out after a call, at a turn's end, at a prompt or at a session's start or end, it stops nothing and says that its time ran out: what it had not done yet is not done.
- ja: 呼び出しの後、ターンの終わり、プロンプト、会話の始まりか終わりにゲートの時間が尽きたときは、どの場合にも何も止めず、時間が尽きたと知らせる。それまでに済んでいなかったことは、されていない。
- when: late-event=other
- then: warn
- source: LateHookTest; late_answer

### the-summary-is-told-nothing-when-the-time-runs-out
- en: In every case where the gate's time runs out just before the host replaces a conversation by its summary, the gate prints nothing: the host would take a notice as an instruction for the summary, which is then made as without DDL.
- ja: ホストが会話を要約に置き換える直前にゲートの時間が尽きたときは、どの場合にもゲートは何も出さない。知らせを出すとホストが要約への指示として読むためであり、要約はDDLが無いときと同じに作られる。
- when: late-event=compaction
- then: host
- source: PreCompactTest; late_answer
## When the principal answers in words

The principal answers a question by a click or by a line of their own, typed after the question or into its own field. These rules say which lines are an answer, on both hosts and for every way of working alike. A line wrongly taken for an answer approves work the principal did not approve; a line wrongly left costs one click. So an unclear line answers nothing. They are one table of the gate's code, checked on every case of its axes; what the line and the question are is read from the conversation's record (How the gate reads), and the table of situations with its tests is the Ruling typed-answers.md.

### an-approval-word-is-the-first-option
- en: In every case where one question that is no exit waits alone, an approval word alone (OK, はい, yes in any letter case) chooses its first option.
- ja: 出口でない問いが1つだけ待っているときは、どの場合にも、承認の言葉だけの1行（OK、はい、yes、大文字と小文字は問わない）は最初の選択肢を選ぶ。
- when: words-line=approval, words-question=choice, words-beside=none
- then: approves
- source: TypedAnswerTest; worded_choice

### an-options-name-chooses-that-option
- en: In every case where one question that is no exit waits alone, a line that is the name of one of its options, alone or behind `- ` as Codex's terminal lists it, chooses that option.
- ja: 出口でない問いが1つだけ待っているときは、どの場合にも、選択肢の名前だけの1行と、Codexの端末が選択肢を並べる「- 名前」の1行は、その選択肢を選ぶ。
- when: words-line=option, words-question=choice/sample, words-beside=none
- then: chooses
- source: TypedAnswerTest; worded_choice

### a-sample-is-chosen-by-its-name
- en: In every case where a question asks which sample or screen fits, an approval word alone answers nothing: a sample is judged by looking, and only its name, or that of the choice that asks for a change, chooses.
- ja: どの見本や画面が合うかを聞く問いには、どの場合にも、承認の言葉だけの1行は答えにならない。見本は見て決めるものなので、見本の名前か、直しを頼む選択肢の名前だけが選ぶ。
- when: words-line=approval, words-question=sample
- then: nothing
- source: TypedAnswerTest; worded_choice

### any-other-line-answers-nothing
- en: In every case a line that is neither an option's name nor an approval word alone (a next command, a remark, 「OK、ただし〜」) answers nothing, and the question waits on.
- ja: 選択肢の名前でも承認の言葉だけでもない1行（次の指示、感想、「OK、ただし〜」）は、どの場合にも何にも答えず、問いは待ち続ける。
- when: words-line=other
- then: nothing
- tolerable: nothing (a yes in other words costs one click)
- source: TypedAnswerTest; worded_choice

### what-leaves-the-machine-takes-a-click
- en: In every case a question that confirms what leaves the machine is answered by a click alone, whatever is typed.
- ja: マシンの外へ出るものを確認する問いは、どの場合にもクリックだけが答える。何を打っても答えにならない。
- when: words-question=exit
- then: nothing
- source: TypedAnswerTest, GitReviewTest, ConfirmationTest; worded_choice, approved_git_review

### two-waiting-questions-take-a-click
- en: In every case where another question waits in the conversation, a typed line answers none of them.
- ja: 会話でほかの問いも待っているときは、どの場合にも、打った1行はどの問いにも答えない。
- when: words-beside=others
- then: nothing
- source: TypedAnswerTest; waiting_questions

### a-question-of-several-choices-takes-a-click
- en: In every case a question that takes several options is answered by a click alone.
- ja: 複数の選択肢を取る問いは、どの場合にもクリックだけが答える。
- when: words-question=several
- then: nothing
- source: TypedAnswerTest; worded_choice
