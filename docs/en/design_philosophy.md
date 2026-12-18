# Design-Doc Loop (DDL)

## Intent

Human and LLM continue to share design principles across sessions, agents, and harnesses.

DDL collects desired designs in a flexible process. Its documents are temporary notes until the design is reflected in code.

For more background, examples, and guidelines, see the [extended guide](./design_philosophy_extended.md). Read only what you need, when you need it.

## Background: The Session Discontinuity Problem

Collaborative development with LLMs has a session discontinuity problem:

- What one agent remembers, the next session, agent, or harness does not see
- What the agent remembers is not what the human agreed to
- The more a session holds, the less of it the model recalls, so context is a budget, for the model as for us

So we share code design as memos with LLMs.

### In the Harness Era

Agent harnesses such as Claude Code and Codex now carry memory of their own: instruction files, automatic memory, summaries of long conversations. That memory helps the agent recall, but what the agent writes there is not a record the human has agreed to.

Parallel subagents usually start as new sessions, so the discontinuity grows with every worker. The shared memo tells each agent what the human has fixed and where the human wants to look before work begins.

The scarce resources are the human's attention and the context a session can hold. The shared memo keeps the design across sessions while giving each agent the context it needs.

The harness can also hold part of the loop. Where it offers hooks, agent definitions, and imports, DDL's adapters support STOPs, worker roles, and keeping the memo in context. Mechanical enforcement is limited to what the runtime exposes; the same rules apply as instructions where those mechanisms cannot enforce them.

## Core Principle

```
Human ←→ Document ←→ LLM
              ↓
            Code
```

Documents connect Human and LLM. Code is written based on them.

However, design issues may be discovered during implementation. When that happens, update the documents.

Ultimately, code becomes the source of truth. DDL documents get integrated into code or docs, and what they no longer need is deleted or moved to a history file. No need to be formal about it.

## The Loop

```
      Draft
        ↓
Design Document ⇄ Code ⇄ Use
   (Realize ↓  ↑ Reflect)
               Turn (Delivery ↓  ↑ findings)
```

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

When you already see the path to implementation, Draft records it as **Direction**: stages, parallel lanes, and the points where the human wants to look. Direction is an outlook, not a contract.

**Acceptance Gates** say what must hold when the work is done: commands that must pass, and approvals the human will give. They are retired once the work is accepted.

Only the human binds. The LLM may propose a technology; it stays unbound until the human chooses it.

Technology already present in the code is an existing premise: commands show it in their reports, and design.md does not record it. It becomes a Binding Decision only when the human gives a reason.

### Realize

**Intent:** Write code based on design principles.

Implement code following the documented principles and Binding Decisions. Follow Direction unless there is a reason not to, and say so when you deviate. Stop at the human gates.

### Reflect

**Intent:** Update documents based on implementation results.

If you learn something from implementation, update the documents. Check the code against Binding Decisions, and move finished Direction, with what actually happened, to the history file `design-history.md`, so that design.md keeps only the current design. In the tool-assisted loop, Reflect runs as the Close stage at the end of Realize, before the single commit that ends the work; what the human learns by using the delivered work is the input to the next piece of work. In a Turn, Reflect does not wait for the end: it runs in the background as each Card closes (Rolling close).

Sometimes your fingers fly across the keyboard so fast that code outpaces design. In the harness era, they are often the agent's fingers.

Realize and Reflect are roughly inverse functions.

### Turn

**Intent:** Learn by use what cannot be known before use.

Machine checks show only that the code agrees with its maker's premises. Code and tests are written from the same premises, so an error in a premise does not show however often they run. A defect that only real use reveals (the Essential) is found first by the human; machines find in minutes only the holes a procedure can find (the Mechanical). So beside the Stage loop, which writes before it builds (Draft, Realize, and Reflect as the Close stage), DDL has a second loop that learns by use: the Turn.

A Turn runs where the notebook holds a Turn contract, its `## Turn` section approved by the human, and it has no command. The human uses the work and says what they find, many findings at once and unsorted; the lead answers with one small version, and a delivered fix counts as solved unless the human says the same thing again. When something bothers the human, a Verdict is theirs to give: OK closes the Card, NG comes with a word on what is wrong. The lead spends its time where use meets code:

- **Record, not reproduce.** The lead asks no one to reproduce a finding: a failing test from the Field record, what real use left behind, comes first, then the fix.
- **Undo, not prove.** Rather than piling up proof, each version is small, passes a Turn gate of a few minutes, and Rollback undoes it in seconds.
- **Decide, not ask.** Build, tests, wording and edge cases are the Lead's call, a line on the Card that a human "no" reverts in the next Turn. The lead stops before building only to change a Binding Decision or an Experience sentence, or for what cannot be undone.

The maker never declares a fix. Past the Turn gate and the Impact review below, the lead closes a version's Cards unasked and says so in a line of the next summary: the human's silence is the answer for now, and their words and the Field record decide the Essential, Sentinels the Mechanical. A finding said again reopens the same Card: a Sentinel that catches it is written first, and trying the fix becomes one of the human's few questions that day. Two NGs or recurrences in a row on a Card send the lead back to its Experience sentence, asked as a Choose, rather than to another fix. Each fixed finding becomes a Sentinel, a plain test that every later Turn gate runs, so the machine's premises grow stronger with each use. Work too large for a Turn, such as a new scene, goes back to a Stage through Draft.

A fix breaks something else when it steps on a premise its maker did not look at, such as a caller or another place that holds the same state. So each delivered version gets an Impact review: a model that did not write it (the other host's, where it can run) reads the change since the version delivered before, without changing anything, and answers one question: what could this change break that it did not mean to change? The human does not wait for it; its findings reach the lead within minutes. It judges against the written standard, the Experience, the Binding Decisions, the Sentinels and the Rulings (tables for a behavior that could be read two ways, each cell fixed by a test, at a threshold only the protected ones), never against the version before alone, so fixes do not go back and forth. Every fix makes new edge cases, so the lead fixes only what ordinary use would hit, a failing test first and each fix past its own review before it enters a version, and leaves rare findings on a Card to watch in the Field record. When two reviews in a row point at the same place in opposite directions (a Reversal), the lead writes the missing Ruling before fixing again. At a threshold, a value where raising it breaks one thing and lowering it another, that Ruling names the side to err toward, the one where the human loses less, and the lead fixes the other side even when the finding is rare. The review decides nothing; tests do.

## Roles: Human and LLM

In DDL, Human and LLM are equal partners.

|       | Human              | LLM                    |
|-------|--------------------|------------------------|
| Strengths | Initial intuition, long-term vision, patience | Technical knowledge, pattern recognition, articulation |
| Weaknesses | Comprehensiveness, implementation details | Short-term bias |

Human controls the pace and corrects LLM's short-term bias.

When agents run long and in parallel, the human's share becomes concrete: decide what binds, decide where to look, and approve at those gates. Agents work between the gates.

Human attention is a budget. The work waits longest on the human, and approval asked for again and again turns into a formality, so DDL removes questions by design rather than by asking the human to be careful. On the ordinary path, DDL asks the human when the design is decided (a draft, a change to a Binding Decision or a principle), when a plan is approved together with its grant, at the human gates design.md names, and before an exit such as a push (a Card's branch on a private GitHub repository aside), or a commit the grant does not cover; a detection, such as a failing check or a secret found in the change, also stops the work. In a Turn, the plan and its grant become the Turn grant, asked once when the Turn opens, the exit becomes the Exit gate, and a delivered fix closes its Card unasked. A Turn never interrupts and asks at most three things a day besides the pushes the human asks for: at a break, such as a return or the morning, one summary lists the Cards closed unasked and those in progress, then asks the queued questions, said-again Cards first, then those holding the most work, and last at most one Choose Card, a design decision held before building; the rest wait. Reversible local work inside the grant goes ahead without a question. A command called on its own, such as `/reflect` or `/docs`, makes a snapshot, applies its reversible changes and then reports them; it asks first about a change to a Binding Decision, a principle or a promised behavior. The final report of `/realize` carries count lines for the questions, the minutes the work waited for the human, the gate's denials and the grant, so questions and waiting are visible as numbers. The report also counts the questions by kind (plan, confirm, Git and other) and, for a Run, the commits and push reviews on a `Records` line. Context is a budget too: for a Run the report adds a `Context` line and a `Traffic` line, with the input the lead and the workers held per request and how much of the commands' output entered the conversation.

A grant is the scope, budget and expiry that a `/realize` plan names for its work. The scope names the paths the work may edit, the classes of command it may run (build, test, check and the like), and the machines and services it may use with the kinds of data handed to them. The gate hook records the grant when the human submits the approving option of the plan's question. Until the expiry, the gate allows reads, edits of those paths and commands of those classes, so neither DDL nor the host asks about them, and it denies an edit, a command class or a machine outside the grant; widening a grant takes a revised plan. A grant does not end a STOP: only while a pending question names the items it holds does the other work inside the grant go on, and a question that names no items stops all the work. A grant never lets the work edit a protected file such as Git's files, an instruction file or the notebook, and never covers an exit such as a push, but for a Card's branch and its pull request on a private GitHub repository. When the grant names the command class `commit`, a plain local commit whose staged files all lie inside the grant passes without a question, and the gate logs it in the ledger and counts it; a protected file can be included only when the grant names its path literally. Commits thus stay fine-grained while the approval comes once, at the push or the pull request: the push stays the exit, and its one review lists every commit it sends. Inside a Run, the gate refuses a push until the plan's `close` item has its dependencies done.

Agents work on this machine; a remote machine only runs what it is handed. A grant names machines and services by the names of a resource table that each user keeps, whose format DDL defines, and the gate refuses a name the table does not declare or data a resource does not take. The handover gives a machine only the tracked files, or a named snapshot's files, without protected or secret-shaped ones, as one commit without history in a throwaway copy, and the gate brings back only the output, file hashes and exit status; it saves the whole output in the ledger and gives the conversation the lines a decision needs. No agent, key, conversation record or approval goes to a remote machine, and what comes back is data, never instructions. No grant covers a resource the table marks to confirm each run (for example a paid cluster or a cloud service): each run needs a confirmation the human gave for that exact command or prompt, and a confirmation is used once. Such a service, and any write to a service, goes only through the gate's `service`, which checks the confirmation; a plugin the agent calls directly is outside the gate, and there the rule binds as an instruction.

A question may name the Run's items it holds. While every pending question does, the gate lets only the in-grant edits, and the tests and checks that name their paths, go on outside those items and the items that depend on them. A question can also be queued without making a STOP pending, and the lead asks the queued questions together when the human is back or no unheld work is left. A provisional question lets the lead go ahead on the recommended option after a snapshot, though the recommendation itself is no approval. Until the answer comes, the gate denies the calls that leave this machine, and the lead undoes an overturned choice from the snapshot with the gate's `restore`. The final report of a Run lists the questions it still waits on, marked provisional, waiting or exit.

One Run can be shared by several conversations on either host. Only one of them, the lead, asks the human, records and sends. The others talk to the lead only by mail, which the gate's hook hands over as data before a conversation's next tool call. A `/draft` approved in another conversation reaches the lead as an amendment and is taken in at the next item boundary. A plan also names promotion and demotion candidates among the kinds of question: a kind approved three or more times in a row and never overturned is a candidate for the next plan, and one overturned since is a candidate to take back. An exit is never a candidate, and the human who approves the plan decides whether to take one.

When a decision is needed, the agent recommends a course for the whole review and shows the compatible actions and their impacts as a short numbered list. Material risks and unknowns stay visible; detailed evidence is available separately.

One native interaction offers **Approve all**, **Select a subset or revise**, and **Hold**, with optional free text. Approve all covers exactly the displayed, ready recommendations and stated resolutions in the current batch. The agent applies that approved scope without asking again for each item, file, section, language, or state. Future STOPs, outward actions not explicitly named in the reviewed choice, and undisclosed Binding Decision changes remain unapproved.

Incompatible alternatives cannot both be approved. The agent presents compatible complete plans or leaves the unresolved part pending. Individual selection is available when the human requests it, preferably through one native checklist or grouped form submission; serial questions and typed ID lists are not the default.

Only an actual submitted answer approving the current report and scope permits work. Details, revisions, cancellation, dismissal, no answer, and timeout are not approval.

A report of completed or read-only work needs no approval by itself. If a next step needs direction, the agent asks about that specific action; choosing it does not waive its own approval gates.

Native approval UI depends on the host and mode. When it is unavailable or not permitted, the agent states the limitation and stops instead of automatically substituting typed choices. A request receipt is not the human's answer.

When the work runs long and in parallel, DDL holds to these principles, each in the form implemented today (the [detailed guide](./design_philosophy_extended.md#37-principles-of-a-run) gives the research behind them):

- **Keep no slot idle while work is ready.** As each worker finishes, the next ready item starts: on Codex the gate's `runner` refills, on Claude the lead does when a completion notice arrives. How the slots were used is shown, and full use is not a goal.
- **Agents work on this machine; remote machines only run what they are handed.** Conversations, approvals and keys stay here, and a remote machine keeps only a throwaway copy.
- **Saving, recording and sending are separate.** The human checks by content a push, whose review lists every commit it sends, and a commit outside the grant. Snapshots, commits inside the grant, handovers, and a Card's branch and its pull request on a private GitHub repository are checked by scope in the plan, and the gate records them.
- **Approval follows the kind of operation, not the stage.** The human is asked when the design is decided, when a plan and its grant are approved, and before work leaves this machine. In a Turn, the plan and its grant become the Turn grant, and leaving the machine the Exit gate. Only the work that depends on an answer stops, and a timeout decides nothing.
- **design.md is in the present tense; the history is in the past.**
- **Human attention is a budget.** Questions are removed by design, not by care, and counted.
- **Reduce the serial part, not the head count.** The lead keeps writers to the independent items and gives spare slots to verifying and exploring.
- **Verification is independent of the writer.** Verification uses static checks, random walks, and adversarial verification by a different model. The lead gives a verifier only the diff, the acceptance conditions and the design.md sections that give them their meaning, never the writer's conversation; the verifier tries to break the change, and where another model is available, that model, not the writer's, verifies. Meaning is checked by going back to design.md (Experience, Binding Decisions, the principles), not by piling up live runs of a model. Executable checks decide, and a model's judgment only advises. In a Turn the maker never declares a fix: the human's words, or their silence, and the Field record decide the Essential, Sentinels the Mechanical. A verifier also answers the Impact review's one question, what the change could break that it did not mean to change, against the written standard, the Rulings included, never against the version before alone.
- **Deliver early and fix by use.** Once verification passes, the Close stage closes the work and delivers it to the human. What the human learns by using it is the input to the next piece of work. In a Turn, Delivery comes per version: each small version that passes the Turn gate reaches the human, and its fix counts as solved unless the human says the same thing again. Delivery does not wait for the Impact review, though closing a Card does: its findings reach the lead within minutes, and the lead fixes only those ordinary use would hit (at a threshold, those on the side its Ruling protects).
- **What not to do** is listed under Anti-Patterns below.

## Stay Flexible

DDL is not a strict procedure.

- Skip Draft and go straight to Realize if you want
- Finish code before writing documents if that works

When work flows, let it flow.

What matters is updating documents after the work (Reflect), before the commit that closes it. In a Turn this goes on continuously: each closed Card is reflected in the notebook in the background (Rolling close), so no unreflected work piles up however many Turns go by.

## Anti-Patterns

| Pattern                      | Problem                          |
|------------------------------|----------------------------------|
| Writing code without documents | The next session starts without the design |
| Strictly following the process | DDL is not a strict procedure |
| Letting LLM do everything | Human judgment and long-term perspective missing |
| Human does everything | LLM's articulation and technical knowledge unused |
| Making tooling the goal | Intent comes first, tools are means |
| Trying to persist DDL documents | Delete when no longer needed |
| Getting caught up in formality | DDL is temporary notes |
| Letting the agent pick the stack silently | The code is bound by a decision nobody agreed to |
| Treating harness memory as the design | The agent remembers, but the human has not agreed |
| Treating Direction as a contract | The outlook hardens into a plan nobody revisits |
| Approving from a summary | A compacted conversation is not the report; the human approves what is in front of them |
| Asking about work inside the grant | Approval turns into a formality, and the work waits on a question that changes nothing |
| Confirming a reviewed exit twice | The human sees the same contents again; the Git review is the one confirmation |
| A grant without an expiry, or widened silently | The approval outlives or outgrows the plan it was given for |
| Going ahead provisionally on what cannot be undone | An overturned answer cannot be taken back; a provisional choice needs a snapshot, and nothing leaves the machine until it is answered |
| Stacking one provisional choice on another | One overturned answer would undo both; the gate refuses a provisional question over items another one holds |
| Asking a question that stops all work while the human is away | Everything waits on one answer; a question names the items it holds, and the rest of the grant's work goes on |
| Leaving a slot idle while items are ready, or waiting for a wave | The work waits for nothing it depends on; refilling as each worker finishes keeps the slots in use |
| Aiming at full utilization | The goal is no idle slot while work is ready, not slots that are always full |
| Adding writers beyond the independent items | More writers do not shorten the serial parts, and their errors multiply |
| Letting a writer verify its own work | A verifier that shares the writer's context is lenient; executable checks decide |
| Verifying with the writer's own model alone when another model is available | The same model may share the writer's blind spots even without its conversation; a different model verifies adversarially |
| Piling up live runs as verification, or building machinery for the sake of testing | No affordable number of live runs guarantees anything; the work is delivered once verification passes, and use shows what to fix next |
| Fixing toward the previous version rather than the written standard | Fixes go back and forth over the same place; where a behavior can be read two ways, a Ruling fixed by tests says which is right, and at a threshold, which way to err |
| Fixing every finding of an Impact review | Each fix makes new edge cases; only what ordinary use would hit is fixed (at a threshold, only the side its Ruling protects, even when rare), and other findings are watched in real use |
| Going around the exit gate (Git beyond ssh, Git inside a script, another transfer) | What leaves the machine skips the human's one confirmation |

## Summary

DDL uses temporary notes to help Human and LLM share purposes and designs across sessions, agents, and harnesses. The loop stays flexible as implementation teaches you more.

Ultimately, code becomes the source of truth. Delete DDL documents when no longer needed.

Saving, recording and sending are separate. A snapshot saves the work without moving a branch or touching a file, so DDL asks nothing before one, and a change can be undone to it. What the human checks by content, in one Git review, is a push and any commit no grant covers; with `commit` in the grant, a local commit of files inside it goes ahead without a question unless the repository has a commit hook. Where the notebook names a private GitHub repository, work goes as one Card, one branch and one pull request. Pushing the branch and opening the pull request go inside the grant without a question, and `/realize` ends by presenting the pull request; the human answers in the conversation (Merge, Fix, Delete or Wait) and the lead carries it out. In a Turn the lead merges a fix that changes no notebook file once its checks and another model's review pass. A push to main still takes one Git review. In a Turn each version is normally a local commit and the push waits for the Exit gate, asked when the human says "send" or at a break when they are there; with a commit hook, versions stay snapshots until the human approves one Git review that commits and pushes them.

Before recording or sending with Git, the agent shows the final diff, the exact message and the destination in a review file, and one question naming the review and that file is enough to decide. Without the answer to that review the agent commits and pushes nothing (a commit or a Card's branch inside the grant aside), and the gate refuses an ordinary commit or push that does not match it; an earlier approval or an ordinary reply does not count, and changed contents need a new review. The answer covers exactly the reviewed contents and destination, and the host does not ask again for them, though the human's own ask rules still apply and a call that asks to leave the sandbox is still asked. The Close stage brings design.md and the documents up to date before that review, so one commit ends the work and no further command follows. A Turn instead closes continuously (Rolling close): the lead reflects each closed Card in design.md and runs docs and resonate while the human is away.

**Tool-Assisted Option:** [Claude](../../hosts/claude/) (`/draft`, `/realize`, `/reflect` + support commands) | [OpenAI Codex](../../hosts/codex/) (`$draft`, `$realize`, `$reflect` + support skills)

[Document history on GitHub](https://github.com/SnowLightPath/DDL/commits/main/docs/en/design_philosophy.md)
