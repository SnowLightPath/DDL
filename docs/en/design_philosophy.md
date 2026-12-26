# Design-Doc Loop (DDL)

## Intent

Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together. Its core is one loop: Draft puts the experience people want into words first, Realize gives the words a form, and Reflect brings what use teaches and what the form tells back into words. When the session, the agent or the harness changes, you go on from the same design.

Five sentences make the loop:

1. The experience of the person who uses the thing is written first: before building, together, until it feels right.
2. People decide; agents do not choose.
3. The truth is in neither the words nor the code: it is in the experience, and lies ahead, where shaping it together leads. The code is the present form of the experience, and what use teaches corrects both the words and the code.
4. What is agreed stays in files, not in a conversation or a model's memory.
5. The mechanism is there for the loop; when it gets in the loop's way, the defect is the mechanism's.

`design.md` is the design. It says what the person who uses the thing sees, what they do, and what happens, and adds only the decisions that cannot be separated from that experience. It holds only what the human agreed to, and every conversation starts from it. A specification settles what to build and how, from the side of whoever builds it; the design is written from the side of whoever uses it, and you who write it are one of them.

The principal is the person who says what experience they want, says what they notice in use, and decides. Agents propose and do not choose. The lead, an agent conversation, gives the agreed experience a form. A project runs as Aria, Sonata or Symphony, and the loop is the same in all three.

Where an idea has prior work, the text says what DDL shares with it and where it differs; the sources are listed once, under References. For more background, examples, and guidelines, see the [extended guide](./design_philosophy_extended.md). Read only what you need, when you need it. The same guide is a page to open in a browser: [`experience/guide.html`](https://snowlightpath.github.io/DDL/experience/guide.html#lang=en).

## Background: The Session Discontinuity Problem

Collaborative development with LLMs has a session discontinuity problem:

- What an agent remembers may be shared among one company's products, but does not reach another company's harness
- What the agent remembers is not necessarily what the principal agreed to
- The more a session holds, the less of it the model recalls, so context is a budget, for the model as for us

**When a conversation ends: with and without a shared design**

![Without a shared design, every new conversation starts over. With a shared design, the next conversation, another harness and a worker all start from what was agreed.](../../assets/guide/gap.en.svg)

<sub>A harness's memory helps its agent, but the agent wrote it, and it does not reach another company's harness.</sub>

So we write a design, the experience we want put into words, and share it with LLMs.

### In the Harness Era

Agent harnesses such as Claude Code and Codex now carry memory of their own: instruction files, automatic memory, summaries of long conversations. That memory helps the agent recall, but what the agent writes there is not necessarily a record the principal has agreed to.

Parallel subagents usually start as new sessions, so the discontinuity grows with every worker and with every conversation the principal keeps open. What a session's context window can hold is limited, and the more questions the principal is asked, the more each answer becomes a formality. The shared design tells each agent what the principal has fixed and where they want to look, and gives it the context it needs.

The harness can also hold part of the loop. Where it offers hooks, agent definitions, and imports, DDL's adapters support STOPs, worker roles, and keeping the design in context. Mechanical enforcement is limited to what the runtime exposes; the same rules apply as instructions where those mechanisms cannot enforce them.

A harness replaces a long conversation with a summary, and what was said only there can be lost. The lead therefore goes on from what is recorded, not from memory: before it stops to wait for the principal, it writes on the Card why, the next step and where what it made is. Where a project's Claude Code settings hold DDL's value for the size at which a lead model's conversation is summarized (the install does not write it; the [Claude](../../hosts/claude/README.md#long-conversations) and [Codex](../../hosts/codex/README.md#long-conversations) guides name the setting), the gate hands the lead the state of its Cards (in Sonata, which has no Card, of its work tree), read from its ledger and Git, right after the summary, and the principal reads one line about it at the end of that turn. On Claude Code the gate also has the lead write its decisions on the Card (in Sonata, in design.md or the history file) shortly before, and has the summary keep the principal's own words first. In Symphony the principal can start afresh at any time, whatever those settings hold: `/draft #<n>` or `/realize #<n>`, typed with the Card's number in a new or cleared conversation, brings that Card's state, and the first reply says the next step.

## The Shared Design

**What the design joins, and its two files**

![On the left, the shared design joins people and AI; the code is written from it, and what use teaches and what the form tells go back into it. On the right, design.md, the design that stands now, and design-history.md, how it came about.](../../assets/guide/doc.en.svg)

`design.md` is the design. It says what the person who uses the thing sees, what they do, and what happens, and adds only the decisions that cannot be separated from that experience. How to build it in detail is not written there: the agent works that out from the experience.

The design is the experience to be shaped, put into words. The code is the present form of that experience: only the code can be used, and it tells how things are now. The truth is in neither, but in the experience of using the thing, so what use teaches corrects both the words and the code.

> **How it relates to earlier work**
>
> Clark and Chalmers proposed the Extended Mind: when a human is linked with something outside in both directions, the whole becomes one cognitive system. Inga recalls where a museum is and walks there; Otto, who has Alzheimer's, looks up the place he wrote in his notebook and walks there. For Otto, the notebook plays the role usually played by a biological memory.
>
> design.md is Otto's notebook for people and AI together: it lives in the repository, is loaded at the start of a session, is respected as the design, and is written on purpose through Draft and Reflect.
>
> Among the features of the notebook the paper names that its content was consciously endorsed in the past, and it says that this feature is debatable. DDL makes this endorsement the central one: harness memory is at hand for the agent, but the agent writes it, and the principal has not necessarily endorsed its content, while design.md holds only what they agreed to.

`design.md` is written in the present tense and holds only what was distilled and settled, the current beliefs and design. Every conversation reads it at its start and follows it without asking again.

`design-history.md` is the history file: the principal's own words, the stages and their results, the options not taken and the measured values, read when a reason or a source is needed. Aria keeps design.md only. Sonata and Symphony keep both, because a fix that reverses an earlier one needs the principal's own words to go back to.

What stays in the design is the current experience, the binding decisions, the design not yet built and the validation that stays in use. Finished stages and conditions move to the history, and an experience that has been built can keep only its heading sentences, its body moved to the history.

In Symphony a Card is the record of the talk, and a pull request is the road by which the design and the code reach main; neither replaces the design, and the design on main holds only what was built and merged.

## Aria, Sonata or Symphony

The principal chooses, for each project, whether it runs as Aria, Sonata or Symphony. What differs is what the project has: Git, the gate, who works, how the work is checked and where it is recorded. The gate sees to it that the work waits where the decision is the principal's: it records approvals and mandates, and stops what was not approved. The flow does not differ, nor do the three times the principal is called on from start to finish (the draft, the plan and the result).

The draft is shown and saved on "looks good"; realize shows a plan and builds it on "looks good"; the result is shown, what the principal says is fixed, and OK closes.

In Symphony's Turn a small fix the principal asked for arrives unasked, and the principal is asked at a pitch, a question that changes a Binding Decision, a Card said again and a release. None of the three is a speed, and none changes a model's reasoning effort.

**What Aria, Sonata and Symphony hold**

![What Aria, Sonata and Symphony hold, stacked up. Aria is the design alone. Sonata adds the history file, Git and the gate, and a reviewer once at the end. Symphony adds Cards and pull requests on GitHub, conversations and workers side by side, the Turn and Watch, and its reviewer checks each item. The flow, and your three turns in it, are the same in all three.](../../assets/guide/ways.en.svg)

<sub>The solid step is the design; the colored steps are what each adds. The blue marks are your turns: three, whichever you choose.</sub>

<table>
<tr><th width="193"></th><th width="273">Aria</th><th width="273">Sonata</th><th width="273">Symphony</th></tr>
<tr><td>Needs</td><td>A folder</td><td>A Git repository</td><td>A private GitHub repository and a Turn contract</td></tr>
<tr><td>Conversations</td><td>One</td><td>One, taking one draft</td><td>Side by side: Draft, Stage, Turn, Watch</td></tr>
<tr><td>Who writes</td><td>One lead</td><td>One lead, and at the end one reviewer on another model</td><td>Workers side by side</td></tr>
<tr><td>Fixing what the principal says</td><td>In the same conversation</td><td>In the same conversation</td><td>In the Turn</td></tr>
<tr><td>Record</td><td>The design</td><td>One commit</td><td>Cards and pull requests</td></tr>
<tr><td>Files of the design</td><td>design.md</td><td>design.md and the history file</td><td>design.md and the history file</td></tr>
<tr><td>What you share through Git</td><td>Nothing</td><td>A push, only when asked</td><td>Pull requests and releases</td></tr>
</table>

- **Aria** is the first, plain DDL. Draft, realize and close happen in one conversation, with the design alone: no history file, no Git, and a gate that says nothing. After "done", what the principal says is fixed without a command, and OK closes. Anything left unfixed stays as a `Left:` line at the end of design.md, and the next conversation says it first.
- **Sonata** stands on Git. One conversation takes one draft, one lead writes, and at the end a reviewer on another model checks the experience and the diff once. The result is shown with the commit's review, its diff and message, so OK is the commit, the only one; a push happens only when asked. Sonata has no Turn, Watch, Card or pull request.
- **Symphony** is the DDL the rest of this document describes: GitHub, Cards and pull requests, the Turn and the Watch, and conversations side by side. A project whose instruction file names none of the three runs as Symphony.

`/ddl` starts a project as Aria, Sonata or Symphony, then asks what experience is wanted: it offers the three and sets up the instruction file first; `/ddl sonata` names one and skips the question. For Symphony you settle only the name of a private GitHub repository: the usual settings go into design.md, so `/turn` and `/watch` open at once, before there is any code. `/draft` in a folder with no `design.md` starts as Aria.

Moving up only adds: from Aria, Sonata adds Git and the history file; from Sonata, Symphony adds GitHub, Cards, the Turn and the Watch; the design is not rewritten. DDL does not move a project by itself: when the work outgrows it, DDL says why in one line and suggests moving up. While a Card or pull request is open, a project does not move down.

## The Loop

**One loop, at two sizes**

![One loop at two sizes, joined at the code. On the left, a Stage: Draft puts the experience into words first, Realize gives the words a form, and Reflect brings what the form tells back into the words. On the right, a Turn: a small version is delivered, what is noticed in use becomes a Card and is fixed, and what use teaches goes back into the loop.](../../assets/guide/loops.en.svg)

<sub>In Aria and Sonata, one conversation carries both. In Symphony, the Turn stays open and brings what use teaches back into the loop, again and again.</sub>

There is one loop, and it runs at two sizes. A Stage writes the experience first and then builds it: Draft, Realize, and Reflect as the Close stage. A Turn brings what use teaches back into the loop in small fixes. In Aria and Sonata the one conversation does both: it shows the result, fixes what the principal says and closes on OK. In Symphony both end in a pull request the principal hears as a pitch or, for a small fix, in a one-line notice.

### Draft

**Intent:** Put the experience people want into words first.

An experience is written as what the person who uses the thing sees, what they do, and what happens, in concrete examples, and the same for when something fails, when nothing is there yet, and at the boundaries. It is written from what was said: what was not said is asked, or shown as a premise, never added.

A screen that answers questions, for example, might be written like this:

> Send a question, and the answer appears as it is being written. Stop it partway, and what was written so far stays.
>
> When there is no connection, the question you sent stays, with "Send again".
>
> When nothing has been asked yet, three example questions are there.

In a library, the code its user writes is what they do, and what comes back is what happens.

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

The source is the principal's words and date, or their approval of a report that listed the decision.

<details>
<summary>Copy this example into design.md</summary>

```markdown
## Binding Decisions
| Decision | Why it binds | Source |
|---|---|---|
| Next.js App Router | Answers stream in while they are written, and per-route loading and error states are the core of the experience | "I want to build it with Next.js", "Yes, App Router" (2026-10-17) |
```

</details>

When you already see the path to implementation, Draft records it as **Direction**: stages, parallel lanes, and the points where the principal wants to look. Direction is an outlook, not a contract. **Acceptance Gates** say what must hold when the work is done, and are retired once it is accepted.

**What you say is sorted into four sections**

![Draft sorts what you say into four sections: Experience, Binding Decisions, Direction and Acceptance Gates.](../../assets/guide/draft.en.svg)

Only the principal binds. The LLM may propose a technology; it stays unbound until the principal chooses it. Technology already in the code is an existing premise, shown in reports and not recorded, until they give a reason.

Draft gives back what it heard as experience sentences in the conversation, and until the save you correct them by words as often as you like. A sample or a screen, which you decide by looking, is opened for you and asked about first, on its own.

Where the design names a private GitHub repository, Draft then opens a Card, branches from main, and commits only the design and its history. It then sets the experience sentences that change on the Card, before and after, and asks whether to build them as they are. This is the proposal, described below; there is no pull request yet.

### Realize

**Intent:** Manifest the experience written in design.md as working code.

`/realize` manifests the experience written in the design as working code, honoring its Binding Decisions. It also follows the documented principles. It follows Direction unless there is a reason not to, and says so when it deviates. It stops at the human gates.

A Stage builds an approved proposal on its Card's branch with `/realize`, a commit per item, each past a reviewer and the checks. It asks only when the work would leave its mandate or go against a Binding Decision.

Suppose your booking calendar uses a library with a security flaw. When `/realize` plans the work and when dependencies change, ICE checks whether the advisory covers the version recorded in your project. It downloads public OSV data and compares versions on your machine, without sending your code or dependency list. Offline, it tells you what it could not verify.

Only the affected project gets the proposal. A fix for DDL goes to DDL, and a fix for your app or its development tools goes to your project. In Aria you see it as you work, in Sonata at the one commit review, and in Symphony as a build pitch when the Turn has tried the update. You decide whether to take it.

The calendar's pull request includes the update. Alongside the advisory and the old and fixed versions, the pitch shows whether the date stayed the same when the lead moved a booking from 14:00 to 15:00. If the date shifts or no fix is available, you see what remains unresolved.

After a merge, you can see separately whether the fix reached the version in use and what harm was prevented. Each stays unverified without evidence. A successful update alone proves neither.

### Reflect

**Intent:** Bring what use teaches and what the form tells back into words.

`/reflect` brings what use teaches and what the form tells back into the words: it detects where the code and the design have parted, updates the design where the words are outdated, and leaves code that has left the experience as the next work to build. It checks the code against Binding Decisions, and moves finished Direction to `design-history.md`. In the tool-assisted loop, Reflect runs as the Close stage at the end of Realize, as commits on the branch before the build is pitched in a pull request, so merging it closes the work. In a Turn, Reflect runs in the background as each Card closes (Rolling close).

Sometimes your fingers fly across the keyboard so fast that code outpaces design. In the harness era, they are often the agent's fingers.

Realize gives the words a form, and Reflect brings what the form tells back into the words.

### Turn

**Intent:** Learn by use what cannot be known before use.

Machine checks show only that the code agrees with its maker's premises. Code and tests are written from the same premises, so an error in a premise does not show however often they run. A defect that only real use reveals (the Essential) is found first by the principal; machines find in minutes only the holes a procedure can find (the Mechanical). That is what a Turn is for. A Turn is the conversation that brings what use teaches back into the loop: the principal says what they notice in use, the lead fixes it and delivers a small version, and the principal uses it again.

The principal opens it with `/turn`, in a project whose design holds a Turn contract, the `## Turn` section they approved; it stays open and fixes Cards, and one fix delivered is one version (x.y.z).

A finding said in another conversation (a Draft, a Stage) becomes a Queued Card there, and that conversation goes on with its work; no conversation becomes the Turn or the Watch because the agent read what was said.

The principal uses the work and says what they find, many findings at once and unsorted; the lead answers with one small version. When something bothers the principal, a Verdict is theirs: OK closes the Card, NG comes with a word on what is wrong, and on a pitch the decision is the Verdict. The lead spends its time where use meets code:

**The path of one finding**

![The path of one finding. What you find in use becomes a Card, is fixed from the record of use, passes checks of a few minutes and a review by another model, and arrives as a small version. Silence means solved. Said again, the same Card reopens. A fixed finding becomes a Sentinel and joins every later check.](../../assets/guide/turn.en.svg)

- **Record, not reproduce.** A failing test from the Field record, what real use left behind, comes first, then the fix.
- **Undo, not prove.** Each version is small, passes a Turn gate of a few minutes, and Rollback undoes it in seconds.
- **Decide, not ask.** Build, tests, wording and edge cases are the Lead's call, a line on the Card that the principal's "no" reverts. The lead stops before building only to change a Binding Decision, or for what cannot be undone. For a fix that changes the experience, it first writes the changed Experience sentences, before and after, on the Card, then builds and pitches it.

The maker never declares a fix. Past the Turn gate and the Impact review, the lead merges unasked only a fix the principal said, that changes neither design.md nor an instruction file nor a rule of the gate, and that passed the checks and a review by the other host's model, closes its Card unasked and says so in a one-line notice: a delivered fix is solved unless the principal says the same thing again. A fix that changes what people see, do or get in a way no Experience sentence says is not merged unasked: it becomes a build pitch, together with the sentence.

A finding said again reopens the same Card as a recurrence: a Sentinel that catches it is written first, and the next fix comes as a build pitch. Two NGs or recurrences in a row send the lead back to the Card's Experience sentence, asked as a Choose.

Each fixed finding becomes a Sentinel when its work is closed. A Sentinel is a plain test that, by rule, is among the checks of the Turn gate and runs every time, so each problem that was fixed adds a check that catches it if it returns.

A fix breaks something else when it steps on a premise its maker did not look at. So each fix passes the Impact review before its pull request goes up, and each delivered version is then reviewed as a whole right away. The lead runs the command for both, and the reader is, as a rule, the other host's model; when that cannot be used it is a model of the same host, and with its result the lead cannot merge without asking. That model reads the change, without changing anything, and answers two questions: what could this break that it did not mean to change, and what do people now see, do or get that no Experience sentence says?

It judges against the written standard (the Experience, the Binding Decisions, the Sentinels and the Rulings, tables for a behavior that could be read two ways, each cell fixed by a test), never against the version before alone, so that fixes need not go back and forth. The lead fixes what ordinary use would hit and leaves rare findings on a Card to watch.

But for a data loss that could never show in the record of use, the Ruling is written first and the fix goes toward stopping and saying so. When two Impact reviews in a row point at the same place in opposite directions (a Reversal), the lead writes the missing Ruling first.

The lead checks the model's findings and sorts them; what confirms one is an executable check. While a finding that ordinary use would hit is still open, the lead cannot merge without asking.

### Stay Flexible

DDL is not a strict procedure. The mechanism is there for the loop; when it gets in the loop's way, the defect is the mechanism's.

- Start from `/realize` without typing `/draft` if you want: its plan question then shows the experience sentences first
- Build a form first to try it if that works: before it goes into what people use, show the experience sentences and agree

What matters is updating the documents (Reflect) before the work is closed.

When the mechanism weighs too much, type `/ddl aria` to go back to Aria, which uses the design alone; close open Cards and pull requests first. To take DDL out, run `bash DDL/bin/uninstall.sh` and delete the lines that start with `→ DDL-` or `→ Read the DDL protocol` from each project's instruction file. `design.md` stays, and writing, building, using and correcting goes on without any tool.

## One Shape for Every Project

Every Symphony project runs in one shape with five parts, and building DDL with DDL is this shape applied to DDL itself:

**The same shape, nested in two levels**

![The same shape, nested in two levels: a project above, DDL below. Both run from the principal to the conversations, the private source, the public release and the field, where Watch reads and raises Cards. The project’s conversation records and Field notes are DDL’s field, and the versions DDL releases reach the project’s conversations.](../../assets/guide/shape.en.svg)

<sub>DDL's field is the conversations of the projects that run on it. What DDL fixes reaches every project through a release.</sub>

<table>
<tr><th width="304">Part</th><th width="354">DDL</th><th width="354">Any other project</th></tr>
<tr><td>Principal, who says what they want, says what they notice in use, and decides</td><td>You</td><td>You</td></tr>
<tr><td>Conversations: Turn, Draft, Stage, Watch</td><td>DDL's conversations</td><td>The project's conversations</td></tr>
<tr><td>Private source: code, design and Cards</td><td>DDL's private repository</td><td>The project's private repository</td></tr>
<tr><td>Public</td><td>DDL's public edition</td><td>The project's public release</td></tr>
<tr><td>Field, where the product is used</td><td>The conversations of the projects that run on DDL, and the Field notes people send</td><td>Wherever the product is used</td></tr>
</table>

The experience page ([`experience/index.html`](https://snowlightpath.github.io/DDL/experience/index.html#lang=en), opened in a browser) draws this shape and walks through a project's day step by step. It is the origin of the experience; the design says the same in words.

The principal can keep several conversations open in one project, each the lead of its own work: a Turn fixes what the principal says and delivers it; a Draft writes an experience and proposes it on a Card; a Stage builds an approved proposal. To bring what use teaches back into the loop, a Watch reads the field and the project's conversations and raises Cards.

Each starts from the command of its name: `/turn`, `/draft`, `/realize`, `/watch` (and `/watch close` closes the Watch). A project runs one Turn and one Watch at a time, and any number of Drafts and Stages.

Conversations do not talk to each other; they meet at Cards and pull requests. A Card belongs to the one conversation that took it, any conversation can read it or add a line, and main changes only when a pull request is merged. A conversation that stops leaves its Card, branch and pull request for another to carry on.

### Two Levels

A project's Watch reads that project alone, in two places. In the Field record its real use leaves, it finds the product's defects and the places that are hard to use; in the project's own conversations, it finds a check that fails three times in a row, something the principal had to say again, and conversations that collide. It raises Cards only in its own private source, and the project fixes them. What DDL got wrong there does not become that project's Card, since the project cannot fix it; it goes to DDL.

DDL's field is the conversations of the projects that run on DDL. DDL's Watch reads the conversations of the DDL projects it names on this machine (except those with the line that opts out) and the public Issues, and raises a Card only for a workflow defect it can tie to a DDL rule or mechanism: a gate that refused an approved edit, a dead end, a detour, an instruction said twice, a question asked too often, or a practice a project invented that DDL could adopt.

It also reports three findings on cost: a Claude Code conversation that made more than 5 requests in a row above the size at which it is summarized, a worker on either host that made more than 60 requests and more than twice the median of its role, and, in Claude Code conversations, more files read again or commands run again after a summary than at points without one. For a model whose conversations in DDL's own project are summarized at DDL's size, it also says where that size could go next: when more files were read again or commands run again per summary in the last 7 days than before, it names the size one step up; after a week without such a rise, when a replay of the records is cheapest at another size, it asks whether to move there. It never changes the setting itself.

A DDL Card holds what happened, where in DDL, the version and the counts, with made-up names. Before DDL's Watch raises a Card, the gate scans it for the names and repositories of the other projects it watches, paths of a fixed form and long matches with their conversations, and refuses it if it finds any. This does not guarantee that all project content is found. The fix reaches every project through a release.

DDL's Watch leaves a project's own trouble to that project's Watch while one is open, and tells that project's Turn otherwise. The line `→ DDL-WATCH: off` in a project's instruction file keeps DDL's Watch from listing or reading it; the project's own Watch still opens and reads it.

People who use DDL in their own projects can send what DDL got wrong there as a Field note. When DDL gets in the way (one rule refused again and again, a question asked twice, a hook error), DDL says so in one line at the end of a report that asks nothing, at most once a day.

DDL writes the note from its own records: where in DDL, the counts, the versions and one or two sentences of what happened. The gate refuses to show a text that holds the project's name, repository, paths, file names or conversation lines. The sender reads the whole text and chooses whether to send it, as an issue on DDL's public repository under their own GitHub account.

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

It asks for every one of them: recurrences first, then pitches other work builds on, build pitches, proposals, and last the question that changes a Binding Decision. The number is the principal's own: with `brief --most <n>` the brief asks for at most that many, and the rest wait for the next morning in one line (`brief --most none` removes the number). A decision is recorded on the Card, and that project's conversation carries it out.

```
Morning brief: 4 waiting · 2 projects
Build     DDL PR #32          Stop asking twice (the Turn built it overnight)   [Approve / Don't approve]
Build     Project A PR #31    Load faster (a Stage finished Close)              [Approve / Don't approve]
Proposal  Project A Card #32  Undo any number of times (4 items, until 18:00)   [Go / Revise / Pass / Hold]
Pitches moved to tomorrow 1: Proposal DDL Card #33 decisions in one place
Said in use of DDL (last 7 days): fixes said again 1 (8% of 12 delivered) · conditions to confirm in use: confirmed 2, open 5 (oldest 2026-12-05) · Verdicts 3 (NG 1)
Said in use of Project A (last 7 days): fixes said again 0 (0% of 18 delivered) · Verdicts 2 (NG 0)
Since yesterday 07:00, fixes solved without asking 6 / Cards raised 3
In progress: Stage 2 · Turn 3 / proposals held 2
Side by side: 4 · stacked: 2 (retargeted 1, closed unmerged 1)
Cost (DDL): per merged Card this week $12.50 (the week before $15.80) · seams 4 (the week before 6) · per seam, files read again 2.5 (the week before 2.8), commands run again 0.5 (the week before 0.7)
```

Each project with saved numbers has a `Cost` line, named when the brief lists more than one project. It sets this week beside the week before: the dollars per merged Card, the number of seams (the places where Claude Code summarized a lead's conversation), and the files read again and commands run again per seam. The numbers are the ones the gate's `context --observe` last saved in that project; when that was more than an hour ago, the line says until when they count. A missing number reads `not measured`, a week read only in part says so, and requests that have no price are counted beside the dollars that leave them out. Seams are counted in Claude Code's records alone, so in a project run only on Codex the seams and both numbers per seam read `not measured`. A project with no saved numbers for either week has no such line.

### Daytime Turn

By day the Turn is the principal's own. The principal uses the work and says what they find; within minutes the Turn makes a Card, fixes it on a short branch, passes fast checks and a review by the other host's model, merges, delivers and says so in one line, and the principal uses that version again. For a fix that changes the experience, the changed experience sentences are written on the Card before it is built. A fix that needs a decision, because it changes the experience, cannot be checked by machine or came back, stops at a pull request for the next morning's build pitch. A new experience goes to Draft and becomes the next morning's proposal.

### Release

Nothing reaches the public until the principal says "release it". The lead shows the tag, the public destination and the changes since the last release in one confirmation; on approval it passes the Release gate, tags main and pushes to the public repository. For DDL, a release also moves the pin of the principal's own environment, so each project's conversations get the new DDL at their next start.

### Night Watch and Turn

At night, Watch reads the field and the project's conversations and raises Cards, and the Turn, left open, takes the Queued Cards (labelled Away) through a branch, commits, review and checks to a pull request. The night Turn never merges and never asks; in the morning, the brief has the pitches.

> **How it relates to earlier work**
>
> Dependabot and Renovate already open pull requests on their own, which people merge after checking the tests and release notes, or which Renovate can merge itself once checks pass. DDL's night Turn prepares pull requests for the morning decision, including security updates identified by ICE. GitHub's Copilot cloud agent takes an assigned issue and makes a pull request, which people review and merge; a DDL Card also ends in a pull request, but the principal does not read the code: they hear a pitch that says which experience sentences were realized and how to try it in five minutes, and decide.

## One Card, One Branch, One Pull Request

In Symphony, work goes as one Card (a GitHub issue), one branch (`card/<number>-<short-name>`) and one pull request, in the one private repository that the design's `## GitHub` section names. A Card is one piece of work: something the principal wants, or something use taught, carried to its end, as one block of experience the principal can try and decide in five minutes. Work that starts with `/draft` is proposed on its Card before it is built, and a pull request asks for approval once it is finished. Each of these two times the principal is asked to decide is a pitch. A small fix said in a Turn is built without a proposal.

**One Card, through two decisions, into main**

![One Card goes through one branch and one pull request. The proposal is asked on the Card, with the experience sentences that change, before and after. On Go, the work is built on the same branch, with no pull request meanwhile. Once it is finished, a pull request goes up as the build pitch: Approve takes it into main, and the Card closes. On Don’t approve the pull request closes: to fix it, the work is fixed and the same one is opened again; to stop, the Card closes with the reason, and the work ends there.](../../assets/guide/card.en.svg)

<sub>The first time, you look at experience sentences not yet built, on the Card. The second time, you look at something you can try, in the pull request.</sub>

- **A proposal is asked on its Card.** The Card shows every experience sentence that changes, before and after, with the changes to Binding Decisions, the Direction, and the mandate it asks for. It sets apart as assumptions what Draft added to your words. Draft commits only the design and its history on the branch: nothing is built yet. The decision is Go, Revise, Pass or Hold; Go approves the plan and its mandate at once, and a Stage starts building on the same branch.
- **A pull request asks for approval of what is finished.** Only once `/realize` has built the work, brought it back into the design and checked it does the pull request go up, and this is the build pitch. Its body first quotes the experience sentences it adds and changes, and the question that asks for the decision opens with one of them. The body then says, for each experience sentence, whether it was realized and the evidence, how to try it in five minutes, the Lead's calls, and what changed in the design. The decision is only Approve or Don't approve.

```
Proposal, Card #32 · card/32-undo · 2 files (design.md, design-history.md)
Before: The last action can be undone once
After: Actions can be undone any number of times
Added: An undone action can be redone
Changes no Binding Decision. 4 items, mandate src/** and tests/** until 18:00 today
[Go / Revise / Pass / Hold]
```

The principal decides; the lead gives the agreed experience a form. Before the question, the lead opens a page in the principal's browser: the Card's for a proposal, the pull request's for a build pitch. On a proposal, Revise takes one word, and the lead corrects the sentences and asks again; Pass closes the Card with the reason; Hold leaves it.

The question of a build pitch names which branch goes where. On Approve the lead merges exactly the version the principal saw and the Card closes: merging is the Close. On Don't approve the lead takes one word, on what to fix or on stopping. Either way the pull request closes and leaves the list. To fix, the lead adds commits on the same branch, reopens the pull request under the same number and asks again. When nothing is said, it is taken as a fix. To stop, the lead closes the Card with the reason, then deletes the branch. A pull request with no answer stays in the list and comes again in the next morning brief.

A small fix the principal told the Turn, changing neither design.md nor an instruction file nor a rule of the gate, nor the experience in a way no sentence says, needs no pitch. Fixes prompted by Watch or ICE and those taken up while the principal was away come as build pitches the next morning. A change to a Binding Decision, or anything leaving the private source, is one question before building.

> **How it relates to earlier work**
>
> In Shape Up, a pitch presents a shaped idea (problem, appetite, solution, rabbit holes, no-gos) to the betting table, where the people who bet decide what the next cycle builds; the bet is the one approval. DDL borrows the pitch and the bet, but one principal decides, with as many a day as the principal sets. There are two decisions on a piece of work: on the proposal before it is built, and on whether to approve what was built.
>
> Writing the proposal before building is older still: a PEP is a design document, and PEP 1 sees merit in reaching consensus on its specification and rationale before writing code; Rust's RFCs give substantial changes a controlled path; Working Backwards starts with the press release.
>
> DDL's proposal is the design itself, written on the Card's branch, so the proposal, its code and the decisions share one Card and one branch. GitHub has a draft pull request that marks work in progress and cannot be merged until it is marked ready for review. DDL does not use it and opens a pull request only once the work is finished. The list of pull requests holds only what waits for approval.

## Ask the Principal Only What the Principal Decides

The principal decides at their own pace, and between decisions the lead gives the agreed experience a form. The more questions there are, the more each answer becomes a formality. Companies that make agents report that most permission prompts are approved. The bias toward relying too much on an automated aid's output cannot be prevented by training or instructions. So rather than asking the principal to be careful, DDL keeps its questions to the experience, the decisions bound to it, the mandate, and what goes out.

- **The principal sets how many decisions a day.** The morning brief asks for proposals, build pitches, questions that change a Binding Decision, and Cards said again. A Turn asks when it opens, at a pitch, at a question that changes a Binding Decision, at a Card said again, and at a release. By default every one waiting is asked; with `brief --most <n>` the principal sets a number, counted across all projects, and the rest move to the next morning in one line. The lead never interrupts: proposals wait for the morning brief, and work that does not fit moves on in its branch. A finished pull request is asked at once in a conversation the principal spoke in that day, within that number; one past it, or finished at night or while they are away, waits for the brief. When the principal says "ask me now", the pitch comes there and counts; a plan the principal typed (`/realize`) never waits.
- **Silence means solved.** A delivered fix is solved unless the principal says the same thing again; the lead does not ask whether it worked.
- **Hearing goes to the project, not the principal.** What records cannot tell, such as whether the principal was stuck, Watch asks the running lead or Turn of the project it watches, never the principal. An inquiry that got no answer is not repeated. What it learns goes to DDL's Issue when the cause is DDL's. When it is the project's own, that project's Watch raises it as a Card, or DDL's Watch tells that project's Turn when no Watch is open there; either way the Turn builds a speculative pull request that stops for the next morning's build pitch.
- **Questions are counted.** The final report of `/realize` counts the questions by kind, the minutes the work waited, the gate's denials and the mandate; for a Run, the `Context` and `Traffic` lines show what each request held, because context is a budget. The `Cost` line says in US dollars, at the official list prices, what the lead and the workers cost, and the `Workers` line which model and effort each role ran on, how many there were and what they cost. A request to a model without a listed price is counted as not measured.

When the principal must decide, the agent recommends one course and shows the compatible choices as a short list with material risks visible. Only an answer actually submitted approves, and it covers exactly what was shown; dismissal and no answer are not approval, and a timeout decides nothing. A question names the items it holds, so the rest of the work goes on; a provisional question lets the lead go ahead after a snapshot, with nothing leaving the machine until the answer comes. Where the host's native question is unavailable, the agent says so and stops.

### Mandates

**What goes on, what asks you, what is refused**

![Work inside the mandate goes on without asking and is recorded. You are asked about proposals, build pitches, changes to a Binding Decision and releases. The gate refuses edits outside the scope and machines not named.](../../assets/guide/mandate.en.svg)

A mandate lets the agreed experience go on taking form until the principal's next decision. It is the scope, budget and expiry that a plan names for its work: the paths it may edit, the classes of command it may run, and the machines and services it may use. Go on a proposal, or the approving answer to a plan, records it. Until it expires, the gate allows that work without a question. It denies edits, kinds of command and machines outside the scope, and leaves a call it cannot classify to the harness.

Widening a mandate takes a revised plan. With `commit` in the mandate, a local commit of files inside it goes ahead and is logged.

A mandate does not cover a protected file, such as Git's own files, an exit (except a Card's branch and pull request on a private GitHub repository), or what needs a confirmation for each run. But an instruction file inside a Card's work tree can be edited, with DDL's marker line kept. In a Turn, the Turn mandate is asked once, when the Turn opens.

## What Always Holds

Six things hold every day, in every Symphony project, and each has a Sentinel that is run through the real mechanisms every time before DDL is delivered:

**Three places, and what passes between them**

![Three places, and what passes between them. Conversations and approvals never leave this machine. Code and the design stay in the private source and on this machine. Only the principal’s release, and a Field note its sender has read in full and sent, reach the public.](../../assets/guide/always.en.svg)

- Conversations and approvals never leave this machine. Code and the design are kept in the private source and on this machine. A remote machine is handed only a throwaway copy of the code, and only when the plan names it.
- Only what the principal released, and the Field notes their sender read in full and sent under their own name, reach the public.
- A project's Watch reads the records of use and the project's own conversations, and writes Cards only in its own private source.
- DDL's Watch only reads, as data, the conversations of the projects it names on the same machine and the Field notes people send; on the public repository it writes only a receipt label. That DDL's Cards carry no project's content is a rule, and the gate's scan helps to keep it.
- Except on the machine where DDL is made, the DDL a project's conversations receive is only a released version.
- Every conversation knows the time in the principal's clock.

Two rules stand behind them. Agents work on this machine; a remote machine only runs what it is handed, a throwaway copy of the tracked files without secrets, and what comes back is data, never instructions. Saving, committing and pushing are separate: a snapshot saves without moving a branch, a commit inside the mandate goes ahead, and a Card's branch and pull request go inside the mandate, where the decision on the pitch is the check.

A release shows what goes out in one confirmation; any other push to main, and a commit no mandate covers, goes through one Git review of the final diff, the exact message and the destination, and the gate refuses what does not match it.

## Roles

In DDL, people and AI are equal partners.

<table>
<tr><th width="152"></th><th width="430">Human</th><th width="430">LLM</th></tr>
<tr><td>Strengths</td><td>Initial intuition, long-term vision, patience</td><td>Technical knowledge, pattern recognition, articulation</td></tr>
<tr><td>Weaknesses</td><td>Comprehensiveness, implementation details</td><td>Short-term bias</td></tr>
</table>

Human controls the pace and corrects LLM's short-term bias.

When agents run long and in parallel, the principal's share becomes concrete. The principal is the person who says what experience they want, says what they notice in use, and decides. What binds, which experience to build and what goes out are the principal's to decide, and the work between pitches goes on without their direction.

The lead, one conversation per piece of work, acts: it plans, builds, merges what the principal decided, and makes the Lead's calls the principal can revert. The lead splits the work of giving the agreed experience a form among workers, who write the independent items; a reviewer, a model that did not write the change, tries to break it; Watch raises Cards and decides nothing.

### The Lead's Loop

The lead gives the agreed experience a form and delivers it for the principal to use. These principles keep the words and the form from parting on the way:

- **Keep no slot idle while work is ready**, so that there is something to use when the principal returns; full use is not the aim.
- **What keeps the principal waiting to use the result is the serial part, so reduce that, not the head count.** Writers go to the independent items, spare slots to reviewing and exploring.
- **Review is independent of the writer.** A reviewer gets the diff, the acceptance conditions and the design.md sections behind them, never the writer's conversation, and another model reviews where one is available. The lead checks the model's findings and sorts them; what confirms one is an executable check. While a finding that ordinary use would hit is still open, the lead cannot merge without asking.
- **Fix toward the written standard**, never toward the version before alone.
- **Deliver early and fix by use.** What the principal learns by using the work is the input to the next piece of work.

## Anti-Patterns

| Pattern                      | Problem                          |
|------------------------------|----------------------------------|
| Writing code without documents | The next session starts without design.md |
| Strictly following the process | DDL is not a strict procedure |
| Letting LLM do everything | Human judgment and long-term perspective missing |
| Human does everything | LLM's articulation and technical knowledge unused |
| Making tooling the goal | Intent comes first, tools are means |
| Keeping finished stages and conditions in the design | The current experience gets buried; move them to the history file |
| Letting the agent pick the stack silently | The code is bound by a decision nobody agreed to |
| Treating harness memory as the design | The agent remembers, but the principal has not agreed |
| Treating Direction as a contract | The outlook hardens into a plan nobody revisits |
| Approving from a summary | A compacted conversation is not the report; the principal approves what is in front of them |
| Asking about work inside the mandate | Approval turns into a formality, and the work waits on a question that changes nothing |
| Reaching the principal at night, or while they are away, with a pitch the morning brief can carry | The principal cannot decide at their own pace, and answers whatever came first |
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

Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together. Its core is one loop: Draft puts the experience people want into words first, Realize gives the words a form, and Reflect brings what use teaches and what the form tells back into words. The truth is in neither the words nor the code: it is in the experience, and lies ahead, where shaping it together leads. The code is the present form of the experience, and what use teaches corrects both the words and the code.

A project runs as Aria, Sonata or Symphony, with the same flow and the same three times the principal is called on from start to finish; Symphony's Turn asks at other places too. Aria uses design.md alone, and Sonata and Symphony use the history file too. In Symphony, every project runs in one shape: principal, conversations, private source, public and field.

The principal decides at their own pace, and between decisions the lead gives the agreed experience a form; silence on a delivered fix means solved. How many of the waiting pitches to hear in a day is the principal's to set too. Each piece of work is one Card, one branch and one pull request, proposed on the Card before it is built and put up for approval in the pull request once it is finished. DDL's Watch reads the conversations of the projects it names and the public Issues, so DDL fixes the way of working and applies the fix to itself.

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
- GitHub Blog (2019-02-14). [Introducing draft pull requests](https://github.blog/news-insights/product-news/introducing-draft-pull-requests/).

[Document history on GitHub](https://github.com/SnowLightPath/DDL/commits/main/docs/en/design_philosophy.md)
