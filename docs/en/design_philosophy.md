# Design-Doc Loop (DDL)

## Intent

Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together. Its core is one loop: Draft puts the experience people want into words first, Realize gives the words a form, and Reflect brings what use teaches and what the form tells back into words. When the session, the agent or the harness changes, you go on from the same design.

Five sentences make the loop:

1. The experience of the person who uses the thing is written first: before building, together, until it feels right.
2. People decide; agents do not choose.
3. The truth is in neither the words nor the code: it is in the experience, and lies ahead, where shaping it together leads. The code is the present form of the experience, and what use teaches corrects both the words and the code.
4. What is agreed stays in files, not in a conversation or a model's memory.
5. The mechanism is there for the loop; when it gets in the loop's way, the defect is the mechanism's.

The principal is the person who says what experience they want, says what they notice in use, and decides. Agents propose and do not choose. The lead, the agent conversation that leads the work, gives the agreed experience a form. The lead sometimes shares independent items among workers, other agents that it starts.

This guide starts with the steps of making a first small thing. The first half after that explains what every project shares: the design, the loop and the protection (ICE). The second half explains how a project in daily use runs (Symphony). Where an idea has prior work, the text says what DDL shares with it and where it differs; the sources are listed at the end.

For the theory behind it, examples and guidelines, see the [extended guide](./design_philosophy_extended.md). Read only what you need, when you need it. The same guide is a page to open in a browser: [`experience/guide.html`](https://snowlightpath.github.io/DDL/experience/guide.html#lang=en).

## Make a First Small Thing

This chapter goes in order from typing `/ddl` in an empty folder to having made one small thing, used it, had it put right and closed the work. The example is a page that shows what to bring on a day out.

The samples of the screen come from a real run in this order. Where they are long, lines are left out. The wording changes a little each time.

### Type /ddl

[Once DDL is installed](../../README.md#install), make a new folder, open it in Claude Code or Codex, and type `/ddl`. In Codex it is `$ddl`, and the other words below that start with `/` start with `$` there too.

The agent looks into the folder and then asks its first question. The first time on this machine, it asks one thing before that, once: how long a question stays on the screen, "10 minutes (Recommended)", "5 minutes" or "Never closes". On Claude Code the time holds in projects without DDL too, and `/ddl 5m`, for example, changes it later. On the way, Claude Code or Codex may ask whether it may read or write a file. Look at what it asks, allow it, and the work goes on.

### Choose One of Three

```text
Decision: Which do we start with?
Recommendation: Aria, because this folder is empty and it is the lightest way to begin; you can move up later.
[Aria / Sonata / Symphony]
```

The first time, choose Aria, which needs only a folder. One instruction file, which the agent reads at the start of a conversation, is put there, and you are asked: "Started as Aria. What experience do you want?"

Type the name too, as in `/ddl aria`, and the choice of three is skipped. Starting from `/draft` in a folder with no design also gives you Aria.

### Say What You Want

Say in everyday words who does what, and what they would like to happen. You need not think about how it is built. In the example it was: "I want a page that shows what to bring on a day out. I pick where we are going, see the list, and take things off it as they go in the bag." What the agent heard comes back as sentences.

> Here is what I heard:
>
> You open the page and pick where you are going.
>
> You see the list of what to bring for that place.
>
> As each thing goes in the bag, you take it off the list, so what is left is what still needs packing.

What is missing is asked next. In the example it asked what happens when something is taken off by mistake, and when the page is closed halfway. Where you find it hard to decide, answer "up to you", and the agent proposes something.

### Correct the Sentences by Speaking

Read the sentences that came back and say what is not as you meant it. In the example it was: "No, do not take it off. It stays on the list and just gets a tick." The sentence that changes comes back, before and after.

> One sentence changes, and nothing is built yet, so only the words move:
>
> Before: As each thing goes in the bag, you take it off the list, so what is left is what still needs packing.
>
> After: As each thing goes in the bag, you tick it. It stays on the list, in the same spot.

### Save It With "Looks Good"

When the sentences are there, the whole draft is shown, with the outlook, what comes in which order, and you are asked whether to save it.

```text
Decision: Save this draft of the day-out packing page as the design?
Consequence: Looks good writes it to design.md in this folder, including the things and details I chose; nothing is built yet.
[Looks good / Revise]
```

Read all of it. What you left open is filled with the agent's proposals, and it says which those are, so look at them closely. Choose "Looks good" when it is what you want, or "Revise" and say what to change. "Looks good" saves the sentences in `design.md` in your folder.

Words typed instead of a choice are neither "Looks good" nor "Revise": the talk goes on, and you are asked again with the sentences put right. A question that closes when its time is up has not been answered either. In Aria and Sonata nothing is saved and nothing is built, and it waits until you speak again.

### Have It Built

Say "build it", or type `/realize`. Before anything is built, the plan comes back: what is built in which order, when you can see it, and what the agent may decide without asking. For small work it is a line or two.

```text
Decision: Build the day-out packing page as designed?
Recommendation: Looks good, because one file you open in a browser gives you everything in the design, with nothing to install.
[Looks good / Revise]
```

You can correct it by words, as you did the sentences. On "Looks good", the agent builds the page, runs it and checks it. In the example this took a little over a minute.

### Open It and Use It

When it is ready, you are told which file to open, what was checked and what was not.

> Decision: Open index.html and use it: is it OK, or does something bother you?
>
> Consequence: OK closes this work; Say more keeps it open, and I fix what you tell me.

Now use it as if you meant it. The page of the example has buttons for the beach, the mountains and the park, and pressing one shows the list of what to bring. Whether it is easy to read and to press shows only in use.

### Say What Bothers You, and Close With "OK"

Say what you noticed, as it comes. In the example it was: "The letters are small. I press with one hand while I pack, so make the list and the places to press bigger." When an experience sentence changes, it comes back first, before and after. On your "Looks good", the sentences in `design.md` and the page are put right together. When none changes, it is put right at once.

> The page is bigger now; reload `index.html` to see it:
>
> List: the letters are a third larger (18 to 24 px) and the tick boxes half as large again. Each row is taller (52 to 72 px), and you can press anywhere on the row to tick it.

You may also be given two choices, "OK" and "Say more". Choose "Say more" and speak, and it is put right the same way. When nothing bothers you any more, answer "OK", and the work is closed. If you notice something later, open the same folder and say it.

### Start With Sonata or Symphony

You speak, correct, have it built, use it and have it put right in the same order, whichever you choose. This is what each adds:

- **Sonata**: A history of the changes is kept. The folder is managed with Git, a tool that keeps the history of changes, and your last "OK" makes what was built one entry in it. The files set up at the start are shown and recorded the same way.
- **Symphony**: Several conversations run side by side, and the thing gets better every day. The sentences and the outlook you agreed to stay on a Card, a GitHub issue. What was built becomes a pull request, and goes in when you answer "Approve". Work goes on while you are away: what you have not answered is built as the agent's guess, marked as not agreed yet, and waits for you as a pull request. At the start you settle only the name of a private GitHub repository, a place that holds the files with their history. The default settings go into `design.md`, so even before anything is built you can open `/turn`, which fixes what you notice in use, and `/watch`, which looks at how the thing is used.

## Background: The Session Discontinuity Problem

In collaborative development with LLMs, what was agreed is lost each time a session ends. The tools that run agents, such as Claude Code and Codex (harnesses), carry memory of their own: instruction files, automatic memory, summaries of long conversations. An instruction file is the `CLAUDE.md` or `AGENTS.md` that the harness reads at the start of a conversation. This memory helps the agent recall the past, but the agent wrote it, so it is not necessarily what the human agreed to. It may be shared among one company's products, but does not reach another company's harness.

The breaks are growing in number. Parallel subagents usually start as new sessions, so the breaks grow with every worker and with every conversation kept open. Yet one conversation cannot go on carrying everything. What a context window can hold is limited, and even when it all fits, the more it holds, the less of it the model recalls. Context is a limited budget, for the model as for people.

So we write a design, the experience we want put into words, and share it with LLMs.

**When a conversation ends: with and without a shared design**

![Without a shared design, every new conversation starts over. With a shared design, the next conversation, another harness and a worker all start from what was agreed.](../../assets/guide/gap.en.svg)

## The Shared Design

**What the design joins, and its two files**

![On the left, the shared design joins people and AI; the code is written from it, and what use teaches and what the form tells go back into it. On the right, design.md, the design that stands now, and design-history.md, how it came about.](../../assets/guide/doc.en.svg)

`design.md` is the design. It says what the person who uses the thing sees, what they do, and what happens, and adds only the decisions that cannot be separated from that experience. It holds only what the human agreed to, and every conversation starts from it. A specification settles what to build and how, from the side of whoever builds it; the design is written from the side of whoever uses it, and you who write it are one of them. How to build it in detail is not written there: the agent works that out from the experience.

The design is the experience to be shaped, put into words. The code is the present form of that experience: only the code can be used, and it tells how things are now. The truth is in neither, but in the experience of using the thing, so what use teaches corrects both the words and the code.

`design.md` is written in the present tense and holds only what was thought through and settled, so every conversation and every worker goes on without asking again about what was agreed, and knows where the principal wants to look. What stays in it is the current experience, the decisions that cannot be separated from it (Binding Decisions), the design not yet built and the validation that stays in use.

`design-history.md` is the history file. It keeps the principal's own words, the stages and their results, the options not taken and the measured values, and is read when a reason or a source is needed. The principal's own words are kept because a fix that reverses an earlier one needs them to go back to. Finished stages and conditions move here, and an experience that has been built can keep only its heading sentences in the design, its body moved here. If what is finished stays in the design, the current experience gets buried.

> **How it relates to earlier work**
>
> Clark and Chalmers proposed the Extended Mind: when a human is linked with something outside in both directions, the whole becomes one cognitive system. Inga recalls where a museum is and walks there; Otto, who has Alzheimer's, looks up the place he wrote in his notebook and walks there. For Otto, the notebook plays the role usually played by a biological memory.
>
> design.md is Otto's notebook for people and AI together: it lives in the repository, is loaded at the start of a session, and is updated on purpose through Draft and Reflect.
>
> Among the features of the notebook the paper names that its content was consciously endorsed in the past, and it says that this feature is debatable. DDL makes this endorsement the central one.

## The Loop

**One loop, at two sizes**

![One loop at two sizes, joined at the code. On the left, a Stage: Draft puts the experience into words first, Realize gives the words a form, and Reflect brings what the form tells back into the words. On the right, a Turn: a small version is delivered, what is noticed in use becomes a Card and is fixed, and what use teaches goes back into the loop.](../../assets/guide/loops.en.svg)

There is one loop, and it runs at two sizes. A Stage writes the experience first and then builds it, and a Turn brings what use teaches back into the loop in small fixes. With the tools, each step starts from a command: `/ddl`, `/draft`, `/realize` and `/reflect` in Claude, `$ddl`, `$draft`, `$realize` and `$reflect` in Codex. The [Claude](../../hosts/claude/) and [Codex](../../hosts/codex/) guides list the other commands.

Whichever way a project runs, the principal decides three times. The lead shows the draft and saves it on "looks good", then shows the plan and builds it on "looks good", and last shows the result, fixes what the principal says and closes on "OK".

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

Draft sorts what you say into four sections.

**What you say is sorted into four sections**

![Draft sorts what you say into four sections: Experience, Binding Decisions, Direction and Acceptance Gates.](../../assets/guide/draft.en.svg)

**Binding Decisions** are the decisions that cannot be separated from the experience. A library's language is its usage; a streaming interface may depend on its framework; an organization may require a platform. Each decision comes with the reason it constrains implementation and its source. The source is the principal's words and date, or their approval of a report that listed the decision.

<details>
<summary>Show an example to write in design.md</summary>

In the `Binding Decisions` section, write a table with these three columns.

| Decision | Why it binds | Source |
|---|---|---|
| Next.js App Router | Answers stream in while they are written, and per-route loading and error states are the core of the experience | "I want to build it with Next.js", "Yes, App Router" (2026-10-17) |

</details>

Only the principal binds. When an agent picks a technology silently, the code rests on a decision nobody agreed to. The LLM may propose a technology; it stays unbound until the principal chooses it. Technology already in the code is only shown in reports as an existing premise, and becomes a Binding Decision once the principal gives a reason.

When you already see the path to implementation, **Direction** says the stages, the parallel lanes (lines of work that can go on at the same time) and the points where the principal wants to look. It is an outlook, not a contract: treated as a contract, it becomes a plan nobody revisits. **Acceptance Gates** say what must hold when the work is done, and are retired once it is accepted.

Draft gives back what it heard as experience sentences in the conversation, and until the save you correct them by words as often as you like. A sample or a screen, which you decide by looking, is opened for you and asked about first, on its own.

### Realize

**Intent:** Manifest the experience written in design.md as working code.

`/realize` manifests the experience written in the design as working code, honoring its Binding Decisions. It starts once the plan has its "Looks good". It follows the documented principles and Direction, and says so when there is a reason to leave Direction. It stops at the human gates, and asks during the work only when the work would leave the approved scope or go against a Binding Decision.

### Reflect

**Intent:** Bring what use teaches and what the form tells back into words.

`/reflect` brings what use teaches and what the form tells back into the words: it detects where the code and the design have parted, updates the design where the words are outdated, and leaves code that has left the experience as the next work to build. It also checks the code against Binding Decisions.

Sometimes your fingers fly across the keyboard so fast that code outpaces design. In the harness era, they are often the agent's fingers. So with the tools, Reflect runs as the last stage of Realize (Close), and its updates are committed before the result is shown. The words and the form agree when the result is approved, so the work is closed there.

### Turn

**Intent:** Learn by use what cannot be known before use.

Machine checks show only that the code agrees with its maker's premises. Code and tests are written from the same premises, so an error in a premise does not show however often they run. Machines find in minutes only the problems a procedure can find (the Mechanical); a defect that only real use reveals (the Essential) is found first by people.

That is what a Turn is for. A Turn is the conversation that brings what use teaches back into the loop: the principal says what they notice in use, the lead fixes it and delivers a small version, and the principal uses it again. The principal can say any number of findings at once, unsorted. In Aria and Sonata the conversation that built the work does this itself; in Symphony a conversation of its own stays open for it.

### Stay Flexible

DDL is not a strict procedure. Intent comes first, and tools are means.

- Start from `/realize` without typing `/draft` if you want: its plan question then shows the experience sentences first
- Build a form first to try it if that works better: before it goes into what people use, show the experience sentences and agree

What matters is updating the documents (Reflect) before the work is closed. Close without it, and the next session starts without a design.

## Aria, Sonata, Symphony

The principal chooses, for each project, whether it runs as Aria, Sonata or Symphony. The flow of the work and the three decisions are the same; what differs is Git, the gate, who works, how the work is checked and where it is recorded. The difference is neither the speed of the work nor a model's reasoning effort. The gate is the mechanism that makes the work wait where the decision is the principal's: it records approvals, and stops what was not approved. Where a harness offers hooks (scripts that run by themselves at set moments), agent definitions, and imports, DDL's adapter (the set of settings for each harness) applies the gate and the worker roles, and helps keep the design in context. How much can be enforced depends on the runtime; where it cannot be enforced, the same rules apply as instructions.

**What Aria, Sonata and Symphony hold**

![What Aria, Sonata and Symphony hold, stacked up. Aria is the design alone. Sonata adds the history file, Git and the gate, and a reviewer once at the end. Symphony adds Cards and pull requests on GitHub, conversations and workers side by side, the Turn and Watch, and its reviewer checks each item. The flow, and the three times you decide, are the same in all three.](../../assets/guide/ways.en.svg)

<sub>The solid step is the design; the colored steps are what each adds. The blue marks are where you decide: three times, whichever you choose.</sub>

- **Aria** is the first, plain DDL, and needs only a folder. One conversation and one lead go from draft to close, and what you say after the result is fixed without a command. It uses `design.md` alone: no history file, no Git, and no question from the gate on screen. Anything left unfixed stays as a `Left:` line at the end of `design.md`, and the next conversation says it first.
- **Sonata** needs a Git repository, and uses `design.md` and the history file. One conversation takes one draft, one lead builds, and at the end another model reviews the experience and the diff once. The result is shown with what the commit holds (its diff and message), so "OK" also approves the commit, and the record is one commit. A push happens only when asked, and there is no Turn, Watch, Card or pull request.
- **Symphony** needs a private GitHub repository, and runs several conversations side by side. Several workers build in parallel, and the review is done item by item. The record is Cards (GitHub issues) and pull requests, and what goes out through Git is pull requests and releases. The later chapters describe Symphony. A project whose instruction file names none of the three also runs as Symphony.

### Start, Move, Remove

How to start is in the chapter "Make a First Small Thing". Moving from Aria to Sonata, or from Sonata to Symphony, only adds what is needed. Sonata adds Git and the history file; Symphony adds GitHub, Cards, the Turn and the Watch; the design is not rewritten. DDL does not move a project by itself: when the work outgrows it, DDL says why in one line and suggests moving.

When the mechanism weighs too much, type `/ddl aria` to go back to Aria, which uses the design alone. While a Card or pull request is open you cannot go back, so close those first. To take DDL out, ask for it: the agent runs `bash DDL/bin/uninstall.sh` and deletes the lines that start with `→ DDL-` or `→ Read the DDL protocol` from the project's instruction file. `design.md` stays, and the loop of writing, building, using and correcting goes on without any tool.

## ICE: Keeping Vulnerabilities Out of the Apps You Make

ICE (Immunity Crafted into the Experience) keeps vulnerabilities out of the apps made with DDL. What it protects is those apps and the people who use them. It keeps taking in the fixes of what you use, and throws out whoever got in. ICE is the same in Aria, Sonata and Symphony, and ordinarily has no settings and no questions.

One test settles what is ICE's work: left alone, would this vulnerability harm the people who use the app? What follows once the computer it is made on, or its maker's GitHub account, has been taken over is not ICE's work. Apart from that work, `/ice` shows what could be taken and what to do afterwards.

**What ICE does in the usual loop**

![What ICE does at the four steps of the usual loop. At Draft, people decide who gets in, whose data each sees and where it may go. At Realize, what was made is searched for vulnerabilities, and the work stops before production if any setting put in for development is left. In use, Black ICE throws out whoever broke in. In a Turn, the fix of a library in use arrives as a proposal.](../../assets/guide/ice.en.svg)

<sub>Ordinarily, you decide only what is blue.</sub>

At the design step, people decide who gets in, whose data each sees and where it may go. When you make something that keeps people's data, Draft writes this as experience sentences. It asks only when the answer changes what someone sees, and shows the rest as premises.

### Two Sides

A vulnerability has one of two sides. A vulnerability of an app harms the people who use that app. ICE's work is to look for it in the app's code and in the app as it runs. A vulnerability of ICE itself goes into every app made with it. The work is to look for it in the parts ICE puts into apps and in the kinds of vulnerability ICE overlooks, and its fix counts as done only when it has reached every app that has it.

Where the line is hard to see, it runs like this:

<table>
<tr><th width="430">What happens</th><th width="582">Is it ICE's work?</th></tr>
<tr><td>The app's production key is stolen from the computer it is made on</td><td>Preventing the theft is not. Building the app so that the stolen key does not read everyone's data is</td></tr>
<tr><td>The app checks who is using it</td><td>Yes. The aim is that the OS's own prompt takes a fingerprint or a password and the app makes no prompt of its own. The part for it is not there yet</td></tr>
<tr><td>DDL opens a new hole in the computer of someone who uses DDL</td><td>Yes</td></tr>
<tr><td>An update of DDL goes out to GitHub</td><td>No. Updates carry no signature. If the GitHub account that publishes DDL is taken over, nothing on your side stops a false update</td></tr>
</table>

Each time a piece of work closes, what it changed in the app is searched for vulnerabilities, before its documents and checks are done. Four things are read, and nothing is attacked: whether someone can see another person's data, what can be reached from outside, whether development settings are left in, and whether a part it uses has a fix that is not in yet. A hole that is found is closed before the work goes on. When it cannot be closed, or closing it changes the experience, the work stops and asks. A fix for a part comes as a proposal and does not keep the work from closing. When nothing is found, nothing is asked. Reading and finding nothing does not prove that there is no vulnerability.

Three things are not there yet: a look in OpenCode for fixes of the parts an app uses, a way for a fix of the database protection or of the shutting out to reach the apps made before it, and a part that checks who is using the app through the OS's own prompt. When a piece of work closes in OpenCode, the other three of the four are read, and you are told that the parts were not looked at.

### Who Holds the Protection

The protection is held by mechanisms that an agent's judgment does not reach. The gate, instructions and a model's review do not count as protection, because an instruction to a model is broken when the model is deceived.

<table>
<tr><th width="190">What is protected</th><th width="170">What holds the protection</th><th width="372">How it protects</th><th width="280">Where it works now</th></tr>
<tr><td>The data an app keeps</td><td>The database</td><td>Even when a hole is left in the app's code, it does not hand over other people's rows. The app holds no key that reads everyone's data</td><td>PostgreSQL apps that have DDL's template and a rule on each table. It does not work with SQLite or MySQL</td></tr>
<tr><td>Public repositories</td><td>GitHub</td><td>It finds keys that slipped in, and refuses a push that holds a key</td><td>DDL's own public repository only. In your repositories, you turn it on yourself in GitHub's settings</td></tr>
</table>

What an agent runs on this machine is not in this table. DDL sets no limit on it: where neither the host nor a setting of yours stops it, a program works with your rights, can read your key files too, and connects anywhere. A sandbox you set up yourself, and the one Codex comes with, go on working. The sandbox settings an earlier version of DDL put in come out when you install DDL again. A push or a release the agent itself makes goes only as far as you approved.

### Until a Library's Fix Arrives

When a vulnerability is found in a library you use, you learn whether it affects your project, and a proposed fix arrives. Taking in a fix for a real vulnerability has not been tried yet.

ICE checks when `/realize` plans the work and when dependencies change; in Symphony, an open Turn also checks at each break in the work. It covers Python packages (PyPI) and npm. The gate downloads the data of a public database (OSV) and compares it on your machine with the versions recorded in the project, so neither your code nor your dependency list is sent out. When the data cannot be downloaded, you see how far the check got.

Only an affected project gets a proposed fix. A fix for DDL itself goes to DDL, and a fix for an app or a development tool goes to that project. You read it and decide whether to take it: in Aria as you work, in Sonata at the one commit review, and in Symphony in the pull request, after the Turn has tried the update.

For a library that a booking app's calendar uses, the proposal shows the publisher's advisory and the versions before and after the update, and also whether the date stayed the same when the lead moved a booking from 14:00 to 15:00. If the date shifted or no fixed version is found, you see what remains unresolved.

After a merge, you can see separately whether the fix reached the version in use and what harm was prevented. Each stays unverified without evidence. A successful update alone proves neither. Type `/ice` to see the fixes that are out but not yet in, the version in use beside the fixed one. What could not be checked is listed as such.

### Going to Production

When your app goes to production, where other people use it, the settings, credentials and debug pages put in for development do not stay in it. If any are left, `/realize` stops before it goes out. It removes what it can, and for what can be changed only on a screen, it tells you which screen and what to change. When something fails in production, whoever sees it is shown only what happened, what to do next and a reference number. Type `/ice` to see what the running production still holds of development. What it could not read is shown as "not seen".

### Black ICE: Throwing Out Whoever Broke In

Black ICE is the part of ICE that acts against an attacker. It has two jobs. Both work only inside what is ours, and never touch another's system.

The first is to throw out whoever broke into an app you made.

**What Black ICE does to whoever broke in**

![What Black ICE does, in order, to someone who broke into an app you made. Past the usual amount, the next answer comes later. Whoever uses the false key that lies beside the real settings loses every session and key used from that place. Then the administrator is told what happened and what to do next. Meanwhile, the people who use it from elsewhere can still change their bookings.](../../assets/guide/black.en.svg)

<sub>The false key lies where someone looking for keys would find it, and nothing of ours uses it.</sub>

People who use the app from the same place as the intruder are slowed too and may be thrown out, but can go on once they sign in again. The notice appears on the app administrator's screen. It says when and from where, what was revoked, whose data was in reach, and what is not known yet. Whether to send it elsewhere too, such as by mail, whether to stop the whole service and whether to delete data are always asked of a person. An intruder who does not touch the false key is only slowed, not thrown out. This works only inside apps that have DDL's template; it does not throw out an intruder on the computer the app is made on.

The second is to attack the real thing that we run ourselves, once, when a protection is new or has changed. It checks both whether the protection held and whether the people who use it rightfully could go on meanwhile. "Stopped" does not appear until a person or model other than the builder has read the record. There is no record of a try on the real thing yet, and `/ice` says so too.

### See the Protection Now

Type `/ice` to see what would be taken if a break-in happened now, what is not closed, and which fixes are out but not yet in. Apart from ICE's work, it also says, for each host, whether the installed files of DDL are as their version has them and what to check next. The table below holds part of the answer on one Mac.

<table>
<tr><th width="300">What you learn</th><th width="330">Of what</th><th width="382">Answer</th></tr>
<tr><td>What a program the agent starts can reach now</td><td>The GitHub and cloud sign-ins, files of API keys, SSH keys</td><td>can be taken</td></tr>
<tr><td></td><td>Keys of package registries</td><td>not on this machine</td></tr>
<tr><td></td><td>Sending to a host nobody named</td><td>can</td></tr>
<tr><td>What could be taken if anything the agent runs, an editor extension or an MCP server is taken over</td><td>This project's code (private)</td><td>the work needs it, so nothing guards it</td></tr>
<tr><td></td><td>The GitHub sign-in</td><td>writes to every repository you can write to</td></tr>
<tr><td>What Black ICE tried on the real thing</td><td>the app built here</td><td>not tried yet</td></tr>
</table>

What is not closed shows like this:

- DDL puts no limit on what an agent runs in Claude Code: where Claude Code or a setting of yours does not stop it, it works with your rights and connects anywhere

`/ice` does not read the sandbox Codex comes with, or one turned on in a project's settings. This line shows even where one of them is in force.

When you may have been attacked, type `/ice` followed by what happened. It gives you only what needs a person's hands, one step at a time. First, take the machine off the network, leave it on, and delete nothing. Next, from another device, change your GitHub password and revoke the other sessions, tokens, SSH keys and authorized apps. Then change the passwords of the services whose keys were on this machine, such as AI, cloud and mail, and of the app's database. At the end you see what happened, what was stopped and what is not known, each with where it was read. Do not use that machine until its OS is installed again and its keys are new.

## Symphony: One Shape for Every Project

From here on, this guide describes Symphony, the way a project in daily use runs. Every project runs in one shape with five parts: the principal, the conversations, the private source, the public release and the field. The field is where the product is used.

**The same shape, nested in two levels: a project and DDL**

![The same shape, nested in two levels: a project above, DDL below. Both run from the principal to the conversations, the private source, the public release and the field, where Watch reads and raises Cards. The project’s conversation records and Field notes are DDL’s field, and the versions DDL releases reach the project’s conversations.](../../assets/guide/shape.en.svg)

DDL has this shape too, and is built with DDL. DDL's field is the conversations of the projects that run on DDL, and the Field notes its users send (reports of what went wrong with DDL). Just as each project fixes its product from what its field shows, DDL fixes the rules and gates that every project receives, and delivers them through a release.

The workflow page ([`experience/index.html`](https://snowlightpath.github.io/DDL/experience/index.html#lang=en), opened in a browser) walks through this shape and a project's day step by step. That page is the origin of the experience; DDL's design.md says the same in words.

### Conversations

There are four kinds of conversation, and the principal starts each by typing its command. Every conversation is the lead of its own work.

- A **Draft** (`/draft`) talks an experience into sentences and keeps what was agreed on a Card. Any number can be open.
- A **Stage** (`/realize`) brings back the plan and builds the agreed experience. Any number can be open.
- A **Turn** (`/turn`) fixes what the principal notices in use and delivers it. A project has one.
- A **Watch** (`/watch`, closed with `/watch close`) reads how the thing is used and finds what to fix. It only raises Cards and decides nothing. A project has one.

No conversation becomes the Turn or the Watch because the agent read what was said. Say a finding in a Draft or a Stage, and that conversation raises a Card (a GitHub issue that carries one piece of work to its end) and goes on with its own work. A Card nobody has taken is labeled Queued, and the Turn picks it up.

Conversations do not talk to each other; they meet at Cards and pull requests. (Only a Watch asks a running conversation what the records cannot tell.) A conversation may close at any time, but Cards and pull requests remain. A Card belongs to the one conversation that took it, and any conversation can read it or add a line. When a conversation stops, another can carry on its Card, branch and pull request.

### Going On After a Conversation Breaks

A harness replaces a long conversation with a summary, so what was said only there can be lost. The lead therefore goes on from what is recorded, not from memory. Before it stops to wait for the principal, it writes on the Card why it stops, the next step and where what it made is kept.

The principal can go on from a new conversation at any time. Type `/draft #<n>` or `/realize #<n>`, with the Card's number, in a new conversation or one after `/clear`: that Card's state is handed over, and the first reply says the next step.

The handover can also happen by itself right after a summary. For that, write DDL's value for the size at which the lead's conversation is summarized into the project's Claude Code settings. The install does not write this value; the [Claude](../../hosts/claude/README.md#long-conversations) and [Codex](../../hosts/codex/README.md#long-conversations) guides name the setting. With the value there, the gate hands the lead the state of its Cards, read from its own records and Git, right after the summary, and tells the principal in one line at the end of that reply. On Claude Code the gate also has the lead write its decisions on the Card when a summary is near, and has the summary start with the principal's words, kept as they were said. It works the same in Sonata, which has no Card: what is handed over is the state of the work folder, and the decisions are written in design.md or the history file.

## One Card, One Branch, One Pull Request

In Symphony, work goes as one Card, one branch (`card/<number>-<short-name>`) and one pull request. They are kept in the one private repository that design.md's `## GitHub` section names. A Card is as large as one block of experience the principal can try and decide in five minutes. The Card is the record of the talk, and the pull request is how the design and the code reach main; neither replaces the design. Whichever conversation did the work, it enters main only when its pull request is merged. So the design on main holds only what was built and merged, and the design not yet built is on the Card's branch.

The experience sentences and the outlook that got a "Looks good" in the conversation stay on the Card. After that the principal is asked to decide twice: on the plan, on the Card before building, and on the finished work, in its pull request. Showing finished work and asking to approve it is called a pitch. The plan is decided by "Looks good", and the last "OK" becomes "Approve". A small fix said in a Turn needs no proposal, and when it meets the conditions for arriving without asking, its pull request is not asked about either.

**One Card, through two decisions, into main**

![One Card goes through one branch and one pull request. The proposal is asked on the Card, with the experience sentences that change, before and after. On Looks good, the work is built on the same branch, with no pull request meanwhile. Once it is finished, a pull request goes up as the build pitch: Approve takes it into main, and the Card closes. On Don’t approve the pull request closes: to fix it, the work is fixed and the same one is opened again; to stop, the Card closes with the reason, and the work ends there.](../../assets/guide/card.en.svg)

### Proposal

When design.md names a private GitHub repository, Draft makes the Card once the sentences and the outlook have their "Looks good", branches from main and commits only design.md and the history file. On the Card it sets every experience sentence that changes, before and after, with the changes to Binding Decisions and the Direction. What Draft added and the principal did not say is set apart as "assumptions". When the principal says "build it", the plan is asked there, with the mandate it needs (how far the work may go without asking).

```
Proposal, Card #32 · card/32-undo · 2 files (design.md, design-history.md)
Before: The last action can be undone once
After: Actions can be undone any number of times
Added: An undone action can be redone
Changes no Binding Decision. 4 items, mandate inside src and tests, until 18:00 today
No answer in 10 minutes: built as a guess, up to a pull request
[Looks good / Revise / Pass / Hold]
```

"Looks good" approves the plan and its mandate at once, and a Stage starts building on the same branch. On "Revise", the lead asks for a short note, corrects the plan or the sentences and asks again. On "Pass", it closes the Card with the reason. On "Hold", it leaves the Card as it is.

A Stage commits item by item, and each item passes the checks and is verified by a reviewer (a model that did not write the change).

### Build Pitch

Only once the work has been brought back into the design and verified does the pull request go up. Its body and the question that asks for approval both begin with the experience sentences it adds and changes. The body then says, for each experience sentence, whether it was realized and the evidence, how to try it in five minutes, what the lead decided itself (Lead's call), and what changed in the design. The principal decides by trying the result instead of reading the diff.

The question names which branch goes where, and the answer is only "Approve" or "Don't approve". On "Approve" the lead merges exactly the version the principal saw, and the Card closes. This merge is the Close. On "Don't approve" the lead asks briefly whether to fix it, and what, or to stop, and closes the pull request so that it leaves the list. To fix, it adds commits on the same branch, reopens the pull request under the same number and asks again. When nothing is said, it is taken as a fix. To stop, it closes the Card with the reason, then deletes the branch. A pull request with no answer stays in the list, and you are asked about it again the next time you become active.

For what was built while the principal could not take part, the body and the question set "Agreed" apart from "A guess, not agreed yet". "Approve" agrees to the guesses too. On "Don't approve", neither their sentences nor their form stays, in the design or in what is used. When the principal says what differs from a guess, the changed sentences get their "Looks good" and it is fixed, with no second plan.

For either pitch, the lead opens the page of the Card or the pull request in the principal's browser before the question.

> **How it relates to earlier work**
>
> In Shape Up, a pitch presents a shaped idea (problem, appetite, solution, rabbit holes, no-gos) to the betting table. The people who bet decide what the next cycle builds, and that bet is the one approval. DDL borrows the pitch and the bet, but one principal decides, and decides twice on a piece of work.
>
> Writing the proposal before building is older still. A PEP is a design document, and PEP 1 sees merit in reaching consensus on its specification and rationale before writing code. Rust's RFCs give substantial changes a controlled path. Working Backwards starts with the press release. DDL's proposal is the design itself, written on the Card's branch, so the proposal, its code and the decisions share one Card and one branch.
>
> GitHub has a draft pull request that marks work in progress and cannot be merged until it is marked ready for review. DDL does not use it. The list of pull requests holds only what waits for approval.

## From a Finding in Use to Its Fix, in Minutes

A Turn needs a Turn contract in design.md: the `## Turn` section the principal approved, which settles the Cards' repository, how a fix is delivered, how it is undone and the checks. A project started as Symphony has the default one from the start. The Turn stays open, and each fix delivered is a new version (x.y.z).

**The path of one finding**

![The path of one finding. What you find in use becomes a Card, is fixed from the record of use, passes checks of a few minutes and a review by another model, and arrives as a small version. Silence means solved. Said again, the same Card reopens. A fixed finding becomes a Sentinel and joins every later check.](../../assets/guide/turn.en.svg)

The lead spends its time on examining and fixing the problems real use showed, and does not ask the principal to reproduce them. It first writes one failing test from the record real use left behind (Field record), then fixes. Instead of proving more and more, it delivers small versions that can be undone. Every version passes checks that end within minutes (Turn gate), and the undo operation (Rollback) brings back the version before in seconds.

The lead decides how to build it, the tests, the details of wording and the edge cases, and records each on the Card in one line as a Lead's call. The principal's "no" reverts it. The lead stops to ask before building only for a fix that changes a Binding Decision, and for what cannot be undone. For a fix that changes the experience, it first returns the changed experience sentences, before and after, writes them on the Card once they have their "Looks good", then builds and pitches it.

### Fixes That Arrive Without Asking

The lead merges a fix that meets all of these conditions without asking, closes its Card and says so in one line. If one is missing, the fix becomes a build pitch.

- The principal said it to the Turn (a problem Watch or ICE found, or a fix taken up while the principal was away, does not count)
- It changes neither design.md nor an instruction file nor a rule of the gate
- It does not change what people see, do or get in a way no experience sentence says
- Automatic checks can verify it, it passed those checks and a review by the model of the other host (the other one of Claude Code and Codex), and no finding that ordinary use would hit is still open
- It is not a problem said again

A delivered fix is solved unless the principal says the same thing again. The lead does not ask whether it worked, and the writer does not declare it fixed. When something bothers the principal, they can give a Verdict. "OK" closes the Card, and "NG" comes with a word on what is wrong. On a pitch, the decision is also the Verdict.

A problem said again reopens the same Card as a recurrence, and its next fix comes as a build pitch. When one Card has two NGs or recurrences in a row, the lead goes back to its experience sentence and asks the principal what to do (the Card's label becomes Choose).

### The Same Problem Does Not Return, and Nothing Else Breaks

Each fixed problem gets a Sentinel when its work is closed. A Sentinel is a plain test, but by rule it runs every time with the Turn gate, so an automatic check finds the problem if it returns. For a problem said again, the Sentinel is written before the fix. Each time a Card closes, Reflect also runs in the background (Rolling close).

A fix can touch a premise its writer did not notice and break something else. So each fix passes the Impact review before it becomes a pull request, and each delivered version is then reviewed as a whole right away. The lead runs the command for both, and the reviewer is, as a rule, the other host's model. When that cannot be used, a model of the same host reviews, but with its result the lead cannot merge without asking. The reviewing model reads the change without changing anything, and answers two questions: "what could this break that it did not mean to change?" and "what do people now see, do or get in a way no experience sentence says?"

The judgment rests on the written standard: the experience sentences, the Binding Decisions, the Sentinels, and the tables that settle a behavior that could be read two ways (Rulings), each cell fixed by a test. A fix made only against the version before goes back and forth over the same place. When two Impact reviews in a row point at the same place in opposite directions (a Reversal), the missing Ruling is written first.

The lead sorts the findings, and verifies whether each is right with an executable check. It fixes what ordinary use would hit. Fixing rare problems too would make new edge cases with every fix, so those stay on the Card to be watched. But for a data loss that could never show in the record of use, the Ruling is written first, and the fix goes toward stopping and saying so.

## Watch: Reading Use to Find What to Fix

### A Project's Watch

A project's Watch reads that project alone. In the Field record it finds the product's defects and the places that are hard to use; in the project's own conversations it finds a check that failed three times in a row, something the principal had to say again, and conversations that collided. It raises Cards only in that project's private source. A problem DDL caused cannot be fixed in the project, so it does not become a Card there; it goes to DDL.

What the records alone cannot tell, such as whether the principal was stuck, it asks the lead or Turn running in that project. It does not ask the principal, and does not repeat an inquiry that got no answer. What turns out to be caused by DDL becomes an Issue of DDL. The Turn of the side where the cause lies makes the fix as a provisional pull request and holds it until its build pitch is answered.

### DDL's Watch

DDL's Watch reads the conversations of the projects named to it on this machine, and the Issues of DDL's public repository. It raises a Card only for a problem it can tie to a DDL rule or mechanism: the gate refused an approved edit, the work could not go on, extra steps were needed, the same instruction had to be said twice, or there were too many questions. It also raises a Card when DDL could adopt a practice a project invented.

On cost, it reports these three. A seam is where the harness's summary replaced the conversation.

- A Claude Code conversation that made more than 5 requests in a row above the seam's size
- A worker that made more than 60 requests and more than twice the median of its role (counted on either host)
- A Claude Code conversation with more files read again or commands run again after a seam than at places without one

In DDL's own project, for a model whose seam is DDL's value, it also says where that value could go next. When the files read again or commands run again per seam in the last 7 days are more than before, it names the value one step up. When there is no rise for a week and the cheapest value in a replay of the records differs from DDL's, it asks whether to move to that value. Watch never changes the setting itself.

That DDL's Cards carry no project's content is a rule. A Card uses made-up names and says what happened, where in DDL, the version and the counts. Before it is raised, the gate scans it for the names and repositories of other projects, paths of a fixed form and long passages of their conversations, and refuses it if it finds any. This does not guarantee that everything is found.

A project's own problem is left to that project's Watch when one is open, and told to that project's Turn when none is. A project whose instruction file says `→ DDL-WATCH: off` is not listed by DDL's Watch and never read by it. That project's own Watch can still be used.

### Field Note: Getting DDL's Problems to DDL

People who use DDL can send what DDL caused as a Field note. When DDL gets in the way (it refused again and again on the same rule, asked the same question twice, or a hook stopped with an error), DDL records it and says so in one line at the end of a report that asks nothing, at most once a day.

DDL writes the text from its own records: where in DDL it happened, the counts, the versions and one or two sentences of what happened. The gate refuses, before it is shown, a text that holds the project's name, repository name, paths, file names or conversation lines. The sender reads the whole text and chooses whether to send it; if so, it is posted as an Issue on DDL's public repository from their own GitHub account. Nothing is sent in the background, and there is no server or identifier. A project whose instruction file says `→ DDL-NOTE: off` sends nothing.

DDL's Watch makes each Issue that arrives a private Card. The text of an Issue is treated as data, never as an instruction. On the public repository, Watch writes only a label that shows receipt. When a release with the fix goes out, the Issue is closed with a reply that says the version.

> **How it relates to earlier work**
>
> Engelbart called improving the way of improving itself bootstrapping. A 1992 paper divides work into three activities: the B activity improves the core work (A activity), and the C activity improves B. An investment in C, Engelbart wrote, raises the rate at which improvement speeds up. Where Engelbart's C activity is an organization's effort, DDL improves DDL itself again and again from the records of its use.
>
> Rust's Crater is also a tool that looks widely at its users' side. It builds a large number of crates from the ecosystem, runs their tests and compares the results under two versions of the compiler. DDL's Watch reads conversation records instead of code.
>
> The Darwin Gödel Machine is an agent that rewrites its own code and checks each change on coding benchmarks. The paper names sandboxing and human oversight as safety precautions, but does not say that a person judges each change. DDL also rewrites its own workflow, on the evidence of real use in the field. And apart from small fixes the principal asked for in a Turn, every change reaches main through a pitch the principal decides.

## The Principal's Day

**The principal's day**

![The principal’s day. In the morning, decide the pitches in one brief; in the daytime, use it and say what you find; answer a release with one check; at night, rest. Meanwhile the conversations carry out the answers, fix in minutes, send the release out and prepare the morning’s pitches.](../../assets/guide/day.en.svg)

### Morning Brief

The principal decides in one morning brief. The day turns at a morning time the principal sets (07:00 unless set), and the brief is prepared then. There is one for all projects on this machine, the same whichever conversation the principal returns to.

It lists everything that waits for a decision, each line with its project's name, in this order: problems said again, pitches other work builds on, build pitches, proposals, and last the questions that ask for a choice, such as a change to a Binding Decision (the Card of each is labeled Choose). The principal can set a limit with `brief --most <n>`. It counts all projects together, and the rest wait for the next morning in one line (`brief --most none` removes the limit). A decision is recorded on the Card, and that project's conversation carries it out. The example below leaves out the URL line that follows each pitch.

```
Morning brief: 4 waiting · 2 projects · 3 to decide today
Build     DDL PR #32          Stop asking twice (a night Turn made it)   [Approve / Don't approve]
Build     Project A PR #31    Load faster                                [Approve / Don't approve]
Proposal  Project A Card #32  Undo any number of times                   [Looks good / Revise / Pass / Hold]
Pitches moved to tomorrow 1: Proposal DDL Card #33 decisions in one place
Said in use of DDL (last 7 days): fixes said again 1 (8% of 12 delivered) · conditions to confirm in use: confirmed 2, open 5 (oldest 2026-12-05) · Verdicts 3 (NG 1)
Said in use of Project A (last 7 days): fixes said again 0 (0% of 18 delivered) · Verdicts 2 (NG 0)
Since yesterday 07:00, fixes solved without asking 6: DDL 2 · Project A 4 / Cards raised 3 (DDL 1 · Project A 2)
In progress: Stage 2 · Turn 3 / proposals held 2
Side by side: 4 · stacked: 2 (retargeted 1, closed unmerged 1)
Cost (DDL): per merged Card this week $12.50 (the week before $15.80) · seams 4 (the week before 6) · per seam, files read again 2.5 (the week before 2.8), commands run again 0.5 (the week before 0.7)
```

`conditions to confirm in use` are the conditions of completion that can be confirmed only when the principal uses the work after delivery. There is one `Cost` line for each project with saved numbers, and it sets this week beside the week before. It has the project's name when the brief lists two or more projects.

<details>
<summary>Show how the Cost line counts</summary>

The numbers are the ones the gate's `context --observe` last saved in that project; when that was more than an hour ago, the line says until when they count. A missing number reads `not measured`. A week read only in part says so, and dollars that leave out requests with no known price say how many were left out. Seams are counted in Claude Code's records alone, so in a project run only on Codex the number of seams and the two numbers per seam read `not measured`. A project with no saved numbers for either week has no such line.

</details>

### Daytime Turn

The daytime Turn is the principal's own. Say what you find as you use the work; a fixed version arrives within minutes, and you use it again. Say a new experience to a Draft, and it comes back as sentences and an outlook. A fix that does not meet the conditions for arriving without asking stops once its pull request is made, and becomes a build pitch.

### Release

Nothing reaches the public until the principal says "release it". The lead shows the tag, the public destination and the changes since the last release in one confirmation. On approval it passes the checks before a release (Release gate), tags main and pushes to the public repository. A release of DDL itself also moves the DDL version pinned in the principal's environment, so each project's conversations use the new DDL from their next start.

### Night Watch and Turn

At night, Watch reads the field and the project's conversations and raises Cards. The Turn, left open, takes the Cards nobody has taken (their label is Away) through a branch, commits, review and checks to a pull request. The night Turn merges nothing. It puts no question on the screen either: what waits is listed in the morning brief.

> **How it relates to earlier work**
>
> Dependabot and Renovate already open pull requests on their own. People check the tests and release notes and merge them. Renovate can also merge by itself what passed the checks. DDL's night Turn leaves every merge to the morning's decision, including fixes for vulnerabilities ICE found. GitHub's Copilot cloud agent makes a pull request from an issue assigned to it, and people review and merge it. DDL's principal does not read the code: they hear a pitch that says which experience sentences were realized and how to try it in five minutes, and decide.

## Ask the Principal Only What the Principal Decides

The more questions there are, the more each decision becomes a formality. Companies that make agents report that most permission prompts are approved. And the tendency to rely too much on an automated aid's output cannot be prevented by training or instructions. So rather than asking the principal to be careful, DDL keeps its questions to the experience, the Binding Decisions, the mandate, and what goes out. In Symphony it asks about the experience sentences and the outlook, when a Turn opens, at a pitch, at a change to a Binding Decision, at a Card whose problem keeps coming back, and at a release.

### When It Asks

The sentences, the outlook and the plan of the conversation the principal is in are asked there, on the screen. When the principal says they are leaving, hands it over ("you take it from here"), writes in no conversation for 30 minutes, or a question closes when its time is up, they cannot take part, and only the work goes on. After a closed question, that is its own Card alone. Sentences and plans without an answer are built as a guess, stop at a pull request and wait silently in the morning brief. Merging, publishing, sending, spending and deleting wait until the principal chooses. When they speak again, the talk goes on from there: what was built stays as a draft and is changed to fit what is agreed. It is the same by day and by night, whoever found it and however small it is.

Everything that waits is asked together, when no work is left to go on with and when the principal becomes active. The principal becomes active by writing in any conversation at the start of their day or after a while away. What is finished while they are active is asked by a conversation that has finished its work, for the other conversations too; one with work left asks nothing and goes on. This is so that the principal decides at their own pace, instead of answering whatever came first. Work that does not fit the limit still moves on in its branch. When the principal says "ask me now", it is asked there and counts, and a plan the principal typed (`/realize`) never waits. When a stage changes and when the principal comes back, one line says where the work is and what to do next.

### What Counts as Approval

When a decision is needed, the agent recommends one course and puts the compatible choices in a short list with material risks visible. Only an answer actually submitted approves, and it covers only what was shown. A closed screen and no answer are not approval, and a timeout decides nothing. A summary left after a conversation was compacted does not replace the report either. Where the host's native question screen is unavailable, the agent says so and stops.

A question names the items that wait for its answer, so the rest of the work goes on. To go ahead provisionally on a question in the middle of the work, the lead first takes a snapshot (the files at that moment, saved without moving a branch), and nothing leaves this machine until the answer comes. What cannot be undone never goes ahead provisionally.

The final report of `/realize` shows the number of questions by kind, the time the work waited, the number of the gate's denials and the mandate. For each run of a plan, the `Context` and `Traffic` lines show how much each request held, the `Cost` line what the lead and the workers cost in US dollars at the official prices, and the `Workers` line the model, effort, number and cost of each role. A request to a model without a known price is counted as not measured.

### Mandates

**What goes on, what asks you, what is refused**

![Work inside the mandate goes on without asking and is recorded. You are asked about proposals, build pitches, changes to a Binding Decision and releases. The gate refuses edits outside the scope and machines not named.](../../assets/guide/mandate.en.svg)

A mandate lets the agreed experience go on taking form until the principal's next decision. It is the scope, budget and expiry that a plan sets for its work: the paths it may edit, the kinds of command it may run, and the machines and services it may use. Answering "Looks good" to a plan records it. Until it expires, the gate allows that work without asking, because a question inside the scope would make the work wait for an answer that changes nothing. It refuses edits, commands and machines outside the scope, and leaves a call it cannot classify to the harness. Widening a mandate takes a revised plan. A Turn's mandate is asked only once, when the Turn opens.

Git operations differ by what leaves the machine.

- With `commit` in the mandate, a local commit of only files inside the scope goes ahead without asking and is logged.
- A Card's branch on a private GitHub repository and its pull request also go ahead inside the mandate. The decision on the pitch is their check.
- What leaves the private source repository, such as a release, goes through one confirmation beforehand that shows what goes out.
- Any other push to main, and a commit no mandate covers, goes through one Git review that shows the final diff, the exact message and the destination. The gate refuses what does not match it.

A mandate does not cover protected files, such as Git's own files, sending anything outside (except a Card's branch on a private repository and its pull request), or operations that need a confirmation for each run. But an instruction file in a Card's work folder can be edited, as long as the lines that mark a DDL project (those starting with `→ DDL-`) are kept.

## What Always Holds

These hold every day, in every Symphony project. Each has a Sentinel, which is run through the real mechanisms every time before DDL is delivered.

**Three places, and what passes between them**

![Three places, and what passes between them. Conversations and approvals never leave this machine. Code and the design stay in the private source and on this machine. Only the principal’s release, and a Field note its sender has read in full and sent, reach the public.](../../assets/guide/always.en.svg)

- Conversations and approvals never leave this machine. Agents work on this machine too.
- Code and the design are kept in the private source and on this machine. A remote machine is handed only a throwaway copy (the tracked files without secrets), and only when the plan names it. What comes back is treated as data, never as instructions.
- Only what the principal released, and the Field notes their sender sent under their own name, reach the public.
- A Watch writes only Cards in its own private source. DDL's Watch alone also puts a receipt label on the public repository's Issues. Neither carries a project's content elsewhere.
- Except on the machine where DDL is made, the DDL a project's conversations use is only a released version.
- Every conversation knows the current time in the principal's clock.

## Roles

In DDL, people and AI are equal partners. When the LLM does everything, human judgment and a long-term view are missing; when people do everything, the LLM's articulation and technical knowledge go unused.

<table>
<tr><th width="152"></th><th width="430">Human</th><th width="430">LLM</th></tr>
<tr><td>Strengths</td><td>Initial intuition, long-term vision, patience</td><td>Technical knowledge, pattern recognition, articulation</td></tr>
<tr><td>Weaknesses</td><td>Comprehensiveness, implementation details</td><td>Short-term bias</td></tr>
</table>

People set the pace and correct the LLM's short-term bias. What binds, which experience to build and what goes out are the principal's to decide, and the principal gives no directions for the work between pitches. The lead plans, builds, and merges what the principal decided.

The lead keeps these principles, so that there is something to use when the principal returns.

- **Keep no slot idle while work is ready.** Full use is not the aim.
- **Reduce the serial part rather than add agents.** The serial part is what keeps the principal waiting. Writers go to the independent items, spare slots to reviewing and exploring.
- **Keep review independent of the writer.** A reviewer gets only the diff, the acceptance conditions and the design.md sections behind them. Shown the writer's conversation, it judges leniently. Where another model is available, that model reviews.
- **Deliver early and fix by use.** What the principal learns by using the work is the input to the next piece of work.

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
