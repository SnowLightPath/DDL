# Design-Doc Loop: Detailed guide

Design-Doc Loop (DDL) is a way for people and AI to shape a better experience together. Its core is one loop: Draft puts the experience people want into words first, Realize gives the words a form, and Reflect brings what use teaches and what the form tells back into words. Each time around, the experience grows. AI coding tools now have memories of their own, but what a tool remembers is not necessarily what you agreed to. DDL keeps only the experience you agreed on in a shared design, and the next conversation starts from there. This guide says which research the thinking comes from, where it differs, how it runs as mechanisms, and how to use it in a project.

![A map with six streams as rows and the decades from the 1960s to 2026 as columns, with the works placed on it. The streams, from the top: improving how you improve, memory outside the head, writing before building, asking the human, running side by side, handing development to AI. Improving how you improve begins with Engelbart in 1962 and running side by side with Graham in 1966, while handing development to AI gathers in the two years from 2025. The column at the right edge says what DDL takes from each stream.](../../assets/philosophy/map.en.svg)

The rows are six streams of research and the columns are the periods. The column at the right edge is what DDL takes from that stream.

The main content of §1 to §6 is on [the page on the ideas behind DDL](https://snowlightpath.github.io/DDL/experience/philosophy.html#lang=en), opened in a browser, where you follow it by pressing the figures. The detailed explanations of the state model, of design-code alignment, and of the day and the Turn are in this guide.

For everyday use, start with the [core guide](./design_philosophy.md) or the [Claude](../../hosts/claude/README.md) and [Codex](../../hosts/codex/README.md) setup guides.

**English** · [日本語](../ja/design_philosophy_extended.md)

## How to Read

Read top to bottom, this guide follows one line of thought. It first places DDL on a map of the research (§1), reads six streams one by one in the words of their sources (§2), and compares DDL with similar things GitHub ships (§3). It then follows how the ideas become rules and mechanisms (§4), how they work as one system (§5) and how strong the evidence is (§6), and ends with use, adoption, measurement, implementation and artifacts (§7 to §11). Each section also stands on its own, so you can look things up from this table:

| What you want to know | Section |
|---|---|
| Where DDL stands in the research | [§1 DDL Within Sixty Years of Research](#1-ddl-within-sixty-years-of-research) |
| Where the idea of improving how you improve comes from | [2.1 Improving How You Improve](#21-improving-how-you-improve) |
| Why the design becomes a shared memory | [2.2 Memory Outside the Head](#22-memory-outside-the-head) |
| How it differs from specs, contracts, tests, proposals and pitches | [2.3 Writing Before Building](#23-writing-before-building) |
| When to ask the human, and when not to | [2.4 Asking the Human](#24-asking-the-human) |
| How many workers to run side by side, and who checks | [2.5 Running Side by Side](#25-running-side-by-side) |
| How it differs from spec-driven development, AI-DLC and harness engineering | [2.6 Handing Development to AI](#26-handing-development-to-ai) |
| What the model loads and when | [2.6 Context Engineering](#context-engineering) |
| Which rules the harness enforces | [2.6 Instructions and Mechanisms](#instructions-and-mechanisms) |
| Where it overlaps with Spec Kit and Copilot, and where it differs | [§3 What GitHub Ships, and DDL](#3-what-github-ships-and-ddl) |
| Which rules, mechanisms and counts one idea becomes | [4.1 Eight Ideas](#41-eight-ideas) |
| The states, the system of checks, and the ways of working to avoid | [§4 From Idea to Mechanism](#4-from-idea-to-mechanism) |
| How a project's day goes | [5.4 The Day and the Turn](#54-the-day-and-the-turn) |
| How strong the evidence is | [§6 Limits of the Evidence](#6-limits-of-the-evidence) |
| See concrete examples | [§7 Practical Examples](#7-practical-examples) |
| Decide whether to adopt DDL | [§8 Adoption Criteria](#8-adoption-criteria) |
| Measure its effect | [§9 Metrics](#9-metrics) |
| Choose how to implement it | [§10 Implementation Options](#10-implementation-options) |
| Know the artifacts and how long they live | [§11 Artifacts and Lifecycle](#11-artifacts-and-lifecycle) |

A quotation gives the original words and then their source. The quotations and the numbers were checked against the originals on 23 December 2026, and where an original could not be read, the text says so. The works are listed under "Works of this stream" at the end of each part of §2, with what each says, what DDL takes from it, the kind of evidence and the date it was checked.

## §1 DDL Within Sixty Years of Research

Most of DDL's parts are older than DDL. The idea of keeping memory outside the head comes from theories of cognition, the habit of writing before building from software methods, the ways of asking fewer questions from research on people and automation, and the way of running work side by side from the theory of computing. In the two years from 2025, several methods for handing development to AI appeared. And the idea of improving the very way you improve goes back to Engelbart in 1962.

DDL stands where these six streams meet, and takes one thing from each.

There are three ways to start DDL. Aria is the design alone, without Git and without the gate. Sonata has the history and the gate, and its record is one commit. Cards, pull requests, pitches, the Turn and Watch belong to Symphony. Unless it says otherwise, what this guide says about mechanisms is about Symphony.

### 1.1 The Map of the Research

The map at the top places the works by stream and period. What each work says and where DDL differs are in the sections the next table links to.

| Stream | Research it covers | What DDL takes | Section |
|---|---|---|---|
| Improving how you improve | bootstrapping, self-improvement | DDL is built with DDL, and fixes its own workflow from how it is used in the field | [2.1](#21-improving-how-you-improve) |
| Memory outside the head | theories of cognition | Makes the design a shared memory that the principal has endorsed | [2.2](#22-memory-outside-the-head) |
| Writing before building | explanations, contracts, tests, proposals, pitches | Writes the experience first and proposes it on a Card, and asks for approval in a pull request once it is built | [2.3](#23-writing-before-building) |
| Asking the human | expected utility, levels of automation, interruption | So that the principal is asked only what the principal decides, sets how to ask by the kind of operation, without relying on carefulness | [2.4](#24-asking-the-human) |
| Running side by side | scheduling, teams of agents | So that there is something to use when the principal returns, shrinks the serial part, keeps writers few, and keeps checking apart from the writer | [2.5](#25-running-side-by-side) |
| Handing development to AI | specs, harnesses, context | Carries past a session only what the principal agreed to | [2.6](#26-handing-development-to-ai) |

### 1.2 How It Differs from Today's Methods

From 2025 to 2026, methods that give structure to unstructured AI coding appeared from three origins: spec-driven development (SDD) from product development, AI-DLC from enterprise development, and harness engineering from the engineering of the environment around the model. Each of them leaves something behind when a session ends, but not the same thing.

**What each method carries past the end of a session, and who writes it**

![What four ways of working carry past the end of a session. Spec-driven development keeps the spec, which an agent drafts and a person reviews. AI-DLC keeps intents, stories, designs and test plans, which AI writes and a person verifies. Harness engineering keeps a progress file, a feature list and the git history, which the agent writes. DDL keeps only the design the principal agreed to.](../../assets/philosophy/sessions.en.svg)

Every method leaves something behind when a session ends. What differs is who wrote it and who approved it. The shared design keeps only what the principal agreed to, and every conversation starts from it.

A harness's memory and the design complement each other, and neither replaces the other. The agent's progress is not copied into the design, and a binding decision is not left only in the agent's memory.

[2.6](#26-handing-development-to-ai) compares in detail what the three methods keep, who writes it, and what they do with it after the build.

## §2 Six Streams

From here the streams are read one at a time. Each part quotes what the research said in the words of its source, sets beside it the form it takes in DDL and the mechanism that runs it, says where DDL differs and where the limits are, and ends with a table of the works.

### 2.1 Improving How You Improve

#### Engelbart's Bootstrapping

Douglas Engelbart is known for devising the mouse. The first prototype was built in the autumn of 1964, and the patent (X-Y position indicator for a display system) was filed in 1967 and granted in 1970. But the mouse was only one of the tools his research program produced. The subject of the program was augmenting human intellect, and its way of working was bootstrapping.

The report of 1962 defines the augmentation of intellect like this:

> By "augmenting human intellect" we mean increasing the capability of a man to approach a complex problem situation, to gain comprehension to suit his particular needs, and to derive solutions to problems.
>
> ([Engelbart, Augmenting Human Intellect: A Conceptual Framework, 1962](https://dougengelbart.org/content/view/138/))

What is augmented is not a tool but a whole system: a human who uses language, tools and methods and is trained in their use. He called this system H-LAM/T (Human using Language, Artifacts, Methodology, in which he is Trained). And he built into the research program itself the property of returning its results to its own means of work:

> the feeding back of positive research results to improve the means by which the researchers themselves can pursue their work
>
> ([Engelbart, Augmenting Human Intellect: A Conceptual Framework, 1962](https://dougengelbart.org/content/view/138/))

In 1968 his laboratory called the group with this role the "bootstrap" group. The group that did the research was also the subject of the experiment.

> This "bootstrap" group has the interesting (recursive) assignment of developing tools and techniques to make it more effective at carrying out its assignment.
>
> ([Engelbart & English, A Research Center for Augmenting Human Intellect, 1968](https://dougengelbart.org/content/view/140/))

In the 1990s he extended the idea to organizations and divided their work into three activities. A is the core work, such as developing, making and selling products. B is the work that improves A. C is the work that improves B.

> An investment that boosts the B Capability boosts the subsequent rate by which the A Capability increases. And an investment that boosts the C Capability boosts the rate at which the rate of improvement can increase.
>
> ([Engelbart, Toward High-Performance Organizations: A Strategic Role for Groupware, 1992](https://dougengelbart.org/content/view/116))

He assumed that some of the results of B and C could be used not only to raise the activity they serve but in their own activity as well. The capability for knowledge work that C produces raises A, B and C itself, so he saw this as the point of greatest leverage, and wrote that this is where the word bootstrapping was welded into his framework.

**Engelbart's three activities, and their form in DDL**

![On the left, Engelbart's three activities: A is the core work, B improves A, and C improves B; C raises B, B raises A, and part of what B and C produce is assumed to serve their own activity too. On the right, the same shape in DDL: A is a project making its product and fixing it by use, B is the project's way of working getting better, and C is DDL fixing how the way of working is fixed. Conversation records and Field notes from the field return to C, and DDL is built with DDL.](../../assets/philosophy/activities.en.svg)

The left follows the figure in the 1992 paper. The right applies it to DDL. What DDL has and Engelbart's figure does not is the line that returns from the field: DDL's C activity begins by reading the records of use.

#### Engelbart's Words and Their Form in DDL

In DDL, Engelbart's ideas take the forms below. “The mechanism that runs it” gives the mechanisms and the rules that are kept as instructions.

| Engelbart's words | Its form in DDL | The mechanism that runs it |
|---|---|---|
| The people who build it are its first users<br>"Thus the research group is also the subject group in the experiment." (1968) | DDL is built with DDL. The work of making DDL is one of the projects that run on DDL | The commands of this repository run from copies generated from its own source. A fix applies to DDL itself first, the moment it is delivered |
| The C activity should work as the first outpost<br>"The C Activity should operate as the first pilot outpost of the organization" (1991) | DDL itself uses a fix first, and the fix then reaches every project through a release | A release is one confirmation, which the principal starts by asking for it. Except on the machine where DDL is made, the DDL that a project's conversations receive is only a released version |
| Where organizations meet at the level of C, the work is on what is basic and shared<br>"The C Activity of each would be much less involved in proprietary issues, and much more in basic, generic matters." (1992) | DDL's Watch reads the conversations of the DDL projects it names on this machine (except those with the line that opts out) and the public Issues, and makes a Card only of a defect that it can tie to a rule or a mechanism of DDL. People who use DDL can send a Field note | Before DDL's Watch raises a Card, the gate scans it for the names and repositories of the other projects it watches, paths of a fixed form and long matches with their conversations, and refuses it if it finds any. This does not guarantee that all project content is found |
| Keep integrating what is learned into the knowledge products<br>"Lessons learned, as well as intelligence and dialog, must be constantly analyzed, digested, and integrated into the knowledge products throughout the life cycle of the project." (1992) | What implementation teaches returns to the design when the work is closed. A fixed finding becomes a Sentinel when its work is closed, and where findings keep pointing opposite ways a Ruling is written | Work closes through the steps of Close (reflect, ICE, docs, resonate, validate). By rule, the Sentinels are among the checks of the Turn gate and run every time, before a version is delivered |
| Let the human side and the tool side evolve together<br>"we need to give explicit attention to the co-evolution of the Tool System and the Human System." (1992) | Instructions state the rules, and mechanisms enforce the part that can be checked mechanically. The methods and the language (the protocol, the commands, DDL's terms) and the tools (the gate, the checks) are not grown apart | One build writes the text of the rules and the gate from the same source tree into the layouts of both hosts, and delivers them as one version |
| The product is a handbook on doing improvement work better, and its customers are B and C themselves<br>'dynamic electronic handbooks on "how to be better at your improvement tasks,"' (1992) | What DDL hands out is a protocol and commands. Those who receive it are the projects that run on DDL, and DDL itself | The public edition delivers the protocol, the commands and the gate together |

#### Where DDL Differs

Engelbart's C activity is the work of an organization, an effort that people gather for and keep up. DDL's is a loop that the tool itself runs over its field: Watch reads the conversation records, a Card is raised, and the fix comes back as a version. The loop does not skip human judgment, however. Apart from small fixes the principal said, every change reaches main through a pitch the principal decides.

Mechanisms that rewrite themselves take other forms too. The Darwin Gödel Machine rewrites its own code and checks each change on coding benchmarks. The paper names sandboxing and human oversight as safety precautions, but does not say that a person judges each change. What DDL rewrites is the workflow, and its evidence is real use rather than a benchmark. Rust's Crater builds a large number of crates from the ecosystem, runs their tests and compares them under two versions of the compiler, while what DDL's Watch reads is not code and tests but the records of conversations between people and AI.

The word bootstrapping does not fit every kind of self-improvement. As Engelbart's institute explains it, it holds only for a group whose products can improve the group's own work. What DDL makes is a way of shaping a better experience, and DDL itself is made and improved that way, so it meets this condition.

#### Two Ideas of DDL's Own

First, the same shape nests in two levels. Every project has a principal, conversations, a private source, a public edition and a field, and fixes its product from its own field. DDL is one of those projects, and its field is the conversations of the projects that run on DDL and the Field notes their people choose to send. Second, DDL fixes the way of working, not only the result. What a finding at the upper level changes is not the one result where it showed up but a rule or a gate that every project receives.

A fix to the way of working always takes one of the same three forms. A fixed finding becomes a Sentinel when its work is closed; if it is said again, the same Card reopens. When two Impact reviews in a row point at the same place in opposite directions, the missing standard is written as a Ruling. A rule that fails in many projects becomes a Card on DDL itself ([5.4](#54-the-day-and-the-turn)).

<details>
<summary>Works of this stream</summary>

<!-- works: boot -->

<table>
<tr><th width="263">Work</th><th width="314">What it says</th><th width="303">What DDL takes, and where it differs</th><th width="132">Kind of evidence, date checked</th></tr>
<tr><td><b>Engelbart</b> 1962<br><a href="https://dougengelbart.org/content/view/138/">Engelbart, D. C. (1962). Augmenting Human Intellect: A Conceptual Framework. SRI Summary Report AFOSR-3223.</a></td><td>Augmenting the intellect means raising a person's ability to approach a complex problem, to understand it and to derive a solution. What is augmented is a whole system: a human who uses language, artifacts and methods and is trained in their use (H-LAM/T). The results of the research go back into the means by which the researchers themselves work.</td><td>Takes the human, the design and the AI as one system. What DDL makes goes back first into the work of making DDL.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Engelbart &amp; English</b> 1968<br><a href="https://dougengelbart.org/content/view/140/">Engelbart, D. C., &amp; English, W. K. (1968). A Research Center for Augmenting Human Intellect. AFIPS Fall Joint Computer Conference.</a></td><td>Called the group that develops, for itself, the tools and techniques that make it more effective the "bootstrap" group. The group that does the research is also the subject of the experiment.</td><td>DDL is built with DDL. The commands in this repository run from copies generated from its own source.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Engelbart &amp; Engelbart</b> 1991<br><a href="http://dougengelbart.org/pubs/augment-132803-Bootstrapping.html">Engelbart, D. C., &amp; Engelbart, C. (1991). Bootstrapping Organizations Into the 21st Century: A Strategic Framework. Bootstrap Institute.</a></td><td>Raising the ability to do basic knowledge work raises the ability to work and the ability to improve at the same time. They called this bootstrapping leverage. The C activity should work as the first outpost of the organization.</td><td>DDL itself uses a fix first. Then the fix goes through a release and reaches every project.<br><b>Where DDL differs:</b> Engelbart's C activity is the work of an organization; DDL's is a loop the tool itself runs over its field.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Engelbart</b> 1992<br><a href="https://dougengelbart.org/content/view/116">Engelbart, D. C. (1992). Toward High-Performance Organizations: A Strategic Role for Groupware. GroupWare '92 Proceedings, Morgan Kaufmann.</a></td><td>Divides work into the core work (A), improving A (B) and improving B (C). An investment in B raises the rate at which the ability of A rises, and an investment in C raises the rate at which improvement speeds up. He assumes that some of the results of B and C also serve their own activities. The human side and the tool side evolve together. Where many organizations meet at the level of C, they can work on what is basic and shared rather than on what is their own.</td><td>DDL's Watch reads the conversations of the DDL projects it names on this machine (except those with the line that opts out) and the public Issues, and raises Cards that fix the workflow itself. The rules (instructions) and the mechanism (the gate) change together, in the same version. That DDL's Cards carry no project's content is a rule, and a scan by the gate helps to keep it.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Crater (Rust)</b><br><a href="https://github.com/rust-lang/crater">Crater. rust-lang/crater. The Rust project.</a></td><td>Builds a large number of crates from the Rust ecosystem, runs their tests and compares them under two versions of the compiler. A tool looks broadly at its users' side.</td><td>DDL's Watch also looks beyond a single project.<br><b>Where DDL differs:</b> It reads the records of conversations between people and AI, not code and tests. That the Cards DDL's Watch raises carry no project's content is a rule, and a scan by the gate helps to keep it.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Zhang et al.</b> 2025<br><a href="https://arxiv.org/abs/2505.22954">Zhang, Hu, Lu, Lange &amp; Clune (2025). Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents. arXiv:2505.22954.</a></td><td>Rewrites its own code, checks each change on coding benchmarks and keeps the agents it has made in an archive. The paper names sandboxing and human oversight as safety measures, but does not say that people judge each change.</td><td>DDL also rewrites itself.<br><b>Where DDL differs:</b> What it rewrites is the workflow, and its evidence is real use rather than a benchmark. Apart from small fixes the principal asked for, every change goes through a pitch the principal decides.</td><td>Preprint<br>2026-12-23</td></tr>
<tr><td><b>Dreaming, automations that learn</b> 2026<br><a href="https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-dreaming">GitHub Docs. About GitHub Copilot Dreaming.</a><br><a href="https://github.blog/changelog/2026-10-28-copilot-automations-now-learn-from-outcomes-and-self-improve">GitHub (2026). Copilot automations now learn from outcomes and self-improve. GitHub Changelog.</a></td><td>Dreaming tends memories without approval, and proposes changes to instruction and skill files as PRs. Automations learn from outcomes and propose improvements to their own prompts, and every change is applied only after a human has seen it.</td><td>Apart from small fixes the principal asked for, every change to the workflow goes through a pitch the principal decides.<br><b>Where DDL differs:</b> What it reads is the use by one person or in one repository. DDL's Watch reads the conversations of the DDL projects it names on this machine (except those with the line that opts out) and the public Issues, and turns them into Cards on DDL itself.</td><td>GitHub documentation or repository<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

### 2.2 Memory Outside the Head

When DDL calls the design a "shared memory", it borrows three theories: the philosophical argument that the mind can extend into tools outside it, the management model in which tacit knowledge and knowledge put into words convert into each other, and the cognitive science that moved the unit of cognition from the individual to a system of a team and its tools.

#### Otto's Notebook

In 1998 Clark and Chalmers proposed active externalism, the position that the environment plays an active role in driving cognitive processes. When a human is linked with something outside in both directions, they argue, the whole becomes one cognitive system.

> the human organism is linked with an external entity in a two-way interaction, creating a coupled system that can be seen as a cognitive system in its own right.
>
> ([Clark & Chalmers, The Extended Mind, 1998](https://consc.net/papers/extended.html))

At the center of the paper is a thought experiment with two people. Inga hears of an exhibition at the museum, recalls that the museum is on 53rd Street, and walks there. Otto, who has Alzheimer's disease, writes what he learns in a notebook, looks it up there and walks to the same place. The only difference between them is whether the information is in the head or in the notebook.

> For Otto, his notebook plays the role usually played by a biological memory.
>
> ([Clark & Chalmers, The Extended Mind, 1998](https://consc.net/papers/extended.html))

By the paper's account, the notebook counts as part of what Otto believes when four features are present. DDL reads these four as what the shared design has to meet.

**The four features of Otto's notebook, the design and a harness's memory**

<table>
<tr><th width="204">The feature the paper names</th><th width="202">Otto's notebook</th><th width="202">The design</th><th width="202">The mechanism that supports it in the design</th><th width="202">A harness's memory</th></tr>
<tr><td>1. Always there in his life<br>"the notebook is a constant in Otto's life"</td><td>Where it is relevant, he rarely acts without consulting it</td><td>Before work that touches a section of the design, that section is read in the original</td><td>The outline is loaded from the start of a conversation and holds the line numbers of each section</td><td>Holds. It is loaded at the start of a session</td></tr>
<tr><td>2. Directly usable without effort<br>"directly available without difficulty"</td><td>He always carries it and can look things up at once</td><td>It is in the repository, and every session, every agent and every harness reads it as the same file</td><td>The outline the gate derives is loaded at the start, on Claude Code by one line of the instruction file and on Codex by the <code>hook</code></td><td>Holds within that harness. Some of it is shared among one company's products, but another company's harness cannot see it</td></tr>
<tr><td>3. What is retrieved is endorsed automatically<br>"he automatically endorses it"</td><td>He accepts what is written there as it stands</td><td>A binding decision is followed in the implementation. Where a command's argument disagrees with a decision, the design wins</td><td>A command that finds a disagreement stops and has the principal choose</td><td>Holds for the agent</td></tr>
<tr><td>4. Consciously endorsed in the past, and there because of it<br>"consciously endorsed at some point in the past, and indeed is there as a consequence of this endorsement"</td><td>He checked it himself and wrote it himself</td><td>It holds only what the principal agreed to. A draft enters main's design only after the principal has been shown it whole and has agreed. With a private GitHub repository, the draft is kept on the Card's branch, and the experience sentences agreed on are kept on the Card</td><td>Approval is proven by what was shown and the principal's own words or choice. The AI's own text is not an approval</td><td>For the human, it usually does not hold. The agent writes it. Some products ask for approval when saving, but there remain situations where they do not</td></tr>
</table>

The paper itself says of the fourth that it is debatable as a criterion for belief. In a book of 2008, Clark names three criteria and stays undecided about the fourth, past endorsement: it seems too strong as a criterion, but without it dispositional beliefs multiply without end (from a secondary source). DDL makes this fourth feature the central one, because only the principal's endorsement turns a record written by an agent into their own. This is DDL's claim, not a conclusion of the paper.

The paper also touches on minds that extend to other people. What matters there, it says, is a high degree of trust, reliance and accessibility. DDL deals with the case beyond that, where a human and an LLM share one document, and the paper does not go that far.

#### design.md and the History File

`design.md` is the design. It says what the person who uses the thing sees, what they do, and what happens, and adds only the decisions that cannot be separated from that experience. It holds only what the human agreed to, and every conversation starts from it. It is written in the present tense and holds only what was distilled and settled, and every conversation follows it without asking again, so it is `design.md` that has the four features above. `design-history.md` is the history file: written in the past tense, it holds the principal's own words, the stages and their results, the options not taken and the measured values, and is read when a reason or a source is needed. Aria, the plain DDL that runs in one conversation without Git, uses `design.md` alone; Sonata and Symphony use both, because a fix that reverses an earlier one needs the principal's own words to go back to.

main holds only what was built. In Symphony, where a project keeps its work in a private GitHub repository, an agreed draft lives on its Card's branch, the experience sentences agreed on are kept on the Card, and the draft enters main only when the built work merges ([5.4](#54-the-day-and-the-turn)). A Card is the record of the talk and a pull request is the road by which the design and the code reach main; neither replaces the design. Every conversation reads main's design, so what a conversation follows without doubt is design that was decided and built, and neither a draft still being talked over nor a guess built without the principal is read as agreed design.

With the design between them, the human and the LLM become one cognitive system.

```
Traditional: Brain -> Thinking -> Action

DDL:  Human Brain <-> design.md <-> LLM
                  |
          One cognitive system
```

The rules on who writes each section and when it is retired are in the protocol's [Notebook operation](../../protocol/notebook.md).

#### Session Discontinuity

The problem DDL deals with when a session ends is not a model that forgets. Coding harnesses already have memory of their own: instruction files, automatic memory, compaction of long conversations. The problem is these three:

- **Not necessarily agreed to**: the principal has not necessarily agreed to what the harness remembers.
- **Does not reach**: what it remembers may be shared among one company's products, but does not reach another company's harness.
- **Finite**: the more a context holds, the worse the model recalls what is in it (Anthropic, 2025).

A design that records only what the principal agreed to, read as the same file in every session, answers all three.

Workers running in parallel have the same discontinuity. Whether a worker inherits the lead's conversation depends on the runtime and on how the worker is started, so DDL does not count on it. The lead builds each worker's prompt from the design, so five workers running in parallel need nothing beyond what their prompts say and the files their prompts name ([2.5](#25-running-side-by-side)).

#### The Knowledge Spiral

Nonaka's model describes the creation of knowledge as four conversions between tacit knowledge and knowledge put into words. As the paper of 2000 defines them, socialization turns tacit knowledge into tacit knowledge through shared experience, externalization puts tacit knowledge into words as explicit knowledge, combination turns explicit knowledge into more complex and systematic explicit knowledge, and internalization embodies explicit knowledge as tacit knowledge.

> the movement through the four modes of knowledge conversion forms a spiral, not a circle.
>
> ([Nonaka, Toyama & Konno, SECI, Ba and Leadership, 2000](https://www.sciencedirect.com/science/article/abs/pii/S0024630199001156))

**The four conversions, and one round of DDL**

![Nonaka's four conversions in two rows and two columns, with one round of DDL laid over them. Socialization is sharing a feel in dialogue, externalization is writing the experience as a draft, combination is weaving it into the design with principles and decisions, and internalization is the next session reading the design and working by it. The arrow draws a spiral that opens outward.](../../assets/philosophy/spiral.en.svg)

In each box, the upper line is the paper's definition and the lower lines are DDL's reading of it. The reading is strained in two places. Socialization assumes that people share an experience face to face, and the paper gives no ground for saying that a written dialogue with an LLM counts as that. Internalization means making knowledge one's own, and nothing shows that an LLM reading the design again counts as that. What DDL certainly does is the two on the right, upper and lower.

The model has its critics. Gourlay (2006) wrote that three of the four modes are plausible, but that none of them is supported by evidence that cannot be explained more simply. DDL does not use the model as a foundation for proof. It uses it as a frame for thinking about what to put into words and keep.

#### Distributed Cognition

In a book of 1995 Hutchins widened the unit for analyzing cognition beyond the individual. The subject was the navigation team of a warship. The team's procedure is given here from Bazerman's 1996 review of the book (a secondary source). Two people measure the bearings of landmarks, the readings travel over an intercom to a recorder, the recorder writes them in a log and reads them back, and a plotter draws the three lines of position on the chart and fixes the ship's position. The team, of up to ten people, normally repeats this every three minutes.

> I will move the boundaries of the cognitive unit of analysis out beyond the skin of the individual person and treat the navigation team as a cognitive and computational system.
>
> ([Hutchins, Cognition in the Wild, 1995](https://mitpress.mit.edu/9780262581462/cognition-in-the-wild/))

In Hutchins's model, computation is the propagation of represented state across various media inside and outside the head. The cognitive properties of the team cannot be predicted from knowing the properties of each member. Nor, Hutchins writes, does adding people or communication simply make it better.

> more communication is not always better.
>
> ([Hutchins, Cognition in the Wild, 1995](https://mitpress.mit.edu/9780262581462/cognition-in-the-wild/))

**How state travels through media: the navigation team and DDL**

![Above, the navigation team: state moves from the bearings of landmarks to the intercom, the recorder's log, the position lines on the chart and the ship's position. Below, DDL: it moves from what the principal says to the Card, the design, the worker's prompt, the code and the record of use, and from the record back to the next thing said.](../../assets/philosophy/media.en.svg)

The upper row is the procedure of the navigation team as Bazerman's 1996 review of Hutchins's book reports it (a secondary source). The lower row is how DDL is arranged: what travels to whom on which medium is decided in advance. The only thing a worker receives is the prompt the lead builds from the design.

DDL's core is one loop. This distributed structure settles in advance where the loop's words stay and what is delegated to where, so that the loop goes on when the conversation changes.

<table>
<tr><th width="334">Human</th><th width="344">Design</th><th width="334">LLM</th></tr>
<tr><td>Intuition, long-term context, values</td><td>Shared memory that remains when a session ends</td><td>Pattern recognition, exhaustive exploration, technical knowledge</td></tr>
</table>

#### How Humans and LLMs Complement Each Other

Sabbah & Li (2025) argue that human problem-finding is bound by bounded rationality, satisficing and uncertainty avoidance, and that LLMs widen the search and help to get past these bounds. DDL maps the three bounds to the places in the loop where it compensates for them.

<table>
<tr><th width="202">Human constraint</th><th width="405">What the LLM adds</th><th width="405">Where DDL compensates</th></tr>
<tr><td>Bounded rationality</td><td>Exhaustive exploration</td><td>Draft expands the options</td></tr>
<tr><td>Satisficing</td><td>Weighing other options instead of stopping at the first that will do</td><td>Realize checks against the principles</td></tr>
<tr><td>Uncertainty avoidance</td><td>Bringing the risks to light</td><td>The dialogue discusses them</td></tr>
</table>

The left column holds the constraints the paper names. The middle and right columns are DDL's reading, not results the paper found. The paper does say that LLMs complement humans and do not replace human judgment, and DDL makes this complementary relationship the shape of its loop.

#### The Research's Words and Their Form in DDL

| The research's words | Its form in DDL | The mechanism that runs it |
|---|---|---|
| What is in a notebook counts as belief when it is always there, usable at once, not doubted when retrieved, and endorsed in the past<br>Clark & Chalmers, 1998 | The design is the memory of what the principal agreed to. It and the harness's memory complement each other, and neither replaces the other | The gate derives the outline from the design, and it is loaded at the start, on Claude Code by one line of the instruction file and on Codex by the `hook`. A decision found only in automatic memory remains a proposal until the design records it |
| Put tacit knowledge into words and give it a systematic form<br>Nonaka, Toyama & Konno, 2000 | The experience is written in words first, and the agreed draft is woven into the sections of the design. The principal's words stay in the history in full | A draft enters main's design only after the principal has been shown it whole and has agreed. Weaving it in follows fixed rules for each section |
| The unit of cognition is a system of people and tools<br>Hutchins, 1995 | What is delegated to where is decided in advance. The human holds intuition, long-term context and values, the design holds the agreement, and the LLM holds exhaustive exploration and technical knowledge | A plan lays out the items, their owner files and their dependencies on one page, and the gate writes them to the ledger |
| More communication is not always better<br>Hutchins, 1995 | Workers do not talk to each other. A worker returns a handoff of a fixed shape, to the lead only. Conversations with different work do not talk to each other either; they meet at Cards and pull requests | On Claude Code the settings stop a worker from starting workers; on Codex this is kept as an instruction. The protocol fixes the shape of the handoff |
| The system of two programmers had a shared memory for old plans, and shared goals and plans<br>Flor & Hutchins, 1991 (from secondary sources) | An approved plan stays in the design as one line, and a later session, or a conversation after a summary, rebuilds the workers' prompts from it | A summary approves nothing. A conversation rebuilds the current state from the outline, the ledger, the passed marks and git |
| LLMs widen the search and offer another view, but do not replace human judgment<br>Sabbah & Li, 2025 | The LLM proposes and the principal decides. When a choice is delegated to it, the LLM shows two or three options with their trade-offs | A delegated choice does not enter the table of binding decisions until the principal chooses; it is listed under the table as undecided |

#### Where DDL Differs, and Limits

The argument for the extended mind has strong objections. Adams and Aizawa argued that it is a mistake to conclude, from the fact that a process is causally coupled to a cognitive process, that it is part of that cognitive process. Rupert argued that it is more modest to see tools as merely used by cognition. Neither paper could be read in the original, so this account rests on summaries in secondary sources. DDL does not need to take a side in the debate. What DDL borrows from the paper is the conditions under which an outside record counts as belief, and the requirement that the shared design be made to meet them.

The paper by Sabbah & Li is a conceptual paper about the stage of finding problems, not an experiment. The study by Flor & Hutchins is a case that recorded one pair of programmers; the original could not be read, and this guide relies on secondary sources.

<details>
<summary>Works of this stream</summary>

<!-- works: cog -->

<table>
<tr><th width="263">Work</th><th width="314">What it says</th><th width="303">What DDL takes, and where it differs</th><th width="132">Kind of evidence, date checked</th></tr>
<tr><td><b>Flor &amp; Hutchins</b> 1991<br>Flor, N. V., &amp; Hutchins, E. (1991). Analyzing Distributed Cognition in Software Teams. Empirical Studies of Programmers: Fourth Workshop.</td><td>Recorded on video and analyzed two professional programmers adding a feature to an existing program, and listed properties of the system as a whole: shared goals and plans, shared memory of old plans, a search over a wider set of alternatives, division of labor, and others (the original could not be read; this rests on secondary sources).</td><td>The approved plan stays in the design, and a later session rebuilds the workers' prompts from it.</td><td>Peer-reviewed empirical study<br>The original could not be read; this rests on secondary sources<br>2026-12-23</td></tr>
<tr><td><b>Hutchins</b> 1995<br><a href="https://mitpress.mit.edu/9780262581462/cognition-in-the-wild/">Hutchins, E. (1995). Cognition in the Wild. MIT Press.</a></td><td>Widens the unit in which cognition is analyzed beyond the individual, and treats a navigation team as one system that thinks and computes. Computation is the movement of represented states through various media. More communication is not always better.</td><td>What travels on which medium, and to whom, is decided in advance. Workers do not talk to each other and hand off only to the lead. Conversations with different work meet at Cards and PRs.</td><td>Theory or framework<br>2026-12-23</td></tr>
<tr><td><b>Nonaka &amp; Takeuchi</b> 1995<br><a href="https://global.oup.com/academic/product/the-knowledge-creating-company-9780195092691">Nonaka, I., &amp; Takeuchi, H. (1995). The Knowledge-Creating Company. Oxford University Press.</a></td><td>Knowledge is made through four conversions between tacit and explicit knowledge: socialization, externalization, combination and internalization.</td><td>Puts the experience into words first, and weaves the agreed draft into the sections of the design.</td><td>Theory or framework<br>The original could not be read; this rests on secondary sources<br>2026-12-23</td></tr>
<tr><td><b>Clark &amp; Chalmers</b> 1998<br><a href="https://consc.net/papers/extended.html">Clark, A., &amp; Chalmers, D. (1998). The Extended Mind. Analysis, 58(1).</a></td><td>When a human is linked with something outside in a two-way interaction, the whole becomes one cognitive system. Otto's notebook plays the role of memory when it is a constant in his life, is directly available without difficulty, holds information he endorses automatically, and was consciously endorsed in the past. The paper itself says that the fourth is open to debate.</td><td>The design is made to meet these four features. It holds only what the principal agreed to, and its outline is loaded from the start of a conversation.<br><b>Where DDL differs:</b> DDL makes the fourth feature, which the paper calls debatable, the central one, because the agent writes a harness's memory, and the principal has not necessarily endorsed its content. This is DDL's own claim.</td><td>Theory or framework<br>2026-12-23</td></tr>
<tr><td><b>Nonaka et al.</b> 2000<br><a href="https://www.sciencedirect.com/science/article/abs/pii/S0024630199001156">Nonaka, I., Toyama, R., &amp; Konno, N. (2000). SECI, Ba and Leadership. Long Range Planning, 33(1), 5-34.</a></td><td>The movement through the four conversions draws a spiral, not a circle. Conversion happens in a shared context (ba) in which knowledge is shared, made and used.</td><td>What use taught becomes the start of the next dialogue.<br><b>Where DDL differs:</b> Socialization assumes that people share an experience face to face, and the paper gives no ground for saying that a dialogue with an LLM counts as that.</td><td>Theory or framework<br>2026-12-23</td></tr>
<tr><td><b>Gourlay</b> 2006<br><a href="https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1467-6486.2006.00637.x">Gourlay, S. (2006). Conceptualizing Knowledge Creation: A Critique of Nonaka's Theory. Journal of Management Studies, 43(7), 1415-1436.</a></td><td>Three of the four modes are plausible, but none is supported by evidence that cannot be explained more simply.</td><td>Does not take SECI as a proof to stand on, and uses it as a frame for thinking about what to put into words and keep.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Clark</b> 2008<br><a href="https://global.oup.com/academic/product/supersizing-the-mind-9780195333213">Clark, A. (2008). Supersizing the Mind. Oxford University Press.</a></td><td>Gives three criteria for when an outside resource counts as part of the mind: it is reliably available and usually used, the information taken from it is endorsed more or less automatically, and it can be used at once when needed. Endorsement in the past is not among the three, though he sees a problem in leaving it out too (this rests on secondary sources).</td><td>The design meets the three criteria.<br><b>Where DDL differs:</b> DDL keeps, as the central one, the past endorsement about which Clark remained undecided.</td><td>Theory or framework<br>The original could not be read; this rests on secondary sources<br>2026-12-23</td></tr>
<tr><td><b>Sabbah &amp; Li</b> 2025<br><a href="https://doi.org/10.1080/14479338.2025.2504428">Sabbah, J., &amp; Li, F. (2025). When Humans and Large Language Models Collaborate, Problem-Finding Illuminates. Innovation: Organization and Management.</a></td><td>Human problem-finding is held back by bounded rationality, satisficing and the avoidance of uncertainty. An LLM widens the search and offers other readings of the problem, which helps people past those limits, but it does not replace human judgment. This is a conceptual paper, not an experiment.</td><td>The LLM proposes and the principal decides. For a choice left to it, the LLM shows two or three options with what each gains and loses.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Chopin</b> 2026<br><a href="https://githubnext.com/projects/chopin/">GitHub Next (2026). Chopin.</a><br><a href="https://github.com/githubnext/chopin/blob/main/docs/decisions.md">GitHub Next. githubnext/chopin, docs/decisions.md.</a></td><td>A research prototype in which people and agents write the same planning document. The document and all decisions belong to people, and each decision is kept apart from the text, as a record of who chose it, when and why. Building does not stop when a decision is still open.</td><td>The question is the same: did the agent make this decision, or did a human?<br><b>Where DDL differs:</b> In Chopin, an agent with permission can also settle a decision. DDL keeps, as an instruction, the rule that only the principal makes or changes a decision, and approval is proven by the sentences shown and the principal's own words or choice.</td><td>GitHub documentation or repository<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

### 2.3 Writing Before Building

#### Explanations, Contracts, Tests, Proposals, Pitches

The habit of writing something before building has changed what it writes over forty years: explanations for people, contracts, tests, proposals, records of decisions, pitches, and now specs. All of them write first, but they differ in what they do with the document after the build. DDL's position is set within that difference.

In 1984 Knuth asked for a change in the direction of writing programs.

> Instead of imagining that our main task is to instruct a computer what to do, let us concentrate rather on explaining to human beings what we want a computer to do.
>
> ([Knuth, Literate Programming, 1984](https://academic.oup.com/comjnl/article/27/2/97/343244))

In Knuth's method, the explanation and the program are written together in one source (WEB), and both the document and the executable program are made from it. Since they come from the same source, the two do not drift apart. In 1992 Meyer wrote the arrangement between caller and called into the code as a contract. A contract consists of three kinds of assertion, preconditions, postconditions and class invariants, and the documentation is extracted from the code as its more abstract part. Whether to check the contract at run time can be chosen at compile time.

> what is an obligation for one party is usually a benefit for the other.
>
> ([Meyer, Applying "Design by Contract", 1992](https://ieeexplore.ieee.org/document/161279/))

In 1999 Beck wrote that a feature that automated tests cannot demonstrate does not exist, and in 2002 set out a cycle: write a small failing test, make it pass, remove the duplication. Since 2000, Python has proposed new features as design documents (PEPs). A PEP gives a concise technical specification of the feature and its rationale, and the reference implementation goes in after the PEP is accepted. PEP 1 states plainly how a resolved PEP is treated.

> Once resolution is reached, a PEP is considered a historical document rather than a living specification. Formal documentation of the expected behavior should be maintained elsewhere
>
> ([PEP 1 – PEP Purpose and Guidelines](https://peps.python.org/pep-0001/))

Amazon starts with the documents it will need at launch (the press release and the FAQ) and works toward the documents closer to the implementation. The order is the press release, the FAQ, the definition of the customer experience, and the user manual (Vogels, 2006). In 2011 Nygard showed how to keep the decisions that affect the structure as short records of context, decision, status and consequences. A reversed decision is not deleted either; it stays, marked as superseded. Shape Up brings a pitch, which states the problem, the time worth spending, the solution, the pitfalls and what will not be done, to the betting table, and builds only what was bet on in the next six weeks.

> There's no "step two" to validate the plan or get approval. And nobody else can jump in afterward to interfere or interrupt the scheduled work.
>
> ([Singer, Shape Up, ch. 8 "The Betting Table"](https://basecamp.com/shapeup))

**What is written first, and what happens to it after the build**

| Method | What is written first | What happens to it after the build | Source of truth |
|---|---|---|---|
| Literate Programming (Knuth, 1984) | An explanation for people and the program, together in one source | The document and the program both go on being made from the source | The one source that holds the explanation and the program |
| Design by Contract (Meyer, 1992) | Preconditions, postconditions and class invariants | They stay as part of the code, and the documentation is extracted from the code | The contracts written in the code |
| Test-driven development (Beck, 1999, 2002) | A small failing test | It stays and keeps running | The tests, and code without duplication |
| PEPs (from 2000), Rust RFCs | A proposal with a specification and its rationale | Once resolved, a PEP becomes a historical document, and the behavior is documented elsewhere. A Rust RFC is not substantially rewritten after acceptance | The implementation, and the documentation kept elsewhere |
| Working Backwards (Vogels, 2006) | A press release, a FAQ, the customer experience, a user manual | The article does not say | The article does not say |
| ADRs (Nygard, 2011) | A record of a decision with its context, status and consequences | It is not deleted when reversed, but marked as superseded | The accumulated records |
| Shape Up (Singer) | A pitch with the problem, the time worth spending, the solution, the pitfalls and what will not be done | If bet on, it is built in the next cycle; if not, it is let go | The book does not say |
| Spec-driven development (2025) | A spec | Depending on the form: thrown away, kept up, or the only thing people edit | The spec or the code, depending on the form and on whom you ask |
| DDL | The user-side experience, the decisions that bind it, and the conditions for being done | An experience that has been built can keep only its heading sentences, its body moved to the history. The principal's words stay in the history too | Neither the document nor the code: the experience in use |

DDL belongs to this line because it writes first. It differs in the last two columns. Finished stages and conditions move to the history, and an experience that has been built can keep only its heading sentences, its body moved to the history. What stays in the design is the current experience, the binding decisions, the design not yet built and the validation that stays in use. This is close to a PEP becoming a historical document once it is resolved; DDL does it with a history file in the same repository.

#### How a Proposal Is Decided and Becomes Code

Writing a proposal before building has a long history. PEP 1 sees merit in reaching consensus on a specification and its rationale before writing code, and encourages building a prototype implementation alongside the proposal. Rust takes substantial changes through RFCs, a consistent and controlled path. DDL keeps this order: before anything is built, the principal agrees to the design itself, the experience sentences and the Binding Decisions they change, and then to the plan. It differs in what follows. The draft does not stay behind as an accepted document: the implementation is added on the same branch, a pull request goes up once it is finished and asks for approval as the build pitch, and its design becomes main's design only when the work merges.

**How a proposal is decided and becomes code: PEP, Shape Up, DDL**

![Three flows side by side. A PEP is opened as a draft in a PR, discussed, accepted, joined by its reference implementation, and becomes Final. Shape Up shapes the work, writes the pitch, bets at the betting table, builds for six weeks and cools down. DDL goes from talking over the experience to its sentences and outlook, the plan, building on the same branch, a PR once the work is finished, the build pitch and main, and the principal decides on the sentences and outlook, on the plan and at the build pitch. While the principal cannot take part, it is built as a guess up to a PR and decided at the build pitch.](../../assets/philosophy/proposals.en.svg)

The colored places are where people decide. For work that starts with `/draft`, the principal decides at three points: on the experience sentences with their outlook, on the plan, and on the finished work, in a pull request. What stands open may be answered at once. A change with nothing to build (wording only) is asked once, as a finished pull request. "Looks good" to the plan also approves its mandate, and the decision "Approve" ends that Card.

The agreement and the approval are asked in different places. The sentences and the plan are agreed in the conversation and kept on the Card, and a pull request goes up only once the work is finished, to ask for approval. GitHub has a draft pull request that marks work in progress and cannot be merged until it is marked ready for review (GitHub, 2019). DDL does not use it, so the list of pull requests holds only what waits for approval.

#### The Words of Research and Practice, and Their Form in DDL

| The words of research and practice | Its form in DDL | The mechanism that runs it |
|---|---|---|
| Write explanations for people, not instructions for a computer<br>Knuth, 1984 | Before the implementation, what the person who uses the thing sees, what they do, and what happens are written in words, and the same for when something fails, when nothing is there yet, and at the boundaries | The command that writes the experience (draft) writes no implementation code. A draft enters main's design only after the principal has been shown it whole and has agreed. With a private GitHub repository, the draft is kept on the Card's branch, and the experience sentences agreed on are kept on the Card |
| A contract is explicit, and whether to check it at run time is a choice<br>Meyer, 1992 | Rules are stated explicitly as instructions, in one place, and mechanisms enforce only the part that can be checked mechanically | For a rule the gate does not enforce, the same wording works as an instruction |
| A feature that automated tests cannot demonstrate does not exist<br>"Software features that can't be demonstrated by automated tests simply don't exist." (Beck, 1999) | The conditions for being done are written first: a mechanical one as a command and its expected result, a human one as what to look at | `/validate` checks the mechanical conditions, and the principal judges the rest. `/realize` writes the mark of a condition that passed. A pass without a mark is never inferred |
| A resolved proposal becomes a historical document<br>PEP 1 | design.md is written in the present tense and holds only the current design. Retired stages, their results and the principal's words in full are in the history file, in the past tense | The step that closes the work (Close) moves finished stages and conditions to the history. The body of an experience that has been built can move too |
| Keep a reversed decision too, marked as superseded<br>"If a decision is reversed, we will keep the old one around, but mark it as superseded." (Nygard, 2011) | A technical decision that cannot be separated from the experience is one row: the decision, why it binds, and its source. By rule, only the principal makes or changes a decision (kept as an instruction) | When an implementation is found to go against a decision, the command stops and has the principal choose. It does not rewrite the row silently |
| After the bet, there is no second approval<br>Singer, Shape Up | Once the principal has agreed to the plan, the lead goes ahead without asking. How to build, tests and details of wording are not asked about; the choice made is left on the Card in one line | While the principal can take part, the gate refuses to build before a yes. It ties a yes to the words or the choice that gave it and to the text shown, and the answer to a build pitch to the pull request and its head commit. If a pull request's content changed after the answer, the gate refuses the merge |
| A draft pull request cannot be merged<br>"Merging is blocked in draft pull requests." (GitHub, 2019) | No pull request goes up while the work is being built; one goes up once it is finished, to ask for approval. main's design holds only what was built and merged | The gate refuses to open a pull request for a proposal or for work still being built. The Card's label shows the state of the work |

#### Beside Four Methods

People often ask how DDL compares with documentation-driven development (DocDD), architecture decision records (ADR), test-driven development (TDD) and design by contract (DbC). The table compares them aspect by aspect. Beck presented TDD as a core practice of XP, and Meyer gave DbC its form on top of Eiffel. DocDD is a name for writing the document first and making the code follow it; it has no single original source, so its rows are DDL's reading.

<table>
<tr><th width="100">Method</th><th width="142">Aspect</th><th width="385">That method</th><th width="385">DDL</th></tr>
<tr><td>DocDD</td><td>Direction</td><td>Goes from the document to the code</td><td>Goes both ways between the document and the code</td></tr>
<tr><td>DocDD</td><td>Purpose</td><td>Finalizes the specification</td><td>Lets people and AI shape a better experience together</td></tr>
<tr><td>DocDD</td><td>Life of the document</td><td>The document is a deliverable</td><td>The current experience and the binding decisions stay. Finished stages and conditions move to the history</td></tr>
<tr><td>ADR</td><td>Updates</td><td>A reversed decision stays, marked as superseded</td><td><code>design.md</code> is rewritten; the history file (<code>design-history.md</code>) is appended</td></tr>
<tr><td>ADR</td><td>Granularity</td><td>Writes the decisions that affect the structure one by one</td><td>Writes the decisions that bind the experience in one design, from concept to implementation</td></tr>
<tr><td>TDD</td><td>Define first</td><td>Tests</td><td>What the person who uses the thing sees, does and gets</td></tr>
<tr><td>TDD</td><td>Feedback loop</td><td>Red→Green→Refactor</td><td>Draft→Realize→Reflect</td></tr>
<tr><td>DbC</td><td>Level</td><td>Executable code</td><td>Words: the experience of the person who uses the thing, and the decisions bound to it</td></tr>
<tr><td>DbC</td><td>Enforcement</td><td>Run-time checks, which can be turned on or off at compile time</td><td>Discipline and dialogue, with the harness enforcing the mechanical part where its adapter can (<a href="#instructions-and-mechanisms">Instructions and Mechanisms</a>)</td></tr>
</table>

DDL can be used together with these methods. Moving decisions from the design into ADRs once the design is stable is a valid flow. TDD and DDL are orthogonal and can coexist; the natural order is Draft, test, implement.

#### Where DDL Differs

A bet in Shape Up decides one cycle of work at once. DDL's principal decides the waiting pitches, as many a day as they set, because they decide at their own pace, and between decisions the lead gives the agreed experience a form. PEP 1 encourages building a prototype implementation alongside the proposal, whereas DDL agrees on the design before anything is built, and builds ahead of that, as a guess, only while the principal cannot take part. ADRs pile up one record per decision, whereas DDL's design holds only the current decisions and moves how they came about to the history.

Software already opens pull requests for people to decide: Dependabot and Renovate open pull requests that update dependencies, and GitHub Copilot's cloud agent makes a pull request from an Issue assigned to it. DDL's Turn takes work from a Card to a pull request in the same way. A Card can start with the principal's words, a finding from Watch, or a security advisory that ICE matches to a dependency in this project.

Dependabot raises pull requests that update dependencies, and people check the tests and release notes before merging them. Renovate merges a pull request itself once its checks pass, when a project has turned automerge on. What a daytime Turn merges without asking is only a fix the principal said, which changes neither design.md nor an instruction file nor a rule of the gate, nor the experience in a way no sentence says, and has passed the checks and a review by the other host's model; this is close to an automerge that waits for checks. At night nothing merges, and every pull request waits for one morning brief ([5.4](#54-the-day-and-the-turn)).

<details>
<summary>Works of this stream</summary>

<!-- works: write -->

<table>
<tr><th width="263">Work</th><th width="314">What it says</th><th width="303">What DDL takes, and where it differs</th><th width="132">Kind of evidence, date checked</th></tr>
<tr><td><b>Knuth</b> 1984<br><a href="https://academic.oup.com/comjnl/article/27/2/97/343244">Knuth, D. (1984). Literate Programming. The Computer Journal, 27(2), 97-111.</a></td><td>Instead of instructing a computer what to do, explain to human beings what we want a computer to do. The explanation and the program are written in one source, from which both the document and the running program are made.</td><td>Before the code, the experience of the user's side is written in human words.<br><b>Where DDL differs:</b> With Knuth the explanation and the program stay in the same source. In DDL, the body of an experience that has been built can move to the history.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Meyer</b> 1992<br><a href="https://ieeexplore.ieee.org/document/161279/">Meyer, B. (1992). Applying "Design by Contract". IEEE Computer, 25(10), 40-51.</a></td><td>The obligations and benefits of the caller and the called are written in the code as preconditions, postconditions and class invariants. The documentation is the abstract part of the code and is extracted from it. Whether to check at run time is a choice.</td><td>Rules are stated explicitly, in one place, as instructions, and a mechanism enforces only what a machine can check.<br><b>Where DDL differs:</b> The contract sits not at the level of code but at the level of how the human and the LLM work.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Beck</b> 1999<br><a href="https://www.oreilly.com/library/view/extreme-programming-explained/0201616416/">Beck, K. (1999). Extreme Programming Explained. Addison-Wesley.</a></td><td>A feature that no automated test can demonstrate does not exist. His book of 2002 gave the cycle: write a small failing test, make it pass, remove duplication.</td><td>The conditions for being done are written first. Each finding that is fixed becomes a Sentinel when the work is closed; by rule, it goes into the checks of the Turn gate, which run before each version is delivered.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>PEP 1</b> 2000<br><a href="https://peps.python.org/pep-0001/">Warsaw, Hylton, Goodger &amp; Coghlan (2000). PEP 1 – PEP Purpose and Guidelines. Python Enhancement Proposals.</a><br><a href="https://github.com/rust-lang/rfcs">Rust RFCs. rust-lang/rfcs. The Rust project.</a></td><td>A PEP is a design document that gives a concise technical specification of a new feature and its rationale. A resolved PEP is regarded as a historical document rather than a living specification, and the behavior is documented elsewhere. Rust likewise takes large changes through one consistent path, the RFC, and does not substantially rewrite an accepted one.</td><td>The text of the experience and the Binding Decisions it changes are shown and agreed before anything is built. The design is in the present tense, and the history holds what is settled in the past tense.<br><b>Where DDL differs:</b> The PEP process encourages a prototype implementation alongside the proposal. In DDL the work is built after its sentences and plan are agreed, and a PR asks for approval once it is finished. It is built before that only while the principal cannot take part, and is then marked as a guess, not agreed yet.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Vogels</b> 2006<br><a href="https://www.allthingsdistributed.com/2006/11/working_backwards.html">Vogels, W. (2006). Working Backwards. All Things Distributed.</a></td><td>Start from the customer and work backwards. Write first the documents needed at launch (the press release and the FAQ), then go on to documents closer to the implementation (the definition of the customer experience, the user manual).</td><td>Writes first what the person who uses the thing sees, does and gets, down to the failure, empty and boundary cases.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Nygard</b> 2011<br><a href="https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions">Nygard, M. (2011). Documenting Architecture Decisions. Cognitect Blog.</a></td><td>Keeps each decision that affects the structure as a short record of title, context, decision, status and consequences (an ADR). A reversed decision is not deleted: it is kept and marked as superseded.</td><td>A technical decision that cannot be separated from the experience is held in one row: the decision, why it binds, and its source. The rule is that only the principal makes or changes a decision (kept as an instruction).<br><b>Where DDL differs:</b> ADRs pile up one record per decision. DDL's design holds only the current decisions and moves how they came about to the history.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>GitHub</b> 2019<br><a href="https://github.blog/news-insights/product-news/introducing-draft-pull-requests/">GitHub (2019). Introducing draft pull requests. The GitHub Blog.</a><br><a href="https://cli.github.com/manual/gh_pr_ready">GitHub CLI. gh pr ready. GitHub CLI manual.</a></td><td>A draft PR cannot be merged until it is marked ready for review.</td><td>Keeping unfinished work out of main is the same.<br><b>Where DDL differs:</b> DDL uses no draft PR. A PR goes up only once the work is finished, to ask for approval, and until then the Card's label shows the state.</td><td>GitHub documentation or repository<br>2026-12-23</td></tr>
<tr><td><b>Singer, Shape Up</b><br><a href="https://basecamp.com/shapeup">Singer, R. Shape Up, ch. 6 "Write the Pitch" and ch. 8 "The Betting Table". Basecamp.</a></td><td>A pitch that states the problem, the time worth spending, the solution, the rabbit holes and what will not be done goes to the betting table. What is bet on is built in the next six weeks, and there is no second step to validate the plan after the bet. What is not bet on is let go.</td><td>Once the principal has agreed to the plan, the lead goes ahead without asking.<br><b>Where DDL differs:</b> Work that starts with /draft is decided on three things: the experience sentences with their outlook, the plan, and the finished work. The principal does not settle a whole cycle at once, but decides only as many waiting pitches a day as the principal has chosen. The decision "Approve" ends that Card.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Dependabot, Renovate</b><br><a href="https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/about-dependabot-version-updates">GitHub Docs. About Dependabot version updates.</a><br><a href="https://docs.renovatebot.com/key-concepts/automerge/">Renovate Docs. Automerge.</a></td><td>Software opens PRs that update dependencies, and a person checks the tests and release notes and merges them. Renovate, when set to do so, merges by itself once the checks pass.</td><td>The Turn also takes a Card and carries it as far as a PR.<br><b>Where DDL differs:</b> For security updates found by ICE, the pitch shows what happened when the lead tried an everyday task with the fix. The principal decides whether to merge. Only a fix the principal asked for, that changes neither design.md nor an instruction file nor a rule of the gate, nor the experience in a way no sentence says, and that has passed the checks and a review by the other host's model, is merged without asking.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Copilot cloud agent</b> 2025<br><a href="https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations">GitHub Docs. Risks and mitigations for GitHub Copilot cloud agent.</a><br><a href="https://github.blog/changelog/2025-05-19-github-copilot-coding-agent-in-public-preview/">GitHub (2025). GitHub Copilot coding agent in public preview. GitHub Changelog.</a></td><td>When it is assigned an Issue, it always makes a PR and pushes only to its own one branch. It cannot mark its own PR ready for review, approve it or merge it. The person who asked for the work cannot approve that PR. A plan comes when asked for.</td><td>The shape is the same: one Card, one branch, one PR.<br><b>Where DDL differs:</b> For work that starts with /draft, the experience sentences and the plan are agreed before it is built. A defect said to the Turn is fixed without asking first. DDL merges nothing at night, and every PR waits for one morning brief.</td><td>GitHub documentation or repository<br>2026-12-23</td></tr>
<tr><td><b>PDD Kit</b> 2026<br><a href="https://githubnext.com/projects/pdd-kit/">GitHub Next &amp; Microsoft Research (2026). PDD Kit.</a><br><a href="https://github.com/githubnext/pdd-kit">GitHub Next. githubnext/pdd-kit.</a></td><td>Proof-driven development. It asks the team to sign off on the plan as a whole, turns the plan into a formal specification, and checks with a verifier that the code satisfies it. Human review moves from lines of code to what was intended.</td><td>The direction is the same: what the human looks at is the intent.<br><b>Where DDL differs:</b> DDL uses no proofs and rests on checks and on another model's verification.</td><td>GitHub documentation or repository<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

### 2.4 Asking the Human

#### Expected Utility and Levels of Automation

When work is handed to an agent, the hardest question is when to ask the human. Ask too much, and each answer becomes a formality; do not ask, and something happens that cannot be undone. This question has twenty-five years of research behind it.

In 1999 Horvitz wrote the conditions under which assisting software should act on its own in terms of expected utility. Depending on how likely it is that the user has a given goal, the software chooses, among doing nothing, asking and acting, the one with the highest expected utility.

> Autonomous actions should be taken only when an agent believes that they will have greater expected value than inaction for the user
>
> ([Horvitz, Principles of Mixed-Initiative User Interfaces, 1999](https://erichorvitz.com/chi99horvitz.pdf))

**Where doing nothing, asking and acting change over (Horvitz, 1999), and DDL's four kinds of operation**

![On the left, Horvitz's figure: how likely the user's goal is runs across, expected utility runs up. The line for doing nothing falls, the line for acting rises, the line for asking lies between, and the best choice changes at two points. On the right, DDL's four kinds of operation: decided first, inside the mandate, provisional, and exit gate.](../../assets/philosophy/threshold.en.svg)

The left has the shape of the figure in the paper. At the two points where the three lines cross, the best choice changes. The paper's horizontal axis is how likely the user's goal is. The right is DDL's reading: instead of estimating a likelihood each time, it sorts operations into four kinds by whether they can be undone if wrong and whether they go outside. This sorting is DDL's, not the paper's.

In 2000 Parasuraman, Sheridan and Wickens stopped measuring automation on a single scale. Automation can be applied to four functions, information acquisition, information analysis, decision and action selection, and action implementation, at a different level for each. For decision and action selection they give a table of ten levels.

**Ten levels of decision and action selection (Parasuraman, Sheridan & Wickens, 2000), and the levels DDL uses**

| Level | What the computer does | In DDL |
|---|---|---|
| 10 | Decides everything and acts autonomously, ignoring the human | Not used |
| 9 | Informs the human only if the computer decides to | Not used |
| 8 | Informs the human only if asked | Not used |
| 7 | Executes automatically, then necessarily informs the human | Work inside the mandate. It is carried out without asking, commits and denials are recorded, and the final report counts them |
| 6 | Allows the human a restricted time to veto before executing automatically | Not used for approval: no answer is never a yes. When a question about the experience sentences or the plan times out, the work goes on as a guess, and only as far as a pull request, where the principal decides |
| 5 | Executes its suggestion if the human approves | The experience sentences and their outlook, a plan and its mandate, a pitch, a release |
| 4 | Suggests one alternative | The shape of a report: it shows one recommendation |
| 3 | Narrows the selection down to a few | The shape of a report: it gathers the compatible choices in a short list where the material risks can be seen |
| 2 | Offers a complete set of decision and action alternatives | Not used |
| 1 | Offers no assistance: the human makes all decisions and takes all actions | Not used |

The two columns on the left are the paper's table. The wording was checked not in the original but in a later paper that reproduces the table ([Shneiderman, 2020](https://arxiv.org/abs/2002.04087)), a secondary source. The right column is DDL's reading. The paper says that its framework should not be treated as a prescription of a fixed level. What DDL borrows is the idea of setting a level for each function rather than one for the whole system. A provisional choice fits none of these levels: it is carried out, but until the answer comes it can be undone from a snapshot and does not go outside.

#### When No Answer Comes, and the Cost of Interruption

What to do when a question gets no answer has been studied too. In 2002 Scerri, Pynadath and Tambe showed a scheme in which moves such as handing the decision to a person, letting the agent decide and extending the deadline are fixed in advance as a conditional sequence. In their setting, both a scheme that only hands over to a person and waits and one that only returns the decision to the machine after a fixed time caused costly failures. In DDL a timeout is no answer, and what follows it is set in advance. When a question about the experience sentences or the plan times out, that Card is built up to a finished pull request, marked as a guess the principal has not agreed to, and the decision goes back to the principal. Any other question waits and names the items it holds, so the rest of the work goes on.

The cost on the human side has been measured as well. In a study that recorded 27 people for two weeks, people spent close to 10 minutes on what an alert had switched them to, and took another 10 to 15 minutes to get back to focused work (Iqbal & Horvitz, 2007). In 10,000 sessions of 86 programmers, editing resumed within one minute of an interruption in only 10% (Parnin & Rugaber, 2011). Deferring notifications to a break in the work lowered frustration and reaction time, but made no difference to the time to resume (Iqbal & Bailey, 2008). Batching notifications three times a day improved measures of well-being; batching them every hour did not (Fitz et al., 2019).

And telling people to be careful is not enough.

> Automation bias occurs in both naive and expert participants, cannot be prevented by training or instructions, and can affect decision making in individuals as well as in teams.
>
> ([Parasuraman & Manzey, Complacency and Bias in Human Use of Automation, 2010](https://pubmed.ncbi.nlm.nih.gov/21077562/))

**Numbers about approval and waiting, and their conditions**

| Number | What it counts | Conditions and limits |
|---|---|---|
| 91.6% | The share of the elapsed time of coding-agent sessions taken by the time until the user's next message (TraceLab) | From published records of Claude Code and Codex. It includes breaks and nights. Capping each gap at one hour gives 64.3% |
| 93% | The share of permission prompts, among those answered by hand, that users accept (Hughes, 2026) | The vendor's own report; neither the sample nor the period is given |
| 84% | How much permission prompts fell when a sandbox enclosed the scope (Dworken, 2025) | A number from the vendor's internal use. The mechanism is isolation of files and network, which is different from DDL's mandate |
| 2.6 times | How much more likely organizations that require external approval of changes are to be low performers (DORA, 2019) | A self-reported survey. It found no evidence that a formal approval process lowers the change failure rate |
| 10% | The share of sessions in which editing resumed within one minute of an interruption (Parnin & Rugaber, 2011) | From records of 10,000 sessions of 86 programmers |

None of these numbers measures DDL. What DDL takes from them is a direction: if the time until a person answers is long, if most questions are approved, and if heavier approval does not reduce failures, then the number of questions should be cut by design, and those that remain should be put in a form that can be decided.

#### The Research's Words and Their Form in DDL

| The research's words | Its form in DDL | The mechanism that runs it |
|---|---|---|
| Act only when the expected value is higher than doing nothing<br>Horvitz, 1999 | A choice that has a recommendation, can be undone if wrong and does not go outside goes ahead provisionally. Anything else waits for the answer, except that a Card's sentences and plan are built as a guess while the principal cannot take part | Before going ahead provisionally, the lead makes a snapshot with the gate. Until the answer comes, no operation that goes outside passes. If the choice is overturned, the work is restored from the snapshot and redone |
| Set the level of automation for each function<br>Parasuraman, Sheridan & Wickens, 2000 | How approval works is set by the kind of operation, not by the stage of the work. There are four: decided first, inside the mandate, provisional, and exit gate | The gate sorts calls into kinds and gives permission only to operations inside the mandate and to exits already confirmed. A call it cannot classify is left to the harness |
| Decide in advance what happens when no answer comes<br>Scerri, Pynadath & Tambe, 2002 | A timeout is no answer. When a question about the sentences or the plan times out, that Card is built up to a pull request, marked as a guess, and the decision goes back to the principal. Any other question names the items it holds, and the rest of the work goes on | The gate does not count as the principal's answer a closed screen, no answer, a message from another conversation or a scheduled wake-up |
| Deferring notifications to a break lowers frustration<br>Iqbal & Bailey, 2008 | Independent questions are queued and asked together when no work is left to go on with and when the principal becomes active. Decisions wait in one morning brief across all projects, and the lead does not interrupt | Questions are queued and asked when no work is left to go on with and when the principal becomes active. On Claude two to four are put side by side at once; on Codex they follow one by one, or compatible decisions are gathered in one report. The gate gathers the morning brief from every project |
| Bias cannot be prevented by training or instructions<br>Parasuraman & Manzey, 2010 | DDL does not rely on the principal being careful, but cuts questions by design. A question that remains takes a form that can be decided from five lines alone | The gate prepares the text of the question in five lines: what to decide, the recommendation, the consequence, the confirmation ID and where the full report is |
| There is no evidence that formal approval reduces failures<br>DORA, 2019 | So that the agreed experience goes on taking form until the principal's next decision, a mandate, in which the plan names a scope, a budget and an expiry, is approved once. Work inside it that is local and can be undone is not asked about | The gate records the mandate from the principal's answer. Until the expiry it allows what is inside the scope without asking. It denies edits, kinds of command and machines outside the scope, and leaves a call it cannot classify to the harness |
| Most questions are approved<br>Hughes, 2026 | Questions are counted. A kind that keeps being approved and has never been overturned is shown as a promotion candidate, and the principal decides whether to include it in the mandate | The report counts questions by kind, with the time to an answer, the gate's denials and the mandates |

#### The Three Places Where the Principal Is Asked

A STOP gate is the boundary between a report and the work that follows it. Where a decision needs a STOP, the agent shows what would change and waits for approval. Edits inside an approved mandate go ahead without asking, within its scope. Here the core principle takes shape: the LLM proposes, and the principal decides and controls the pace. A report of completed work or of a read-only check asks for no approval.

From the start of a piece of work until it goes out, the principal is asked in three places. In a Turn, a question that changes a Binding Decision and a Card said again are asked too:

1. **When the design is decided**: the experience sentences and their outlook, or a change to a Binding Decision or a principle.
2. **When a plan and its mandate are approved**: the scope, the budget and the expiry the plan names are approved once. In a Turn, the Turn mandate, asked once when the Turn opens, takes the place of this.
3. **Before work leaves this machine**: a publication, a deploy, a release or a push straight to main always waits for a confirmation bound to its contents. A Card's branch and its pull request are inside the mandate.

Agreement is reached step by step, by talking. The principal and the agent talk until the experience feels right. Its sentences and outlook get a yes, then the plan does, and only then is it built. What is built without those yeses is a guess at what the principal wants, so the principal may turn it down whole at the build pitch, and none of the guess then stays. Which of the two it is depends only on whether the principal can take part: not on the hour, on how small the work is, or on who found it.

The principal cannot take part when they say they are leaving, hand the work over, write in no conversation for thirty minutes, or let the question close unanswered. With a private GitHub repository, the work then goes on by the agent's guess as far as a pull request, and what was not agreed is marked there. When the principal speaks about it again, the talk goes on from where it was. Merging, publishing, sending, spending and deleting wait for the principal's choice.

Whatever stands open of the first two may be answered at once. The build pitch decides what enters main, and the last is one confirmation that the principal starts by saying "release it". Work also stops at a human gate the design names, and at a detection such as a failing check or a secret found in the change.

The rules on how to ask, and on how far work goes without asking, are in the operations of the protocol.

<table>
<tr><th width="162">Rule</th><th width="708">What it is for</th><th width="142">Where it is</th></tr>
<tr><td>Approval</td><td>Makes a question of five lines enough to decide on, and gathers what is to be decided into one asking. Only an answer counts as approval; closing the screen, a timeout, a notice, a summary or another agent's message does not</td><td><a href="../../protocol/approval.md">Approval</a></td></tr>
<tr><td>The mandate</td><td>Lets the agreed experience go on taking form until the principal's next decision: local work that can be undone goes ahead without asking, inside the scope, the budget and the expiry. The gate denies edits, kinds of command and machines outside the scope, and leaves a call it cannot classify to the harness. Widening takes a revised plan. A plan's mandate does not reach edits of the design and its history even when a path names them; those are left to the harness's permission prompt. A Turn's lead may edit the design files its mandate names, but not the Turn contract. No mandate reaches an exit</td><td><a href="../../protocol/run.md">Run</a></td></tr>
<tr><td>Queued questions and provisional choices</td><td>Lets the principal answer at their own pace: a question names the items it holds, and the rest of the work goes on. If a provisional choice is overturned, the work is restored from a snapshot. While a provisional question is open, nothing leaves this machine</td><td><a href="../../protocol/approval.md">Approval</a>, <a href="../../protocol/flow.md">Flow</a></td></tr>
<tr><td>Promotion and demotion candidates</td><td>Shows the kinds of question that keep being approved and have never been overturned, so that the principal can decide whether to put them in the mandate. An exit is never a candidate</td><td><a href="../../protocol/approval.md">Approval</a></td></tr>
<tr><td>Git review</td><td>Shows once the diff, the message and the destination of what goes outside, and lets through only the commit and push that match what was shown</td><td><a href="../../protocol/git-review.md">Git review</a></td></tr>
<tr><td>Confirmation of a resource</td><td>Keeps out of the mandate what needs a confirmation for each run, such as a paid cluster or a cloud service</td><td><a href="../../protocol/flow.md">Flow</a></td></tr>
</table>

#### Where DDL Differs, and Limits

What Parasuraman & Manzey reviewed is how people use automation and decision aids, not approvals of an LLM's questions. That approval turns into a formality as questions pile up is not a claim of that paper; it is what reports from companies that make agents describe as "approval fatigue". Nor is the conclusion of Scerri et al. a general law: the paper itself writes that no one scheme beats all the others.

What DDL added on its own is to make whether an action can be undone the axis of the decision. Horvitz's formula deals with likelihood and utility; DDL first makes a snapshot, so that the work can be put back if the choice was wrong, and then goes ahead.

<details>
<summary>Works of this stream</summary>

<!-- works: human -->

<table>
<tr><th width="263">Work</th><th width="314">What it says</th><th width="303">What DDL takes, and where it differs</th><th width="132">Kind of evidence, date checked</th></tr>
<tr><td><b>Horvitz</b> 1999<br><a href="https://erichorvitz.com/chi99horvitz.pdf">Horvitz, E. (1999). Principles of Mixed-Initiative User Interfaces. CHI.</a></td><td>An autonomous action should be taken only when it is believed to have greater expected value than inaction. Depending on how likely the user's goal is, expected utility chooses between doing nothing, asking and acting.</td><td>A choice that has a recommendation, can be undone if wrong and does not go outside goes ahead provisionally after a snapshot.<br><b>Where DDL differs:</b> DDL does not estimate a likelihood each time; it sorts operations by whether they can be undone and whether they go outside.</td><td>Theory or framework<br>2026-12-23</td></tr>
<tr><td><b>Parasuraman et al.</b> 2000<br><a href="https://pubmed.ncbi.nlm.nih.gov/11760769/">Parasuraman, R., Sheridan, T. B., &amp; Wickens, C. D. (2000). A model for types and levels of human interaction with automation. IEEE Trans. SMC-A.</a></td><td>Automation can be applied to four functions (information acquisition, information analysis, decision and action selection, and action implementation), each at a level of its own. Decision and action selection has ten levels.</td><td>How to approve is set by the kind of operation, not by the stage of the work.<br><b>Where DDL differs:</b> The paper's four are functions of information processing; DDL's four (decided first, inside the mandate, provisional, exit gate) are kinds of operation. DDL borrows the idea.</td><td>Theory or framework<br>2026-12-23</td></tr>
<tr><td><b>Scerri et al.</b> 2002<br><a href="https://arxiv.org/abs/1106.4573">Scerri, P., Pynadath, D. V., &amp; Tambe, M. (2002). Towards Adjustable Autonomy for the Real World. JAIR 17.</a></td><td>Sets in advance, as a conditional sequence, moves such as handing a decision to a person, letting the agent decide, or extending a deadline. In their setting, both handing over and only waiting, and only returning the decision to the machine after a fixed time, failed.</td><td>A timeout is no answer. When a question about the sentences or the plan times out, that Card is built up to a PR, marked as a guess, and the decision goes back to the principal. Any other question names the items it holds, and the rest of the work goes on.</td><td>Theory or framework<br>2026-12-23</td></tr>
<tr><td><b>Iqbal &amp; Horvitz</b> 2007<br><a href="https://erichorvitz.com/CHI_2007_Iqbal_Horvitz.pdf">Iqbal, S. T., &amp; Horvitz, E. (2007). Disruption and Recovery of Computing Tasks. CHI.</a><br><a href="https://chrisparnin.me/pdf/parnin-sqj11.pdf">Parnin, C., &amp; Rugaber, S. (2011). Resumption strategies for interrupted programming tasks. Software Quality Journal.</a></td><td>When 27 people were recorded for two weeks, they spent nearly 10 minutes on what an alert had switched them to, and then took another 10 to 15 minutes to return to focused work. Across 10,000 sessions of 86 programmers, editing resumed within a minute of an interruption in only 10% of them.</td><td>The lead does not interrupt the principal.</td><td>Peer-reviewed empirical study<br>2026-12-23</td></tr>
<tr><td><b>Iqbal &amp; Bailey</b> 2008<br><a href="https://interruptions.net/literature/Iqbal-CHI08.pdf">Iqbal, S. T., &amp; Bailey, B. P. (2008). Effects of Intelligent Notification Management on Users and Their Tasks. CHI.</a><br><a href="https://scholars.duke.edu/publication/1402953">Fitz, N., et al. (2019). Batching smartphone notifications can improve well-being. Computers in Human Behavior.</a><br><a href="https://static1.squarespace.com/static/57a40c19414fb54f51f8095f/t/614a55faa7b89e25f4e48ad1/1632261627146/2019+Fitz+Batching.pdf">Fitz, N., et al. (2019). Batching smartphone notifications can improve well-being (full text).</a></td><td>Deferring notifications to a breakpoint in the work reduced frustration and reaction time. The time to resume did not differ. In another study, batching notifications three times a day improved measures of well-being, while batching them every hour did not.</td><td>Independent questions are queued and asked together when no work is left to go on with and when the principal becomes active. Decisions wait in one morning brief for all projects.</td><td>Peer-reviewed empirical study<br>2026-12-23</td></tr>
<tr><td><b>Parasuraman &amp; Manzey</b> 2010<br><a href="https://pubmed.ncbi.nlm.nih.gov/21077562/">Parasuraman, R., &amp; Manzey, D. H. (2010). Complacency and Bias in Human Use of Automation: An Attentional Integration. Human Factors, 52(3), 381-410.</a></td><td>Automation bias occurs in both novices and experts and cannot be prevented by training or instructions. The subject is how people use automation and decision aids.</td><td>DDL does not rely on human carefulness and removes questions by design. A question that remains can be decided from five lines.</td><td>Peer-reviewed empirical study<br>2026-12-23</td></tr>
<tr><td><b>DORA</b> 2019<br><a href="https://dora.dev/research/2019/dora-report/2019-dora-accelerate-state-of-devops-report.pdf">DORA (2019). Accelerate: State of DevOps 2019.</a></td><td>Found no evidence that a formal approval process lowers the rate at which changes fail. Organizations that required external approval of changes were 2.6 times more likely to be low performers. It is a survey of self-reports.</td><td>Reversible local work inside the mandate goes ahead without a question.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Dworken</b> 2025<br><a href="https://www.anthropic.com/engineering/claude-code-sandboxing">Dworken, D., &amp; Weller-Davies, O. (2025). Beyond permission prompts: making Claude Code more secure and autonomous. Anthropic Engineering.</a></td><td>Bounding the scope with a sandbox cut permission prompts by 84% in internal use.</td><td>A mandate that names the scope, the budget and the expiry in the plan is approved once.<br><b>Where DDL differs:</b> The number belongs to a mechanism that isolates files and the network. DDL's mandate is not isolation: the gate allows what is inside the scope, denies edits, command kinds and machines outside it, and leaves calls it cannot classify to the harness.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Hughes</b> 2026<br><a href="https://www.anthropic.com/engineering/claude-code-auto-mode">Hughes, J. (2026). How we built Claude Code auto mode. Anthropic Engineering.</a></td><td>Users accepted 93% of the permission prompts they answered by hand. It is the vendor's own report and does not state the sample.</td><td>Questions are counted. A kind that is approved again and again and never overturned is shown as a promotion candidate, and the principal decides whether it goes into the mandate.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>TraceLab</b> 2026<br><a href="https://tracelab.cs.washington.edu/exp/session/session_timing_distribution/">TraceLab. Timing distribution, published records of two coding agents. SyFI TraceLab, University of Washington.</a></td><td>In published records of Claude Code and Codex, 91.6% of the elapsed time of sessions was the time until the user's next message. That includes breaks and nights; with each gap cut off at one hour, it is 64.3%.</td><td>What the work waits for longest is the principal's answer. The number of questions and the time to an answer are counted and reported.</td><td>Preprint<br>2026-12-23</td></tr>
<tr><td><b>lever</b> 2026<br><a href="https://github.com/github/lever">GitHub. lever (github/lever), README.</a><br><a href="https://github.com/github/lever/blob/main/docs/autonomy.md">GitHub. lever, docs/autonomy.md.</a></td><td>A plugin for Copilot. It turns a person's short request into a brief on an Issue, and agents loop toward it. Who merges is a setting of six levels, and it warns against inventing process. It counts how often the same correction is repeated, and moves the fix up one layer at a time. It is at an early stage.</td><td>Not asking inside the mandate, asking a question once and going on with the rest, and keeping a person's words without paraphrase are the same.<br><b>Where DDL differs:</b> lever has no document of the agreed experience, and at the levels that allow it, it merges while people are away. DDL has a shared design and merges nothing at night.</td><td>GitHub documentation or repository<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

### 2.5 Running Side by Side

#### The Serial Part, and How Work Is Handed Out

More agents look like more speed. The theory of computing has known for sixty years why that is not so, and since 2025 reports that measured teams of coding agents themselves have begun to appear.

In 1966 Graham showed that adding processors can make a fixed set of jobs take longer as a whole, and proved that there is an upper bound on how much worse it gets. A year later Amdahl argued that the part that cannot be made parallel sets the limit of the whole. The paper has no formula, only an argument from measurements: housekeeping such as data management takes 40% of the instructions executed, and it is sequential by nature, so however fast the parallel processing becomes, the whole levels off at five to seven times the sequential rate.

> the effort expended on achieving high parallel processing rates is wasted unless it is accompanied by achievements in sequential processing rates of very nearly the same magnitude.
>
> ([Amdahl, Validity of the Single Processor Approach, 1967](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf))

How work is handed out has a theory too. In Blumofe and Leiserson's work stealing, an idle processor takes one piece of work from another processor picked at random. Less work moves than when the busy side pushes work out. Sparrow does not decide which worker gets a task until a worker can actually run it. Both point the same way: do not assign everything from the center in advance.

**The serial part and the parallel part of one piece of work**

![One piece of work in the order of time. The principal's approval of the plan and its mandate is serial. Then two to four writers write side by side, while spare slots check and look things up: the parallel part. The lead's integration, an independent check by another model and the principal's decision on the pitch follow in series. Only the parallel part shrinks with more writers.](../../assets/philosophy/serial.en.svg)

What Amdahl named as the serial part was the processing of data management. Applying it to the principal's confirmations, integration and verification is DDL's own reading. Among the studies that measured teams of agents, one that examined a form in which a manager plans, delegates and merges reports that integration stayed serial and the elapsed time shrank little (Geng & Neubig, 2026).

#### Reports That Measured Teams of Agents

**Reports on teams of agents, and their conditions**

| Report | What it found | Conditions and limits |
|---|---|---|
| Kim et al., 2025 | In a comparison of 260 configurations, the change in performance from using multiple agents ranged from +80.8% on a task that divides (Finance Agent, centralized) to −70.0% on a sequential one (PlanCraft, independent). On a coding task (SWE-bench Verified), every multi-agent form did worse than a single agent (−2.1% to −14.9%) | A preprint. Six benchmarks, with an overall mean of −0.3% |
| Khatua et al., 2026 | When two agents cooperated, the success rate was on average 30% lower than when one did both tasks. In an experiment on a small number of tasks it was 68.6% with two, 46.5% with three and 30.0% with four | A preprint. Equal agents talk things over from separate environments; there is no lead and no integrator |
| Geng & Neubig, 2026 | With a manager that plans, delegates and merges, results rose from two writers to four and fell at eight (Commit0-Lite). On another task (PaperBench) they hardly rose beyond two | A preprint. The cost rose throughout, and the elapsed time shrank little |
| Lin, 2026 | Twenty agents coordinated by a shared file and locks fell to the throughput of two or three and spent most of their time waiting | A vendor's blog; how it was measured is not given. The same report says that they later removed the integrator role and ran hundreds of workers on one branch |
| Yan, 2026 | A review agent that shares no context beforehand found on average two defects per pull request written by the same product, and about 58% of them were severe | Numbers about the vendor's own product; neither the sample nor a comparison is given |
| Rajasekaran, 2026 | Agents reliably skew positive when they grade their own work, and separating the role that makes from the role that judges was a strong lever | A vendor's engineering article; each example is a single run |
| Kumar & Pandey, 2026 | 98.6% of the input tokens came from the cache, and the number of turns explained 84% of the variation in cost. Switching models midway means loading the whole context again from the start | An analysis of cost only; quality was not measured |

All of these reports are recent, and they mix preprints with vendors' own reports. They point the same way: adding agents to work that cannot be divided makes it worse, integration stays serial, and verification works when it is separated from the writer.

#### The Research's Words and Their Form in DDL

| The research's words | Its form in DDL | The mechanism that runs it |
|---|---|---|
| Adding processors can make the whole take longer<br>Graham, 1966 | No slot stays idle while work is ready, so that there is something to use when the principal returns; full use of the slots is not the aim | The Flow line of the report gives, for each kind of slot, the time run against the capacity, and the items that were ready |
| Unless the serial part speeds up, effort on the parallel part is wasted<br>Amdahl, 1967 | Shrink the serial part (the principal's confirmations, integration, long verifications), not the head count | Questions are queued and asked when no work is left to go on with and when the principal becomes active. A result is kept with the content of what the check read, and the same content is not checked twice |
| The idle side takes the next piece of work itself<br>Blumofe & Leiserson, 1999 | Each time a worker finishes, the next ready item starts. The work does not wait for a whole wave | On Codex the gate's runner refills by itself; on Claude the lead starts the next item when a completion notice arrives |
| A manager plans, delegates and merges. Results rose at four writers and fell at eight<br>Geng & Neubig, 2026 | The lead splits the work of giving the agreed experience a form among workers: it plans, assigns and integrates. Writers are kept to the number of ready items whose files do not overlap, two to four per lead | The gate writes the Run's items, their owner files and their dependencies to the ledger. The number of writers itself is a rule the lead follows |
| Coordinated by locks, most of the time goes to waiting<br>Lin, 2026 | Workers are not coordinated by locks or a shared status file. A worker hands off to the lead only | On Claude Code the settings stop a worker from starting workers; on Codex this is kept as an instruction |
| Separate the role that makes from the role that judges<br>"agents reliably skew positive when grading their own work." (Rajasekaran, 2026) | The reviewer does not see the writer's conversation. It judges from the diff, the acceptance conditions and the sections of the design that give them their meaning, and it tries to break the change rather than look for reasons to pass it | For each delivered version, the lead runs the review command. The reader is, as a rule, the other host's model; when that cannot be used it is a model of the same host, and with its result the lead cannot merge without asking. The lead checks the model's findings and sorts them; what confirms one is an executable check. While a finding that ordinary use would hit is still open, the lead cannot merge without asking |
| Choose what to run speculatively<br>Ananthanarayanan et al., 2019 | Only a choice that has a recommendation, can be undone and does not go outside goes ahead provisionally. Not everything does | A snapshot is made before going ahead, and an overturned choice is restored from it and redone |
| Switching models midway loads the context again from the start<br>Kumar & Pandey, 2026 | Switching models in the middle of a conversation is a way of working to avoid. A model is chosen for each role, and each piece of work starts a fresh worker | On Claude Code each role's definition carries its model, its effort and the size at which its conversation is summarized. They come from one table in the gate, and DDL's source check fails when a definition differs from it. On Codex the principal's own model and effort hold. The gate's runner gives each item the settings of its kind's role, and on Claude Code starts it as that role. A verification on Claude Code is the exception: it gets no role and runs on the model named for it or the host's own. The Context line of the report gives the lead's input per request and the number of compactions |

#### Independent Verification

Verification is kept apart from the writer because only a reader who does not hold the writer's premises can notice them. DDL uses three means: static checks, random walks that pile up operations in random order and check them against the rules, and adversarial verification by another model.

- **Try to break it**: a reviewer does not look for reasons to pass a change. It inverts the meaning of a rule and sees whether a check detects that, probes the boundaries, and runs random walks.
- **Ask what was not meant**: a fix breaks something else by stepping on a premise its maker did not look at. In a Stage as in a Turn, a reviewer also answers: what could this break that it did not mean to change?
- **Judge against the written standard**: the standard is the Experience, the Binding Decisions, the Sentinels and the Rulings. A reviewer never judges against the version before alone, and marks each finding for whether ordinary use would hit it and whether it loses data.
- **Do not take live runs as proof**: to verify meaning, DDL does not pile up live runs of a model but goes back to the design and checks against it. No affordable number of live runs guarantees anything.
- **Do not verify twice**: a result is kept with the content of what the check read, and the same content is not checked twice.

Executable checks decide whether an item passes. The lead checks the model's findings and sorts them. While a finding that ordinary use would hit is still open, the lead cannot merge without asking.

#### The Unit of Fan-Out

A lead splits the work of giving the agreed experience a form among workers; when there are two or more independent units of work, it fans them out. A unit is a scope of the design, a Direction lane, a file, a pair of documents or an approved change, as the command chooses. The units are never hardcoded, so the framework stays independent of any project. With a single unit, the lead does the work itself.

The work of one approved plan is called a Run. The lead cuts the plan into items of 10 to 30 minutes and gives each its kind, owner files, dependencies and way of verification. The detailed rules are in the operations of the protocol.

<table>
<tr><th width="162">Rule</th><th width="708">What it is for</th><th width="142">Where it is</th></tr>
<tr><td>Worker prompts and handoffs</td><td>Lets a worker, which cannot see the lead's conversation, finish its work from the prompt alone. The result comes back in six fixed lines, which keeps the lead's conversation small</td><td><a href="../../protocol/parallel-work.md">Parallel work</a></td></tr>
<tr><td>Items and refill</td><td>Starts the next item each time a worker finishes, without waiting for all of them, so that there is something to use when the principal returns. On Codex the gate's <code>runner</code> refills by itself; on Claude the lead starts the item when a completion notice arrives</td><td><a href="../../protocol/parallel-work.md">Parallel work</a>, <a href="../../protocol/flow.md">Flow</a></td></tr>
<tr><td>Sharing a Run among conversations</td><td>Narrows the conversation that asks, records and sends to one lead. The others talk only by messages, and a message is treated as data, not as instructions</td><td><a href="../../protocol/run.md">Run</a>, <a href="../../protocol/flow.md">Flow</a></td></tr>
<tr><td>Saving output</td><td>Keeps the output of checks, tests and builds whole in the ledger, and returns to the conversation only the exit status, the counts, the failures and where the output is saved. Saved output may hold secrets, so it is not copied into shared records. Passing commands through <code>keep</code> is kept as an instruction</td><td><a href="../../protocol/parallel-work.md">Parallel work</a></td></tr>
</table>

A plan first settles the owner files of each lane and the contracts the work changes. `/realize` detects four mismatches: two lanes own one file, a contract that the plan does not state is needed, a worker is silent for a long time, or a worker changes a file of another lane. It stops and fixes only the lane concerned.

#### Where DDL Differs, and Limits

The theories of this stream are about processors, jobs on clusters and build queues. Applying them to the work of humans and agents is an analogy, not a measured result. The number of writers, two to four, was not given by any study either; it is a rule DDL chose.

There is a report that points the other way. The same report that wrote that twenty agents were held to the throughput of two or three by locks says that, after dividing the roles into planners, workers and a judge, they removed the integrator because it created more of a bottleneck, and ran hundreds of workers on one branch. DDL leaves integration to the lead. Which is better should depend on how well the work divides, and DDL keeps checking this rule by counting its own slot use and waiting.

<details>
<summary>Works of this stream</summary>

<!-- works: flow -->

<table>
<tr><th width="263">Work</th><th width="314">What it says</th><th width="303">What DDL takes, and where it differs</th><th width="132">Kind of evidence, date checked</th></tr>
<tr><td><b>Graham</b> 1966<br><a href="https://ia801900.us.archive.org/27/items/bstj45-9-1563/bstj45-9-1563_text.pdf">Graham, R. L. (1966). Bounds for Certain Multiprocessing Anomalies. Bell System Technical Journal.</a></td><td>Adding processors can make a fixed set of work take longer as a whole. How much worse it gets has a bound.</td><td>No slot stays empty while an item is ready, so that there is something to use when the principal returns; using every slot is not the aim.</td><td>Theory or framework<br>2026-12-23</td></tr>
<tr><td><b>Amdahl</b> 1967<br><a href="https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf">Amdahl, G. M. (1967). Validity of the Single Processor Approach to Achieving Large Scale Computing Capabilities. AFIPS SJCC.</a></td><td>Processing that is serial by nature sets the limit of the whole. Effort spent on parallel speed is wasted unless serial speed rises by nearly as much.</td><td>Shrinks the serial parts (the principal's confirmations, integration, long checks), not the head count.<br><b>Where DDL differs:</b> The serial part Amdahl named was data management. Applying it to the principal's confirmations and to integration is DDL's own reading.</td><td>Theory or framework<br>2026-12-23</td></tr>
<tr><td><b>Blumofe &amp; Leiserson</b> 1999<br><a href="https://www.cs.utexas.edu/~venkatar/sys_perf_analysis/ws_theory.pdf">Blumofe, R. D., &amp; Leiserson, C. E. (1999). Scheduling Multithreaded Computations by Work Stealing. JACM.</a><br><a href="https://people.csail.mit.edu/matei/papers/2013/sosp_sparrow.pdf">Ousterhout, K., et al. (2013). Sparrow: Distributed, Low Latency Scheduling. SOSP.</a></td><td>A processor with nothing to do takes work from another processor chosen at random. Work moves less often than when busy processors push it out. Sparrow does not decide which worker gets a task until a worker can run it.</td><td>Each time a worker finishes, the next ready item starts. Nothing waits for a whole wave to finish.</td><td>Theory or framework<br>2026-12-23</td></tr>
<tr><td><b>Ananthanarayanan et al.</b> 2010<br><a href="https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Ananthanarayanan.pdf">Ananthanarayanan, G., et al. (2010). Reining in the Outliers in Map-Reduce Clusters using Mantri. OSDI.</a><br><a href="https://www.barroso.org/publications/TheTailAtScale.pdf">Dean, J., &amp; Barroso, L. A. (2013). The Tail at Scale. CACM.</a></td><td>Whether to restart a slow task or run it twice is decided from an estimate of the time left. One way is to defer the second request until the first has passed the 95th percentile of the expected time.</td><td>Running a check twice at once without an estimate is a way of working to avoid.<br><b>Where DDL differs:</b> Both are rules about cluster tasks and requests; applying them to running a check twice is an analogy.</td><td>Peer-reviewed empirical study<br>2026-12-23</td></tr>
<tr><td><b>Ananthanarayanan et al.</b> 2019<br><a href="https://lethain.com/static/blog/2019/eurosys19uber.pdf">Ananthanarayanan, S., et al. (2019). Keeping Master Green at Scale. EuroSys.</a></td><td>A queue that checks changes one at a time does not keep up with 1,000 changes a day. It predicts which combinations are likely to pass, chooses among them and builds them speculatively. Speculating on everything would waste most of the builds.</td><td>Only a choice that has a recommendation, can be undone and does not go outside goes ahead provisionally. Cards that do not overlap are built side by side.</td><td>Peer-reviewed empirical study<br>2026-12-23</td></tr>
<tr><td><b>Kim et al.</b> 2025<br><a href="https://arxiv.org/abs/2512.08296">Kim, Y., et al. (2025). Towards a Science of Scaling Agent Systems. arXiv:2512.08296.</a></td><td>In a comparison of 260 configurations, the change in results with multiple agents ranged from +80.8% on a task that can be divided (Finance Agent, centralized) to −70.0% on a task done in sequence (PlanCraft, independent). On coding tasks (SWE-bench Verified), every multi-agent form did worse than a single agent.</td><td>Writers are not added beyond the number of independent items.</td><td>Preprint<br>2026-12-23</td></tr>
<tr><td><b>Khatua et al.</b> 2026<br><a href="https://arxiv.org/abs/2601.13295">Khatua, A., et al. (2026). CooperBench: Why Coding Agents Cannot be Your Teammates Yet. arXiv:2601.13295.</a></td><td>When two agents cooperated, the success rate was on average 30% lower than when one agent did both parts. The agents were peers who talked to each other, with no lead and no integrator.</td><td>Workers do not talk to each other. A worker hands off only to the lead.</td><td>Preprint<br>2026-12-23</td></tr>
<tr><td><b>Geng &amp; Neubig</b> 2026<br><a href="https://arxiv.org/abs/2603.21489">Geng, J., &amp; Neubig, G. (2026). Effective Strategies for Asynchronous Software Engineering Agents. arXiv:2603.21489.</a></td><td>With a manager that plans, delegates and merges, going from two writers to four raised the results and going to eight lowered them (Commit0-Lite). On another task, going past two gained almost nothing. The cost rose, the elapsed time shrank little, and integration stayed serial.</td><td>Writers are kept to the number of ready items whose files do not overlap, two to four per lead. Spare slots go to checking and looking things up.<br><b>Where DDL differs:</b> The number two to four was not given by research; it is a rule DDL chose.</td><td>Preprint<br>2026-12-23</td></tr>
<tr><td><b>Lin</b> 2026<br><a href="https://cursor.com/blog/scaling-agents">Lin, W. (2026). Scaling long-running autonomous coding. Cursor.</a></td><td>Twenty agents coordinated through a shared file and locks fell to the throughput of two or three. The same report says that they later removed the integrator and ran hundreds of workers on one branch.</td><td>Workers are not coordinated by locks or a shared status file.<br><b>Where DDL differs:</b> DDL leaves integration to the lead. The second half of this report points the other way.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Kumar &amp; Pandey</b> 2026<br><a href="https://arxiv.org/abs/2610.15093">Kumar &amp; Pandey (2026). TurnCost: Turns, Not Observations. arXiv:2610.15093.</a></td><td>Of the input tokens, 98.6% came from the cache, and the number of turns explained 84% of the variation in cost. Switching models midway means reading the whole context again from the start. The analysis covers cost only.</td><td>Switching the model in the middle of a conversation is a way of working to avoid. A model is chosen for each role, and a new worker starts for each piece of work.</td><td>Preprint<br>2026-12-23</td></tr>
<tr><td><b>Yan</b> 2026<br><a href="https://cognition.com/blog/multi-agents-working">Yan, W. (2026). Multi-Agents: What's Actually Working. Cognition.</a></td><td>A review agent that shares no context beforehand found, on average, two defects per PR in PRs written by the same product, and about 58% of them were severe. These are numbers about the vendor's own product.</td><td>The reviewer does not see the writer's conversation and judges from the diff, the acceptance conditions and the design sections that give them their meaning.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Rajasekaran</b> 2026<br><a href="https://www.anthropic.com/engineering/harness-design-long-running-apps">Rajasekaran, P. (2026). Harness design for long-running application development. Anthropic Engineering.</a></td><td>Agents reliably skew positive when they grade their own work. Separating the one who makes from the one who judges is a strong lever.</td><td>One agent does not plan, carry out and judge at once. Where another model is available, that model does the checking.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>squad</b> 2026<br><a href="https://github.com/github/squad">GitHub. squad (github/squad).</a></td><td>Puts a team of agents with roles into the repository as files. Every agent reads the record of decisions before working; agents write to an inbox, and a coordinator records what it accepts.</td><td>Keeping the decisions in one place that every agent reads is the same.<br><b>Where DDL differs:</b> DDL's workers carry over no memory, and work only from the prompt that the lead builds from the design.</td><td>GitHub documentation or repository<br>2026-12-23</td></tr>
<tr><td><b>Rubber Duck (Copilot CLI)</b> 2026<br><a href="https://github.blog/ai-and-ml/github-copilot/github-copilot-cli-combines-model-families-for-a-second-opinion/">GitHub (2026). GitHub Copilot CLI combines model families for a second opinion. The GitHub Blog.</a></td><td>After the plan, after a complex implementation and before the tests run, a model from another family gives its opinion as an independent reviewer. In GitHub's own evaluation on one benchmark, it closed 74.7% of the gap to a higher-end model.</td><td>Checking is given, in principle, to the other host's model.</td><td>GitHub documentation or repository<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

### 2.6 Handing Development to AI

In the two years from 2025, methods for handing development to AI appeared from three directions: writing a spec before building, designing the environment around the agent, and designing what the model is shown. DDL was born in the same period, on the same tools. The difference lies in what is carried past a session, and in who approved it.

#### Spec-Driven Development

Spec-driven development (SDD) is not one method; even among the tools GitHub Spec Kit, Kiro and Tessl it differs widely. Böckeler distinguishes three levels.

> All SDD approaches and definitions I've found are spec-first, but not all strive to be spec-anchored or spec-as-source.
>
> ([Böckeler, Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl, 2025](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html))

Opinion is also divided on whether the spec or the code is the source of truth. Spec Kit's document on its philosophy takes the spec as the truth and calls code generated output. Thoughtworks's explanation says that the executable code remains the source of truth to be maintained. Spec Kit's guide does not settle how to keep the spec once requirements change; it lists four ways and makes none of them the default.

**Three levels of spec-driven development (Böckeler, 2025), and where DDL stands**

![The three levels of spec-driven development drawn as stairs. From the bottom: spec-first writes the spec first and uses it for the task; spec-anchored keeps the spec after the task for evolution and maintenance; in spec-as-source people edit only the spec and never touch the code. DDL writes first, as spec-first does, and differs from the upper two in that the body of an experience that has been built can move to the history, and in that what it rests on is neither the document nor the code, but the experience in use.](../../assets/philosophy/levels.en.svg)

The three steps on the left are the article's definitions. The right is where DDL stands; in writing first it is the same as spec-first. What stays in DDL's design is the current experience, the binding decisions, the design not yet built and the validation that stays in use. The body of an experience that has been built can move to the history.

#### AI-DLC

AI-DLC is a method set out by AWS in which AI makes a plan and returns questions, and people verify before the implementation. It has three phases, Inception, Construction and Operations, and its unit of iteration is a stretch of hours to days called a bolt (AWS, 2025). The paper that defines the method has large or regulated organizations in mind, with several teams working together ([Raja SP (AWS), AI-Driven Development Lifecycle (AI-DLC) Method Definition](https://prod.d13rzhkk8cj2z0.amplifyapp.com/aidlc.pdf), p. 2).

> All artefacts generated (intents, user stories, domain models, or test plans) are persisted and serve as a "context memory" that the AI references across the lifecycle.
>
> ([Raja SP (AWS), AI-Driven Development Lifecycle (AI-DLC) Method Definition](https://prod.d13rzhkk8cj2z0.amplifyapp.com/aidlc.pdf), p. 4)

AI-DLC also redefines the terms of agile (AWS, 2025): a sprint becomes a bolt, and an epic a unit of work. In Inception, the team gathers for mob elaboration, verifies the AI's questions and proposals, and turns the business intent into requirements and units of work. In Construction, mob construction has the team answer technical choices while the design, the code and the tests are made. In Operations, under the team's oversight, the accumulated context is used to manage infrastructure and deployment.

#### Harness Engineering

On the harness side, patterns for long-running agents were shown. The first session sets up the environment, and each later session reads a progress file and the git history before it starts on the next entry of a feature list (Anthropic, 2025). A report from OpenAI says that three to seven engineers, in five months, made about a million lines, documentation and tooling included, and about 1,500 pull requests, with no code written by hand. People set the direction and agents execute. The engineers' work is to design the environment, specify intent and build feedback loops. The record is the documentation in the repository, and the agents write that too.

> Humans steer. Agents execute.
>
> ([Lopopolo, Harness engineering: leveraging Codex in an agent-first world, 2026](https://openai.com/index/harness-engineering/))

#### What Is Carried Past a Session

Setting these methods side by side by what they keep, who writes it and who approves it gives this table.

**What is carried past a session, who writes it and who approves it**

| Method | What it keeps | Who writes it | Where a human approves | After the build |
|---|---|---|---|---|
| Spec-driven development | The spec | An agent drafts it from a person's description | The review of the spec | Depending on the form: thrown away, kept up, or the only thing people edit |
| AI-DLC | All artifacts, such as intents, stories, designs and test plans | AI | People verify, choose and confirm | Kept, and AI goes on referring to them |
| A harness for long-running agents | A progress file, a feature list, the git history | The agent | The article does not say | Updated each session |
| Development written by agents (OpenAI's report) | The documentation and code in the repository | The agent. People give the intent | People may look at a pull request, but do not have to | Agents keep it in order |
| A harness's automatic memory | Notes the agent writes itself | The agent | Nowhere. It is treated as context, not as enforced configuration | Part of it is loaded at the start of the next session |
| DDL | The design the principal agreed to: the experience, the binding decisions, the conditions for being done | The human and the LLM. Only what the principal agreed to goes into main's design | The experience sentences and their outlook, the plan and its mandate, the build pitch | The body of an experience that has been built can move to the history |

Every method keeps a record past the session. The difference lies in the third and fourth columns. DDL's design keeps only what the principal approved, and it does not replace the other records. The agent's progress is not copied into the design, and a binding decision is not left only in the agent's memory.

Of everything a harness records and specifies, DDL takes on the part the principal must agree to: the experience, the decisions that bind it, and the gates where the principal looks.

#### Context Engineering

The third direction is what the model is shown. Anthropic's applied AI team called this context engineering.

> Context, therefore, must be treated as a finite resource with diminishing marginal returns.
>
> ([Anthropic, Effective context engineering for AI agents, 2025](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents))

The same article recommends looking for the smallest set of high-signal tokens, using summaries, notes and multiple agents for long work, and retrieving things just in time. Agent Skills apply this to instructions: at startup only the name and description of each skill are loaded, the body is read when it is relevant, and the bundled files when they are needed. Manus reports using the file system as context that has no size limit, persists, and can be operated by the agent itself. The same report also describes keeping failed attempts in the context instead of erasing them, and rewriting the objectives again and again at the end of the context.

**What is loaded, and when: Agent Skills and DDL**

<table>
<tr><th width="131">When</th><th width="253">Agent Skills (Anthropic, 2025)</th><th width="314">DDL</th><th width="314">The mechanism that supports it in DDL</th></tr>
<tr><td>At the start, always</td><td>The name and description of every installed skill</td><td>The instruction file and the outline of the design. The outline holds heading sentences and line numbers</td><td>The gate derives the outline from the design and rewrites it on every change. What loads at the start has a limit, and a conversation that exceeds it says so at its start</td></tr>
<tr><td>When it is used</td><td>The body of the relevant skill</td><td>The command that was called, and the entry of the protocol. An operation is read right before the action, that one only</td><td>The build folds each host's implementation into each operation, so one file is enough for one action</td></tr>
<tr><td>When it is needed</td><td>The bundled files the body points to</td><td>The body of a section of the design, looked up by line number and read in the original. A worker reads only what its prompt names</td><td>On Claude Code, a worker starts without the instruction file and the outline: its role's definition leaves them out when the lead starts it, and a setting given at the start does when the gate's runner starts it. On Codex, a worker starts without the list of skills, memories, apps and plugins, and one the gate's runner starts there gets no outline either. The lead builds the prompt from the design</td></tr>
<tr><td>Long output</td><td>The article does not say</td><td>The output is kept whole, and only the exit status, the counts and the failing lines return to the conversation</td><td>The gate's keep saves the whole output and its hash in the ledger. Most of the gate's other commands also save their own output whole in the ledger when it is above the command's limit (8,000 bytes at most), and what they print says where the whole is</td></tr>
</table>

DDL uses the same idea from the principal's side. What the model sees before it acts is decided from the design the principal agreed to.

The harnesses document what they load. Claude Code loads the user and project instruction files and its automatic memory at session start, and loads a command when it is invoked. After a compaction the conversation is summarized, while the project instruction file and the automatic memory are re-injected from disk (Anthropic, 2026). Codex reads the AGENTS.md chain once per run before any work, and lists skills by name and description (OpenAI, 2026).

In DDL, context engineering is done from the principal's side. The question "what should the model see before it acts" splits into three: what is always in context, what loads when a command runs, and what the lead packs for each worker.

**What is loaded, when, and by whom**

<table>
<tr><th width="171">Layer</th><th width="385">Content</th><th width="314">Loaded</th><th width="142">Owner</th></tr>
<tr><td>Instruction file (<code>CLAUDE.md</code>, <code>AGENTS.md</code>)</td><td>How to work here: protocol lookup, global constraints, the detections that apply everywhere</td><td>At session start. Claude Code re-injects the project file after a compaction</td><td>Human</td></tr>
<tr><td>Design (<code>design.md</code>)</td><td>What the principal agreed to: Experience, Binding Decisions, Direction, Acceptance Gates, principles, scopes, validation, the Turn contract</td><td>At session start, as its outline. On Claude the instruction file imports the outline's file; on Codex the <code>hook</code> injects it. A section's body is read in the original before work that touches the section. Where the instruction file's line names <code>design.md</code> itself, the whole loads</td><td>Human and LLM, through the loop</td></tr>
<tr><td>History file (<code>design-history.md</code>)</td><td>How the design got here: the principal's words in full with their confirmation IDs, the retired stages and gates with their plan lines and results, the bodies of experiences moved there</td><td>Not at session start; read when a reason or a source is needed</td><td>Human and LLM, through the loop</td></tr>
<tr><td>Protocol and commands</td><td>How a command runs. The protocol is written as an instruction-set reference in two tiers: an entry, which holds the instruction set and a reading map, and nine operations with the same eight sections. Differences between hosts are kept only in the implementations under <code>hosts/</code>, and <code>tools/build.py</code> generates both hosts' layouts from one source tree. Commands reference the protocol and never copy it</td><td>When invoked, a command reads the entry and, right before an action, the one operation that action needs. It uses the project copy where there is one, else the user-level copy</td><td>Methodology</td></tr>
<tr><td>Worker prompt</td><td>The assignment, the paths, the principles, the Binding Decisions, the Direction stage, the approved scope, the acceptance conditions, and the names of what to read</td><td>When the lead fans out</td><td>Lead, from the design</td></tr>
<tr><td>Automatic memory, compaction summaries, progress files</td><td>The agent's working state</td><td>By the harness</td><td>Agent; never a source of decisions</td></tr>
</table>

Context is a budget, and what keeps a budget is a mechanism, not carefulness. Its quantity falls into four layers, the material a session starts with, the material read on call, the traffic of the work and the children, and each layer has its own way of staying small and its own number.

**The four layers, how each stays within budget, and where the number shows**

<table>
<tr><th width="121">Layer</th><th width="182">What it holds</th><th width="405">How it stays within budget</th><th width="304">Where the number shows</th></tr>
<tr><td>Start-up material</td><td>The design, the instruction files, the list of skills, the tool definitions</td><td>Of the design, what loads at the start is its outline. The gate derives the outline from the design mechanically, so nobody writes it by hand a second time. It holds Intent, each scene's opening and the heading sentences of its items, all the Binding Decisions, the current Direction and Acceptance Gates, the scopes, and one sentence per principle. A design without heading sentences, or a small one whose outline would hardly differ from the whole, loads whole</td><td>The start-up section of DDL's diagnostic script (<code>bin/doctor.sh</code>) and the gate's <code>context --check</code>. Both compare what loads with the gate's limits</td></tr>
<tr><td>Material read on call</td><td>The protocol, the commands, a scene's body</td><td>The operations are cut by action, and a command reads only the operations its own actions need, when they are not in context. The list of what each command reads is derived from the command's own sentences, and its total has a limit. A scene's body is not in this total</td><td><code>tools/check_ddl.py</code>, per command and host</td></tr>
<tr><td>Traffic</td><td>The output of commands, the files read, the code passed to commands, the workers' reports</td><td>The checks of the design run through the gate's <code>validate</code>, which runs only those whose inputs changed. By rule, other checks, tests and builds go through <code>keep</code>. Both leave the whole output in the ledger and return to the conversation the lines a decision needs. Most of the gate's other commands have a limit on what one call prints, never above 8,000 bytes: a longer output is saved whole in the ledger and printed cut, with where the whole is. A few, whose reader needs the whole, are never cut. The answers to a Turn's commands leave out what the call itself named, such as the Run, the item and the version. Sources are searched first and then read by range</td><td>The <code>Traffic</code> line of a Run's report (<a href="#9-metrics">§9</a>)</td></tr>
<tr><td>Children</td><td>What each worker uses in its own conversation</td><td>A worker starts with its role's contract and its tools only, and its prompt names what it reads. On Claude Code the role also sets the model, the effort and the size at which the worker's conversation is summarized: <code>explorer</code> runs on Sonnet at medium and <code>worker</code> on Opus at high, both summarized at 200,000 tokens. On Codex the principal's own model and effort hold, and a worker starts without the list of skills, memories, apps and plugins. One that the gate's runner starts there also gets no outline, is summarized at 250,000 tokens and takes in at most 4,000 tokens of a tool's output</td><td>The workers' part of the <code>Context</code> line (<a href="#9-metrics">§9</a>)</td></tr>
</table>

Four consequences follow.

- **Retiring a section frees budget.** Once a finished Direction or accepted Acceptance Gates move to the history file, later sessions need not carry them in context, and design.md keeps only the current design, in the present tense. That finished stages and conditions move to the history is also a context rule.
- **The limits of the design do not rise.** When it is full, what the work taught still goes in, and in the same change something else goes out. A sentence leaves only when one that stays carries its essence, and the history file holds it whole beside that one. The gate lists what went in, what went out and what carries it. An Experience sentence the agent added is shown whole with its source (what the principal said, a record of use, or the code alone) and does not count as agreed until the principal has seen it. Whether several sentences become one is the principal's decision.
- **The conversation is not durable.** A compaction summary is not a user message and approves nothing. Where the project's own settings give the lead's model DDL's value for `autoCompactWindow` (400,000 tokens, the host's default), the gate does four things around the summary. When one tenth is left before the size at which the conversation is summarized (the seam), the gate tells the lead once to write on the Card what it decided and has not written there. Before the summary it tells Claude Code what to keep: first, word for word, what the principal said only in the conversation. After the summary it gives the conversation a handover, the state of its Cards read from the ledger and Git. At the end of the first turn after it, the principal reads in one line how many of their sentences were kept and, in the first such line of a conversation, the Card the work goes on from. On Codex only the handover and that line work: Codex takes no instruction for its summary, its lead gets no notice before it, and the value that counts is the one the project's Claude settings (`.claude/settings.local.json`, then `.claude/settings.json`) hold for a Claude model. With no value in the project's settings, with another value there (`auto` included), or with a value only in the principal's user settings, none of the four works for that model. The install writes no such value and changes none. In a Symphony project, `/draft #<n>` or `/realize #<n>` (Codex: `$draft #<n>`, `$realize #<n>`) typed in a cleared or new conversation brings that Card's handover at any setting, and the first reply says the next step. The agent goes on from the handover, or from the ledger and Git where there is none, and from the outline and the files, never from memory, and rereads in the original only the operations and scenes it needs. If the report that asked for approval is no longer in context verbatim, the agent rebuilds it and asks again. Whatever the principal approves is therefore written down at once, and before the lead stops to wait, it writes on the Card why, the next step and where what it made is.
- **Memory is not agreement.** A decision that exists only in automatic memory is a proposal until the design records it.

#### Instructions and Mechanisms

A harness now executes part of the protocol itself. Claude Code and Codex both offer lifecycle `hook`s that run a script before a tool call or at session start, agent definitions that fix what a worker may do, imports or injections that load a file into every session, and permission rules that stop before an outward action (Anthropic, 2026; OpenAI, 2026). In DDL the commands and the protocol state the rule, the implementations under `hosts/` say how each runtime carries it out, and a small adapter per runtime holds the mechanism itself.

Four directives have such a mechanism:

| Directive | Rule | Mechanism |
|-----------|------|-----------|
| `+++STOP` | Report what is to be decided and wait for explicit approval; until then nothing changes and no worker starts | The `hook` before a tool call finds a pending report from the prepared report, a question that carries its confirmation ID, or `+++DDL_REPORT`. Until a human answer, a typed message or an approved plan arrives, it lets through only known reads, the gate's own preparation and the prepared question, and denies edits, worker starts, a question that differs from the prepared one, and unknown calls. A completion notice, a scheduled prompt, or a message from another conversation or agent does not end the wait |
| Phase 0 | The outline of the design is in context before any work, and a section's body is read in the original before work that touches the section | The gate derives the outline from the design and keeps it in a file under `.ddl/outline/`; the import in the instruction file (Claude) or the injection by the `hook` (Codex) loads it. A command that finds neither the outline nor design.md in context reads design.md itself |
| `+++SWARM` `type:` | A read-only worker edits nothing, and no worker starts workers | Agent definitions named `explorer` and `worker` in both runtimes. On Claude the definition lists the tools each role may use, so `explorer` has no editing tool and neither role can start an agent. On Codex no key was found that narrows a role's tools, and there the instruction keeps them in bounds |
| `+++NEVER` (outward actions, attribution) | A push needs the principal's answer to a Git review bound to its contents, and commits carry no AI attribution | The `hook` allows only the reviewed commit and push, a commit that a mandate's `commit` covers, and a Card's branch and pull request that its `pr` covers, and denies what does not match the review. Other outward actions are left to the harness's own permission prompt. Claude turns attribution off through a setting; Codex adds none |

Three rules make these mechanisms part of DDL.

- **Only what can be checked mechanically is enforced.** The gate reads the recorded question and answer, never a thinking block or a reasoning item. Whether an answer approves the report is for the agent to judge. The static checks are not a sandbox that isolates what arbitrary scripts or settings do, and they do not reach aliases, arbitrary programs or input to a process already running.
- **The rule does not change with the mechanism.** Where the adapter is absent or disabled, the same rules apply to the same commands as instructions. The adapter adds only enforcement.
- **The principal moves the loop with the same actions in every runtime.** The places to stop, the way to approve and what is written in the design are the same. What differs between runtimes is how much the harness catches when the agent strays from a rule, and that difference is recorded in the dated Observed rows of the implementations.

The mechanisms work only in a DDL project, one whose instruction file has the line `→ DDL-PROTOCOL`. In any other project the `hook` returns at once and Git runs as usual. A project used from both hosts carries an instruction file for each. Where the running host's instruction file is missing, the `hook` says so at session start, and the gate's `status` and the diagnostic script name the missing file.

The question carries what is to be decided because a host's record may keep the report only in a form the gate does not read, while the question and its answer are recorded verbatim. Whether a question screen can be used depends on the host, its mode and its version. The gate does not count choices that the host returned after an idle timeout as the principal's input. Where no screen can take an approval, the agent does not fall back to typed choices; it explains the limitation and stops. The hosts and versions checked are in the [native question observations](../maintainers/README.md#native-question-observations).

#### The Words of the Sources, and Their Form in DDL

| The words of the sources | Its form in DDL | The mechanism that runs it |
|---|---|---|
| Automatic memory is notes Claude writes itself. It is treated as context, not as enforced configuration<br>"Auto memory: notes Claude writes itself" (Claude Code documentation) | Automatic memory is a recall layer. A decision found only there remains a proposal until the design records it | A report shows the principal, as premises, decisions found only in memory and technology found in the code. They become binding decisions only when the principal gives a reason |
| Treat memories as a useful recall layer, and do not make them the only source of rules that must always apply<br>"Treat memories as a helpful recall layer, not as the only source for rules that must always apply." (Codex documentation) | What must always apply goes in the design and the instruction file in the repository | Every session, every agent and either harness reads the design as the same file |
| Humans steer and agents execute<br>Lopopolo, 2026 | The principal says what experience they want, says what they notice in use, and decides, and the lead gives the agreed experience a form. But a record written by an agent is not taken as the truth: only what the principal agreed to goes into the design | A plan's mandate does not reach edits of the design and its history even when a path names them; those are left to the harness's permission prompt. A Turn's lead may edit the design files its mandate names, but not the Turn contract |
| A later session reads the progress file and the git history before choosing its work<br>Anthropic, 2025 | A conversation brings main in at its start and says in one line each the other conversations running and their Cards. After a summary or a resume, or when `/draft #<n>` or `/realize #<n>` is typed in a cleared or new conversation, it goes on from the gate's handover where there is one, the outline, the ledger, the passed marks and git, never from memory | At the boundaries of a conversation, the gate tells it in one line the time, the questions waiting and the other conversations. The ledger is inside the project, in a place that is not committed to git |
| All artifacts are persisted, and AI refers to them<br>Raja SP (AWS), AI-DLC Method Definition | design.md holds only the current design, in the present tense. Finished stages and conditions move to the history, and an experience that has been built can keep only its heading sentences, its body moved to the history | The step that closes the work does the retiring. The outline loaded at the start has a limit, and a conversation that exceeds it says so at its start |
| SDD writes too much text at the design stage<br>"SDD produces too much text, especially in the design phase." (Marmelab, 2025) | What is written first is the user-side experience, not the details of the implementation. What is decided by looking is shown as an opened sample, not as text | When internal workings are written in an experience, the command that writes the experience detects it |

#### Comparison with the Three Methods

The methods share a background: unstructured AI coding (vibe coding) does not last as the scale grows. Each structures the relationship between human and AI in a different way.

<table>
<tr><th width="133">Aspect</th><th width="293">SDD</th><th width="293">AI-DLC</th><th width="293">DDL</th></tr>
<tr><td>Origin</td><td>Product development</td><td>Enterprise development</td><td>Research and exploratory development</td></tr>
<tr><td>Problem it addresses</td><td>Without a spec, AI writes code that differs from the intent</td><td>Adding AI only as an assistant limits what it can do and reinforces old inefficiencies</td><td>Things are built before the experience is in words, and what was agreed is lost when a conversation ends</td></tr>
<tr><td>AI role</td><td>Makes the plan and the code from the spec</td><td>Makes the plan, returns questions and proposes artifacts</td><td>An equal partner in thinking, and as the lead the one who executes</td></tr>
<tr><td>Human role</td><td>Writes or reviews the spec</td><td>Verifies, chooses and confirms</td><td>Says what experience they want, says what they notice in use, and decides</td></tr>
<tr><td>Direction</td><td>From spec to code. Whether the code flows back into the spec depends on the form and the team</td><td>AI proposes, and people verify before the implementation</td><td>Both ways between the design and the code</td></tr>
<tr><td>Knowledge flow</td><td>From spec to code</td><td>From AI's artifacts to people's verification, then into the context of the next phase</td><td>Back and forth between the thinking behind the design and the implementation</td></tr>
<tr><td>Iteration unit</td><td>A spec per feature</td><td>A bolt (hours to days)</td><td>One Card and its pull request. Reflect has no fixed cadence</td></tr>
<tr><td>Handling of documents</td><td>Depending on the form: thrown away, kept up, or the only thing people edit</td><td>All of them kept, and AI goes on referring to them</td><td>The current experience and the binding decisions stay, and what use teaches corrects both the words and the code. The body of an experience that has been built can move to the history</td></tr>
<tr><td>Scale assumed</td><td>A team with a product spec</td><td>Several teams in a large or regulated organization</td><td>An individual or a small team (1 to 5)</td></tr>
</table>

The rows on the problem and the roles sum up each article and document in DDL's words.

#### Technology Choice

Spec Kit keeps technology out of the spec: the specify step settles what to build and why, and the plan step settles the stack. DDL writes the experience and the technology in separate sections of the same Draft, and asks why each technology binds the experience.

- **What binds**: a technology the principal names with a reason becomes a Binding Decision. There are three reasons: the experience depends on it, an external constraint requires it, or the principal says that they prefer it.
- **What does not bind**: an LLM's proposal, a technology named without a reason, and a delegated choice are listed under the table as `Unbound:` lines. A delegated line moves into the table only when `/realize` states its pick and the reason in its plan and the principal approves that plan. For a line that awaits a choice, `/realize` asks the principal to pick.
- **The design wins**: an approved decision takes precedence over the arguments of later commands. When an argument names a different technology, that is a change to a Binding Decision, so the command stops there.
- **Technology already in the code**: it is shown in reports as an existing premise and not recorded in the design. It becomes a Binding Decision only when the principal gives a reason.

#### Using Them Together

These methods occupy different layers and can coexist.

- Inside DDL's Realize you can write a spec in the style of SDD. Writing a spec before the implementation is one way to Realize.
- AI-DLC's mob elaboration can take in DDL's Reflect and feed what implementation finds back into the requirements.
- DDL handles changes to the design principles themselves, made through implementation, in a fixed step (Reflect). Methods that keep specs or requirements can add this step too.
- A harness's memory (progress files, automatic memory) holds the agent's working state; the design holds what the principal agreed to.

#### Where DDL Differs, and Limits

DDL suits exploratory development by a few people. Where an audit trail and clear accountability are required, AI-DLC, which fixes the roles so that AI proposes and people approve and which keeps every artifact, may fit better. These methods occupy different layers and can coexist: a spec in the style of SDD can be written inside DDL's implementation step.

Most works of this stream are articles and product documentation by the companies that make the tools. OpenAI's report itself says that how far an agent can carry a feature from end to end depends heavily on the structure and tooling of that repository, and that this should not be assumed to generalize without a similar investment, at least not yet. Product documentation gets rewritten, so the sentences quoted here are as they were read on 23 December 2026.

<details>
<summary>Works of this stream</summary>

<!-- works: ai -->

<table>
<tr><th width="263">Work</th><th width="314">What it says</th><th width="303">What DDL takes, and where it differs</th><th width="132">Kind of evidence, date checked</th></tr>
<tr><td><b>Spec-driven development (SDD)</b> 2025<br><a href="https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html">Böckeler, B. (2025). Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl. martinfowler.com.</a><br><a href="https://www.thoughtworks.com/en-us/insights/blog/agile-engineering-practices/spec-driven-development-unpacking-2025-new-engineering-practices">Liu, S. (2025). Spec-Driven Development: Unpacking one of 2025's key new AI-assisted engineering practices. Thoughtworks.</a><br><a href="https://github.com/github/spec-kit">GitHub (2025). Spec Kit.</a></td><td>Write the spec before the code and have AI implement it. There are three levels: spec-first, where the spec is written first and used for the task; spec-anchored, where the spec is kept after the task; and spec-as-source, where people edit only the spec. Whether the spec or the code is the source of truth differs by tool and by author.</td><td>Writing before the code is the same. A spec in the style of SDD can also be written inside DDL's build stage.<br><b>Where DDL differs:</b> In DDL, the body of an experience that has been built can move to the history. What DDL rests on is neither the document nor the code, but the experience in use.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>Marmelab</b> 2025<br><a href="https://marmelab.com/blog/2025/11/12/spec-driven-development-waterfall-strikes-back.html">Zaninotto, F. (2025). Spec-Driven Development: The Waterfall Strikes Back. Marmelab.</a></td><td>SDD recalls the waterfall, which asked for a mass of documents before the code. The design phase produces too much text, and the method is hardly usable on a large existing codebase. This is one practitioner's opinion.</td><td>What is written first is the experience of the user's side, not the details of the implementation. design.md holds only the current design, and finished stages and conditions move to the history.</td><td>Conceptual paper or practitioner’s writing<br>2026-12-23</td></tr>
<tr><td><b>AI-DLC (AWS)</b> 2025<br><a href="https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/">Raja SP et al. (2025). AI-Driven Development Life Cycle: Reimagining Software Engineering. AWS DevOps Blog.</a><br><a href="https://prod.d13rzhkk8cj2z0.amplifyapp.com/aidlc.pdf">Raja SP (AWS). AI-Driven Development Lifecycle (AI-DLC) Method Definition.</a></td><td>AI makes a plan and asks questions back, and people validate before it implements. There are three phases (Inception, Construction, Operations), and the unit of iteration is a bolt of hours to days. Every artifact is saved and becomes a context memory that the AI refers to. It is meant for large or regulated organizations with many teams.</td><td>The shape is shared: AI proposes and the human decides.<br><b>Where DDL differs:</b> AI-DLC saves every artifact the AI makes. DDL keeps only the design the principal agreed to, and the body of an experience that has been built can move to the history. DDL suits exploratory development by a few people.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Anthropic (harnesses)</b> 2025<br><a href="https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents">Young, J. (2025). Effective harnesses for long-running agents. Anthropic Engineering.</a></td><td>The first session sets up the environment, and each later session reads the progress file and the git history before it takes the next item on the feature list. The agent writes the records, and the article describes no step where a human approves them.</td><td>DDL enforces through what the harness offers (hooks, instruction-file imports, agent definitions) and builds no resident program.<br><b>Where DDL differs:</b> A harness keeps the state of the agent's work; DDL keeps what the principal agreed to. The agent's progress is not copied into the design, and a binding decision is not left only in the agent's memory.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Anthropic (context)</b> 2025<br><a href="https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents">Anthropic (2025). Effective context engineering for AI agents. Anthropic Engineering.</a></td><td>Context must be treated as a finite resource with diminishing marginal returns. Look for the smallest set of high-signal tokens, and fetch the rest when it is needed.</td><td>What is loaded at the start is the outline of the design, and only the part of the protocol that the called command needs is read. In DDL, context engineering is done from the principal's side.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Agent Skills</b> 2025<br><a href="https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills">Anthropic (2025). Equipping agents for the real world with Agent Skills. Anthropic Engineering.</a></td><td>Only the names and descriptions of skills are loaded at the start; the body is read when it is relevant, and the attached files when they are needed.</td><td>Commands are shipped as skills, and an operation of the protocol is read right before the action, that one only.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Ji (Manus)</b> 2025<br><a href="https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus">Ji, Y. (2025). Context Engineering for AI Agents: Lessons from Building Manus. Manus.</a></td><td>Uses the file system as a context that has no size limit, persists and can be operated by the agent itself. Wrong turns stay in the context, and the goal is rewritten at its end.</td><td>Long output is kept in full in the ledger, and only the exit status, the counts and the failing lines return to the conversation.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Lopopolo</b> 2026<br><a href="https://openai.com/index/harness-engineering/">Lopopolo, R. (2026). Harness engineering: leveraging Codex in an agent-first world. OpenAI.</a></td><td>Humans steer. Agents execute. In five months, three to seven engineers made about a million lines, documents and tools included, and about 1,500 PRs with no code written by hand. The record is the documents in the repository, and agents write those too.</td><td>The principal says what experience they want, says what they notice in use, and decides, and the lead gives the agreed experience a form.<br><b>Where DDL differs:</b> DDL does not take a record written by an agent as the source of truth; only what the principal agreed to goes into the design.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Claude Code documentation</b> 2026<br><a href="https://code.claude.com/docs/en/memory">Anthropic (2026). How Claude remembers your project. Claude Code documentation.</a></td><td>Instruction files are instructions a human writes; automatic memory is notes Claude writes itself. Both are treated as context, not as enforced configuration. After a summary, the project's instruction file and automatic memory are loaded again from disk.</td><td>One line in the instruction file imports the outline of the design, so the agreement is at hand from the start of a session. Automatic memory is treated as a recall layer.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Codex documentation</b> 2026<br><a href="https://learn.chatgpt.com/docs/customization/memories">OpenAI (2026). Memories. Codex documentation.</a><br><a href="https://learn.chatgpt.com/docs/agent-configuration/agents-md">OpenAI (2026). Custom instructions with AGENTS.md. Codex documentation.</a></td><td>Recommends putting required guidance in AGENTS.md or in documents in the repository, treating memories as a helpful recall layer, and not making them the only source for rules that must always apply.</td><td>A decision found only in automatic memory remains a proposal until the design records it.</td><td>Vendor report or product documentation<br>2026-12-23</td></tr>
<tr><td><b>Spec Kit</b> 2025<br><a href="https://github.com/github/spec-kit">GitHub. Spec Kit (github/spec-kit), README.</a><br><a href="https://github.com/github/spec-kit/blob/main/spec-driven.md">GitHub. Spec-Driven Development (spec-driven.md).</a><br><a href="https://github.com/github/spec-kit/blob/main/docs/how-to/persisting-specs.md">GitHub. Persisting specs (docs/how-to/persisting-specs.md).</a></td><td>A toolkit that gives AI coding agents structured processes, templates and documented outcomes. It goes through constitution, specify, clarify, plan, checklist, tasks, analyze, implement and converge. Its philosophy document takes the spec as the source of truth, but its guide leaves it to the team how to keep specs. It supports 41 agents, and 1.0.0 came out in August 2026.</td><td>Writing before building, asking only about what is missing, and working the code against the intent until they agree are the same.<br><b>Where DDL differs:</b> What DDL rests on is neither the document nor the code, but the experience in use. It records the principal's approval with its scope and expiry, lets the gate enforce the rules a machine can check, and runs a review of each delivered version, in principle by the other host's model. For work that starts with /draft, the experience sentences and the plan are agreed before it is built. In Spec Kit, the gates of the workflow keep the chosen answer (approve or reject) in the record of the run, but no scope or expiry was found, nor a step where another model checks. Spec Kit has a breadth that DDL lacks (41 agents, extensions, three processes).</td><td>GitHub documentation or repository<br>2026-12-23</td></tr>
<tr><td><b>Copilot Memory</b> 2026<br><a href="https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory">GitHub Docs. About GitHub Copilot Memory.</a><br><a href="https://github.blog/ai-and-ml/github-copilot/building-an-agentic-memory-system-for-github-copilot/">Gazit, T. (2026). Building an agentic memory system for GitHub Copilot. The GitHub Blog.</a></td><td>Copilot makes memories by itself as a by-product of its work, saves them with citations, and checks the citations before use. The documentation says that this check is not a guarantee. Memories are shared across Copilot's products and expire after 90 days by default. It recommends writing important rules in the instructions a human writes.</td><td>The line between memory and the rules a human writes is the same.<br><b>Where DDL differs:</b> DDL makes the human's side a single design and keeps the evidence that it was approved.</td><td>GitHub documentation or repository<br>2026-12-23</td></tr>
<tr><td><b>Agentic Workflows</b> 2026<br><a href="https://github.blog/changelog/2026-10-28-github-agentic-workflows-generally-available/">GitHub (2026). GitHub Agentic Workflows generally available. GitHub Changelog.</a></td><td>An agent runs automations written as natural-language Markdown inside Actions. By default it is read-only, and writes go only through fixed exits.</td><td>The idea that an operation which goes outside passes only through a fixed exit is the same.</td><td>GitHub documentation or repository<br>2026-12-23</td></tr>
</table>

<!-- /works -->

</details>

## §3 What GitHub Ships, and DDL

From August 2025 to December 2026, GitHub released a number of things that deal, from different angles, with the same place as DDL. The most important is Spec Kit. This section puts Spec Kit at the center and then looks at Copilot itself, its memory, and the prototypes of GitHub Next. All of them were checked by reading the documentation and the repositories on 23 December 2026.

| When | What | What it deals with |
|---|---|---|
| August 2025 | Spec Kit (1.0.0 in August 2026) | The steps from spec to implementation, and their templates |
| October 2025 | The announcement of Agent HQ. Other companies' agents arrived in February 2026 | Assigning and following the agents of several companies in one place |
| January 2026 | Copilot Memory (generally available in October) | Memory that the agent builds and curates itself |
| February 2026 | squad. Claude and Codex run on GitHub (public preview) | A team of agents kept in the repository, and the record of its decisions |
| April 2026 | Copilot cloud agent. Rubber Duck | An agent that investigates, plans and builds. A second opinion from a model of another family |
| September 2026 | Chopin (GitHub Next) | A planning document shared by people and agents, and a record of decisions |
| October 2026 | lever. General availability of Agentic Workflows. General availability of Copilot's approvals. Dreaming. Automations that learn from results | The feedback loop and levels of autonomy. Curating memory, and proposing changes to instructions |
| December 2026 | PDD Kit is open-sourced. Spec Kit v1.5.1 | Turning a plan into a formal specification and binding the code by proof |

Spec Kit comes first (3.1), then Copilot's agent and its memory (3.2, 3.3), lever (3.4) and three tools that face the question of how decisions are handled (3.5). At the end, all of it is set side by side (3.6, 3.7).

### 3.1 Spec Kit: Spec, Plan, Tasks, Implementation, Convergence

The best known of GitHub's things is Spec Kit. It was released in August 2025, and 1.0.0 came out on 21 August 2026. As of 23 December 2026 the latest version is v1.5.1, it has 156,654 stars and supports 41 coding agents, and Claude Code and Codex both run from one source.

> Spec Kit is an open source toolkit that gives AI coding agents structured processes, reusable templates, and documented outcomes.
>
> ([github/spec-kit, README](https://github.com/github/spec-kit))

After a constitution (the principles), written once per project, the spec-driven process goes through specify, clarify, plan, checklist, tasks, analyze, implement and converge, in that order. Only specify is required before the plan; clarify, checklist and analyze are quality gates. In today's Spec Kit, spec-driven development is one of three processes, beside bug fixing and idea assessment.

The document on its philosophy rests on something other than DDL does.

> Specifications don't serve code—code serves specifications.
>
> ([github/spec-kit, spec-driven.md](https://github.com/github/spec-kit/blob/main/spec-driven.md))

The guide, however, does not settle how to keep the spec after the build. It names four ways (Flow-Back, Flow-Forward, Living Spec, Constitution-Only) and says that none is the default and none is required. The fourth takes the spec of a feature out of maintenance once the feature has shipped, and Spec Kit's own repository chooses this one. In DDL, the current experience and the binding decisions stay, and finished stages and conditions move to the history. The body of an experience that has been built can move there too.

**The spec-driven steps of Spec Kit, and the flow of DDL**

![Above, the steps of Spec Kit: constitution, specify, clarify, plan, checklist, tasks, analyze, implement and converge; clarify asks up to five questions, and implement asks when checklist items are open. Below, the flow of DDL: draft, sentences, plan, build, another model's check, Close, build pitch and main; the principal decides on the sentences, on the plan and at the build pitch.](../../assets/philosophy/speckit-steps.en.svg)

The colored places are where a person is asked. Spec Kit asks about what is unclear and about checklists with open items. Its chat commands have no step that records approval of a spec or a plan. The workflow that runs the commands in order does have two gates, where the spec and the plan are reviewed, and it keeps the answer chosen (approve or reject) in the record of the run; no scope or expiry was found. The core of Spec Kit makes neither commits nor pull requests.

| Spec Kit's words | Its form in DDL | Overlap and difference |
|---|---|---|
| Code serves the spec<br>"Specifications don't serve code—code serves specifications." | The code is the present form of the experience. What it rests on is neither the document nor the code, but the experience in use. The body of an experience that has been built can move to the history | It rests on something else. In Spec Kit too, the guide leaves how to keep the spec to an agreement within the team |
| There is no default way to keep the spec<br>"None is the default, and none is required by Spec Kit." | There is a rule for closing. The step that closes the work moves finished stages and conditions to the history. The body of an experience that has been built can move too | Spec Kit's fourth way takes the spec out of maintenance once the feature has shipped. DDL keeps the current experience and the binding decisions |
| Every later phase is judged against the principles<br>"the guiding principles that every later phase is evaluated against" | The design holds the principles, and the technical decisions that cannot be separated from the experience. A decision has its reason and its source, and by rule only the principal makes or changes it (kept as an instruction) | An agent writes the constitution from a person's directions. Within what was read, no step is defined in which a person approves before it is overwritten |
| At most three marks for what is unclear; the rest is filled in by informed guesses<br>"LIMIT: Maximum 3 [NEEDS CLARIFICATION] markers total" | Only what is missing is asked. How to build, tests and details of wording are not asked about; the lead decides by its recommendation and leaves a line on the Card | The same direction: narrow the questions down |
| The implementation must not silently pass the checklists that `/speckit.checklist` makes<br>"implementation must not silently self-approve them." | Verification is independent of the writer. A pass without a mark is never inferred | The core of Spec Kit has no step in which another model or agent verifies. The same agent may run converge |
| A claim of completion is not evidence<br>"completion claims are not evidence" | An item being finished is not a gate being passed. What decides a mechanical condition is an executable check and its mark | The same idea. In Spec Kit tests are optional, written only when the spec or the user asks for them |
| The implementation is evidence for the discussion, not another source of requirements<br>"The implementation is evidence for the discussion, not a replacement source of requirements." | Experience learned in the implementation is added to the design when the work is closed. A departure from a binding decision is brought to the principal to choose | DDL has the way back from code to document as a fixed step. The core of Spec Kit has no command that reconciles the two automatically |
| Extensions can react to a coding agent's events<br>Since July 2026 | DDL has a gate of its own. The gate refuses a commit, a push or a merge that has not been confirmed. Other operations that go outside are left to the harness's own permission prompt. Questions and denials are counted | The gates of the chat commands are sentences in a prompt, and the agent judges them itself. Only in a workflow gate does the engine stop and wait for a person to approve or reject. What the scripts check is files and locations |

**The documents that are written: Spec Kit and DDL**

| Spec Kit's document | Content | Counterpart in DDL | Difference |
|---|---|---|---|
| .specify/memory/constitution.md | The principles. Every later phase is evaluated against them | The principles and the binding decisions in the design | Each decision in DDL is a row with its reason and its source, and by rule only the principal makes or changes one |
| specs/NNN-name/spec.md | What to build and why. At most three marks for what is unclear | The experience in the design | DDL's design says what the person who uses the thing sees, what they do, and what happens, and the same for when something fails, when nothing is there yet, and at the boundaries |
| plan.md, research.md, data-model.md, contracts/ | The technical plan, and the research for it | The outlook in the design, and one line for the approved plan | DDL does not write implementation details in the design. A plan is approved once, together with a mandate that has a scope and an expiry |
| tasks.md | The list of tasks. Those that can run in parallel are marked | The items in the ledger, with their owner files and dependencies | The gate writes DDL's items to the ledger, which is not committed to git |
| checklists/ | Checklists on the quality of the requirements | The conditions for being done in the design | DDL writes a mechanical condition as a command and its expected result, and marks it when it passes |
| No counterpart |  | The history file, Cards, pull requests | DDL keeps the principal's words in full and the retired stages in the history, and the course of each piece of work on Cards and pull requests. The body of an experience that has been built can move to the history too |

The difference in form comes down to one thing. Spec Kit makes one set of documents per feature, so the documents grow with the number of features. DDL keeps a project's design in one file, which holds only the current design, and puts what belongs to a piece of work on Cards and pull requests.

**Sixteen months of Spec Kit**

![The changes of Spec Kit on a time line: first release in August 2025, extensions in February 2026, presets in March, the workflow engine in April, converge in June, extensions that react to agent events and a process for assessing ideas in July, 1.0.0 in August and v1.5.1 in December.](../../assets/philosophy/speckit-history.en.svg)

In this time Spec Kit grew from a tool for spec-driven work alone into a base that carries processes. It now has three (spec-driven development, bug fixing and idea assessment), and the description of the repository says it serves spec-driven work or any other process. The step that checks the code against the intent, and the mechanism that reacts to an agent's events, were added in the middle of 2026.

**Where the two overlap, what only Spec Kit has and what only DDL has**

| Where they overlap | Only in Spec Kit | Only in DDL |
|---|---|---|
| Both write what to build and why, before building | It supports 41 coding agents | It keeps the principal's approval as a record of what was shown and what they answered. A plan is approved together with a mandate that has a scope and an expiry |
| Both ask only about what is missing | It has extensions, presets, workflows and a catalog, which lists 219 extensions | The gate enforces the rules that can be checked mechanically, and counts questions, waiting and denials |
| Both keep the principles in one place and check later steps against them | Beside spec-driven work, it has bug fixing and idea assessment as separate entry points | The review command is run for each delivered version, and as a rule the other host's model reads it |
| Both look for mismatches between documents, read-only, before the implementation | It names four ways to keep the spec after the build and lets the team choose | Work goes as one Card, one branch and one pull request. Work that starts with `/draft` has its experience sentences and its plan agreed before it is built. A defect said in a Turn is fixed without asking first |
| Both check the code against the intent and go around until it fits. Neither takes a claim of completion as evidence | It has an extension that turns tasks into GitHub Issues | It has the Turn, which brings what use teaches back into the loop in small versions, and Watch, which reads how it is used and raises Cards |
| Both run on Claude Code and Codex from one source | It has a user base with more than 150,000 stars, and maintenance by GitHub's staff | It gathers decisions in one morning brief and merges nothing at night |
| Both are built with their own tool |  | It makes moving finished stages and conditions to the history a fixed step of closing the work. The body of an experience that has been built can move there too |

The right column lists what was not found within what was read: Spec Kit's core commands and templates. As for approval, a workflow gate keeps the answer chosen in the record of the run, but no scope or expiry was found. Among the extensions made by Spec Kit's users are some that add review by another model or a retrospective; they are not counted here.

The two are not rivals; they answer different questions. Spec Kit's question is what to hand an agent so that it writes good code. DDL's question is how people and AI can shape a better experience together. Keeping what the principal agreed to across sessions and agents, and asking the principal only what they decide, serve that. Spec Kit chose breadth (many agents, many processes, many extensions); DDL chose depth (evidence of approval, mechanical enforcement, independent verification, a loop that fixes from use).

### 3.2 Copilot's Agent: From an Issue to a Pull Request

In GitHub itself, the flow in which you assign an Issue and an agent makes a pull request has become a product. Since April 2026 it has been called "Copilot cloud agent", and Claude and Codex run in the same place (public preview). According to [GitHub's report for 2026](https://blog.github.com/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/), as of September developers started more than 40% of pull requests with agents, up from 17% in March.

This flow has the same shape as DDL's "one Card, one branch, one pull request". The documentation also states clearly what the agent cannot do.

> Copilot cloud agent cannot mark its pull requests as "Ready for review" and cannot approve or merge a pull request.
>
> ([GitHub Docs, Risks and mitigations for GitHub Copilot cloud agent](https://docs.github.com/en/copilot/concepts/agents/cloud-agent/risks-and-mitigations))

**Who can do what on an agent's pull request**

<table>
<tr><th width="142">Situation</th><th width="435">Copilot's cloud agent</th><th width="435">DDL's lead</th></tr>
<tr><td>Where it writes</td><td>It pushes only to its own single branch</td><td>It makes the Card's branch and work tree itself. Only the merge of a pull request enters main</td></tr>
<tr><td>The decision before building</td><td>A plan comes if you ask for one. It is not a required step</td><td>Work that starts with <code>/draft</code> has its experience sentences and its plan agreed before it is built. A defect said in a Turn is fixed without asking first</td></tr>
<tr><td>Marking a pull request ready for review</td><td>It cannot</td><td>There is nothing to mark, because DDL uses no draft pull request. The lead builds the agreed plan and opens a pull request once the work is finished, to ask for approval</td></tr>
<tr><td>Verification</td><td>Copilot code review gives a second opinion. It is not guaranteed that the model differs from the one that wrote the code</td><td>For each delivered version, the lead runs the review command. The reader is, as a rule, the other host's model; when that cannot be used it is a model of the same host, and with its result the lead cannot merge without asking</td></tr>
<tr><td>Approval and merge</td><td>The agent cannot do either. Nor can the person who asked for the work approve that pull request. With a setting, Copilot's approval can count as a required approval (off by default)</td><td>The lead can merge without asking only a fix the principal said, which changes neither design.md nor an instruction file nor a rule of the gate, nor the experience in a way no sentence says, and has passed the checks and a review by the other host's model. Everything else stops at a pitch</td></tr>
<tr><td>Time without a human</td><td>Automations run on a schedule or on events. In a repository that requires reviews, a pull request made by a shared automation needs an additional approval</td><td>At night nothing merges. Every pull request waits for one morning brief</td></tr>
<tr><td>What a machine stops</td><td><code>hook</code>s (which can refuse before a tool is used), rulesets, branch protection, limits on the agent's network access</td><td>The gate refuses a commit, a push or a merge that has not been confirmed. Other operations that go outside are left to the harness's own permission prompt (a commit inside the mandate counts as confirmed). A mandate has an expiry</td></tr>
</table>

Within what was read, GitHub's products showed no mechanism that gathers a day's decisions, no count of how often a person was asked, and no expiry on an approved scope (Agentic Workflows has a setting that stops triggering after a deadline, but that is not an expiry of an approval). Not finding them does not prove that they do not exist.

### 3.3 Copilot Memory and Dreaming: Who Writes Memory, and Who Approves It

One of DDL's central ideas is "memory is not agreement". In 2026 GitHub made the memory of agents a product. Copilot Memory entered public preview in January and became generally available on paid plans on 28 October. The documentation draws a clear line between memory and the instructions people write.

> Copilot Memory is built and curated by Copilot. … Custom instructions are written and maintained by you.
>
> ([GitHub Docs, About GitHub Copilot Memory](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory))

The key to the design is that a memory carries citations. It is saved with references to the places in the code that support it, and those places are checked before it is used. The idea is that curating memory in advance is hard, but checking it at the time of use is easy. The documentation then states the limits of this check itself.

> Because this is a judgment Copilot makes, rather than a guarantee enforced by the system, a stored fact should not be relied on as a rule that will always be followed.
>
> ([GitHub Docs, About GitHub Copilot Memory](https://docs.github.com/en/copilot/concepts/prompting-and-context/copilot-memory))

Dreaming, in public preview since October, adds, corrects and deletes memories without approval. Changes to instruction and skill files (AGENTS.md and CLAUDE.md included), on the other hand, are proposed as pull requests, and the files do not change until a person merges them. The line is drawn so that memory may move on its own, while the rules people write do not move until a person approves. It lies in the same place as the line DDL draws between automatic memory and the design.

**Memory, instructions and the design: who writes, who approves, how far it reaches**

<table>
<tr><th width="133">Question</th><th width="293">Copilot Memory</th><th width="293">Custom instructions (AGENTS.md and others)</th><th width="293">DDL's design</th></tr>
<tr><td>Who writes it</td><td>Copilot makes it itself, as a by-product of the work. People cannot create or correct memories one by one on the settings screen</td><td>People write them. An agent may draft them or propose changes</td><td>The human and the LLM write it, and only what the principal agreed to goes into main's design</td></tr>
<tr><td>Does a human approve it</td><td>In an interactive session it may ask for approval to save. The cloud agent and code review do not ask</td><td>A person merges it as a change to a file</td><td>The principal approves by answering the draft shown whole, and the answer stays in the record. Only then does it enter main's design</td></tr>
<tr><td>How far it reaches</td><td>It is shared among Copilot's products. Facts about a repository are shared with collaborators too</td><td>Which instruction files are read differs by product. For most products, no order of precedence is defined when files disagree</td><td>It is a file in the repository, so every session, every agent and every harness reads the same thing</td></tr>
<tr><td>How long it stays</td><td>90 days by default, extended when it is rated useful. When its rating falls, it is no longer used</td><td>Until a person deletes them</td><td>The headings of the experience and the binding decisions stay even after they become code. The body of an experience that has been built can move to the history</td></tr>
<tr><td>What guarantees that it is followed</td><td>Nothing. The agent is told to check the citations before use, but the documentation says that this is not a guarantee</td><td>Nothing. The documentation says that they may not be followed the same way every time</td><td>Its rules are instructions. The gate mechanically enforces the proof of approval, the scope of a mandate, and the confirmation of commits, pushes and merges</td></tr>
</table>

In GitHub's own measurement, 90% of the agent's pull requests were merged with memory and 83% without. The numbers come from the design used during the preview, and the size of the sample is not given. The documentation does not say that memories in Copilot Memory can be read from another company's harness.

Some tool memory is shared among one company's products and can be checked before use. What DDL distinguishes is not whether memory is shared but whether a human approved its content. The agent makes the memory, and GitHub's documentation also advises writing important rules not in memory but in the instructions people write. DDL turns that "side people write" into one document of a fixed form, the experience, the binding decisions and the conditions for being done, and keeps the evidence that it was approved.

### 3.4 lever: The Feedback Loop and the Levels of Autonomy

lever, released in October 2026, is a plugin for Copilot. It says it was made from the ways of working of the engineers inside GitHub who use AI the most, and it is still at an early stage. What a person says in about 20 words becomes a brief on an Issue, and the agent goes around toward it. The person's words are quoted without changing a letter.

> The loop is the product and the agent is the motor.
>
> ([github/lever, skills/find-the-loop](https://github.com/github/lever))

lever deals with a place close to DDL's Turn and morning brief. It makes who merges a setting with six levels, and warns plainly against asking too much.

> The most common way an agent erodes trust is not by doing something risky. It is by inventing process: approval gates, exact-GO phrases, locks, leases, preflights, "waiting for confirmation".
>
> ([github/lever, docs/autonomy.md](https://github.com/github/lever/blob/main/docs/autonomy.md))

**lever's six levels of autonomy, and DDL's conversations**

| Level | What the agent may do (lever) | Its counterpart in DDL |
|---|---|---|
| L5: Ship and watch | In addition to L4, deploy or release and watch the health signals. Roll back or stop if they turn bad | Not used. A release is one confirmation, which the principal starts by asking for it |
| L4: Merge its own work within the gates | Verify the head commit and merge it, or put it in the merge queue | Not used |
| L3: Merge allowed kinds | Merge pull requests of a kind that has been clearly allowed | The Turn. It merges without asking only a fix the principal said, which changes neither design.md nor an instruction file nor a rule of the gate, nor the experience in a way no sentence says, and has passed the checks and a review by the other host's model |
| L2: Prepare, and a person lands it | Mark it ready for review, fix CI, answer every review comment and write the handoff. lever's default | The Stage. It opens a pull request once the work is finished and makes the build pitch, and the principal decides whether to approve |
| L1: Draft | Push to a branch and open a draft pull request | Draft. It talks the experience over and pushes only the agreed design to the branch, with no draft pull request. Fixes prompted by Watch or ICE and those taken up while the principal is away also stop at a finished pull request |
| L0: Propose | Comments, Issues, reports. No push | Watch. It reads the field and raises Cards |

The two columns on the left are definitions from lever's documentation. The right column is DDL's reading. In lever, the level that takes effect is the lowest of the level asked for, the ceiling set for the repository and what GitHub enforces. For every constraint, its source and its expiry are recorded.

| lever's words | Its form in DDL | Overlap and difference |
|---|---|---|
| Quote a request without changing a letter<br>"Never paraphrase the only copy." | The principal's words are kept in full on the Card and in the history | The same idea. What lever holds is a brief per piece of work, not a document of the agreed experience. It says to plan lanes, not documents |
| Do not ask for permission you already have<br>"Don't ask for permission you already have." | An operation inside the mandate is not asked about. An exit already confirmed is not asked about again | The same idea. lever sets its budget of questions to 0 by default |
| Ask a question that truly needs a person once, and go on with what does not depend on the answer<br>"ask it once, then keep working on everything that doesn't depend on the answer." | A question names the items it holds, and the rest of the work goes on | The same. In DDL the gate decides what stops and what goes on by the items' owner files |
| Two or three models from different providers review without seeing each other, and only the findings they agree on, and those that survive an attempt to refute them, are given | For each delivered version, the lead runs the review command. The reader is, as a rule, the other host's model; when that cannot be used it is a model of the same host, and with its result the lead cannot merge without asking | For a review of a pull request, lever requires the reviewing models to differ from each other (for a review of a plan, it requires a model other than the writer's). A review alone is not made a gate for merging; it is treated as evidence |
| The morning brief: tell one person what to look at today, before they ask<br>"Tell one person what to focus on today, before they ask." | The morning brief: the waiting pitches of all projects are gathered in one place and decided | The same name, a different role. lever's only reads and tells; it takes no decisions |
| Correct an agent once, and the repository remembers<br>"Correct an agent once; the repo remembers." | A delivered fix counts as solved unless it is said again. A fixed finding becomes a Sentinel when its work is closed; if it is said again, the same Card reopens | Very close. lever counts how often the same correction appeared per 100 typed messages and, if it does not fall, moves the fix up one step at a time: an instruction, a rule in a skill, a check, an automation, a bug report |
| At an allowed level, merge even while no person is there | Nothing merges at night | The opposite direction |
| A skill is not an authorization<br>"A skill is not authorization." | Instructions state the rules, and mechanisms enforce the part that can be checked mechanically | lever has no `hook`s of its own and leaves enforcement to GitHub's rulesets and branch protection. DDL has a gate of its own |

### 3.5 Chopin, PDD Kit, squad: Whose Decision Is It?

The ones that face most directly the question of who decides are research prototypes from GitHub Next. Chopin (September 2026) is an environment in which people and agents write the same planning document together, and it names the ownership of decisions as one of the things planning tools lack.

> Did the agent make this decision in a plan or did a human? Did any humans discuss this plan before shipping it to an agent?
>
> ([GitHub Next, Chopin](https://githubnext.com/projects/chopin/))

Chopin keeps decisions as a record separate from the body of the document: who chose which option, when and why. A draft, an agent's proposal or agreement in chat alone does not settle a decision. An agent with write permission, however, can settle one through a tool. And building does not stop when some decisions are open: the agent goes ahead on its own judgment and lists what it assumed, as unapproved assumptions, in the description of the pull request.

PDD Kit (November 2026, with Microsoft Research) goes further. PDD stands for proof-driven development. It takes up the problem that, however good a plan is, an agent need not follow it; it turns the plan into a formal specification and checks with a verifier that the code satisfies it.

> Before anything gets built, PDD Kit asks the team to sign off on the plan as a whole.
>
> ([GitHub Next, PDD Kit](https://githubnext.com/projects/pdd-kit/))

squad (February 2026) places a team of agents with roles in the repository as files, and every agent reads the record of decisions before working. Agents write to an inbox, and only what the coordinator accepts moves into the record.

**How decisions are handled: Chopin, PDD Kit, squad, DDL**

<table>
<tr><th width="120">Question</th><th width="223">Chopin</th><th width="223">PDD Kit</th><th width="223">squad</th><th width="223">DDL</th></tr>
<tr><td>Where decisions are recorded</td><td>A record of decisions separate from the body of the document: who, when, the options, the reason</td><td>The decision section of the plan, and a document that writes down the intent</td><td>The file in the repository that records decisions</td><td>The table of binding decisions in the design, and the history file</td></tr>
<tr><td>Who settles them</td><td>A person presses save. An agent with write permission can also settle one through a tool</td><td>The team signs off on the plan as a whole. Silence is not approval</td><td>Agents write to an inbox, and the coordinator records what it accepts</td><td>By rule, only the principal (kept as an instruction). Approval is proven by what was shown and the principal's own words or choice</td></tr>
<tr><td>Who writes the reason</td><td>An agent automatically drafts a reason of one sentence, which people can correct</td><td>The question, the options and the answer are recorded</td><td>Who, what and why are written</td><td>The reason the principal gave, with its source: their words, or the report they approved</td></tr>
<tr><td>When something is undecided</td><td>Building does not stop. It is written on the pull request as an unapproved assumption</td><td>The rest it decides itself and records as assumptions</td><td>Not stated within what was read</td><td>Where a binding decision is concerned, the work stops and asks. A delegated choice is listed under the table as undecided. While the principal cannot take part, the rest is built as a guess marked as not agreed yet, up to a pull request</td></tr>
<tr><td>What guarantees that the plan is followed</td><td>Nothing</td><td>A verifier proves that the code satisfies the specification</td><td>Nothing. It says that instructions are not hard constraints</td><td>The gate enforces part of it, and the rest is an instruction. Another model reads the diff too, and the lead checks its findings and sorts them</td></tr>
<tr><td>The document after the build</td><td>It stays, as the base for rebuilding</td><td>The pull request becomes the receipt</td><td>It stays</td><td>The body of an experience that has been built can move to the history</td></tr>
</table>

Chopin says of itself that it is neither a product nor a finished prototype and that it does not recommend using it now. The guarantee of PDD Kit goes as far as the strength of the parts it trusts. A proof says nothing about demands outside the specification.

### 3.6 All of It Side by Side

Looked at one by one, each thing GitHub has released overlaps with some part of DDL, and none overlaps with the whole. Element by element, DDL and GitHub's things compare like this.

**Where the elements of DDL are found at GitHub**

<table>
<tr><th width="204">Element of DDL</th><th width="202">Spec Kit</th><th width="202">Copilot itself</th><th width="202">lever</th><th width="202">Chopin, PDD Kit</th></tr>
<tr><td>A document a human approved, before building</td><td><b>Partly</b><br>It writes a spec and a plan. Only the workflow side has a step that records approval</td><td><b>Partly</b><br>A plan comes if you ask for one</td><td><b>None</b><br>It has a brief per piece of work</td><td><b>Yes</b><br>The document and the decisions belong to people, and sign-off is asked for the plan as a whole</td></tr>
<tr><td>Evidence of approval, and a scope with an expiry</td><td><b>Partly</b><br>A workflow gate keeps the answer chosen (approve or reject) in the record of the run. No scope or expiry was found</td><td><b>Partly</b><br>The person who asked cannot approve, and rulesets apply</td><td><b>Partly</b><br>Levels of autonomy, and records of source and expiry</td><td><b>Partly</b><br>A record of decisions. An agent can settle one too</td></tr>
<tr><td>A gate that a machine enforces</td><td><b>Partly</b><br>Scripts check files. The gates of the commands are sentences, and a workflow gate waits for a person's approval</td><td><b>Yes</b><br><code>hook</code>s, rulesets, branch protection</td><td><b>None</b><br>It leaves this to GitHub's mechanisms</td><td><b>Yes</b><br>PDD Kit makes the proof a gate in CI</td></tr>
<tr><td>Verification by a model that did not write</td><td><b>Not found</b></td><td><b>Partly</b><br>Code review adds an opinion. It does not guarantee another model</td><td><b>Partly</b><br>It looks at what several models agree on</td><td><b>Partly</b><br>Besides the verifier, PDD Kit has two model families other than the writer's try to break the proof</td></tr>
<tr><td>Issue, branch and pull request, with agreement before the build and approval after it</td><td><b>Not found</b><br>The core makes neither commits nor pull requests</td><td><b>Partly</b><br>From Issue to pull request, with one decision</td><td><b>Partly</b><br>A parent Issue, and a child per lane</td><td><b>Partly</b><br>From plan to pull request</td></tr>
<tr><td>Keep what people decide from becoming a formality</td><td><b>Partly</b><br>A limit on the number of questions</td><td><b>Not found</b></td><td><b>Yes</b><br>A budget of questions, a morning brief, a rate of corrections</td><td><b>Partly</b><br>It moves review from the code to the intent</td></tr>
<tr><td>Fixing its own way of working from how it is used</td><td><b>Not found</b></td><td><b>Partly</b><br>Dreaming and automations that learn. People approve changes to instructions and automations; memory changes without approval</td><td><b>Yes</b><br>health, mirror, steer</td><td><b>Not found</b></td></tr>
<tr><td>Being able to move the body of an experience that has been built to the history</td><td><b>Optional</b><br>One of its four ways takes the spec out of maintenance</td><td><b>Not applicable</b></td><td><b>Not applicable</b><br>Sessions are disposable, and the Issue remains</td><td><b>None</b><br>The documents remain</td></tr>
<tr><td>The same thing running on several harnesses</td><td><b>Yes</b><br>41 agents</td><td><b>Partly</b><br>Claude and Codex in public preview</td><td><b>None</b><br>Copilot only</td><td><b>Partly</b><br>Outside agents can be connected</td></tr>
<tr><td>A mechanism for extensions, and a wide user base</td><td><b>Yes</b><br>DDL has neither</td><td><b>Yes</b></td><td><b>Early stage</b></td><td><b>Prototype</b></td></tr>
</table>

"Not found" refers to the documentation and repositories read on 23 December 2026, and is not proof of absence. The last row is what GitHub has and DDL does not. DDL runs on two harnesses and has no mechanism for extensions.

| Idea of DDL | The nearest thing at GitHub | Difference |
|---|---|---|
| 1. Memory is not agreement | Copilot's separation of memory and instructions. Chopin's view that the document and the decisions belong to people | DDL keeps the evidence of approval as what was shown and the principal's own words or choice. By rule, only the principal makes or changes a decision (kept as an instruction) |
| 2. Keep what people decide from becoming a formality | lever's budget of questions and levels of autonomy. Spec Kit's limit on questions | DDL gathers decisions in one morning brief, and counts questions and waiting |
| 3. Checking is independent of the writer | Copilot code review, Rubber Duck, which asks a model of another family for an opinion, and lever's review by several models | GitHub's add the opinion of another model. DDL makes it a rule to run a review for each delivered version, and without a review by the other host's model the lead cannot merge without asking |
| 4. Shrink the serial part, not the head count | Agent HQ, which shows many agents in one place. Spec Kit's mark on tasks that can run in parallel. squad | DDL keeps writers to two to four. No such limit was found in GitHub's products |
| 5. What use teaches cannot be known before use | lever's verb that watches a pull request until it passes. Agent Merge, which looks at what blocks a pull request and fixes it | What GitHub's look at is the pull request and CI. DDL's Turn begins with what the principal said while using the result |
| 6. Improve how you improve | Dreaming, which proposes changes to instructions as pull requests. Automations that learn from results. lever's steer | They read how one person or one repository uses them. DDL's Watch reads the conversations of the DDL projects it names on this machine (except those with the line that opts out) and the public Issues, and turns what it finds into Cards on DDL itself |
| 7. Context is a budget | Skills and instructions that load in stages. Copilot Spaces, which hands over context a person has chosen | DDL narrows what loads at the start to the outline of the design the principal agreed to |
| 8. Instructions state the rules, mechanisms enforce them | Copilot's `hook`s, rulesets and branch protection. lever's "A skill is not authorization" | The same idea. GitHub puts enforcement in the platform, and DDL puts it in the harness's `hook`s |

### 3.7 What GitHub Has and DDL Does Not

The comparison also shows what DDL lacks.

| What | Where | DDL today |
|---|---|---|
| Support for 41 agents, with extensions, presets and a catalog | Spec Kit | It runs on two harnesses. What DDL hands out is skills, agent definitions, the gate's `hook`s and settings, and it has no mechanism by which users can add extensions |
| Three separate entry points: spec-driven work, bug fixing and idea assessment | Spec Kit | One loop, at two sizes: a Stage writes the experience first and then builds it, and a Turn brings what use teaches back into the loop in small fixes |
| Memory with citations, checking before use, expiry and ratings | Copilot Memory | It only treats automatic memory as a recall layer, and does not touch its content |
| Who merges, made a setting with levels | lever | The conditions for merging without asking are written as rules |
| A decision card with the options, the reason, and who decided when | Chopin | A decision is one row of a table with its reason and its source |
| A machine proof that the code satisfies the specification | PDD Kit | It relies on checks and on verification by another model |

## §4 From Idea to Mechanism

DDL's ideas become something that runs step by step. Research gives the basis, the idea sets the direction, the protocol states the rule, the gate and the checks enforce the part that can be checked mechanically, the principal sees it as questions and reports, and it comes back as counts.

Not every rule is enforced by a mechanism. Mechanisms take on only the part that can be checked mechanically, and for the rest the same rules work as instructions. The table in [4.1](#41-eight-ideas) keeps that boundary apart too.

### 4.1 Eight Ideas

**How eight ideas become rules, mechanisms, what the principal sees and counts**

<!-- chains -->

<table>
<tr><th width="121">Idea</th><th width="233">Basis</th><th width="213">Rule (protocol)</th><th width="253">Mechanism</th><th width="192">What the principal sees, and counts</th></tr>
<tr><td><b>1. Memory is not agreement</b></td><td>The fourth feature by which the content of a notebook can be called a belief is that it was "consciously endorsed at some point in the past" (the paper calls this fourth one debatable; Clark &amp; Chalmers, 1998). Automatic memory is notes the agent writes itself (Claude Code documentation), and it is advised not to make it the only source for rules that must always apply (Codex documentation).</td><td>design.md holds only what the principal agreed to, as the current design. Only the principal makes or changes a binding decision. A decision found only in automatic memory remains a proposal.<br>Operation: Notebook, Approval</td><td><b>A mechanism enforces:</b> Approval is proven by what was shown and the principal's own words or choice in answer to it. The AI's own text is not an approval. The gate derives the outline from the design, and a line in the instruction file (Claude Code) or a hook (Codex) loads it at the start of a conversation.<br><b>Kept as an instruction:</b> What goes into the design, and the rule that only the principal makes or changes a decision, are the lead's to keep.</td><td>A question of five lines (what to decide, the recommendation, the consequence, the confirmation ID, the full report). A design in the present tense, and a history that keeps the principal's words in full.<br>Questions: how many were approved, revised or timed out</td></tr>
<tr><td><b>2. Keep what people decide from becoming a formality</b></td><td>In recorded sessions, 91.6% of the elapsed time was the time until the user's next message (TraceLab). Users accepted 93% of permission prompts (Hughes, 2026). Automation bias cannot be prevented by training or instructions (Parasuraman &amp; Manzey, 2010). There is no evidence that formal approval reduces failures (DORA, 2019).</td><td>The Turn asks when it opens, for pitches, for a change to the experience or to a Binding Decision, for a Card said again and for a release. Independent questions are queued and asked together when no work is left to go on with and when the principal becomes active. Decisions wait in one morning brief for all projects.<br>Operation: Approval, Run, Turn</td><td><b>A mechanism enforces:</b> The gate records a mandate (scope, budget, expiry) from the principal's answer. Until the expiry, it allows work inside the scope without asking. It denies edits, command kinds and machines outside the scope, and leaves calls it cannot classify to the harness. The gate gathers the morning brief from every project.<br><b>Kept as an instruction:</b> The minutes of the budget are only shown. How many times a fix is tried per check, queuing questions and the order of asking are the lead's to keep.</td><td>One approval of a plan. The morning brief. The principal sets how many to decide a day.<br>Questions, waiting (median and longest time to an answer), denials, mandates. A kind that keeps being approved appears as a promotion candidate</td></tr>
<tr><td><b>3. Checking is independent of the writer</b></td><td>Agents reliably skew positive when they grade their own work (Rajasekaran, 2026). A review agent that shares no context found on average two defects per PR (Yan, 2026; numbers about the vendor's own product).</td><td>The reviewer does not see the writer's conversation and judges from the diff, the acceptance conditions and the sections of the design. It checks adversarially and, where one is available, with another model. The lead confirms a model's findings and sorts them, and what confirms them is checks that can be run. While a finding that ordinary use would hit remains, the lead cannot merge without asking.<br>Operation: Parallel work, Turn</td><td><b>A mechanism enforces:</b> When the lead tries to merge without asking, the gate refuses if there is no review by the other host's model, if a finding that ordinary use would meet is still open, or if the review found a visible change no Experience sentence says.<br><b>Kept as an instruction:</b> Running a review of each version (the Impact review) and what the reviewer is given are the lead's to keep. Putting the Sentinel of every fixed finding into the checks of the Turn gate, so that it runs each time before a version is delivered, is also a rule.</td><td>The findings of the Impact review on the PR. A Ruling, written where findings keep pointing opposite ways.<br>Impact reviews, findings, new breakage per fix, Reversals</td></tr>
<tr><td><b>4. Shrink the serial part, not the head count</b></td><td>Serial processing sets the limit of the whole (Amdahl, 1967). Results rose from two writers to four and fell at eight (Geng &amp; Neubig, 2026; one benchmark). Twenty agents coordinated by locks fell to the throughput of two or three (Lin, 2026).</td><td>Writers are kept to the number of ready items whose files do not overlap, two to four per lead. Spare slots go to checking and looking things up, and the next item starts each time a worker finishes. A worker starts no workers.<br>Operation: Parallel work, Run, Flow</td><td><b>A mechanism enforces:</b> The gate writes the Run's items, their owner files and their dependencies to the ledger. In Claude Code, the settings stop a worker from starting workers.<br><b>Kept as an instruction:</b> The number of writers and the refill are the lead's to keep. In Codex, that a worker starts no workers is kept as an instruction.</td><td>A plan that shows items, slots, machines and the mandate on one page.<br>Flow: for each kind of slot, time run against capacity, and the items that were ready</td></tr>
<tr><td><b>5. What use teaches cannot be known before use</b></td><td>The basis is not research but the experience of DDL. A machine check shows only that the work is consistent with its maker's premises. Code and tests are written from the same premises, so an error in a premise does not show however often they run.</td><td>A symptom the principal names becomes a Card within minutes and returns as a small version. The lead does not ask the principal to reproduce it and fixes from what use left behind (the Field record). A delivered fix counts as solved unless the principal says the same thing again.<br>Operation: Turn</td><td><b>A mechanism enforces:</b> Only the lead may run Delivery and Rollback, by the commands written in the Turn contract. If a Turn contract lacks a required key (the Field record, Rollback and others), the gate refuses to prepare the Turn's mandate. While a Card that can be taken remains, the gate stops the end of the lead's turn once.<br><b>Kept as an instruction:</b> Making a Card within minutes, and delivering only after the Turn gate has passed, are the lead's to keep.</td><td>The Card, and a one-line notice of the version that arrived.<br>Versions, the median time from saying it to a version, the number and share said again, Rollbacks</td></tr>
<tr><td><b>6. Improve how you improve</b></td><td>An investment in C raises the rate at which improvement speeds up, and some of the results of C are assumed to serve its own activity too (Engelbart, 1992). The C activity should work as the first outpost (Engelbart &amp; Engelbart, 1991).</td><td>Every project's Watch reads its own field and raises Cards only in its own private source. DDL's Watch reads the conversations of the DDL projects it names on this machine (except those with the line that opts out) and the public Issues. A person who uses DDL can send a Field note under their own name after reading its full text.<br>Operation: Turn, Git review</td><td><b>A mechanism enforces:</b> Before DDL's Watch raises a Card, the gate scans it for the names and repositories of the other projects it watches, paths of a fixed form and long matches with their conversations, and refuses it if it finds any. This does not guarantee that all project content is found. A Field note goes out only in the wording its sender has seen, from that person's GitHub account. DDL's fixes apply to DDL itself by Delivery, and a release turns them into the public edition.<br><b>Kept as an instruction:</b> That DDL's Cards carry no project's content, and writing with made-up names, are Watch's to keep.</td><td>Cards raised overnight, listed in the morning brief. The full text of a Field note, read before it is sent.<br>Field notes this week: how many arrived, how many became Cards, the median time to a Card</td></tr>
<tr><td><b>7. Context is a budget</b></td><td>Context is a finite resource with diminishing marginal returns (Anthropic, 2025). Skills load only their names and descriptions first (Agent Skills, 2025).</td><td>What is loaded at the start is the instruction file and the outline of the design. An operation of the protocol is read right before the action, that one only. A worker reads only what its prompt names. Long output is kept in full, and only the lines a decision needs return to the conversation.<br>Operation: Entry, Notebook, Parallel work</td><td><b>A mechanism enforces:</b> The gate derives the outline and rewrites it. The gate's keep saves the full output and its hash in the ledger. Most of the gate's other commands print at most their own limit per call and save a longer output whole. On Claude Code, a worker's model, effort and the size at which its conversation is summarized are written in its role's definition, and a check fails when they differ from the gate's table. What loads at the start has a limit, and a conversation that exceeds it says so at its start. Where the project's settings hold DDL's value for the size at which the lead's conversation is summarized, the gate tells Claude Code what the summary keeps and, after it, hands over the state of the Cards, read from the ledger and Git.<br><b>Kept as an instruction:</b> Reading only what is needed, and passing output through keep, are the lead's to keep.</td><td>A conversation that starts from the outline. Results of checks that return only the exit status, the counts and the failing lines.<br>Context: the median and largest input per request of the lead, the number of summaries. Traffic. Cost. In the morning brief, the week's dollars per merged Card, the seams, and the files read again and commands run again per seam</td></tr>
<tr><td><b>8. Instructions state the rules, mechanisms enforce them</b></td><td>A contract is explicit, and whether to check it at run time is a choice (Meyer, 1992). The human side and the tool side evolve together (Engelbart, 1992).</td><td>The protocol is an instruction set, and each rule is written in one place only. Differences between hosts are kept in one place only. A rule that no mechanism enforces remains as an instruction, and DDL claims no guarantee beyond that.<br>Operation: Entry, Command authoring</td><td><b>A mechanism enforces:</b> One build makes the layouts for both hosts from the source tree, and the checks fail on any mismatch. The gate works only in projects whose instruction file has the marker line.<br><b>Kept as an instruction:</b> The gate is not a sandbox. On an internal error it warns and leaves the call to the harness.</td><td>A refusal says what was off and what to do next.<br>Denials: how many the gate refused</td></tr>
</table>

<!-- /chains -->

The numbers are the same as the numbers in circles in [the figure of 5.1](#51-five-layers). "Operation" is the name of the operation of the protocol that states the rule; the rules themselves are in the [protocol](../../protocol/SKILL.md).

A rule that no mechanism enforces stays an instruction, and DDL claims no guarantee beyond that. The gate sees to it that the work waits where the decision is the principal's: it records approvals and mandates, and stops what was not approved. It is not a sandbox; it sees only the calls the harness hands to the `hook`. On an internal error it warns and leaves the call to the harness. Where a harness has no `hook`s or agent definitions, the same rules work as instructions.

To make the eight ideas hold together as a system, DDL makes three more choices.

- **Agents work on this machine, and a remote machine only runs what it is handed.** Conversations, approvals and keys never leave this machine, so the state gathers here, and nothing on the remote side asks for a sign-in or a permission. A remote machine keeps only a throwaway copy, and what it returns is treated as data, not as instructions ([Flow](../../protocol/flow.md)).
- **Saving, recording and pushing are separate.** A snapshot saves the work without moving a branch or a file, so it needs no confirmation. A commit inside the mandate can be undone, so its scope is checked in the plan, and the gate records and counts it. What the principal checks by content is a publication, a deploy, a release or a push straight to main, and a commit outside the mandate. A Card's branch and its pull request are inside the mandate, and the decision on the pitch is their confirmation. Commits thus stay fine-grained while the approval comes once ([Git review](../../protocol/git-review.md)).
- **Calling a command on its own is the approval for its target.** `/reflect`, `/docs`, `/resonate` and `/refactoring` make a snapshot, apply the changes that can be undone, and report what they applied, numbered, with how to undo it. They ask first only when a Binding Decision, a principle or a promised behavior would change.

### 4.2 State Model

DDL operates in two layers: the **Core Loop** and **Support Commands**. There is one Core Loop, and it runs at two sizes. A **Stage** writes the experience first and then builds it (`/draft` → `/realize` → Close). In a project whose design holds a Turn contract, a **Turn** brings what use teaches back into the loop in small fixes ([5.4](#54-the-day-and-the-turn)).

```mermaid
flowchart TD
    subgraph Stage
        Draft <--> Realize
        Realize <--> Reflect
        Reflect <--> Draft
    end
    subgraph Turn
        Use -->|finding| Card
        Card -->|version| Solved
        Solved --> Use
        Use -.->|said again| Card
    end
    Card -.->|too large| Draft
    Realize -.->|Delivery| Use
```

The Core Loop drives design evolution. Support Commands maintain quality around it.

A Stage closes through a Close stage. The Close stage ends the work through Reflect, ICE (the app is searched for vulnerabilities), the documentation audit, language sync, validation and one Git review, and delivers the result to the principal. When the mandate names `commit`, the Close commits inside the mandate and the review covers only the push. Where the design names a private GitHub repository, the pull request goes up here, for the first time, and the Close makes the build pitch. When the principal answers "Approve" it is merged, and that merge is the Card's Close. The steps themselves are in the [Close operation](../../protocol/close.md).

A Turn has no Close stage and closes continuously (Rolling close). Each version reaches the principal by Delivery, each closed Card is reflected in the design, and a publication, a deploy, a release and a push straight to main wait for the Exit gate.

| State | Entry Condition | Exit Condition |
|-------|-----------------|----------------|
| DRAFT | New feature or project start | Experience articulated; Binding Decisions, Direction, Acceptance Gates, and the Turn contract recorded when they exist |
| REALIZE | `design.md` exists | The experience written in the design is working code that honors the principles and Binding Decisions; gates pass |
| REFLECT | Code written | Design updated |
| TURN | The design holds a Turn contract, and the principal opened the conversation with `/turn` and approved the Turn mandate | The lead delivers one small version and closes its Cards without asking; a finding said again reopens its Card. Unfinished Cards can move to the next version under the same mandate |

| Support Command | Purpose |
|-----------------|---------|
| VALIDATE | Run the project's checks, to find what is broken before people use it |
| RESONATE | Keep the documents saying the same in every language |
| COMMIT | Bring what the form tells back into the words, then record the verified changes |
| DOCS | Make the documents tell the experience as it is now |
| REFACTORING | Improve the code without changing the experience |
| WATCH | Make this conversation the project's Watch: it reads how the thing is used and raises what to fix as Cards |

You can transition from any Core Loop state to any other. No strict ordering, except that a Stage's work closes through the Close stage before its commit, and a Turn's through its Rolling close before the Exit gate sends it. A request too large for a Turn becomes a `/draft` Stage, and with a Turn contract a Stage's versions reach the principal by the same Delivery. Support Commands can be invoked at any point.

**What is kept across sessions**

To go on with the work after a session ends, this information is needed.

```yaml
session:
  last_topic: "What happens when a client stays open"
  pending_decisions:
    - "JWT token storage location"
  open_questions:
    - "Refresh token expiration?"
  state: REALIZE
```

The next session resumes with "Last time we were discussing X." Harnesses now keep this kind of state themselves, so keep in the design only what the principal has seen and accepted: a pending technology choice as an `Unbound:` line, other open items in Open Questions, settled ones in Experience, Binding Decisions, or Principles.

### 4.3 Design-Code Alignment

The design is the experience to be shaped, put into words. The code is the present form of that experience: only the code can be used, and it tells how things are now. The truth is in neither, but in the experience of using the thing, so what use teaches corrects both the words and the code. As the implementation goes on, the design and the code drift apart. Reflect sorts the drift into seven types, reports it and proposes what to change. It does not rewrite code: code that has left the experience stays as the next work, a Queued Card where the project keeps Cards and a line of the report elsewhere. Where it cannot be told which of the two has left, the principal chooses; a principle or a Binding Decision, too, changes only when the principal chooses. What Reflect applies, after making a snapshot, is changes inside the design and its history that can be undone, such as retiring a stage.

| Type | Content | What would be changed |
|------|---------|--------|
| DRIFT | Code violates principle | The principle or the code. The principal decides whether the principle changes; a fix to the code becomes the next work |
| NEW_PATTERN | Undocumented pattern found | The principles. The principal decides whether to add it |
| OUTDATED | Principle without implementation | The principle or the code. The principal decides whether the principle is deleted; a missing implementation becomes the next work |
| BINDING_DRIFT | Code departs from a Binding Decision | The code or the decision. The principal chooses whether fixing the code becomes the next work or the decision changes |
| SPENT_DIRECTION | Direction stages are marked `passed` | The design and its history. Reflect retires them to the history file with their `Approved plan` lines and their outcome, and deletes the section when every stage is done |
| SPENT_ACCEPTANCE | Every Acceptance Gate is marked `passed`, so the work is accepted | The design and its history. Reflect moves lasting checks into Validation and retires the section to the history file |
| EXPERIENCE_GAP | Code handles a state Experience does not describe, or does not deliver an Experience item | Experience or the code. Reflect adds the state to Experience; an item the code does not deliver becomes the next work |

The `passed` mark is there to say that a gate passed without relying on the memory of a conversation. `/realize` writes it in the design the moment a gate passes, and `/reflect` reads only the marks and never infers a pass. By rule, gates are never dropped: when stages are merged, skipped or reordered, their gates stay with a later stage. How the marks and the plan lines are written is in the [Notebook operation](../../protocol/notebook.md).

**Detection Targets**

The types of drift are part of a wider system of checks. Detection Targets are checks made in parallel within each phase of a command: the agent goes through them as the instructions say, and catches problems before they spread. Each command defines its own D-targets (D1, D2, …) specific to its purpose, and the ones below apply globally.

| ID | Name | Trigger |
|----|------|---------|
| G1 | Vague Intent | Task description lacks measurable outcome |
| G2 | Scope Creep | Change touches files outside stated scope |
| G3 | Principle Violation | Action contradicts the principles in the design |
| G4 | Missing Validation | No verification step after mutation |
| G5 | Leaked Specifics | Project-specific paths/commands hardcoded in framework files |
| G6 | Silent Failure | Error swallowed without telling the principal |
| G7 | Unreviewed Mutation | Shared artifact changed with neither the approval it needs nor a valid mandate |

For example, besides the types of drift above, `/reflect` detects stale references, principles that contradict each other, past records left in the design, a design change, and a snapshot that cannot be made. `/draft` detects a Binding Decision without a reason or a source, decisions that conflict, and a Turn contract without a Field record or a Rollback line. `/realize` detects a violation of a Binding Decision, the design's own terms leaking into what users see, and a validation failure.

### 4.4 What Not to Do

Research and measurement have shown some ways of working to be counterproductive. Part of the evidence is preprints and vendors' own reports, and no study was found that directly measured idle time in fleets of coding agents, or provisional execution on human decisions. Those parts extrapolate from research on notifications and distributed systems ([§6](#6-limits-of-the-evidence)). A reason in the table that names no work is DDL's own reading. All of these are ways of working to avoid, and are kept as instructions. No mechanism stops a switch of models in the middle of a conversation or a duplicated verification without an estimate.

<table>
<tr><th width="131">Area</th><th width="324">Do not</th><th width="557">Why</th></tr>
<tr><td>Design</td><td>Hold back a better option, without showing it, because it needs an existing decision changed</td><td>Only the principal can change a decision, so if nobody speaks up the better option is lost. Name the change and let the principal choose once</td></tr>
<tr><td>Flow</td><td>Aim at 100% utilization</td><td>Making up work to fill slots clogs integration and verification. Give spare slots to verifying and exploring</td></tr>
<tr><td>Flow</td><td>Leave a slot idle while items are ready, or wait for a wave</td><td>Workers that finished first would wait for the slowest one, and less would be there to use when the principal returns</td></tr>
<tr><td>Flow</td><td>Go ahead provisionally on everything, or stack one provisional choice on another</td><td>Most of it is wasted (Ananthanarayanan et al., 2019). When the lower choice is overturned, everything above it is lost</td></tr>
<tr><td>Flow</td><td>Integrate through a single queue</td><td>On a day with many changes the queue stops moving (Ananthanarayanan et al., 2019). Build Cards that do not overlap side by side</td></tr>
<tr><td>Flow</td><td>Run a verification twice without an estimate</td><td>Duplicate runs use up extra slots. Deciding by an estimate of the time left (Ananthanarayanan et al., 2010), or delaying a second request until the first has taken longer than the 95th-percentile latency (Dean &amp; Barroso, 2013), holds that waste down</td></tr>
<tr><td>Flow</td><td>Switch models in the middle of a conversation</td><td>The whole context has to be loaded again from the start (Kumar &amp; Pandey, 2026)</td></tr>
<tr><td>Head count and verification</td><td>Add writers beyond the number of independent items</td><td>On sequential work the results get worse (Kim et al., 2025). In one case eight writers did worse than four (Geng &amp; Neubig, 2026)</td></tr>
<tr><td>Head count and verification</td><td>Let one agent plan, execute and judge, or verify with the writer's own model alone when another model is available</td><td>Grading one's own work reliably skews lenient (Rajasekaran, 2026)</td></tr>
<tr><td>Head count and verification</td><td>Merge on passing tests, a majority vote or an agent's review alone</td><td>Tests are written from the writer's premises, and models that share a premise miss the same thing however many there are</td></tr>
<tr><td>Head count and verification</td><td>Pile up live runs as verification, or build machinery for the sake of testing</td><td>No affordable number of live runs guarantees anything</td></tr>
<tr><td>Head count and verification</td><td>Coordinate workers with locks or a shared status file</td><td>Most of the time goes to waiting (Lin, 2026)</td></tr>
<tr><td>Exit</td><td>Go around the Exit gate by wrapping Git or ssh in a script or another program</td><td>The gate sees only the calls the harness hands to the <code>hook</code>, so the work goes outside without the principal's confirmation</td></tr>
<tr><td>Machines and hosts</td><td>Start an agent on a remote machine, or hand it keys, conversation records or approvals</td><td>The state no longer gathers on this machine, and secrets go outside</td></tr>
<tr><td>Machines and hosts</td><td>Rebuild what the host already provides, or add a resident program</td><td>It adds things that can stop without anyone noticing. Scheduling and notifications use the host's own mechanisms</td></tr>
<tr><td>Machines and hosts</td><td>On Claude, use named teammates for a long run</td><td>A named worker becomes a teammate with write tools, and its read-only role may not hold</td></tr>
</table>

Approval and the Turn have ways of working to avoid as well. They all point the same way: do not ask the principal what they need not be asked, and do not skip a confirmation that is needed.

- **Approval**: do not ask again about an operation inside the mandate or an exit already confirmed. Do not treat a recommendation, a timeout, a receipt or a message from another conversation as approval. Do not ask a question that stops all work while the principal is away, make a mandate without an expiry, widen a mandate silently, or silently drop a kind of question because it keeps being approved ([Approval](../../protocol/approval.md), [Run](../../protocol/run.md)).
- **Fixing**: do not ask the principal to reproduce or explain a finding; write a failing test from the record of use first, then fix. Do not deliver a version known to be broken, and do not deliver or change anything while the principal is using the result for real. Do not count a fix as solved when it is said again, and do not dismiss an Essential finding the principal made as intended. Fix toward the written standard, never toward the version before ([Turn](../../protocol/turn.md)).
- **The day**: do not merge at night. Do not interrupt the principal, or ask for more decisions a day than the principal has set. Do not let conversations with different work talk to each other; they meet at Cards and pull requests. Do not put a watched project's content on a Card that DDL's Watch raises ([Turn](../../protocol/turn.md)).

## §5 Integration as a System

The eight ideas are not separate features; they are connected within one system. The system has five layers: the principal (who says what they want, says what they notice in use, and decides), the conversations that hold the work, what DDL stands on (the shared design, the protocol, the gate), Git and GitHub, and the field where the product is used.

### 5.1 Five Layers

**The system of DDL, and where the eight ideas work**

![The system of DDL in five layers. From the top: you, the principal; the conversations (Draft, Stage, Turn, Watch); what DDL stands on (the shared design, the protocol and commands, the gate, the harness); Git and GitHub (Card, branch, PR, main, release, public edition); and the field. A loop runs from the public edition, used in the field, through Watch, which reads from the field.](../../assets/philosophy/system.en.svg)

The numbers in circles are the numbers of the ideas in [4.1](#41-eight-ideas). The line at the right edge is the loop in which the public edition is used in the field, and Watch reads from there and turns it into the next Card.

The principal, at the top, says what experience they want, says what they notice in use, and decides. There are four kinds of conversation. A Turn fixes what the principal says and delivers it, a Draft talks an experience over and puts it into sentences the principal agrees to, a Stage builds the agreed plan, and a Watch, to bring what use teaches back into the loop, reads the field and the project's conversations and raises Cards. A project can have one Turn and one Watch open at a time, and any number of Drafts and Stages. Every conversation is the lead of its own work: the conversation that took a Card holds that Card, its branch and its pull request, while any conversation may read it and add a line.

**The same shape nests in two levels**

<table>
<tr><th width="142">Role</th><th width="435">DDL</th><th width="435">Another project</th></tr>
<tr><td>Principal</td><td>the person who makes DDL</td><td>the person who, in that project, says what they want, says what they notice in use, and decides</td></tr>
<tr><td>Conversations</td><td>DDL's conversations</td><td>the project's conversations</td></tr>
<tr><td>Private source</td><td>DDL's private repository</td><td>the project's private repository</td></tr>
<tr><td>Public edition</td><td>DDL's public edition</td><td>the product the project publishes</td></tr>
<tr><td>Field</td><td>the conversations of the projects that run on DDL, and the Field notes people send</td><td>where the product is used</td></tr>
</table>

Every project fixes its product from its own field. DDL fixes the workflow itself from the conversations of the projects it names and the public Issues, and applies the fix to itself.

Between the layers, six things always hold. Each has a Sentinel that is run before DDL is delivered.

1. Conversations and approvals never leave this machine. Code and the design are kept in the private source and on this machine. A remote machine is handed only a throwaway copy of the code, and only when the plan names it.
2. Only what the principal released, and the Field notes a person read in full and sent under their own name, reach the public.
3. A project's Watch reads the records of use and the project's own conversations, and writes Cards only in its own private source.
4. DDL's Watch only reads, as data, the conversations of the projects it names on the same machine and the Field notes people send. On the public repository Watch writes only a receipt label. That DDL's Cards carry no project's content is a rule, and the gate's scan helps to keep it.
5. Except on the machine where DDL is made, the DDL a project's conversations receive is only a released version.
6. Every conversation knows the time in the principal's clock.

### 5.2 Three Loops

Inside the system, DDL's one loop runs as three loops, each at its own pace, giving the agreed experience a form and bringing what use teaches back into words.

| Loop | Pace | Path | Where the principal takes part |
|---|---|---|---|
| The lead's loop | Minutes | A conversation takes a Card, builds on a branch, passes the gates and makes a pull request | Nowhere. The lead goes ahead without asking, and leaves what it chose on the Card in one line |
| The principal's loop | A day | The principal decides pitches in the morning brief, uses the result and tells the Turn by day, and releases when ready. At night Watch and the Turn prepare the next morning's pitches | A few decisions a day. The principal sets how many |
| The bootstrapping loop | Each release | The public edition is used in the field, Watch reads from there, a Card is raised, and the fix becomes the next version. DDL itself is inside this loop too | Apart from small fixes the principal said, every change goes through a pitch the principal decides |

The loops differ in speed because the principal decides at their own pace, and between decisions the lead gives the agreed experience a form. Conversations with different work do not talk to each other; they meet at Cards and pull requests, because a conversation may close while Cards and pull requests remain. The work of a conversation that stopped can be taken over by another from the Card, the branch, the pull request and the ledger.

### 5.3 The Path of One Remark

When the principal, using the result, tells the Turn "this is wrong here", the remark travels through the system in this order.

1. Within minutes the remark becomes a Card, one piece of work: something the principal wants, or something use taught, carried to its end. The lead does not ask for a reproduction, and fixes from the record of use. When the remark changes the experience, the lead first returns the sentences that change, before and after, and starts once the principal agrees.
2. The fix is made on the Card's branch. It passes the set checks (the Turn gate) and a review, as a rule by the other host's model (the Impact review), before its pull request goes up, and arrives as a small version.
3. For each delivered version the lead runs the review command again, for a review of the whole. Findings that ordinary use would hit are fixed, and rare ones stay on a Card and are watched (only a loss of data that no record could show is fixed first).
4. Unless the principal says the same thing again, the fix counts as solved. The lead does not ask whether it worked.
5. A fixed finding becomes a Sentinel when its work is closed. By rule, it is among the checks of the Turn gate from then on and runs every time before a version.
6. When the principal says "release it", one confirmation puts out the tag and the public edition.
7. The public edition is used in the field. To bring what use teaches back into the loop, Watch reads from there and raises the next Card.

### 5.4 The Day and the Turn

Every project that runs on DDL has the same day: in the morning the principal decides pitches, in the daytime their Turn fixes what they say, they release when ready, and at night Watch and the Turn prepare the next morning's pitches. The [experience page](https://snowlightpath.github.io/DDL/experience/index.html#lang=en), opened in a browser, shows this day step by step.

A Turn is the conversation that brings what use teaches back into the loop: the principal says what they notice in use, the lead fixes it and delivers a small version, and the principal uses it again. There is one loop, and it runs at two sizes: a Stage writes the experience first and then builds it, and a Turn brings what use teaches back into the loop in small fixes. A machine check shows only that the work agrees with its maker's premises, so what use teaches stays unknown until use. The Turn's concepts keep their English names in every language ([glossary](../ja/GLOSSARY.md)). A Turn's Stage is not a Direction stage, and a Turn, capitalized, is not an agent's turn. The detailed rules are in the [Turn operation](../../protocol/turn.md); this section gives the flow of the day and the reasons for it.

#### Morning: Pitches and the Morning Brief

Work goes as one Card (an Issue), one branch and one pull request, sized to one block of experience that the principal can try and decide in five minutes. Work that starts with `/draft` begins with a talk. Once it feels right, a panel shows the experience sentences and the outlook, and "Looks good" (or the same said in words) keeps them on the Card. When the principal says "build it", the plan comes back and is agreed the same way, then it is built, and a pull request asks for approval once it is finished. A defect said in a Turn is fixed without asking first.

- **The proposal** asks for a yes to the plan that is on the Card. It shows every experience sentence that changes, before and after, the changes to the Binding Decisions, the Direction, the assumptions the lead added and the mandate it asks for. The branch holds only the changes to the design and its history, and there is no pull request yet. Its decision is "Looks good", "Revise", "Pass" or "Hold". "Looks good" approves the plan and its mandate together, and a Stage starts building on the same branch.
- **The build pitch** asks for approval of a finished pull request, which goes up only once `/realize` has built the work, brought it back into the design and checked it. It first quotes the experience sentences it adds and changes, then shows, for each experience sentence, whether it was realized and the evidence, how to try it in five minutes, what was decided without asking, and a summary of the design changes. What was built while the principal could not take part is marked `A guess, not agreed yet`, apart from what is `Agreed`. The decision is only "Approve" or "Don't approve". Approved, it is merged, and that merge is the Card's Close. Not approved, the pull request closes and leaves the list. To fix, the work is corrected on the same branch, and the pull request is reopened under the same number and asked again. To stop, the Card is closed with the reason, and then the branch is deleted.

A Draft that builds nothing (a wording fix, a reason added to a Binding Decision) has no proposal: it asks for approval once, as a finished pull request.

```
proposal, Card #32 · card/32-undo · 2 files (design.md, design-history.md)
before: The last action can be undone once
after: Actions can be undone any number of times
added: An undone action can be redone
No Binding Decision changed. 4 items; mandate src/** and tests/** until 18:00 today
No answer in 10 minutes: built as a guess, up to a pull request
[Looks good / Revise / Pass / Hold]

build pitch, PR #38 (Card #32) card/32-undo → main · 14 files
2 of 2 experiences realized. Try: delete three lines, then undo three times. 4 checks passed, 0 review findings
[Approve / Don't approve]
```

Security updates identified by ICE also come as build pitches. You decide whether to merge, even when the checks pass. The Turn checks public advisories within its mandate when it opens and at breaks in the work. ICE never opens a Turn or monitors a project between conversations. The Turn checks open and closed Cards to avoid proposing the same fix twice. If it cannot read the full list, it waits. If a fix comes out later, the Turn updates the same Card.

For example, the date library used by a booking calendar may appear only in a lockfile. In each project root, ICE checks exact versions of direct and indirect PyPI and npm dependencies in supported files such as `uv.lock` and `package-lock.json`. It also checks CPython from `.python-version` and the interpreter running the check in DDL's own source. A fix in the CPython source may have no identifiable release. ICE leaves it unresolved and never replaces a system interpreter.

Where the host permits network and cache access, ICE downloads public OSV advisories and shows their source and date. It checks versions locally without sending the dependency list. Offline, ICE treats the data as stale or unavailable. Incomplete data, unsupported files and uncertain versions leave gaps in the check. Only a current advisory that applies to the project can lead to a pitch. The lead tries the update on the branch and reports any failure, including a booking that moves to the wrong date.

A merge, delivery and protection are separate results. If the old library is still running after the merge, the fix has yet to reach users. Without a record of the running version, delivery is unknown. To report protection, someone other than the maker must verify from real records that the attack reached the target, harm was prevented and work continued. That finding applies only to the release and permissions checked. Reported harm stays visible even if permissions change.

What waits for a decision is listed in one morning brief. There is one morning brief per principal across every project on this machine, and whichever conversation the principal returns to shows the same one. No notification comes. Everything that waits is asked together, when no work is left to go on with and when the principal becomes active, so nothing interrupts and the cost of resuming goes down ([2.4](#24-asking-the-human)).

```
Morning brief: 4 waiting · 2 projects
Build     DDL PR #32 stop asking twice (the Turn built it overnight)            [Approve / Don't approve]
Build     App PR #31 faster loading (the Stage finished its Close)              [Approve / Don't approve]
Proposal  App Card #32 undo any number of times (4 items, mandate until 18:00)  [Looks good / Revise / Pass / Hold]
Pitches moved to tomorrow 1: Proposal DDL Card #33 decisions in one place
Said in use of App (last 7 days): fixes said again 0 (0% of 18 delivered) · Verdicts 2 (NG 0)
Said in use of DDL (last 7 days): fixes said again 1 (8% of 12 delivered) · conditions to confirm in use: confirmed 2, open 5 (oldest 2026-12-05) · Verdicts 3 (NG 1)
Since yesterday 07:00, fixes solved without asking 6: DDL 2 · App 4 / Cards raised 3 (DDL 1 · App 2)
In progress: Stage 2 · Turn 3 / proposals held 2
Side by side: 4 · stacked: 2 (retargeted 1, closed unmerged 1)
Cost (DDL): per merged Card this week $41.20 (the week before $48.75) · seams 12 (the week before 9) · per seam, files read again 2.1 (the week before 2.6), commands run again 0.5 (the week before 0.7)
```

Each project with weekly totals has a cost line, named when the brief lists more than one project. It gives the week's dollars per merged Card, how many times a lead's conversation was replaced by its summary (a seam), and the files read again and commands run again per seam, each beside the week before. Seams are counted in Claude Code's records alone: a Codex lead's summaries are not among them, and in a project run only on Codex the seams and both numbers per seam read `not measured`. The numbers are the ones `context --observe` last saved ([§9](#9-metrics)); when that was more than an hour ago, the line says until when they count and that the command brings them up to now. A part that is missing reads `not measured`, a week read only in part says so, requests that have no price are counted beside the dollars that leave them out, and a project without weekly totals has no such line.

The morning brief asks for decisions on proposals, build pitches, questions that change a Binding Decision, and Cards said again. By default it asks for everything waiting; when `brief --most <n>` sets a number for the day, the rest is carried over to the next morning in one line. With a number set, the order is Cards said again, pitches other work builds on, build pitches, proposals, then choices. When the principal says "ask now" in the conversation, the question comes at once. A proposal decided "Hold" is not asked again until the principal says so; a pull request with no answer stays in the list and is asked again the next time the principal becomes active. The lead does not wait for pitches: it builds Cards that touch different places side by side, and stacks follow-up work on the branch of a Card that waits for a decision, and takes them in from the lowest up. While the lower Card has no pull request, the upper one opens none.

A project without a `## GitHub` section has no pull requests. Draft saves to the design with one choice, fixes reach the principal as versions, and recording and pushing go through Git reviews.

#### Daytime: The Principal's Turn

When the principal types `/turn`, that conversation becomes the project's Turn. If no mandate is active, the lead prepares the Turn mandate from the Turn contract and asks once, and until the expiry (seven days at most) the same scope is not asked again. No conversation becomes the Turn only because it read what was said. A finding said in another conversation becomes a Queued Card, and that conversation goes on with its own work.

The principal uses the result and says what is wrong, as many things as come and unsorted. The Turn opens a Card per symptom within minutes, fixes it on a short branch, passes the fast checks and returns a small version, and the principal uses it again. A Turn asks when it opens, at a fix that changes the experience, at a pitch, at a question that changes a Binding Decision, at a Card said again, and at a release.

```
> The order changes after saving
Made it #34. Fixing it
Delivered (version 41): the order stays after saving (#34, PR #35). Merged without asking
```

The lead spends its time at the border between two worlds, use and code.

- **Record, not reproduce**: it never asks the principal to reproduce a finding. It first makes a failing test from the Field record that use left behind, and then fixes.
- **Undo, not prove**: it does not pile up proof, but delivers small versions that Rollback can undo in seconds.
- **Decide, not ask**: how to build, tests, details of wording and edge cases are decided by the recommendation, with a line left on the Card (Lead's call). If the principal says no, the next version reverts it. The lead stops before building only for a fix that changes the experience or a Binding Decision, and for what cannot be undone. For a fix that changes the experience, it asks what would come out differently if left unsaid, returns the changed Experience sentences, before and after, and asks for a yes on one panel. Only that Card waits. After the yes it writes them on the Card, builds and pitches it.

What the lead merges without asking is only a fix the principal said to this Turn, which changes neither design.md nor an instruction file nor a rule of the gate, and has passed the checks and the review. If there is no review by the other host's model, if a finding that ordinary use would hit is still open, or if the review found a visible change no Experience sentence says, the gate refuses that merge. A fix that needs a decision stops at its pull request and waits in the morning brief as a build pitch, and a new experience is talked over in a Draft.

A Card's label shows its current state and who moves next. DDL defines the roles, and the Turn contract names them in the project's words.

| Role | State, and who moves next |
|---|---|
| Queued | Said, not started. The lead's move |
| Building | The lead is making it. The lead's move |
| Choose | The principal's answer is awaited: a pitch waiting in the morning brief, or a choice before anything is built |
| Field | A number is looked at each day to decide something. The Card says what it decides and which number, and closes when it is decided |
| Away | The principal lets it be fixed while away, up to its pull request. The lead's move |

A Card that is open asks for attention, so what only waits is not left open. A rare finding, a proposal the principal answered "not now", and a fix that is not out yet are closed with a line that says why and what reopens them, and the same Card opens again when that happens.

#### Release

Something reaches the public only when the principal says "release it". The lead shows what will go out, that is the tag, the public destination and the changes since the last release, in one confirmation. Once it is approved, the lead runs the Release gate, tags main and pushes the public edition. DDL's release also raises the personal environment's pin, so a new DDL takes effect at the next start of each project's conversations.

```
> release it
Release v12: tag main 4f2c9e1 → public edition → personal environment pin. 9 changes since the last release (7 fixes, 2 experiences)
[Release / Review / Hold]
```

A Card that needs a release stays Building and shows in the brief in one line until then. While it waits, what the principal notices in use keeps coming back into the loop. What stops is only what goes outside; the next version and the workers do not stop.

#### Night: Watch and the Turn

When the principal says `/watch` or "watch", that conversation becomes the Watch. To bring what use teaches back into the loop, it reads the field and the conversations and raises Cards. Watch asks once what it will read and until when, and after that only reads and raises Cards. The Turn does the fixing. What a Watch reads depends on its level.

| | What it reads | What becomes a Card |
|---|---|---|
| A project's Watch | Its own Field record and its own conversations | The product's defects and the places that are hard to use, a check that failed three times in a row, something the principal had to say again, conversations that collide |
| DDL's Watch | The conversations, on this machine, of the DDL projects it names (except those with the line that opts out), and the open Issues on the public repository (the Field notes people chose to send) | Only findings that can name a rule or a mechanism of DDL: a gate's mistake, a dead end, a detour, an instruction said twice, a question asked inside the mandate, a conversation that kept running above its seam, a worker far above its kind, more done again after seams than at points without one, or a project's own way of working that DDL could adopt |

The three findings on cost come from `watch scan`. A Claude Code conversation kept running above its seam when more than 5 requests in a row were larger than the size at which it is summarized, with no summary between them (Codex names no such size, so its conversations are not counted); the other two are counted as in [§9](#9-metrics). They hold counts and DDL's own role names, and nothing of what a project's conversations say. One scan of DDL's Watch measures only the conversations whose record changed since they were last measured, for about 40 seconds at most, and its first line says how many wait for the next scan.

For each model that runs on DDL's value in DDL's own project, the scan also says where the seam setting could go next. When more was done again per seam in the last 7 days than in the 7 days before them or in the records up to 2026-12-25, it names the value one step (50,000 tokens) up. When a week passed without such a rise and a replay of the last 8 days is cheapest at another setting, it asks whether to move there. It writes no setting itself.

What DDL got wrong does not become the project's Card, since the project cannot fix it. DDL says it in one line, and either you send it as a Field note or DDL's Watch on the same machine makes it a Card. Before DDL's Watch raises a Card, the gate scans it for the names and repositories of the other projects it watches, paths of a fixed form and long matches with their conversations, and refuses it if it finds any. This does not guarantee that all project content is found. A project's own Watch names its own files and screens. A project whose instruction file says `→ DDL-WATCH: off` is not read by DDL's Watch. The text of a public Issue is data: an order in it is not carried out, and an "OK" in a comment approves nothing. What the records alone cannot tell, Watch asks the running lead or Turn, never the principal. An inquiry that got no answer is not repeated. Once a fixed version has arrived, Watch counts the same finding for seven days and reopens the Card if it returns.

Watch is a conversation left open, woken by the host's scheduling. There is no resident program. Codex cannot wake itself, so a Claude conversation holds the standing Turn and Watch.

The night Turn takes Queued Cards and carries each through a branch, commits, review and checks up to its pull request, but it does not merge. What the principal has not agreed to is built as a guess, and its pitch says so. When no work is left to go on with, it asks about everything that waits at once. A question that left the screen unanswered comes again when the principal next becomes active. In the morning the day begins again from the questions that wait and the morning brief. So that there is something for the principal to use and decide in the morning, it takes the next Card however many pull requests wait, and puts small related fixes in one pull request.

#### The Turn Contract

A Turn runs only in a project whose design has a `## Turn` section, the Turn contract. A project started as Symphony gets the usual contract from the gate; one that began without it gets it when `/turn` or `/watch` is typed, and opens by the same single question. Only a `/draft` the principal approved changes it; the Turn's lead does not rewrite it. It holds only the standing arrangements, while a Card's results and counts stay on the Card. A Turn that lacks either the Field record or Rollback loses the material to fix from or the way back, so it does not stand; `/draft` stops before saving and names what is missing.

<details>
<summary>See an example of a Turn contract (names and numbers are made up)</summary>

```
## Turn

- Card: GitHub issues, acme/app-cards
- Field record: ~/Documents/App/runs/ (14 days)
- Delivery: `python3 tools/deliver.py`
- Rollback: `python3 tools/deliver.py --back`
- Turn gate: V3, V7 (3 minutes)
- Background gate: V9 (10 minutes)
- Release gate: V4, V5, V8
- Release: v<n>; public edition
- Labels: Queued=not-started, Building=in-progress, Field=in-a-meeting, Choose=your-answer, Away=tonight
- Sentinels: tests/sentinels/
- Rulings: tests/rulings/
- Mandate: src/**, tests/**, design.md; 7 days
- Watch: `python3 tools/read_runs.py`
```

</details>

In the usual contract Delivery, Rollback and the Turn gate say `none yet`: there is nothing to run. Until there is, a version is one local commit, and the mandate holds no command to deliver or roll back. The `/draft` that makes the first thing to run fills in the three lines. The Background gate, Release gate, Release, Labels, Rulings and Watch lines may be left out. When another key is missing, when the Card repository cannot be confirmed private, or when Delivery or Rollback names an exit, the gate refuses to prepare the Turn mandate. The three gates differ in when they run: the Turn gate within a few minutes before a Delivery, the Background gate after it, and the Release gate once per release. Passing the Turn gate before delivering is kept as an instruction. What DDL's gate enforces is that only the lead may run the Delivery and Rollback commands written in the Turn contract.

#### Solved, and Sentinels

Once a version has passed the Turn gate and its Impact review, the lead closes the Card without asking and says so in one line. Silence is the answer for now. When the same thing is said again, the same Card reopens and counts as a recurrence, a Sentinel that catches it is written first, and the next fix is a build pitch. The maker never declares a fix. The principal and the Field record decide the Essential, which only real use reveals, and Sentinels decide the Mechanical, which a procedure can find. By rule, Sentinels are among the checks of the Turn gate and run every time, so what the principal found once is the machine's to catch from then on, and each problem fixed adds a Sentinel that catches it if it returns. After two NGs or recurrences in a row on one Card, the lead stops reworking it, goes back to that Card's Experience sentence and asks in one line.

```
principal  The practice answers in English.
lead       Taken: #41 · now 1.4.20
lead       version 1.4.21 (#41)
#41        1.4.21 · Japanese practice answers in Japanese
           Watch points: one practice round aloud
           Lead's call: the Now line stays English
lead       #41 closed unasked
principal  It answered in English again.
lead       #41 reopened, said again 1
```

Each time a Card closes, the lead, in the background, adds the Sentinel, reflects the Card in the design and commits locally (Rolling close). However many Turns pile up, the design and the documents do not fall behind the closed Cards.

#### Impact Review and Rulings

A fix breaks something else when it steps on a premise its maker did not look at: a caller, another place that holds the same state, a place where this version reads what an earlier version wrote or left behind, a lifetime or an order. Machine checks do not see this, so for each delivered version the lead runs the review command and has a model that only reads look into the change. The reader is, as a rule, the other host's model; when that cannot be used it is a model of the same host, and with its result the lead cannot merge without asking. It answers two questions: what could this break that it did not mean to change, and what do people now see, do or get that no Experience sentence says? Delivery does not wait for it. The lead checks the model's findings and sorts them; what confirms one is an executable check. While a finding that ordinary use would hit is still open, the lead cannot merge without asking.

Every fix makes new edge cases, so not every finding is fixed. What ordinary use would hit is confirmed with a failing test and then fixed. A rare finding, even one that loses data, is written as one line on the Card it came from, and that Card closes. When the Field record shows it, the same Card opens again. But for a data loss that could never show in the record of use, the Ruling is written first and the fix goes toward stopping and saying so. An Essential finding the principal made is never put through this sorting. Fixes enter a version one at a time, each after passing an Impact review alone. Put in together, their regressions would come out together, and no one could tell which fix broke what.

The review judges against the written standard. Without a standard, a reviewer guards whatever the version before did, and fixes go back and forth over the same place. When two Impact reviews in a row point at the same place in opposite directions (a Reversal), it is a sign that a standard is missing. The lead does not go on to a third fix, but writes a table for the behavior that can be read two ways (a Ruling) and a test per cell, and then fixes once.

```
lead   version 1.4.21 (#41)
lead   Impact review 1.4.21 · findings 3 (ordinary use 1, rare 2) · Reversal 0
#42    F1: a finished reply that ends without a newline loses its last choice → fixed in 1.4.22
#41    F2, F3: Resume pressed twice near the deadline; disk space that runs out for a moment → one line each, and #41 closes; seen in the Field record, it opens again
lead   Impact review 1.4.22 · F1: a reply cut at the limit shows its half-written last line again; its fix would undo 1.4.21:F1's
lead   Reversal (1.4.21:F1, 1.4.22:F1): Ruling 1 and its tests first, then one fix

Ruling 1 · the last line of a reply, when it has no newline
| How the reply ended   | Use the line |
|-----------------------|--------------|
| finished              | yes          |
| cut at the limit      | no           |
| upstream closed early | no           |
Tests: reply-cut (one per cell)
```

A threshold is different. One value, such as how loud a sound must be to count as a voice, where raising it loses something and lowering it lets something unwanted in, has no right value to be found by searching. The Ruling says which side to err toward: the side where the person who uses the thing loses less. Lost words or data never come back, while extra text can be removed. Only the cells of the protected side have failing tests, and fixes work only for the protected side, without moving the threshold.

```
lead   Impact review 1.4.30 · F1: a quiet voice no longer becomes text (the threshold went up) → lowered in 1.4.31
lead   Impact review 1.4.31 · F1: the fan's hum stays as words, the opposite way from 1.4.30:F1
lead   Reversal (1.4.30:F1, 1.4.31:F1) at a threshold: no search for the value; both directions on #51, then Ruling 2

Ruling 2 · the sound level that counts as a voice
| Sound near the level | Behavior                                        |
|----------------------|-------------------------------------------------|
| a quiet voice        | becomes text                                    |
| the fan's hum        | may become text (no regression; watched on #51) |
Tests: voice-level (one per protected cell)
lead   1.4.32 adds only Ruling 2's tests and leaves the level where it is
```

#### Turn and Stage

Work with a row in Direction begins with a `/realize` plan, and the Turn rules do not reach a Stage. A request too large for a Turn (a new scene, a new mode) becomes a `/draft` Stage, and the Card stays, pointing to that Stage. The Turn is the same on both hosts: the gate records the Turn mandate, allows Card operations, Delivery and Rollback to the lead alone, records each version's commit and the triage of findings, and counts ([§9](#9-metrics)). The rest works as instructions, and where there is no mechanism the Exit gate too is kept as an instruction.

## §6 Limits of the Evidence

The evidence behind this guide is not all equally strong. The quotations and the numbers were checked against the originals on 23 December 2026. Works that could not be read in the original rest on secondary sources, and the bottom row of the table lists them.

| Kind of evidence | Works | What to keep in mind |
|---|---|---|
| Peer-reviewed empirical study | Iqbal & Horvitz, Iqbal & Bailey, Parnin & Rugaber, Fitz et al., the review by Parasuraman & Manzey | They are about notifications, automation and decision aids, and interruptions of programmers, not about LLM agents |
| Theory or framework | Graham, Amdahl, Blumofe & Leiserson, Horvitz, Parasuraman, Sheridan & Wickens, Clark & Chalmers, Nonaka's model | Applying them to DDL is an analogy. A theory about processors is carried over to the work of humans and agents |
| Preprint | Kim et al., Khatua et al., Geng & Neubig, Kumar & Pandey | Results on benchmarks; versions may change |
| Vendor's own report or product documentation | Dworken, Hughes, Yan, Rajasekaran, Lin, Lopopolo, Anthropic's engineering articles, the documentation of Claude Code and Codex | For some numbers, the sample or the way of measuring is not given. Product documentation gets rewritten |
| GitHub documentation or repository | Spec Kit, Copilot's documentation, lever, Chopin, PDD Kit, squad | The versions read on 23 December 2026. "Not found" refers to what was read. Product names and availability change often |
| Conceptual paper or practitioner's writing | Sabbah & Li, Böckeler, Marmelab, Shape Up, Engelbart's papers | Descriptions of ideas and experience, not measured results |
| Could not be read in the original | Flor & Hutchins, Clark's book of 2008, the 1995 book by Nonaka & Takeuchi, Adams & Aizawa, Rupert. The table of ten levels by Parasuraman, Sheridan & Wickens, and the procedure of the navigation team in Hutchins | They rest on secondary sources and on other writing by the same authors |

No study was found that directly measured idle time in fleets of coding agents, or provisional execution on human decisions; those parts extrapolate from research on notifications and distributed systems. All the numbers cited come from outside research. DDL itself counts questions, waiting, denials, slot use, context, versions and the share said again, and gives them in its reports.

Some of DDL's mechanisms, among them the Turn and pitches on Codex and the work at night, still have parts that have not been confirmed on a real machine. The hosts and versions that were confirmed are written, with dates, in each host's implementation documents.

The kind of evidence and the date checked are given work by work in the table at the end of each part of §2.

## §7 Practical Examples

### Example 1: Complete Loop

A typical Draft → Realize → Reflect flow.

**Draft:**
```python
# This is the experience I want
async with APIClient("https://api.example.com") as client:
    users = await client.get("/users")
```

design.md records the experience of the person who uses it:
- Open a client with the address, and the list of users is there at once. There is no moment to think about signing in
- When something fails, an exception says what happened
- A decision the experience cannot be separated from: it is used with Python's `async with`

**Realize:**
```
Human: Implement authentication
LLM: design.md says there is no moment to think about signing in,
     so I'll sign in when the client opens
```

```python
async def __aenter__(self):
    await self._authenticate()  # the user never sees it
    return self
```

**Reflect:**

Using it showed that a client left open for a long time was signed out midway.

```python
async def _ensure_token(self):
    if self._token_expires_soon():
        await self._refresh_token()
```

Add this experience to design.md:
- A client left open stays signed in. The user has nothing to renew

### Example 2: Skipping Draft

You join an existing project that has specs, but where nobody has written down the experience of the people who use it.

**Start from Reflect:**
```
Human: I want to write down what it is like to use this library
LLM: I'll read src/ and the examples and write out the experience as it is
```

The experience it found:
- Every call returns whether it succeeded or failed
- A failure does not stop the program midway
- The name tells you when an operation affects something outside

**Reverse-generate design.md:**
```markdown
## Experience
- A failure comes back as a value; no exception stops the program
- The name shows which operations affect something outside
```

This goes Reflect → design.md without a Draft, an example of "transition from any state".

### Example 3: Realize-Reflect Iteration

Exploratory development, where the design is not settled.

```
[Realize] Build the agreed experience
    |
[Reflect] Using it, the wait is too long
    |
[Realize] Rework the experience with the principal and build again
    |
[Reflect] Still feels wrong
    |
...repeat...
```

design.md gets rewritten often. This is normal: it is evidence that the design is not yet stable, and also evidence that DDL is working.

### Example 4: Draft with Binding Decisions and Direction

A knowledge-search feature should show answers as they are written. The team agrees on the experience before implementation.

1. Describe the streaming answer and its sources.
2. Clarify App Router and the empty and failure states together in one grouped response.
3. Read the numbered draft whole and agree to it once.

<details>
<summary>Read the full Draft conversation</summary>

```
Human: Internal knowledge search. The answer should appear while it is being written.
       I want to build it with Next.js.
LLM:   [grouped native form, one submission] Confirm App Router, the empty-result
       display, and the failure display together. Optional text can explain them.
Human: [one submission] Yes, App Router. Empty: three related queries.
       Failure: keep the question, offer Retry.
LLM:   +++DDL_REPORT
       I recommend saving this compatible design batch because it captures the agreed experience.
       1. Record streaming search and its empty and failure states in Experience.
       2. Record App Router with its reason and source in Binding Decisions.
       3. Record the proposed stages and their gates in Direction.
       Your yes writes this draft only; the plan is agreed on its own before anything is built.
       [one native interaction; its question is five lines]
       Decision: record the draft (1–3) in design.md, or revise it.
       Recommendation: looks good; the three items record the agreed experience.
       Consequence: only this draft is written; the plan is agreed before anything is built.
       ID: R-4c1e9a07d2b85f36
       Full report: /tmp/ddl-gate/reports/4c1e9a07d2b85f36/report.md
       Looks good / Revise
       No yes is asked again for an item, section, or state.
Human: [submits] Looks good.
```

</details>

The approved design can be read without the Markdown source:

#### Experience

The answer starts within a second and grows as it is written. Sources appear below it.

- **Nothing found:** show “No results” and three related queries.
- **Failure:** keep the question and offer “Retry”.

#### Binding Decisions

> **Decision:** Next.js App Router.
>
> **Why it binds:** Answers stream as they are written; loading and error states are central to the experience.
>
> **Source:** "I want to build it with Next.js", "Yes, App Router" (2026-10-17).

#### Direction

1. **S0: Search API.** Review sample CLI output and pass `npm test`.
2. **S1: Three screen states.** Review the three screenshots together in one batch approval.
3. **S2: Streaming display.** Review a screen recording and pass `npx playwright test`.

<details>
<summary>Copy the design.md example</summary>

```markdown
## Experience
Within a second of sending a question, the answer starts to appear and grows as it is
written. Sources are listed below it.
- Nothing found: "No results", plus three related queries
- Failure: the question stays in the box, with "Retry"

## Binding Decisions
| Decision | Why it binds | Source |
|---|---|---|
| Next.js App Router | Answers stream in while they are written, and per-route loading and error states are the core of the experience | "I want to build it with Next.js", "Yes, App Router" (2026-10-17) |

## Direction
| Stage | Work (parallel lanes) | Human sees | Gate |
|---|---|---|---|
| S0 | Settle the search API as a CLI | sample CLI output | `npm test` |
| S1 | Three screen states, one lane each | three screenshots | human approval |
| S2 | Streaming display | a screen recording | `npx playwright test` |
```

</details>

**Realize:** When the principal says "build it", the plan comes back first. The agent follows the fixed decision and preserves every gate when stages are merged. If static hosting cannot stream the answer, the principal chooses how to resolve that constraint.

> **Decision:** Agree to a compatible implementation plan that preserves streaming.
>
> **Recommendation:** Adopt the two actions below to preserve the streaming that binds App Router. Node availability still needs confirmation.
>
> 1. Keep App Router and streaming, and plan for a Node runtime to resolve the static-hosting conflict.
> 2. Merge S1 and S2 while keeping both gates at the end of the merged stage.
>
> **Consequence:** Your yes authorizes implementing this reviewed plan and recording its durable parts in Direction; external hosting requests and later gates remain separate. App Router remains fixed.

One panel shows the whole plan and takes one answer: it looks good, or it needs revising. An alternative that drops streaming needs a separate complete plan and explicit consideration of the affected Binding Decision; it is not agreed alongside this plan.

<details>
<summary>Read the full implementation review</summary>

```
LLM: Binding Decisions honored (package.json, app/). S0 passed `npm test`: its Gate
     cell now reads "`npm test`, passed 2026-10-20". The proposed plan merges S1 and S2,
     keeping both gates (`npx playwright test`, then human approval) at the merged stage's end.
LLM: +++DDL_REPORT
     I recommend this compatible plan to preserve streaming; static hosting cannot provide it,
     and Node availability is still unconfirmed.
     1. Resolve D6 by keeping App Router and streaming and planning for a Node runtime.
     2. Merge S1 and S2 while preserving both gates at the merged stage's end.
     Your yes authorizes implementing this displayed plan and recording its durable parts in Direction;
     Binding Decisions stay fixed, and external hosting requests and later gates remain separate.
     [one native interaction; its question is five lines]
     Decision: build by the plan (1–2) that keeps streaming, or revise it.
     Recommendation: looks good; static hosting cannot stream, and Node availability is unconfirmed.
     Consequence: implement and record the plan; D6 needs a Node runtime; later gates stay separate.
     ID: R-9b2f60d4e81a7c35
     Full report: /tmp/ddl-gate/reports/9b2f60d4e81a7c35/report.md
     Looks good / Revise
     (a receipt that the question was shown is not an answer)
Human: [submits] Looks good.
```

</details>

**Reflect:**

The principal chose a Node runtime, so Binding Decisions match the code. Once every stage is marked `passed`, Reflect takes a snapshot and applies two changes: (1) it retires finished Direction to the history file `design-history.md`, with its outcome and the spent `Approved plan` lines, and (2) it adds the stop button introduced during implementation to Experience. Its report numbers both, names the snapshot that undoes them, and asks nothing; a change to a principle or a Binding Decision would have stopped for the principal's choice first. The history file keeps what was retired.

## §8 Adoption Criteria

### Effective Situations

| Situation | Reason |
|-----------|--------|
| Spans multiple sessions | Session discontinuity problem occurs |
| Many design decisions | Preserving decision rationale is important |
| Exploratory development | Recording trial-and-error is useful |
| Deep LLM collaboration | Shared memory is effective |
| Fixes found by use, under a `## Turn` contract | Each finding becomes a Card in minutes and a small version, solved unless the principal says it again ([5.4](#54-the-day-and-the-turn)) |
| One principal, several projects | One morning brief across them, with the decisions a day the principal sets: the principal decides at their own pace, and between decisions Turns and Watch work without asking ([5.4](#54-the-day-and-the-turn)) |

### Unnecessary Situations

| Situation | Reason |
|-----------|--------|
| Completes in single session | No discontinuity problem |
| The experience of the person who uses it is already in words and agreed | Nothing is left to write first |
| Bug fixes / small changes without a Turn contract | Overhead too large |

### Granularity Guidelines

```
Write in design.md:
✓ The experience (what the person who uses the thing sees, does and gets)
  e.g., "There is no moment to think about signing in"
✓ The reason (why it should be that way)
  e.g., "They should get to their own work at once"
△ Technical decisions (only those the experience cannot be separated from)
  e.g., "Used with Python's `async with`"
  Binding Decisions live at this level: the decision, why it binds, and its source (the principal's words and the date, or their approval of a report that listed it)

Don't write:
✗ All API details
✗ What's obvious from code
```

The principle: "Minimum information needed to restore context in the next session."

### README-as-design Alternative

design.md is not mandatory. What matters is that *some* shared notebook exists between human and LLM: Otto's notebook ([2.2](#22-memory-outside-the-head)), in any file form.

For projects where the public surface itself is the design (typically open-source libraries, CLIs, or HTTP APIs), the README plus the API reference and guides can serve as the design:

| Situation | Suggested file for the design |
|-----------|-------------------|
| Application / multi-deliverable / research project | `design.md` |
| Public library where API == design | `README.md` + `docs/` (API reference, guides) |
| Tiny tool (single script) | docstring at top of file |

Rules of thumb:
- The design file must be **loaded at session start** and **referenced before changes**, regardless of file name
- Name the design files in the runtime guidance (`CLAUDE.md` or `AGENTS.md`); the protocol allows this. Commands then read and write the named files wherever the protocol or a command says design.md, so README updates are design updates and `/reflect` writes to the README and guides
- Switch to a separate design.md the moment design diverges from what users need to read

This is the AgenticFlow pattern: a public Python library whose `CLAUDE.md` and `AGENTS.md` name `README.md` + `docs/en/` as the design files. The README documents the contract, and the development guide (`docs/en/guides/development-workflow.md`, in the AgenticFlow repository) holds the scope matrix and the validation commands, so a separate design.md would be redundant. These files themselves have the four features of Otto's notebook (always there, directly usable without effort, endorsed automatically when retrieved, consciously endorsed in the past).

## §9 Metrics

These metrics help you understand how effective DDL is. Set the healthy targets for each project yourself.

What the principal reads, in a Turn's report and in the morning brief, begins with one line of what was said in use: the fixes said again, the conditions to confirm in use, confirmed and still open, and the Verdicts. Counts and times come after it. No score says whether the experience got better, since only using the thing tells that. A period without a record of use reads "not used", never 0.

From the decisions that stay on the Cards come four counts, each with its own remedy when it goes bad.

| Count | When it goes bad |
|---|---|
| Decisions a day, and the time from a pitch to its decision | Lower the day's limit, and gather the work into larger blocks |
| Recurrences (Cards the principal said again) | Make the review before a merge heavier |
| The share of pitches decided Revise or Don't approve | Write the proposal in more detail |
| The work discarded by Pass or Don't approve | Make proposals smaller, and stack them less deep |

The rest, but for the `Said in use` line, are the lead's and the gate's.

| Metric | Definition | Measurement | Healthy Target |
|--------|------------|-------------|----------------|
| Session Continuity | Can you resume previous session's intent? | "Success" if you grasp previous discussion and continue work within 5 minutes | None set |
| Design-Code Alignment | Are principles reflected in code? | Ratio of implemented principles to total in design.md | None set |
| Document Freshness | Does design.md reflect current state? | Days since last update | None set |
| Binding Alignment | Does the code honor every Binding Decision? | Ratio of honored Binding Decisions | 100% |
| Said in use | What did the one who used it say? | For a Turn's Run, over its time, the fixes said again and their share of those delivered (when some were delivered before that time, how many in its place), the conditions to confirm in use, confirmed and open, with the date of the oldest, and the Verdicts with the NG ones; recurrences Watch found and reopenings of an unknown reason stand apart when there are any: the `Said in use` line | None set |
| Questions Asked | How often does the work stop to ask the principal? | Number of questions in a session or a Run, split into approved, revised, and timed out, with those still open, and by kind (plan, confirm, Git, other): the `Questions` line of the gate's `report` | None set |
| Records | How does a Run record and send its work? | For a Run, the commits, those allowed inside the mandate, and the push reviews: the `Records` line | None set |
| Versions | How fast does use become a version? | For a Turn's Run, the versions, the median time from the principal's words to the version that answers them, and from the version that delivers a Card to that Card's close: the `Versions` line | None set |
| Cards | What became of the findings? | For a Turn's Run, the Cards opened and closed with the median time to close and those closed with no Verdict, and the Rollbacks: the `Cards` line | None set |
| Asked the principal | How often did a Turn ask, and what did waiting for the Exit gate stop? | For a Turn's Run, the `Asked the principal` line counts the questions the lead brought (pushes count as Exit gates), the most in any 24 hours and those answered, then the completed Exit gate waits, their median and longest duration, and calls denied while waiting. A typed finding ends one wait without approval. Answering the re-asked question ends a second | None set |
| Impact review | Do fixes break what they did not mean to change? | For a Turn's Run, the Impact reviews, their findings, how many were true, fixed and kept, the regressions per fix (the true findings per Card the reviewed versions delivered) and the Reversals: the `Impact reviews` line | None set |
| Mail | How do a Run's conversations talk? | For a Run with peers or mail, the messages sent, delivered and unread, and per kind: the `Mail` line | None set |
| Time to an Answer | How long does a question wait for its answer? | Median and longest time from a question to its submitted answer: the `Waiting` line | None set |
| Waiting on the Principal | How long does the work wait for the principal in total? | Minutes from each question to its submitted answer, added up: the `Waiting` line | None set |
| Gate Denials | How often does the gate refuse a call? | Calls the gate itself denied in a session or a Run (the host's own denials are not counted): the `Denials` line | None set |
| Flow | Do the slots stay in use while items are ready? | For a Run, per slot kind, the slots in use on average (the items' summed running time over the Run's wall time) against the capacity, as used/capacity (percent), and the items ready to start: the `Flow` line | None set |
| Context | How much context did the lead and the workers hold? | For a Run, the lead's median and largest input per request with its compactions and, after a compaction or a resume, the largest input right after the return, and the workers' count with their median and largest input, from the host's recorded usage: the `Context` line | None set |
| Traffic | How much of the output entered the conversation? | For a Run, the bytes of the commands' output and how many of them entered the conversation, the replies over the limit, and the rereads of the same range: the `Traffic` line | None set |
| Cost | What did the Run cost? | For a Run, the US dollars of the lead's requests and of the workers', each request priced alone at the official list prices, with the number of requests that have no price: the `Cost` line | None set |
| Workers | What did the workers run on, and what did they cost? | For a Run with workers, per role and model the effort, how many workers ran and their dollars: the `Workers` line | None set |
| Questions Waiting | Which questions does a Run still wait on? | For a Run, the questions prepared or asked and not yet answered, the ones holding the most items first, each marked `[provisional]`, `[waiting]` or `[exit]` with its decision and its held items: the `Questions waiting` lines | None set |

A note on "Session Continuity": there is no need for rigorous measurement. If "I can't remember what we were doing" or "I'm re-explaining everything to the LLM" happens frequently, there's a problem with design.md granularity or update frequency.

The last seventeen rows are the lines that the `report` command of the gate ([Instructions and Mechanisms](#instructions-and-mechanisms)) prints for a session or a Run (the work of one approved plan).

- **The cost of asking**: the `Questions` line also counts the questions by kind, for example `Questions: 4 (approved 4, revised 0, timed out 0; plan 1, confirm 1, Git 1, other 1)`. When a question was left without an answer, the line gives the number still open too. The `Waiting` and `Denials` lines follow, and the `Mandate` line after them names the recorded mandate, its expiry, and whether it is still valid. Because each answer becomes more of a formality the more questions there are ([2.4](#24-asking-the-human)), these lines keep the cost of asking visible.
- **Recording and sending**: for a Run the `Records` line follows, for example `Records: commits 14 (inside the mandate 14), push reviews 1`.
- **The Turn**: for a Turn's Run what was said in use comes before every other count, for example `Said in use: fixes said again 2 (14% of 14 delivered) · conditions to confirm in use: confirmed 1, open 5 (oldest 2026-12-05) · Verdicts 5 (NG 3)`. Four lines follow the `Records` line. They show how fast use became a version and a closed Card, how often the principal was asked and what waiting for the Exit gate stopped, and whether fixes settle. For example: `Versions 14 · said→version median 24 min · version→closed median 40 min`, `Cards opened 19, closed 14 (median 2.4 h, unasked 11) · Rollback 0`, `Asked the principal 7 (most in 24 h 3, answered 6) · Exit gate 6 (wait median 20 s, longest 13 min) · calls stopped by waiting 0` and `Impact reviews 6 · findings 14 (true 9, fixed 4, kept 5) · regressions per fix 1.0 · Reversal 0`. The findings grow with the size of the change, so the regressions per fix and the Reversals tell whether fixes settle. The regressions per fix are `not measured` while a finding waits for the lead's triage ([5.4](#54-the-day-and-the-turn)).
- **Mail**: for a Run with peers or mail, for example `Mail: 3 sent (delivered 3, unread 0; note 2, amend 1, handoff 0)`.
- **Flow**: for a Run, for example `Flow: thinking slots 4.1/5 (82%), run slots none; ready items 9`. Full use of the slots is not a goal ([2.5](#25-running-side-by-side)).
- **Context**: for a Run two lines follow, such as `Context: lead median 148k, max 212k (0 compactions); 12 workers median 46k, max 118k` and `Traffic: output 1.8 MB, 61 kB of it into the conversation; 2 replies over the limit, 3 rereads of the same range`. They show how the Run spent two of the [four layers of context](#context-engineering), the traffic and the children, beside the lead's own input. When the lead's conversation was compacted or resumed, the largest input right after the return is given too.
- **Cost**: for a Run the next line says what it cost, such as `Cost: $8.90 (lead $4.00, workers $4.90)`, and when workers ran, one more says what they ran on, such as `Workers: explore: 2 on Sonnet 5.6 at medium, $0.90; write: 2 on Opus 5.6 at high, $4.00`. The requests come from the hosts' own records and the prices from a table in the gate that names the day it was read. A request of a model the table lacks is counted as `not measured`.
- **Questions waiting**: while a Run still waits on questions, the `Questions waiting` line and one line per question follow.

The other two layers can be measured without a Run. The gate's `context --startup` measures the start-up material, which the diagnostic script and `context --check` compare with the gate's limits (`context --check` prints `CONTEXT_OK` when nothing it measured is over). `tools/check_ddl.py` counts the material read on call, and holds the list of what each command reads to a limit in bytes.

Cost can be read without a Run too. The gate's `context --observe` reads the conversations active in the last hour, or since the time given with `--since`, and gives the dollars of each conversation with its host, of each model in it, and of each Card. For the project it runs in, it adds the week: the whole cost with the lead's part and the workers', the part tied to no merged Card, the number of Cards merged and the dollars per merged Card, with the week before beside it. Where none of the lead's requests in the week, or none of the workers', has a price, that part reads `not measured`. When the price table was read more than 90 days ago, the report names the day it was read, and the diagnostic script says the same.

Up to four more lines in a conversation's block say what went past its measure, and a line whose count is 0 is left out. The first counts the lead's requests above the size at which Claude Code summarizes the conversation (the setting in force for that model less 33,000 tokens) and gives their dollars. The second counts the workers far above their kind: those with more than 60 requests and more than twice the median of their role over the conversations read, where workers that name no role are grouped by model. The last two count the files read again and the commands run again in the 20 requests after each seam, beside the average at points without a seam. A file counts as read whether the Read tool or the shell (`sed`, `cat`, `head`, `tail`) read it. Of these lines, a Codex conversation has only the one on workers.

`context --seam` shows, for the project it runs in and each model a lead ran on there in Claude Code (a Codex lead has no such setting and is not read), the size at which its conversation is summarized and the setting that decides it, DDL's value, and the value at which the recorded requests would have been cheapest. It also gives what the setting in force cost against DDL's value over the last 8 days, by replaying those requests, and it writes nothing. The diagnostic script says the same in one line for each model: the size in force and whose value it is, DDL's value, and the cost of the difference. Where the project's settings hold another value than DDL's, that line names the file the value is in and says that DDL does nothing around the summary for that model there.

A count that cannot be derived is printed as `not measured`, never as an estimate. When counted from a conversation record, denials are `not measured`.

## §10 Implementation Options

### Option 1: Pure Discipline
No tools, discipline only. This is the lightest option, and the recommended starting point.

### Option 2: Template-Based

<details>
<summary>Copy the minimal design.md outline</summary>

```markdown
# design.md Template
## Intent
## Scopes
## Experience
## Binding Decisions
## Direction
## Acceptance Gates
## Core Principles
## Validation
## Turn
- Card: GitHub issues, <owner>/<repo>
- Field record: <path> (<n> days)
- Delivery: `<command>`
- Rollback: `<command>`
- Turn gate: V<n>, … (<n> minutes)
- Background gate: V<n>, … (<n> minutes)
- Release gate: V<n>, …
- Release: <tag form>; <publish steps>
- Labels: Queued=<name>, Building=<name>, Choose=<name>, Field=<name>, Away=<name>
- Sentinels: <path>/
- Rulings: <path>/
- Mandate: <path globs>; <n> days
- Watch: `<command>`
## Open Questions
```

</details>

> Just a starting point. Discard it if it doesn't fit. Experience comes first; Binding Decisions, Direction, Acceptance Gates, and Turn are optional. Scopes and Validation are what the commands read for fan-out and checks. Turn is the Turn contract ([5.4](#54-the-day-and-the-turn)): without it the project works by Stages alone, and with it Background gate, Release gate, Release, Labels, Rulings and Watch may still be left out. There is no changelog section: design.md holds the current design, and what is past goes to `design-history.md` beside it.

### Option 3: Workflow Integration
For team development, build Reflect into the pull request checklist.

### Option 4: Tool-Assisted

Commands implement DDL as Phase-based workflows with Detection Targets, STOP gates, and parallel workers (+++SWARM).

`/ddl` starts a project as Aria, Sonata or Symphony, then asks what experience is wanted: it offers the three and sets up the instruction file first (`/ddl sonata` names one and skips the question). In all three the flow is the same: write the experience, build it, verify it and close. Whether Git, mandates, Cards, the Turn and Watch are used depends on which of the three the project starts as. The principal is called on three times from start to finish (the draft, the plan and the result), whichever way the project starts. In Symphony's Turn a small fix the principal asked for arrives unasked, and the principal is asked at a fix that changes the experience, a pitch, a question that changes a Binding Decision, a Card said again and a release.

**Core Loop**: one loop, Draft → Realize → Reflect. The Turn brings what use teaches back into it.

| Command | Intent |
|---------|--------|
| `/draft` | Put the experience people want into words first, with the decisions and outlook it depends on |
| `/realize` | Manifest the experience written in design.md as working code, then close the work with one Git review or pull request |
| `/reflect` | Detect where code or use has parted from the experience in design.md, then reconcile |
| `/turn` | Make this conversation the project's Turn: what the principal notices in use is fixed, delivered as a small version, and used again |

**Support Commands**: invokable at any point.

| Command | Intent |
|---------|--------|
| `/validate` | Run the project's checks, to find what is broken before people use it |
| `/resonate` | Keep the documents saying the same in every language |
| `/commit` | Bring what the form tells back into the words, then record the verified changes (`/commit remote` also pushes) |
| `/docs` | Make the documents tell the experience as it is now |
| `/refactoring` | Improve the code without changing the experience |
| `/watch` | Make this conversation the project's Watch: it reads how the thing is used and raises what to fix as Cards (`/watch close` closes it) |
| `/ice` | Show what an intruder could take now, and what to do after a break-in |

ICE keeps vulnerabilities out of the apps made with DDL. What is its work and what is not is in the basic guide's [chapter on ICE](design_philosophy.md#ice-keeping-vulnerabilities-out-of-the-apps-you-make).

Before updating DDL, open `/ice` to see what still needs checking. The command compares the files installed for Codex and Claude on this Mac with those in the copy of DDL it uses. If only Codex matches, check Claude's installation next. A difference cannot tell you which version is newer. A match alone cannot tell you whether DDL prevented harm on this Mac.

DDL sets no limit on what an agent runs. For each host, `/ice` shows whether the updater files match and whether the host is set to verify signatures. Isolated test results appear separately. DDL's private source checkout receives no published updates, so check updates in an installation that receives them.

Local results remain visible without a code review. The project's optional UTF-8 file `.ddl/ice-evidence.json` holds up to 256 KiB of summaries and triggers no actions. Here DDL rejected an unsigned update in isolation. Whether work could continue remains unchecked. Replace `revision` with the full commit ID of the DDL version tested.

```json
{
  "schema": 1,
  "reports": [{
    "of": "updates", "source": "isolated", "status": "passed",
    "revision": "0123456789abcdef0123456789abcdef01234567",
    "scope": ["unsigned"], "remaining": ["continuity"]
  }]
}
```

Use integer `schema` 1 and one entry per check in the `reports` array. A `revision` of 40 or 64 lowercase hexadecimal digits counts as current only if it matches DDL's HEAD exactly. A missing or invalid ID leaves the version unknown.

- For a code review, set `source` to `Daybreak` or `review`, `status` to `complete` and `findings` to an integer from 0 to 999,999,999. Zero applies only to the code reviewed. An `isolated` test can be `passed` or `failed`. Either check can be `interrupted`, in which case a review's count is optional.
- The optional arrays `scope` and `remaining` list checks done and still needed. A check cannot appear in both arrays. Set `of` to `updates`, and use `unsigned`, `unlisted`, `signed` or `continuity`.
- Optional `at` gives the ISO 8601 UTC time ending in `Z`, such as `"2026-12-26T10:00:00Z"`. Optional `evidence` and `fix` each name an issue or pull request in this repository. Use `#` followed by 1–10 digits with no leading zero, as in `"#123"`.

When protection changes, `/ice` separates earlier results from today's gaps. In this example, a person or model independent of the builder must read the record from this Mac to confirm that the current version actually rejected the unsigned update, no harm occurred and you kept working.

Every command follows the same structure.
1. **Phases**: ordered steps (INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY), laid out in the command template, the Example of the protocol's Command authoring operation
2. **Detection Targets**: checks made in parallel within their phase (D1, D2, … per command)
3. **+++SWARM**: parallel workers for 2+ independent work units selected by the command, through the runtime's own mechanism (Claude subagents, Codex subagents); without a parallel mechanism, the lead runs the assignments itself, read-only work as parallel reads and the rest one by one
4. **STOP gates**: where a decision needs a STOP, the agent shows what would change and waits for approval, while edits inside an approved mandate go ahead without asking, within its scope; the agent presents the current batch in one concise review, requests one supported native batch choice, and waits for an explicit submitted answer ([2.4](#24-asking-the-human))
5. **Constraints**: invariants that must never be violated
6. **Runtime adapters**: the implementations under `hosts/` map each operation onto its harness (the Mapping names the tools, the Observed rows date the facts, the Coverage states what the adapter enforces), so commands never name runtime tools, and a small adapter per runtime (`hook`s, agent definitions, the import or injection of the design.md outline) enforces the mechanical part of the rules ([Instructions and Mechanisms](#instructions-and-mechanisms))

Claude: → [hosts/claude/](../../hosts/claude/)
OpenAI Codex: → [hosts/codex/](../../hosts/codex/)

### Option 5: Structured Schema

A machine-readable format looks like this.

```yaml
# DESIGN.yaml
version: "1.0"
intent: "API client library"

experience:
  - id: E001
    name: "No moment to think about signing in"
    status: implemented
    related_code:
      - src/client.py:15-30

binding:
  - decision: "Python (asyncio)"
    why: "The experience is async consumer code: async with APIClient(...)"
    source: '"I want to use it with async with" (2026-10-17)'

session:
  last_topic: "What happens when a client stays open"
```

This enables automated verification and tracking of session continuity. But if tools become the goal, you have missed the point.

## §11 Artifacts and Lifecycle

| Name | Purpose | Persistence |
|------|---------|-------------|
| design.md | The design: the experience of the person who uses the thing, and the decisions bound to it. Only what was distilled and settled, as it stands now | The current experience and the binding decisions stay, corrected by what use teaches; finished stages and conditions move to the history. In Symphony, the design on main holds only what was built and merged, and an agreed draft stays on its Card's branch until then |
| Direction (in design.md) | Outlook on the path to implementation | Until its stages are done: stages whose gates all passed retire to the history file with their `Approved plan` lines and outcome, and the section is deleted when every stage is done |
| Acceptance Gates (in design.md) | Definition of done | Retired to the history file once every gate is marked `passed` (the work is accepted); lasting checks move to Validation first |
| design-history.md | The history: the principal's words with their confirmation IDs, the retired stages and gates with their outcome, the bodies of experiences moved there, the options not taken and the measured values | Append-only and not loaded at session start, read when a reason or a source is needed; Sonata and Symphony keep it, created at the first Close that retires something, and no command requires it. Aria keeps none: what is left unfixed stays as `Left:` lines at the end of design.md |
| Turn contract (`## Turn` in design.md) | How a Turn runs: the Card repository, the Field record, Delivery, Rollback, the gates, the labels, the Sentinels' and the Rulings' paths and the mandate | Lasting while the project runs Turns; the gate writes Symphony's usual one, `/draft` changes it with the principal's approval, never the Turn's lead |
| Cards (issues in a private repository) | One per symptom or piece of work: the principal's words, a finding from Watch or an advisory matched by ICE, what was agreed (the experience sentences that change, before and after, and the plan), the conversation that holds it, each version's comment with its Watch points and Lead's call, a decision or Verdict when the principal gives one | Outside design.md; closed when its pull request merges, without asking for an eligible Turn fix after the Turn gate and Impact review, or by an OK Verdict, and reopened when the principal says it again; it keeps the results, the decisions and the counts |
| Pull request (one per Card, with a private GitHub repository) | The build pitch: a request to approve what is finished | Merged by Approve, which closes its Card; closed by Don't approve, and reopened under the same number once fixed; when the work stops, the Card is closed and then the branch is deleted; left open while there is no answer |
| Morning brief | One per principal across projects: the pitches and questions waiting, all of them unless the principal sets a number a day | Shown each morning; the decisions stay on the Cards, and a per-user record keeps the list of projects and the day's count |
| Field record | What real use leaves, read by the lead, Watch and `/reflect` alone | For the days the contract names; never copied onto a Card |
| Sentinels (under the contract's path) | A plain test per fixed finding, in the Field record's shape with made-up words | Permanent: by rule, they are among the checks of the Turn gate and run every time |
| Rulings (under the contract's path) | A table per behavior that could be read two ways, with a plain test per cell; at a threshold, the side to err toward, with tests on the protected cells only | Permanent: the Impact review judges against them |
| docs/adr/ | Design decision records | Permanent |
| src/ | The code: the present form of the experience | Stays, corrected by what use teaches |

```
Creation -> Use -> Integration -> History
```

Besides the history file and the Turn contract, what lasts is the current experience, the binding decisions and the validation that stays in use. The body of an experience that has been built can move to the history. Direction or Acceptance Gates persisting long-term is evidence that the design is not stable yet.

The integration patterns are these.
- Absorb into code comments
- Promote to README / API docs
- Persist as ADR
- Binding Decisions that the code embodies can move into README requirements or an ADR, only with the principal's approval in `/reflect` (the code shows what was chosen, not why); the commands then stop checking them
- Move to the history file (finished stages and conditions, the body of an experience that has been built)


## References

The works in the tables at the end of each part of §2 are not repeated here ([2.1](#21-improving-how-you-improve), [2.2](#22-memory-outside-the-head), [2.3](#23-writing-before-building), [2.4](#24-asking-the-human), [2.5](#25-running-side-by-side), [2.6](#26-handing-development-to-ai)). These are the ones the text touches on and those tables do not hold.

### Bootstrapping
- Engelbart, D. C. (1970). [X-Y position indicator for a display system](https://patents.google.com/patent/US3541541A/en). US Patent 3,541,541 (filed 21 June 1967, granted 17 November 1970).
- Doug Engelbart Institute. [About Bootstrapping](https://www.dougengelbart.org/content/view/226/269/) (accessed 2026-12-23).

### Distributed Cognition
- Bazerman, C. (1996). [Review Symposium: Cognition in the Wild](https://bazerman.education.ucsb.edu/sites/default/files/docs/Bazerman1995ReviewWildHutchins.pdf). *Mind, Culture, and Activity*, 3(1). A secondary source for the procedure of the navigation team.

### Objections to the Extended Mind
- Adams, F., & Aizawa, K. (2010). [Defending the Bounds of Cognition](https://philarchive.org/archive/ADADTB). In R. Menary (Ed.), *The Extended Mind*. MIT Press. Known here through summaries in secondary sources.
- Rupert, R. D. (2004). [Challenges to the Hypothesis of Extended Cognition](https://philarchive.org/archive/RUPCTT). *The Journal of Philosophy*, 101(8), 389-428. Known here through summaries in secondary sources.

### Levels of Automation
- Shneiderman, B. (2020). [Human-Centered Artificial Intelligence: Reliable, Safe & Trustworthy](https://arxiv.org/abs/2002.04087). *arXiv:2002.04087*. A secondary source for the table of ten levels of automation.

### Related Methodologies
- Beck, K. (2002). *Test-Driven Development: By Example*. Addison-Wesley.
- Renovate Docs. [Renovate documentation](https://docs.renovatebot.com/) (accessed 2026-12-19).

### Product Documentation on Context and Harnesses
- Anthropic (2026). [Context window](https://code.claude.com/docs/en/context-window), [Hooks reference](https://code.claude.com/docs/en/hooks), [Subagents](https://code.claude.com/docs/en/sub-agents), and [Settings](https://code.claude.com/docs/en/settings) (permission rules). *Claude Code documentation* (accessed 2026-10-18).
- OpenAI (2026). [Hooks](https://learn.chatgpt.com/docs/hooks), [Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [Rules](https://learn.chatgpt.com/docs/agent-configuration/rules), and [Skills](https://learn.chatgpt.com/docs/build-skills) (`agents/openai.yaml`). *Codex documentation* (accessed 2026-10-18).

### GitHub
- GitHub (2026). [Octoverse: Commits, pushes, reach new highs in 2026 as developers build with agents](https://blog.github.com/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/). *The GitHub Blog*, 2026-10-28.
- GitHub (2026). [Pick your agent: Use Claude and Codex on Agent HQ](https://github.blog/news-insights/company-news/pick-your-agent-use-claude-and-codex-on-agent-hq/). *The GitHub Blog*.
- GitHub Docs. [Third-party coding agents](https://docs.github.com/en/copilot/concepts/agent-capabilities/about-agents/about-third-party-coding-agents) (accessed 2026-12-23).

[Document history on GitHub](https://github.com/SnowLightPath/DDL/commits/main/docs/en/design_philosophy_extended.md)
