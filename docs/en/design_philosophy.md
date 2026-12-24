# Design-Doc Loop (DDL)

## Intent

DDL is a way for Human and LLM to shape a better experience together. The experience you want is shared as a design, and it grows as you use what was built. When the session, the agent, or the harness changes, you go on from the same design.

What you design is the experience of the person who uses the thing. A specification takes the view of whoever writes the code and settles what to build and how. In DDL you write what the person using it sees, what they do, and what happens. You are one of those people yourself.

DDL keeps what both sides agreed to in one shared design doc, `design.md`. A project runs as Aria, Sonata or Symphony, and the flow is the same in all three: the principal, the human the work is for, decides, and the lead, an agent conversation, does the work between those decisions. In Symphony every project runs in one shape, where the principal hears pitches and decides like an investor. The process stays flexible, and the design doc is a working note until the design is reflected in code.

Where an idea has prior work, the text says what DDL shares with it and where it differs; the sources are listed once, under References. For more background, examples, and guidelines, see the [extended guide](./design_philosophy_extended.md). Read only what you need, when you need it. The same guide is a page to open in a browser: [`experience/guide.html`](https://snowlightpath.github.io/DDL/experience/guide.html#lang=en).

## Background: The Session Discontinuity Problem

Collaborative development with LLMs has a session discontinuity problem:

- What an agent remembers may be shared among one company's products, but does not reach another company's harness
- What the agent remembers is not what the human agreed to
- The more a session holds, the less of it the model recalls, so context is a budget, for the model as for us

**When a conversation ends: with and without a design doc**

![Without a design doc, every new conversation starts over. With a shared design doc, the next conversation, another harness and a worker all start from what was agreed.](../../assets/guide/gap.en.svg)

<sub>A harness's memory helps its agent, but the agent wrote it, and it does not reach another company's harness.</sub>

So we write the design of the experience we want as a memo and share it with LLMs.

### In the Harness Era

Agent harnesses such as Claude Code and Codex now carry memory of their own: instruction files, automatic memory, summaries of long conversations. That memory helps the agent recall, but what the agent writes there is not necessarily a record the human has agreed to.

Parallel subagents usually start as new sessions, so the discontinuity grows with every worker and with every conversation the principal keeps open. The scarce resources are the human's attention and what a session's context window can hold. The shared design doc tells each agent what the human has fixed and where the human wants to look, and gives it the context it needs.

The harness can also hold part of the loop. Where it offers hooks, agent definitions, and imports, DDL's adapters support STOPs, worker roles, and keeping the design doc in context. Mechanical enforcement is limited to what the runtime exposes; the same rules apply as instructions where those mechanisms cannot enforce them.

## The Shared Design Doc

**What the design doc joins, and its two files**

![On the left, the shared design doc joins the human and the LLM; the code is written from it, and problems found on the way go back into it. On the right, design.md, the design that stands now, and design-history.md, how it came about.](../../assets/guide/doc.en.svg)

What `design.md` holds is the design of an experience. The experience of the person who uses the thing comes first, and only the technical decisions it cannot be separated from are added. How to build it in detail is not written there: the agent works that out from the experience.

This design connects Human and LLM, and code is written from the experience in it. A problem with the experience found during implementation goes back into the design.

> **How it relates to earlier work**
>
> Clark and Chalmers proposed the Extended Mind: when a human is linked with something outside in both directions, the whole becomes one cognitive system. Inga recalls where a museum is and walks there; Otto, who has Alzheimer's, looks up the place he wrote in his notebook and walks there. For Otto, the notebook plays the role usually played by a biological memory.
>
> design.md is Otto's notebook for the human and the LLM together: it lives in the repository, is loaded at the start of a session, is respected as the design, and is written on purpose through Draft and Reflect.
>
> Among the features of the notebook the paper names that its content was consciously endorsed in the past, and it says that this feature is debatable. DDL makes this endorsement the central one: harness memory is at hand for the agent, but the agent writes it, and the human has not necessarily endorsed its content, while design.md holds what both sides agreed to.

`design.md` is written in the present tense and holds only what was distilled and settled, the current beliefs and design. Every conversation reads it at its start and follows it without asking again.

`design-history.md` is the history file: the principal's own words, the stages and their results, the options not taken and the measured values, read when a reason or a source is needed. Aria keeps design.md only. Sonata and Symphony keep both, because a fix that reverses an earlier one needs the principal's own words to go back to.

In Symphony a Card is the record of the talk, and a pull request is the road by which the design doc and the code reach main; neither replaces the design doc, and main's design doc holds only designs that were built and merged. Ultimately, code becomes the source of truth. No need to be formal about it.

## Aria, Sonata or Symphony

The principal chooses, for each project, whether it runs as Aria, Sonata or Symphony. What differs is what the project has: Git, the gate, who works, how the work is checked and where it is recorded. The flow does not differ, nor do the three times the principal is called on from start to finish (the draft, the plan and the result).

The draft is shown and saved on "looks good"; realize shows a plan and builds it on "looks good"; the result is shown, what the principal says is fixed, and OK closes.

In Symphony's Turn a small fix the principal asked for arrives unasked, and the principal is asked at a pitch, a question that changes a rule, a Card said again and a release. None of the three is a speed, and none changes a model's reasoning effort.

**What Aria, Sonata and Symphony hold**

![What Aria, Sonata and Symphony hold, stacked up. Aria is the design doc alone. Sonata adds the history file, Git and the gate, and a reviewer once at the end. Symphony adds Cards and pull requests on GitHub, conversations and workers side by side, the Turn and Watch, and its reviewer checks each item. The flow, and your three turns in it, are the same in all three.](../../assets/guide/ways.en.svg)

<sub>The solid step is the design doc; the colored steps are what each adds. The blue marks are your turns: three, whichever you choose.</sub>

<table>
<tr><th width="193"></th><th width="273">Aria</th><th width="273">Sonata</th><th width="273">Symphony</th></tr>
<tr><td>Needs</td><td>A folder</td><td>A Git repository</td><td>A private GitHub repository and a Turn contract</td></tr>
<tr><td>Conversations</td><td>One</td><td>One, taking one draft</td><td>Side by side: Draft, Stage, Turn, Watch</td></tr>
<tr><td>Who writes</td><td>One lead</td><td>One lead, and at the end one reviewer on another model</td><td>Workers side by side</td></tr>
<tr><td>Fixing what the principal says</td><td>In the same conversation</td><td>In the same conversation</td><td>In the Turn</td></tr>
<tr><td>Record</td><td>The design doc</td><td>One commit</td><td>Cards and pull requests</td></tr>
<tr><td>Files of the design</td><td>design.md</td><td>design.md and the history file</td><td>design.md and the history file</td></tr>
<tr><td>What leaves the machine</td><td>Nothing</td><td>A push, only when asked</td><td>Pull requests and releases</td></tr>
</table>

- **Aria** is the first, plain DDL. Draft, realize and close happen in one conversation, with the design doc alone: no history file, no Git, and a gate that says nothing. After "done", what the principal says is fixed without a command, and OK closes. Anything left unfixed stays as a `Left:` line at the end of the design doc, and the next conversation says it first.
- **Sonata** stands on Git. One conversation takes one draft, one lead writes, and at the end a reviewer on another model checks the experience and the diff once. The result is shown with the commit's review, its diff and message, so OK is the commit, the only one; a push happens only when asked. Sonata has no Turn, Watch, Card or pull request.
- **Symphony** is the DDL the rest of this document describes: GitHub, Cards and pull requests, the Turn and the Watch, and conversations side by side. A project whose instruction file names none of the three runs as Symphony.

`/ddl` starts a project: it offers the three, sets up the instruction file and asks what to make; `/ddl sonata` names one and skips the question. For Symphony you settle only the name of a private GitHub repository: the usual settings go into design.md, so `/turn` and `/watch` open at once, before there is any code. `/draft` in a folder with no design doc starts as Aria.

Moving up only adds: from Aria, Sonata adds Git and the history file; from Sonata, Symphony adds GitHub, Cards, the Turn and the Watch; the design doc is not rewritten. DDL does not move a project by itself: when the work outgrows it, DDL says why in one line and suggests moving up. While a Card or pull request is open, a project does not move down.

## The Loop

**Two loops that meet at the code**

![Two loops that meet at the code. On the left, the Stage loop: Draft writes the design doc, Realize turns it into code, and Reflect brings back what was learned. On the right, the Turn loop: a small version is delivered and used, and what is said becomes a Card, is fixed and returns to the code.](../../assets/guide/loops.en.svg)

<sub>In Aria and Sonata, one conversation carries both. In Symphony, the Turn stays open and keeps going.</sub>

Two loops run side by side. The Stage loop writes before it builds: Draft, Realize, and Reflect as the Close stage. The Turn learns by use. In Aria and Sonata the one conversation does both: it shows the result, fixes what the principal says and closes on OK. In Symphony both end in a pull request the principal hears as a pitch or, for a small fix, in a one-line notice.

### Draft

**Intent:** Write the user-side experience first.

Write how the code will be used before implementing it. Verify the API is usable, then implement.

```python
# Draft: Write usage before implementation
async with Client(
    "https://api.example.com"
) as c:
    users = await c.get("/users")
```

Some decisions cannot be separated from the experience. A library's language is its usage; a streaming interface may depend on its framework; an organization may require a platform. Draft records these as **Binding Decisions**, with the reason each decision constrains implementation and its source.

For example, a streaming answer interface might have this decision:

> **Decision:** Next.js App Router.
>
> **Why it binds:** Answers stream in while they are written, and per-route loading and error states are the core of the experience.
>
> **Source:** "I want to build it with Next.js", "Yes, App Router" (2026-10-17).

The source is the human's words and date, or the human's approval of a report that listed the decision.

<details>
<summary>Copy this example into design.md</summary>

```markdown
## Binding Decisions
| Decision | Why it binds | Source |
|---|---|---|
| Next.js App Router | Answers stream in while they are written, and per-route loading and error states are the core of the experience | "I want to build it with Next.js", "Yes, App Router" (2026-10-17) |
```

</details>

When you already see the path to implementation, Draft records it as **Direction**: stages, parallel lanes, and the points where the human wants to look. Direction is an outlook, not a contract. **Acceptance Gates** say what must hold when the work is done, and are retired once it is accepted.

**What you say is sorted into four sections**

![Draft sorts what you say into four sections: Experience, Binding Decisions, Direction and Acceptance Gates.](../../assets/guide/draft.en.svg)

Only the human binds. The LLM may propose a technology; it stays unbound until the human chooses it. Technology already in the code is an existing premise, shown in reports and not recorded, until the human gives a reason.

Where the design doc names a private GitHub repository, Draft opens a Card, branches from main, commits only the design doc and its history, and opens a draft pull request: the proposal pitch, described below.

### Realize

**Intent:** Write code based on design principles.

Implement code following the documented principles and Binding Decisions. Follow Direction unless there is a reason not to, and say so when you deviate. Stop at the human gates.

A Stage builds an approved proposal on its own branch with `/realize`, a commit per item, each past a reviewer and the checks. It asks only when the work would leave its mandate or go against a Binding Decision.

### Reflect

**Intent:** Update documents based on implementation results.

If you learn something from implementation, update the documents. Check the code against Binding Decisions, and move finished Direction to `design-history.md`. In the tool-assisted loop, Reflect runs as the Close stage at the end of Realize, as commits on the branch before the pull request is pitched as built, so merging it closes the work. In a Turn, Reflect runs in the background as each Card closes (Rolling close).

Sometimes your fingers fly across the keyboard so fast that code outpaces design. In the harness era, they are often the agent's fingers.

Realize and Reflect are roughly inverse functions.

### Turn

**Intent:** Learn by use what cannot be known before use.

Machine checks show only that the code agrees with its maker's premises. Code and tests are written from the same premises, so an error in a premise does not show however often they run. A defect that only real use reveals (the Essential) is found first by the human; machines find in minutes only the holes a procedure can find (the Mechanical). So beside the Stage loop, DDL has a second loop that learns by use: the Turn.

The Turn is the conversation the principal opens with `/turn`, where the design doc holds a Turn contract, its `## Turn` section approved by the human; it stays open and fixes Cards, and one fix delivered is one version (x.y.z).

A finding said in another conversation (a Draft, a Stage) becomes a Queued Card there, and that conversation goes on with its work; no conversation becomes the Turn or the Watch because the agent read what was said.

The principal uses the work and says what they find, many findings at once and unsorted; the lead answers with one small version. When something bothers the principal, a Verdict is theirs: OK closes the Card, NG comes with a word on what is wrong, and on a pitch the decision is the Verdict. The lead spends its time where use meets code:

**The path of one finding**

![The path of one finding. What you find in use becomes a Card, is fixed from the record of use, passes checks of a few minutes and a review by another model, and arrives as a small version. Silence means solved. Said again, the same Card reopens. A fixed finding becomes a Sentinel and joins every later check.](../../assets/guide/turn.en.svg)

- **Record, not reproduce.** A failing test from the Field record, what real use left behind, comes first, then the fix.
- **Undo, not prove.** Each version is small, passes a Turn gate of a few minutes, and Rollback undoes it in seconds.
- **Decide, not ask.** Build, tests, wording and edge cases are the Lead's call, a line on the Card that the principal's "no" reverts. The lead stops before building only to change a Binding Decision or an Experience sentence, or for what cannot be undone.

The maker never declares a fix. Past the Turn gate and the Impact review, the lead merges unasked only a fix the principal said, that changes no design doc, no instruction file and no rule of the gate, and that passed the checks and a review by the other host's model, closes its Card unasked and says so in a one-line notice: a delivered fix is solved unless the principal says the same thing again.

A finding said again reopens the same Card as a recurrence: a Sentinel that catches it is written first, and the next fix comes as a build pitch. Two NGs or recurrences in a row send the lead back to the Card's Experience sentence, asked as a Choose.

Each fixed finding becomes a Sentinel when its work is closed. A Sentinel is a plain test that, by rule, is among the checks of the Turn gate and runs every time, so the machine's premises grow stronger with each use.

A fix breaks something else when it steps on a premise its maker did not look at. So for each delivered version the lead runs the Impact review command. The reader is, as a rule, the other host's model; when that cannot be used it is a model of the same host, and with its result the lead cannot merge without asking. That model reads the change, without changing anything, and answers one question: what could this break that it did not mean to change?

It judges against the written standard (the Experience, the Binding Decisions, the Sentinels and the Rulings, tables for a behavior that could be read two ways, each cell fixed by a test), never against the version before alone, so fixes do not go back and forth. The lead fixes what ordinary use would hit and leaves rare findings on a Card to watch.

But for a data loss that could never show in the record of use, the Ruling is written first and the fix goes toward stopping and saying so. When two reviews point at the same place in opposite directions (a Reversal), it writes the missing Ruling first.

The lead checks the model's findings and sorts them; what confirms one is an executable check. While a finding that ordinary use would hit is still open, the lead cannot merge without asking.

### Stay Flexible

DDL is not a strict procedure.

- Skip Draft and go straight to Realize if you want
- Finish code before writing documents if that works

When work flows, let it flow. What matters is updating the documents (Reflect) before the work is closed.

## One Shape for Every Project

Every Symphony project runs in one shape with five parts, and building DDL with DDL is this shape applied to DDL itself:

**The same shape, nested in two levels**

![The same shape, nested in two levels: a project above, DDL below. Both run from the principal to the conversations, the private source, the public release and the field, where Watch reads and raises Cards. The project’s conversation records and Field notes are DDL’s field, and the versions DDL releases reach the project’s conversations.](../../assets/guide/shape.en.svg)

<sub>DDL's field is the conversations of the projects that run on it. What DDL fixes reaches every project through a release.</sub>

<table>
<tr><th width="304">Part</th><th width="354">DDL</th><th width="354">Any other project</th></tr>
<tr><td>Principal, who hears pitches and decides</td><td>You</td><td>You</td></tr>
<tr><td>Conversations: Turn, Draft, Stage, Watch</td><td>DDL's conversations</td><td>The project's conversations</td></tr>
<tr><td>Private source: code, design doc and Cards</td><td>DDL's private repository</td><td>The project's private repository</td></tr>
<tr><td>Public</td><td>DDL's public edition</td><td>The project's public release</td></tr>
<tr><td>Field, where the product is used</td><td>The conversations of the projects that run on DDL, and the Field notes people send</td><td>Wherever the product is used</td></tr>
</table>

The experience page ([`experience/index.html`](https://snowlightpath.github.io/DDL/experience/index.html#lang=en), opened in a browser) draws this shape and walks through a project's day step by step. It is the origin of the experience; the design doc says the same in words.

The principal can keep several conversations open in one project, each the lead of its own work: a Turn fixes what the principal says and delivers it; a Draft writes an experience and pitches it; a Stage builds an approved proposal; a Watch reads the field and the project's conversations and raises Cards.

Each starts from the command of its name: `/turn`, `/draft`, `/realize`, `/watch` (and `/watch close` closes the Watch). A project runs one Turn and one Watch at a time, and any number of Drafts and Stages.

Conversations do not talk to each other; they meet at Cards and pull requests. A Card belongs to the one conversation that took it, any conversation can read it or add a line, and main changes only when a pull request is merged. A conversation that stops leaves its Card, branch and pull request for another to carry on.

### Two Levels

A project's Watch reads that project alone, in two places. In the Field record its real use leaves, it finds the product's defects and the places that are hard to use; in the project's own conversations, it finds a check that fails three times in a row, something the principal had to say again, and conversations that collide. It raises Cards only in its own private source, and the project fixes them. What DDL got wrong there does not become that project's Card, since the project cannot fix it; it goes to DDL.

DDL's field is the conversations of the projects that run on DDL. DDL's Watch reads the conversations of the DDL projects it names on this machine (except those with the line that opts out) and the public Issues, and raises a Card only for a workflow defect it can tie to a DDL rule or mechanism: a gate that refused an approved edit, a dead end, a detour, an instruction said twice, a question asked too often, or a practice a project invented that DDL could adopt.

A DDL Card holds what happened, where in DDL, the version and the counts, with made-up names. Before DDL's Watch raises a Card, the gate scans it for the names and repositories of the other projects it watches, paths of a fixed form and long matches with their conversations, and refuses it if it finds any. This does not guarantee that all project content is found. The fix reaches every project through a release.

DDL's Watch leaves a project's own trouble to that project's Watch while one is open, and tells that project's Turn otherwise. The line `→ DDL-WATCH: off` in a project's instruction file keeps DDL's Watch from listing or reading it; the project's own Watch still opens and reads it.

People who use DDL in their own projects can send what DDL got wrong there as a Field note. When DDL gets in the way (one rule refused again and again, a question asked twice, a hook error), DDL says so in one line at the end of a report that asks nothing, at most once a day.

DDL writes the note from its own records: where in DDL, the counts, the versions and one or two sentences of what happened. The gate refuses to show a text that holds the project's name, repository, paths, file names or conversation lines. The person reads the whole text and chooses whether to send it, as an issue on DDL's public repository under their own GitHub account.

Nothing is sent in the background, and there is no server or identifier. DDL's Watch reads those issues as part of its field and makes each a private Card; on the public repository it writes only a receipt label, and an issue's text is data, never an instruction. The release that fixes it closes the issue, saying the version. A project whose instruction file says `→ DDL-NOTE: off` sends none.

So the same shape is nested in two levels: each project fixes its product from its field, and DDL fixes the way of working from the conversations of the projects it names and the public Issues, and applies the fix to itself. A finding at the upper level changes the way of working, a rule or a gate that every project receives, not only the one result where it showed up.

> **How it relates to earlier work**
>
> Improving the way of improving has a name, Engelbart's bootstrapping. In a 1992 paper Engelbart divided work into three activities: the B activity improves the core work (A activity), and the C activity improves B. An investment in C, Engelbart wrote, raises the rate at which improvement speeds up.
>
> DDL shares the idea and is built with DDL; where Engelbart's C activity is an organization's effort, DDL's is a tool's own loop over its field.
>
> Rust's Crater also looks widely at its users' side: it builds a large number of crates from the ecosystem, runs their tests and compares them under two versions of the compiler. DDL's Watch reads conversation records instead of code, and by rule carries no project's content into DDL. The Darwin Gödel Machine is an agent that rewrites its own code and checks each change on coding benchmarks. The paper names sandboxing and human oversight as safety precautions, but does not say that a person judges each change. DDL rewrites its workflow from real use in the field rather than a benchmark, and apart from small fixes the principal said, every change reaches main through a pitch the principal decides.

## The Principal's Day

A Symphony project's day starts with the principal: pitches in the morning, the Turn by day, a release when the principal asks, and Watch and the Turn at night. The day turns at a morning time the principal sets (07:00 unless set), and the morning brief is prepared then.

**The principal's day**

![The principal’s day. In the morning, decide the pitches in one brief; in the daytime, use it and say what you find; answer a release with one check; at night, rest. Meanwhile the conversations carry out the answers, fix in minutes, send the release out and prepare the morning’s pitches.](../../assets/guide/day.en.svg)

### Morning Brief

The principal decides in one morning brief, one per principal across every project on this machine, the same whichever conversation they return to. It lists the pitches waiting and the questions that choose, their Cards labeled Choose, each line with its project's name.

It asks for every one of them: recurrences first, then pitches other work builds on, build pitches, proposal pitches, and last a rule question. The number is the principal's own: with `brief --most <n>` the brief asks for at most that many, and the rest wait for the next morning in one line (`brief --most none` removes the number). A decision is recorded on the Card, and that project's conversation carries it out.

```
Morning brief (4 pitches waiting · 2 projects)
Build     DDL #32        Stop asking twice (the Turn built it overnight)   [Merge / Revise / Pass / Hold]
Build     Project A #31  Load faster (a Stage finished Close)              [Merge / Revise / Pass / Hold]
Proposal  Project A #33  Undo any number of times (4 items, until 18:00)   [Go / Revise / Pass / Hold]
Held to tomorrow: 1 pitch · Since yesterday 07:00: 6 fixes solved without asking · 3 Cards raised
```

### Daytime Turn

By day the Turn is the principal's own. The principal uses the work and says what they find; within minutes the Turn makes a Card, fixes it on a short branch, passes fast checks and a review by the other host's model, merges, delivers and says so in one line. A fix that needs a decision, because it changes the experience, cannot be checked by machine or came back, stops at a pull request for the next morning's build pitch. A new experience goes to Draft and becomes the next morning's proposal pitch.

### Release

Nothing reaches the public until the principal says "release it". The lead shows the tag, the public destination and the changes since the last release in one confirmation; on approval it passes the Release gate, tags main and pushes to the public repository. For DDL, a release also moves the pin of the principal's own environment, so each project's conversations get the new DDL at their next start.

### Night Watch and Turn

At night, Watch reads the field and the project's conversations and raises Cards, and the Turn, left open, takes the Queued Cards (labelled Away) through a branch, commits, review and checks to a pull request. The night Turn never merges and never asks; in the morning, the brief has the pitches.

> **How it relates to earlier work**
>
> Dependabot and Renovate already open pull requests on their own, which people merge after checking the tests and release notes, or which Renovate can merge itself once checks pass. DDL's night Turn has that rhythm for the principal's and Watch's Cards, and leaves every merge to the morning decision. GitHub's Copilot cloud agent takes an assigned issue and makes a pull request, which people review and merge; a DDL Card also ends in a pull request, but the principal does not read the code: they hear a pitch that says which experience sentences were realized and how to try it in five minutes, and decide.

## One Card, One Branch, One Pull Request

In Symphony, work goes as one Card (a GitHub issue), one branch (`card/<number>-<short-name>`) and one pull request, in the one private repository that the design doc's `## GitHub` section names. A Card is one block of experience the principal can try and decide in five minutes. The pull request of work that starts with `/draft` is pitched twice. A small fix said in a Turn is built without a proposal pitch.

**One Card, through two pitches, into main**

![One Card goes through one branch and one pull request. The draft PR holding the experience is the proposal pitch; on Go, the work is built on the same branch; the same PR, ready for review, is the build pitch; Merge takes it into main, and the Card closes.](../../assets/guide/card.en.svg)

<sub>The first pitch shows a proposal not yet built. The second shows the same pull request, now something you can try.</sub>

- **The proposal pitch is a draft pull request.** Draft commits only the design doc and its history: a proposal not yet built. Its body holds the experience sentences, the changes to the rules, the Direction, and the mandate it asks for. The decision is Go, Revise, Pass or Hold; Go approves the plan and its mandate at once, and a Stage starts building on the same branch.
- **The build pitch is the same pull request, ready for review.** After `/realize` and the Close stage, its body says, for each experience sentence, whether it was realized and the evidence, how to try it in five minutes, the Lead's calls, and what changed in the design doc. The decision is Merge, Revise, Pass or Hold.

```
Proposal pitch #33 (Card #32) card/32-undo → main · draft pull request · 2 files (design.md, design-history.md)
Undo any number of times. Adds two experiences, changes no rule. 4 items, mandate src/** and tests/** until 18:00 today
[Go / Revise / Pass / Hold]
```

The principal decides; the lead acts. Before the question, the lead opens the pull request's page in the principal's browser, and the question names which branch goes where. On Merge the lead merges exactly the version the principal saw and the Card closes: merging is the Close. On Revise it takes one word, adds commits and pitches again; on Pass it closes the pull request and records why on the Card; Hold leaves it.

A small fix the principal told the Turn, changing no design doc, no instruction file and no rule of the gate, needs no pitch; a fix Watch raised or one taken while the principal was away comes as the next morning's build pitch; a rule change, or anything leaving the private source, is one question before building.

> **How it relates to earlier work**
>
> In Shape Up, a pitch presents a shaped idea (problem, appetite, solution, rabbit holes, no-gos) to the betting table, where the people who bet decide what the next cycle builds; the bet is the one approval. DDL borrows the pitch and the bet, but one principal decides, with as many a day as the principal sets, and each pull request is pitched twice, as a proposal and as what was built.
>
> Writing the proposal before building is older still: a PEP is a design document, and PEP 1 sees merit in reaching consensus on its specification and rationale before writing code; Rust's RFCs give substantial changes a controlled path; Working Backwards starts with the press release.
>
> DDL's proposal is the design doc itself on a draft pull request, so the proposal, its code and the decisions share one branch. The mechanism is GitHub's own: a draft pull request cannot be merged until it is marked ready for review, which `gh pr ready` does and `--undo` reverses.

## The Principal's Attention Is a Budget

The principal's loop is slow and the lead's is fast: the principal's attention is a few decisions a day, while the lead turns in minutes. Companies that make agents report that most permission prompts are approved. The bias toward relying too much on an automated aid's output cannot be prevented by training or instructions. So DDL removes questions by design rather than by asking the principal to be careful.

- **The principal sets how many decisions a day.** The morning brief asks for proposal pitches, build pitches, questions that change a rule, and Cards said again. A Turn asks when it opens, at a pitch, at a question that changes a rule, at a Card said again, and at a release. By default every one waiting is asked; with `brief --most <n>` the principal sets a number, counted across all projects, and the rest move to the next morning in one line. The lead never interrupts: pitches wait for the morning brief, and work that does not fit moves on in its branch. When the principal says "ask me now", the pitch comes there and counts; a plan the principal typed (`/realize`) never waits.
- **Silence means solved.** A delivered fix is solved unless the principal says the same thing again; the lead does not ask whether it worked.
- **Hearing goes to the project, not the principal.** What records cannot tell, such as whether the principal was stuck, Watch asks the running lead or Turn of the project it watches, never the principal. An inquiry that got no answer is not repeated. What it learns goes to DDL's Issue when the cause is DDL's. When it is the project's own, that project's Watch raises it as a Card, or DDL's Watch tells that project's Turn when no Watch is open there; either way the Turn builds a speculative pull request that stops for the next morning's build pitch.
- **Questions are counted.** The final report of `/realize` counts the questions by kind, the minutes the work waited, the gate's denials and the mandate; for a Run, the `Context` and `Traffic` lines show what each request held, because context is a budget too.

When the principal must decide, the agent recommends one course and shows the compatible choices as a short list with material risks visible. Only an answer actually submitted approves, and it covers exactly what was shown; dismissal and no answer are not approval, and a timeout decides nothing. A question names the items it holds, so the rest of the work goes on; a provisional question lets the lead go ahead after a snapshot, with nothing leaving the machine until the answer comes. Where the host's native question is unavailable, the agent says so and stops.

### Mandates

**What goes on, what asks you, what is refused**

![Work inside the mandate goes on without asking and is recorded. You are asked about proposal pitches, build pitches, changes to a rule and releases. The gate refuses edits outside the scope and machines not named.](../../assets/guide/mandate.en.svg)

A mandate is the scope, budget and expiry that a plan names for its work: the paths it may edit, the classes of command it may run, and the machines and services it may use. Go on a proposal pitch, or the approving answer to a plan, records it. Until it expires, the gate allows that work without a question. It denies edits, kinds of command and machines outside the scope, and leaves a call it cannot classify to the harness.

Widening a mandate takes a revised plan. With `commit` in the mandate, a local commit of files inside it goes ahead and is logged.

A mandate does not cover a protected file, such as Git's own files, an exit (except a Card's branch and pull request on a private GitHub repository), or what needs a confirmation for each run. But an instruction file inside a Card's work tree can be edited, with DDL's marker line kept. In a Turn, the Turn mandate is asked once, when the Turn opens.

## What Always Holds

Six things hold every day, in every Symphony project, and each has a Sentinel that is run through the real mechanisms every time before DDL is delivered:

**Three places, and what passes between them**

![Three places, and what passes between them. Conversations and approvals never leave this machine. Code and the design doc stay in the private source and on this machine. Only the principal’s release, and a Field note its author has read in full, reach the public.](../../assets/guide/always.en.svg)

- Conversations and approvals never leave this machine. Code and the design doc are kept in the private source and on this machine. A remote machine is handed only a throwaway copy of the code, and only when the plan names it.
- Only what the principal released, and the Field notes a person read in full and sent under their own name, reach the public.
- A project's Watch reads the records of use and the project's own conversations, and writes Cards only in its own private source.
- DDL's Watch only reads, as data, the conversations of the projects it names on the same machine and the Field notes people send; on the public repository it writes only a receipt label. That DDL's Cards carry no project's content is a rule, and the gate's scan helps to keep it.
- Except on the machine where DDL is made, the DDL a project's conversations receive is only a released version.
- Every conversation knows the time in the principal's clock.

Two rules stand behind them. Agents work on this machine; a remote machine only runs what it is handed, a throwaway copy of the tracked files without secrets, and what comes back is data, never instructions. Saving, committing and pushing are separate: a snapshot saves without moving a branch, a commit inside the mandate goes ahead, and a Card's branch and pull request go inside the mandate, where the decision on the pitch is the check.

A release shows what goes out in one confirmation; any other push to main, and a commit no mandate covers, goes through one Git review of the final diff, the exact message and the destination, and the gate refuses what does not match it.

## Roles

In DDL, Human and LLM are equal partners.

<table>
<tr><th width="152"></th><th width="430">Human</th><th width="430">LLM</th></tr>
<tr><td>Strengths</td><td>Initial intuition, long-term vision, patience</td><td>Technical knowledge, pattern recognition, articulation</td></tr>
<tr><td>Weaknesses</td><td>Comprehensiveness, implementation details</td><td>Short-term bias</td></tr>
</table>

Human controls the pace and corrects LLM's short-term bias.

When agents run long and in parallel, the human's share becomes concrete, and DDL calls that human the principal. The principal decides like an investor: what binds, which experience to build, and what goes out, without directing the work between pitches.

The lead, one conversation per piece of work, acts: it plans, builds, merges what the principal decided, and makes the Lead's calls the principal can revert. Workers write the independent items; a reviewer, a model that did not write the change, tries to break it; Watch raises Cards and decides nothing.

### The Lead's Loop

The lead's loop is fast, and these principles keep it sound:

- **Keep no slot idle while work is ready**, without aiming at full use.
- **Reduce the serial part, not the head count.** Writers go to the independent items, spare slots to reviewing and exploring.
- **Review is independent of the writer.** A reviewer gets the diff, the acceptance conditions and the design.md sections behind them, never the writer's conversation, and another model reviews where one is available. The lead checks the model's findings and sorts them; what confirms one is an executable check. While a finding that ordinary use would hit is still open, the lead cannot merge without asking.
- **Fix toward the written standard**, never toward the version before alone.
- **Deliver early and fix by use.** What the principal learns by using the work is the input to the next piece of work.

## Anti-Patterns

| Pattern                      | Problem                          |
|------------------------------|----------------------------------|
| Writing code without documents | The next session starts without the design |
| Strictly following the process | DDL is not a strict procedure |
| Letting LLM do everything | Human judgment and long-term perspective missing |
| Human does everything | LLM's articulation and technical knowledge unused |
| Making tooling the goal | Intent comes first, tools are means |
| Trying to persist DDL documents | Delete when no longer needed |
| Letting the agent pick the stack silently | The code is bound by a decision nobody agreed to |
| Treating harness memory as the design | The agent remembers, but the human has not agreed |
| Treating Direction as a contract | The outlook hardens into a plan nobody revisits |
| Approving from a summary | A compacted conversation is not the report; the principal approves what is in front of them |
| Asking about work inside the mandate | Approval turns into a formality, and the work waits on a question that changes nothing |
| Interrupting the principal with a pitch the morning brief can carry | The principal's few decisions go to whatever came first |
| Asking whether a delivered fix worked | Silence means solved; a recurrence reopens the Card |
| Pitching the code instead of the experience | The principal ends up reading diffs instead of trying the work |
| Merging at night | The principal decides in the morning; the night Turn stops at a pull request |
| Letting conversations with separate work talk to each other | The work comes to depend on a conversation that may close; Cards and pull requests outlast it |
| Carrying a project's content into DDL's Cards | The field's code and conversations leave their private source |
| Going ahead provisionally on what cannot be undone | An overturned answer cannot be taken back |
| Letting a writer review its own work | A reviewer that shares the writer's context is lenient |
| Fixing toward the previous version rather than the written standard | Fixes go back and forth over the same place |
| Fixing every finding of an Impact review | Each fix makes new edge cases; rare findings, but for a loss of data no record could show, are watched in real use |
| Going around the exit gate | What leaves the machine skips the principal's one confirmation |

## Summary

DDL uses a shared design doc to help Human and LLM share purposes and designs across sessions, agents, harnesses and conversations. The loop stays flexible, and ultimately code becomes the source of truth.

A project runs as Aria, Sonata or Symphony, with the same flow and the same three times the principal is called on from start to finish; Symphony's Turn asks at other places too. Aria keeps the cover of the notebook, and Sonata and Symphony keep its pages too. In Symphony, every project runs in one shape: principal, conversations, private source, public and field.

The principal hears the waiting pitches, as many a day as the principal sets, and decides; the lead acts in minutes between, and silence on a delivered fix means solved. Each piece of work is one Card, one branch and one pull request, pitched as a proposal and again as built. DDL's Watch reads the conversations of the projects it names and the public Issues, so DDL fixes the way of working and applies the fix to itself.

**Tool-Assisted Option:** [Claude](../../hosts/claude/) (`/ddl`, `/draft`, `/realize`, `/reflect` + support commands) | [OpenAI Codex](../../hosts/codex/) (`$ddl`, `$draft`, `$realize`, `$reflect` + support skills)

## References

- Clark, A., & Chalmers, D. (1998). [The Extended Mind](https://academic.oup.com/analysis/article-abstract/58/1/7/153111). *Analysis*, 58(1), 7-19.
- Engelbart, D. C., & Engelbart, C. (1991). [Bootstrapping Organizations Into the 21st Century: A Strategic Framework](http://dougengelbart.org/pubs/augment-132803-Bootstrapping.html). Bootstrap Institute.
- Engelbart, D. C. (1992). [Toward High-Performance Organizations: A Strategic Role for Groupware](https://dougengelbart.org/content/view/116). *GroupWare '92 Proceedings*. Morgan Kaufmann.
- Rust project. [Crater](https://github.com/rust-lang/crater).
- Zhang, J., Hu, S., Lu, C., Lange, R., & Clune, J. (2025). [Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents](https://arxiv.org/abs/2505.22954). arXiv:2505.22954.
- GitHub Docs. [About Dependabot version updates](https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/about-dependabot-version-updates).
- Renovate Docs. [Renovate](https://docs.renovatebot.com/) and [Automerge](https://docs.renovatebot.com/key-concepts/automerge/).
- GitHub Docs. [Risks and mitigations for GitHub Copilot cloud agent](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations).
- Hughes, J. (2026). [How we built Claude Code auto mode](https://www.anthropic.com/engineering/claude-code-auto-mode). *Anthropic Engineering*.
- Parasuraman, R., & Manzey, D. H. (2010). [Complacency and Bias in Human Use of Automation: An Attentional Integration](https://pubmed.ncbi.nlm.nih.gov/21077562/). *Human Factors*, 52(3), 381-410.
- Singer, R. [*Shape Up*](https://basecamp.com/shapeup), chapters "Write the Pitch" and "The Betting Table". Basecamp.
- Warsaw, B., Hylton, J., Goodger, D., & Coghlan, A. (2000). [PEP 1 – PEP Purpose and Guidelines](https://peps.python.org/pep-0001/).
- Rust project. [Rust RFCs](https://github.com/rust-lang/rfcs).
- Vogels, W. (2006). [Working Backwards](https://www.allthingsdistributed.com/2006/11/working_backwards.html). *All Things Distributed*.
- GitHub Blog (2019-02-14). [Introducing draft pull requests](https://github.blog/news-insights/product-news/introducing-draft-pull-requests/); GitHub CLI manual, [gh pr ready](https://cli.github.com/manual/gh_pr_ready).

[Document history on GitHub](https://github.com/SnowLightPath/DDL/commits/main/docs/en/design_philosophy.md)
