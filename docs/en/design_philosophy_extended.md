# Design-Doc Loop: Detailed guide

The reasoning, trade-offs, and longer examples behind DDL. For everyday use, start with the [core guide](./design_philosophy.md) or the [Claude](../../hosts/claude/README.md) and [Codex](../../hosts/codex/README.md) setup guides.

**English** · [日本語](../ja/design_philosophy_extended.md)

## How to Read

Read top to bottom, this document follows one line of thought: why a shared design doc works (§1), what DDL inherits from earlier work and where it differs (§2), how the work runs, from a command's gates to a project's day (§3), and how to adopt, measure, implement and keep it (§4–§8). Every source is listed once, at the end. Each section also stands on its own, so the document can be looked up as well:

| Goal | Section |
|------|---------|
| Understand theoretical background | [§1 Cognitive Foundations](#1-cognitive-foundations) |
| See what DDL inherits and where it differs | [§2 Related Methodologies](#2-related-methodologies) |
| See what the model loads and when | [§2.5 Context Engineering](#context-engineering) |
| See which rules the harness enforces | [§2.5 Instructions and Mechanisms](#instructions-and-mechanisms) |
| Systematize operations | [§3 Systematization Framework](#3-systematization-framework) |
| Follow a project's day: two pitches, the morning brief, Turns, Watch and release | [§3.8 The Day and the Turn](#38-the-day-and-the-turn) |
| Get concrete examples | [§4 Practical Examples](#4-practical-examples) |
| Make adoption decisions | [§5 Adoption Criteria](#5-adoption-criteria) |
| Measure effectiveness | [§6 Metrics](#6-metrics) |
| Choose how to implement DDL | [§7 Implementation Options](#7-implementation-options) |
| Manage artifacts and their lifecycle | [§8 Artifacts and Lifecycle](#8-artifacts-and-lifecycle) |


## §1 Cognitive Foundations

DDL intersects with several cognitive science and philosophy theories. These are not post-hoc rationalizations but frameworks referenced during design.

### 1.1 Extended Mind

Clark & Chalmers (1998) proposed "Extended Mind"—the claim that cognition doesn't complete in the brain but integrates with external tools.

The famous **Inga/Otto thought experiment**: Inga remembers the museum address in biological memory; Otto, with Alzheimer's, records it in a notebook. Clark argued Otto's notebook is **functionally equivalent** to Inga's memory (Clark & Chalmers, 1998; Clark, 2008).

design.md in DDL corresponds to "Otto's notebook."

| Functional Equivalence Criteria | Otto's Notebook | design.md |
|--------------------------------|-----------------|-----------|
| Always available | Always carried | Lives in repository |
| Directly accessible | Quick to reference | Loaded at session start |
| Automatically trusted | Followed without doubt | Respected as design principles |
| Consciously recorded in past | Intentionally noted | Explicitly recorded via Draft/Reflect |

This table is DDL's design rationale. By satisfying these 4 conditions, design.md functions as "extended memory" for the Human-LLM system.

**Harness memory is not the notebook.** Agent harnesses now keep memory of their own: instruction files, automatic memory, summaries of long conversations, progress files written for the next session. For the agent, that memory meets the first two conditions. For the human, what the agent wrote there usually fails the fourth: the agent wrote it, and the human never consciously endorsed it. design.md is the part both sides have agreed to. The two complement each other; neither replaces the other.

**A cover and pages.** DDL's notebook has a cover and pages. design.md is the cover: it holds only what was distilled and settled, the current, firm beliefs and design, and every conversation reads it at its start and follows it without asking again; the four conditions are the cover's. design-history.md holds the pages: the principal's own words, the stages and their results, the options not taken and the measured values, read when a reason or a source is needed. Aria, the plain DDL of one conversation without Git, keeps the cover only; Sonata and Symphony keep both, because a fix that reverses an earlier one needs the principal's own words to go back to.

**main holds only what was built.** In Symphony, where a project keeps its work in a private GitHub repository, a proposal's design doc lives on its own branch, shown in a draft pull request, and reaches main only when the built work merges (§3.8). A Card is the record of the talk and the pull request is the road by which the design doc and the code reach main; neither replaces the design doc. Every conversation reads main's design doc, so what it trusts without doubt is design that was decided and built; an idea still being weighed is not read as agreed design.

```
Traditional: Brain -> Thinking -> Action

DDL:  Human Brain <-> design.md <-> LLM
                  |
          One cognitive system
```

### 1.2 SECI Model

Nonaka's SECI model (Nonaka & Takeuchi, 1995; Nonaka, Toyama, & Konno, 2000) describes conversion cycles between tacit and explicit knowledge.

```
+---------------+---------------+
|  Socialization| Externalize   |
|    (share)    |  (articulate) |
| Tacit -> Tacit| Tacit -> Form |
+---------------+---------------+
| Internalize   | Combination   |
|   (embody)    | (systematize) |
| Form -> Tacit | Form -> Form  |
+---------------+---------------+
```

DDL correspondence:

| Phase | DDL Example |
|-------|-------------|
| Socialization | Share "something like this" through Human-LLM dialogue |
| Externalization | Articulate experience in Draft |
| Combination | Structure design.md, organize relationships between principles |
| Internalization | Restore context by reading design.md in next session |

SECI has been criticized for "weak empirical grounding" (Gourlay, 2006). DDL addresses this by presenting concrete, practice-verifiable methods.

### 1.3 Distributed Cognition

Hutchins (1995) proposed "Distributed Cognition"—the view that cognition is distributed across teams, tools, and environments.

Flor & Hutchins (1991) analyzed pair programming and showed that the system as a whole has cognitive properties distinct from individual programmers. DDL explicitly designs this distributed structure.

```
  Human <-------> Document <-------> LLM
    |                |                |
 Intuition       Shared           Pattern
 Long-term       Memory           Recognition
 Values          Persist          Tech Knowledge
```

Where to delegate what—this awareness is DDL's core.

### 1.4 Human-AI Collaboration Research

Research on LLM collaboration has surged in 2024-2025.

**Session Discontinuity Problem**: Chat assistants gained memory years ago, and coding harnesses now add their own: instruction files, automatic memory, compaction of long conversations. The problem DDL addresses is not that the model forgets. It is that what the harness remembers is not something the human agreed to; that it is not shared across agents and harnesses (whether a SWARM worker inherits the lead's conversation depends on the runtime and on how the worker is started); and that it is finite, because the more a context holds, the worse the model recalls any of it (Anthropic, 2025b). design.md answers all three: it carries only what the human agreed to, every session reads the same file, and the lead builds each worker's prompt from it, so five workers running in parallel need nothing beyond what their prompts say.

**LLM as Cognitive Extension**: Sabbah & Li (2025) argue that LLMs can compensate for human bounded rationality.

| Human Constraint | LLM Compensation | DDL Realization |
|-----------------|------------------|-----------------|
| Bounded rationality | Exhaustive exploration | Expand options in Draft |
| Satisficing | Optimal solution pursuit | Check against principles in Realize |
| Uncertainty avoidance | Risk assessment | Discuss in dialogue |

LLMs don't replace humans—they complement. DDL structures this complementary relationship.


## §2 Related Methodologies

Most of DDL's parts existed before DDL. Each subsection below takes one idea, says what DDL shares with the work that had it first and where DDL differs, and leaves the sources to the end. The last subsection (§2.7) ends with the two ideas that are DDL's own.

### 2.1 Documentation-Driven Development (DocDD)

In the lineage of Knuth's Literate Programming (1984). Based on the insight: "What's hard to explain is poorly designed."

| Aspect | DocDD | DDL |
|--------|-------|-----|
| Direction | One-way (Doc→Code) | Bidirectional (Doc⇄Code) |
| Purpose | Finalize specifications | Maintain shared memory |
| Persistence | Documents are deliverables | Documents are temporary |

**Proposals before code.** Writing the proposal before building is older than DocDD. A PEP is a design document that seeks consensus on a specification and its rationale before code is written (Warsaw et al., 2000); Rust takes substantial changes through RFCs, a consistent and controlled path (Rust RFCs); and Working Backwards starts a product by writing its press release (Vogels, 2006). DDL keeps the order: its proposal pitch is the design doc itself, the Experience sentences and the rules they change, shown before anything is built. It differs in what follows. The proposal does not stay behind as an accepted document: the same pull request comes back built as the build pitch, and its design doc becomes main's design only when the work merges (§3.8). GitHub's draft pull requests carry the two pitches: a draft is work in progress that cannot be merged until it is marked ready for review (GitHub, 2019), and `gh pr ready` marks it, or with `--undo` returns it to draft (GitHub CLI).

### 2.2 Architecture Decision Records (ADR)

Popularized by Nygard (2011). Records design decisions and their rationale.

| Aspect | ADR | DDL |
|--------|-----|-----|
| Timing | Post-decision (static) | During decision (dynamic) |
| Updates | Append-only | The cover (design.md) is rewritten; the pages (design-history.md) are appended |
| Granularity | Architecture level | Concept to implementation |

Promoting DDL documents to ADR once stable is a valid workflow.

### 2.3 Test-Driven Development (TDD)

Core practice of XP by Beck (1999).

| Aspect | TDD | DDL |
|--------|-----|-----|
| Define first | Tests | Experience (ideal API) |
| Feedback loop | Red→Green→Refactor | Draft→Realize→Reflect |

TDD and DDL are orthogonal and can coexist. Draft → Test → Implement is a natural flow.

### 2.4 Design by Contract (DbC)

Formalized by Meyer in Eiffel (Meyer, 1992). Makes contracts (invariants) explicit.

| Aspect | DbC | DDL |
|--------|-----|-----|
| Level | Code (executable) | Design policy (conceptual) |
| Enforcement | Runtime checks | Discipline and dialogue, with the harness enforcing the mechanical part where its adapter can (§2.5) |

### 2.5 AI-Era Development Paradigms (2025–2026)

Three structured approaches to AI-assisted development emerged in 2025–2026, each from a different origin and solving a different problem.

| Origin | Paradigm | Core Problem |
|--------|----------|-------------|
| Product development | Spec-Driven Development (SDD) | AI generates wrong code without specs |
| Enterprise development | AI-Driven Development Life Cycle (AI-DLC) | SDLC doesn't account for AI as primary executor |
| Research / exploratory development | Design-Doc Loop (DDL) | Design intent is lost across sessions |

All three share a common background: unstructured AI coding ("vibe coding") doesn't scale. Each structures the Human-AI relationship differently.

#### SDD in Brief

Write specifications in natural language, then let AI generate code from them. Not one methodology—multiple tools (GitHub Spec Kit, Kiro, Tessl) differ significantly (Thoughtworks, 2025; Fowler et al., 2025). The spec is the source of truth; code is derived.

#### AI-DLC in Brief

AWS-originated methodology (Raja SP et al., 2025) that redesigns the entire SDLC with AI as primary executor. Three phases: Inception (mob elaboration → requirements), Construction (mob construction → code), Operation (AI-monitored deployment). Redefines agile terminology: sprints → bolts (hours/days), epics → units of work. Human role: validate and approve AI proposals.

#### Harness Engineering in Brief

In 2025–2026 the harness around the model became an engineering subject of its own. Anthropic described a harness for long-running agents in which an initializer agent sets up the environment, and each later session reads a progress file, a feature list, and the git log before choosing its work (Anthropic, 2025a). OpenAI's harness engineering report describes a product built with no manually written code: engineers design the environment, specify intent, and build feedback loops, while Codex writes the code (Lopopolo, 2026).

Of everything these harnesses record and specify, DDL addresses the part the human must agree to: the experience, the decisions that bind it, and the gates where the human looks.

#### Bots and Agents That Open Pull Requests

Software already opens pull requests for people to decide. Dependabot raises pull requests that update dependencies, and people check the tests and release notes before merging them (GitHub Docs); Renovate opens update pull requests too, and can merge one itself once its checks pass when a project turns automerge on (Renovate Docs). GitHub Copilot coding agent takes an issue assigned to it, works on it and asks for a review of the pull request it made, and people ask for changes by commenting (GitHub, 2025b). DDL's Turn follows the same pattern: it takes a Card, an issue, and carries it to a pull request. It differs in where the Cards come from and in how decisions are rationed. The Cards are the principal's own words and Watch's findings from real use and from the project's conversations, not version updates or one assigned issue. In the daytime a Turn merges without asking only the fixes the principal said, which change no design doc and have passed the checks and another model's review, much as an automerge waits for checks. At night nothing merges, and every pull request waits for one morning brief in which the principal decides as many a day as they set (§3.8).

#### Context Engineering

By late 2025 the discipline had a name. Anthropic's applied AI team described context as "a finite resource with diminishing marginal returns": as the window fills, the model recalls less of what is in it, so an agent should hold the smallest set of high-signal tokens that lets it act, retrieve the rest just in time, compact long conversations into summaries, and give focused sub-agents clean context windows (Anthropic, 2025b). Agent Skills apply the same idea to instructions: at startup only each skill's name and description load, and the body loads when the skill is used (Anthropic, 2025c). Manus reports the same lessons from production: treat the file system as context that is unlimited and persistent, keep the record of wrong turns, and recite the current objectives into the end of the context (Ji, 2025). The harnesses document what they load. Claude Code loads the user and project instruction files and its automatic memory at session start, loads a command when it is invoked, and after compaction re-injects the project instruction file and the memory from disk while the conversation itself is summarized (Anthropic, 2026). Codex reads the AGENTS.md chain once per run before any work, lists skills by name and description, and treats memories as "a helpful recall layer, not as the only source for rules that must always apply" (OpenAI, 2026).

DDL is context engineering done from the human's side. The question "what should the model see before it acts" splits into what is always in context, what loads when a command runs, and what the lead packs for each worker:

| Layer | Content | Loaded | Owner |
|-------|---------|--------|-------|
| Instruction file (`CLAUDE.md`, `AGENTS.md`) | How to work here: protocol lookup, global constraints, G1–G7 | Session start; Claude Code re-injects the project file after compaction | Human |
| design.md | What the human agreed to: Experience, Binding Decisions, Direction, Acceptance Gates, principles, scopes, validation, the Turn contract | Session start, as its outline: the gate derives the outline from design.md, carrying Intent, Direction, Acceptance Gates and the Turn contract (`## Turn`) whole, and the adapter loads it (the import of the outline file with the project instruction file in Claude, the SessionStart injection in Codex). After a compaction the Codex hook injects it again, at the SessionStart event that follows. Where the instruction file's line names design.md itself, the whole of design.md loads instead. A section's body is read in design.md itself before work that touches it, and a command reads design.md in Phase 0 only when neither it nor its outline is in context | Human and LLM, through the loop |
| History file (`design-history.md`) | How the design got here: the human's words in full with their confirmation IDs, and the retired stages and gates with their `Approved plan` lines and outcome | Not at session start; read when a reason or a source is needed | Human and LLM, through the loop |
| Protocol and command | How a command runs. The protocol is written as an instruction-set reference in two tiers: the entry and nine operations; the host's implementations are folded into them in the installed skill. The entry holds the instruction set (the table of directives) and a reading map. Each operation has the same eight sections (Read when, Syntax, Operands, Operation, Formats, Example, Exceptions, Implementation). The operations are cut by action, so a command reads only the rules its own actions need: a command that only makes a snapshot reads no rule about remote machines or services. In the source each host has seven implementations under `hosts/`: `start.md` for Start and one for each operation with host-specific differences (approval, parallel-work, git-review, run, flow, turn), named after that operation; the installed skill folds `start.md` into the entry's Host section and the other six into the Implementation section of the operation of the same name. A command is a skill: `.claude/skills/<name>/SKILL.md` in Claude, `.agents/skills/<name>/SKILL.md` in Codex | When the command is invoked, it reads the `ddl-protocol` entry in Phase 0 and, before each action, the one operation that action needs when it is not already in context, each file carrying the host's implementation inside it; after compaction, it reloads what is no longer in context. Both runtimes use the project copy or else the user-level copy (`$HOME/.claude/skills/`, `$HOME/.codex/skills/`); `tools/build.py` generates both layouts from one host-neutral source tree, and the protocol tree each host receives (the entry and the operations, with that host's implementations folded in) is part of that output. Commands reference the protocol and never copy it | Methodology |
| Worker prompt | The assignment, the unit's paths, the principles, the Binding Decisions, the Direction stage, the approved scope (the rows the human approved for the phase, verbatim; in `/realize` the approved plan) and the acceptance conditions with the validation commands; the names of the Experience items, files and design.md sections the worker reads | When the lead fans out; the worker reads only what the prompt names | Lead, from design.md |
| Automatic memory, compaction summaries, progress files | The agent's working state | By the harness | Agent; never a source of decisions |

Context is a budget, and what keeps a budget is a mechanism, not carefulness. Its quantity falls into four layers, the material a session starts with, the material read on call, the traffic of the work and the children, and each layer has its own way of staying small and its own number:

| Layer | What it holds | How it stays within budget | Where the number shows |
|-------|---------------|----------------------------|------------------------|
| Start-up material | The design doc, the instruction files, the list of skills, the tool definitions | Of the design doc, what loads is its outline. The gate derives the outline from design.md mechanically, so nobody writes it by hand a second time: it holds Intent, each scene's opening and the heading sentence of each of its items, the Binding Decisions with no decision dropped or shortened, the current Direction and Acceptance Gates, the scopes, and one sentence per principle. A scene's body and its table of situations stay in the same design.md and are read in the original before work that touches the scene. A design.md whose items have no heading sentences, or a small one whose outline would hardly differ from the whole, loads whole. When a session is found to have missed something by reading only the outline, the project returns to the whole design doc, on either host, by naming design.md itself on the instruction file's line | The start-up section of DDL's diagnostic script (`bin/doctor.sh`) and the gate's `context --check`, which compare the design doc as it loads, the instruction files, the memory index and the skills' descriptions with the gate's limits; for the instruction-file templates and agent definitions DDL ships, `tools/check_ddl.py` |
| Material read on call | The protocol, the commands, a scene's body | The operations are cut by action, and a command reads only the operations its own actions need, when they are not in context. The list of what each command reads is derived from the command's own sentences, never recounted by hand: the entry, the operations those sentences name and the command's own file, and the total of that list has a limit. A scene's body is read on call too and is in neither that list nor its total | `tools/check_ddl.py`, per command and host |
| Traffic | The output of commands, the files read, the code passed to commands, the workers' reports | The notebook's checks run through the gate's `validate`, which runs only those whose inputs changed since a recorded result, and other checks, tests and builds through its `keep`; both leave the whole output in the ledger and return the lines a decision needs; sources are searched first and then read by range; a worker reports in the fixed shape of the handoff (§3.6) | The `Traffic` line of a Run's report (§6) |
| Children | What each worker uses in its own conversation | A worker starts with its role's contract and its tools only, and its prompt names what it reads (§3.6) | The workers' part of the `Context` line (§6) |

Three consequences follow. First, the budget: every section the loop retires to the history file (a spent Direction, accepted Acceptance Gates) is context that no later session pays for, and design.md keeps only the current design, written in the present tense, so "DDL documents are temporary" is also a context rule. Second, the conversation is not durable: a compaction summary is not a user message and approves nothing. After a compaction or a resume the agent rebuilds the current state from the outline and the ledger (the record the gate keeps of a Run) and rereads in the original only the operations and scenes it needs, so the return is light as well, and a Run's report shows the input right after it. When the report a STOP asked about is no longer in context verbatim, the command rebuilds it from design.md, git, and the files it described and asks again; an approval given after a summary applies only to a report emitted after that summary, and a STOP that a restart interrupted is not resumed: the command runs again from the phase that stopped, skipping the stages whose gates are marked `passed`. Whatever the human approves is written down at once (the draft to design.md, a passed gate to its mark, a delegated choice to the table, an advance approval to its gate, the approved plan to Direction). Third, memory is not agreement: a decision that exists only in automatic memory is a proposal until design.md records it.

#### Instructions and Mechanisms

A harness now executes part of the protocol itself. Claude Code and Codex both offer lifecycle hooks that run a script before a tool call or at session start, agent definitions that fix what a worker may do, imports or injections that load a file into every session, and permission rules that stop before an outward action (Anthropic, 2026; OpenAI, 2026). DDL uses them the way it already used subagents: the commands and the protocol state the rule, the implementations under `hosts/` say how each runtime carries it out (a tool name appears only in the implementations under `hosts/`, and the Coverage states what the adapter enforces and where that enforcement ends), and the mechanism itself lives in a small adapter per runtime (`.claude/settings.json`, `.claude/agents/`, `.claude/hooks/`, and the import line in `.claude/CLAUDE.md` for Claude; `.codex/` for Codex; the adapters' sources live in `hosts/claude/` and `hosts/codex/`, and with the user-level install the same files sit under `$HOME/.claude/` and `$HOME/.codex/`). These mechanisms act only in a DDL project, which the hook recognizes by the line `→ DDL-PROTOCOL` in the project's instruction file; elsewhere the hook returns at once and Git runs as usual. A project used from both hosts carries an instruction file for each: where the running host has none, the hook says so at session start, and the gate's `status` and doctor name the missing file. Four directives have such a mechanism:

| Directive | Rule | Mechanism |
|-----------|------|-----------|
| `+++STOP` | Present the decision report and wait for explicit approval of its current scope; nothing mutates and no worker starts or continues before approval | The PreToolUse matcher checks every tool name on paths that reach the hook. From a prepared report or Git review in the record, a question carrying its ID, or a line-initial `+++DDL_REPORT`, until a human answer, a typed message (on Claude, also one typed while a turn runs), or an approved plan, the gate permits only exact known read tools, polling without input or termination (on Codex also the `sleep` that holds the turn open for the answer), the gate's own preparation, the prepared question, and bounded literal read-only shell forms; edits, worker starts, messages and resumes, a question that lacks the pending ID, differs from the prepared one, or is older than a resume or compaction, and unknown calls are denied. Input no human gave does not end the wait: a worker's completion notice, a scheduled prompt, a message from another session or agent, and on Codex a subagent's prompt or a turn that `codex exec` started |
| Phase 0 | The outline of design.md is in context before any work, and a section's body is read in the original before work that touches it | The gate derives the outline from design.md and keeps it in a file under `.ddl/outline/`; an import of that file in the instruction file (Claude) or an injection of the outline at session start (Codex) loads it. After a compaction the Codex hook injects it again, at the SessionStart event that follows; a command that finds neither the outline nor design.md in context reads design.md itself |
| `+++SWARM` `type:` | A read-only worker edits nothing and starts no workers; no worker starts workers | Agent definitions named `explorer` and `worker` in both runtimes (regular files in Codex's home, because Codex lists a role whose file is a symbolic link and refuses to start it); where the runtime allows, the definition lists the tools its role has, so that `explorer` has no editing tool and neither role a tool that starts or messages an agent, and the spawn depth is one |
| `+++NEVER` (outward actions, attribution) | A push, but for a Card's branch on a private GitHub repository, requires the human's answer to its content-bound Git review, and that one answer is its confirmation; commits carry no AI attribution | The hook allows only the reviewed commit or push, a commit a mandate's `commit` class covers, or a Card's branch and its pull request its `pr` class covers, so the host asks nothing more: in Claude before the tool call, in Codex by answering the host's own permission request, since Codex takes no allow before a tool call. In Codex an independent guard rejects recognized static push forms the review cannot read, without rewriting commands; explicit no-confirmation modes waive only this form guard, and STOP and the review still apply. Claude disables attribution through a setting; Codex adds none |

Three rules keep these mechanisms an organic part of DDL. First, the adapter enforces only what it can check mechanically. The STOP gate finds a pending report from its preparation, its question, or its `+++DDL_REPORT` line, and tracks whether a human has answered since. It reads the recorded question and answer, never a thinking block or reasoning item, and deciding whether that reply approves the report stays with the agent. Ordinary Git commit/push calls additionally require a prepared content review. The gate proves it only from the recorded question being exactly the prepared one and from the human's answer choosing to execute it; a general input boundary does not mandate that permission. Separate checks classify tool calls and recognized static command forms, including Codex pushes. These static guardrails do not sandbox arbitrary scripts or executable and configuration behavior. Second, the rule does not change with the mechanism. When an applicable adapter is absent or disabled, the same commands and rules apply as instructions. Project-local Codex configuration requires project trust; user-level hooks are independent of that trust. The adapter adds enforcement and never adds a rule. Third, the human's actions are the same in every runtime: the same place to stop, the same approval process, the same content recorded in design.md. What differs is how much the harness catches when the agent strays, and that difference is written in the Observed rows of the implementations, dated, not in the commands.

Native question UI is a host capability, separate from the gate hook. Its availability and permitted use vary by host and mode; the absence of approval-capable UI stops the command rather than changing approval to typed choices. The question is five lines in the user's language: what to decide, the recommendation with its reason, the consequence, the confirmation ID, and the absolute path of the full report file. The full report is written to that file before the question, so the question alone is enough to decide. Report clarity and the interpretation of the submitted answer remain protocol instructions. Configured-hook tests check mechanical behavior and do not establish native UI availability, hook trust, or complete transcript-timing coverage.

A question can also end without a human answer: a host may close it after an idle timeout and still return choices that were selected but never submitted. The gate does not count such an automatic result as human input, so the STOP stays pending; whether a genuine submission approves the report remains the agent's judgment.

Whether a host's question screen can collect an answer depends on the host, its mode and its version. Where a screen cannot take the answer once the turn has ended, as in the tested Codex CLI, the agent explains the limitation and stops without a typed-choice fallback. In the Codex GUI a question leaves the screen when its turn ends, so while a question waits for its answer the gate keeps the turn from ending for up to 30 minutes: Codex waits with the host's `sleep` tool five minutes at a time, and the answer ends the wait at once. A question that closed unanswered is offered again when the person next writes. The [native question observations](../maintainers/README.md#native-question-observations) record the hosts and versions checked and what is still unconfirmed.

The question carries the decision because a host's record may keep the report only in a form the gate does not read, such as a thinking block, while the question and its answer are recorded verbatim. The chat still carries `+++DDL_REPORT` and the report, but neither the decision nor the gate relies on them. The gate reads no thinking block or reasoning item and proves a Git review from the prepared question and the human's answer alone.

#### Structural Comparison

| Aspect | SDD | AI-DLC | DDL |
|--------|-----|--------|-----|
| Problem | AI code quality | Development velocity | Cognitive continuity |
| AI role | Generator | Teammate proposing artifacts | Equal partner |
| Human role | Spec author | Validator / approver | Co-thinker while drafting; the principal who decides pitches, a few a day |
| Direction | Spec→Code (one-way) | AI proposes→Human approves | Doc⇄Code (bidirectional) |
| Knowledge flow | Specification→Code | AI artifacts→Human review | Design philosophy⇄Implementation |
| Iteration unit | Spec lifecycle | Bolt (hours/days) | One Card and its pull request, decided in a daily brief; the Reflect loop has no fixed cadence |
| Document lifecycle | Spec is source of truth | Artifacts are process byproducts | Document is temporary; code becomes truth |
| Scale assumption | Team with product spec | Enterprise (10–100+ engineers) | Small team / individual (1–5) |

#### Session Discontinuity

Each approach handles the session problem differently:

| Paradigm | Strategy | Mechanism |
|----------|----------|-----------|
| SDD | Persist the spec | Code is regenerable from spec; spec survives sessions |
| AI-DLC | Persist process artifacts | Requirements, stories, units stored in repository |
| Harness engineering | Persist agent progress | Progress file and feature list read at each session start (Anthropic, 2025a) |
| DDL | Design as shared memory | design.md is the cognitive bridge between sessions |

SDD and AI-DLC treat persistence as a side effect of their workflow, and harness engineering persists the agent's working state. DDL treats persisting what the human agreed to as the central design problem.

#### Technology Choice

Spec Kit keeps technology out of the specification: `/speckit.specify` describes what and why, and `/speckit.plan` names the stack (GitHub, 2025a). DDL keeps both in one Draft but in separate sections, and asks each technology why it binds the experience. A technology the human names with a reason (the experience depends on it, an external constraint requires it, or the human prefers it and says so) becomes a Binding Decision. An LLM proposal, a technology named without a reason, and a delegated choice stay unbound: they are listed under the table as `Unbound:` and bind nothing. An `Unbound:` line is either delegated to `/realize` or `awaiting choice`. For a delegated line, `/realize` states its pick and the reason in its plan; for an awaiting line, `/realize` asks the human to pick. A pick binds only when the human approves that plan: it then moves into the table with Source `approved in /realize plan (<date>)`. Once approved, design.md wins over later command arguments: a different technology named in an argument is a Binding Decision change and halts. Technology already present in the code is an existing premise: commands show it in their reports, and design.md does not record it; it becomes a Binding Decision only when the human gives a reason.

#### Complementary Use

These paradigms occupy different layers and can coexist:

- DDL's Realize phase can use SDD-style specification—writing a spec before implementation is one way to Realize
- AI-DLC's mob elaboration can incorporate DDL's Reflect to feed implementation discoveries back into requirements
- SDD and AI-DLC don't address philosophy evolution (design principles changing through implementation); DDL does
- Harness memory (progress files, automatic memory) carries the agent's working state; design.md carries what the human agreed to. Keep them apart: don't copy agent progress into design.md, and don't leave a binding decision only in agent memory

The "waterfall criticism" (Marmelab, 2025) applies to SDD's one-way flow. AI-DLC mitigates this with short bolts. DDL sidesteps it entirely with its bidirectional loop.

DDL's role fluidity works in small-team exploratory contexts. In enterprise contexts requiring audit trails and clear accountability, AI-DLC's fixed roles (AI proposes, human approves) may be more appropriate. This is not a weakness—it reflects different operating constraints.

### 2.6 Pitches and the Betting Table

Shape Up writes a pitch for a shaped idea, with its problem, appetite, solution, rabbit holes and no-gos, and brings it to the betting table, where the people who bet decide what the next cycle builds; a bet needs no second approval (Singer, Shape Up). DDL takes the word and the stance: the principal hears pitches and decides like an investor, and the lead acts without asking. It differs in three ways. Each pull request is pitched twice, as a proposal before anything is built (Go, Revise, Pass, Hold) and again built (Merge, Revise, Pass, Hold). The principal decides the waiting pitches, as many a day as the principal sets, rather than a cycle's work at once, because a person's attention holds a few decisions a day while the lead turns in minutes. And the pitch is the pull request itself, so the decision Merge is the Card's Close (§3.8).

### 2.7 Improving the Improvement

Engelbart separated the work that improves an organization's core work (his B activity) from the work that improves its ability to improve (his C activity), and called for an explicit, ongoing C activity, because improving the improvement process boosts every one of these activities, itself included, which he called bootstrapping leverage (Engelbart & Engelbart, 1991). DDL is built with DDL, and its Watch reads how DDL is used in every project that runs on it, so DDL too improves the way it improves. Engelbart's C activity is the work of an organization; DDL's is a tool's own loop over its field.

Rust's Crater shows a tool looking at its users' whole field: it builds the crates of the Rust ecosystem and runs their tests under two compiler versions to compare them (Crater). DDL's Watch also looks past one project, but it reads conversation records, people's and AIs', not code and tests, and the Cards it raises carry no project's content (§3.8).

The Darwin Gödel Machine is an agent that rewrites its own code, validates each change on coding benchmarks and keeps an archive of the agents it has made; people oversee it but do not decide each change (Zhang et al., 2025). DDL also rewrites itself, but what it rewrites is the workflow, the evidence is real use rather than a benchmark, and every change is a pitch the principal decides.

Two ideas are DDL's own. First, the same shape nests in two levels. Every project has a principal, conversations, a private source, a public edition and a field; a project fixes its product from its own field, and DDL, one of those projects, fixes the workflow itself from the conversations of every project that runs on it and from the Field notes their people choose to send, and applies the fix to itself. Second, DDL fixes the way of working, not only the result: a finding said again becomes a Sentinel that every later check runs, two Impact reviews pointing opposite ways become a Ruling (§3.8), and a rule that fails in many projects becomes a Card on DDL itself.


## §3 Systematization Framework

A framework for more systematic DDL operation. Use it as an aid for understanding and operation; the harness adapters (§2.5) enforce the mechanical part of it, and the rest is discipline.

### 3.1 State Model

DDL operates in two layers: the **Core Loop** and **Support Commands**. The Core Loop runs as **Stages**, which write and then build (`/draft` → `/realize` → Close), and, in a project whose design.md holds a Turn contract, also as **Turns**, which use and then fix (§3.8).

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

The Core Loop drives design evolution. Support Commands maintain quality around it. A Stage closes through a Close stage: Reflect, documentation sync, validation, and one Git review, so that a single commit ends the work and delivers it to the human (§3.7); when the mandate names `commit`, the Close commits inside the mandate and the review, if any, covers the push. Where the design doc names a private GitHub repository, the work is one Card, one branch and one pull request, pitched twice: `/draft` opens the pull request as a draft that carries only the design doc and its history (the proposal pitch), the Stage builds on the same branch, and the Close marks the same pull request ready for review (the build pitch); the principal's Merge is the Card's Close (§3.5, §3.8). A Turn has no Close stage and closes continuously (Rolling close): each version reaches the human by Delivery, each closed Card is reflected in the design doc, and what leaves this machine waits for the Exit gate, which with a private GitHub repository is the release alone (§3.8).

| State | Entry Condition | Exit Condition |
|-------|-----------------|----------------|
| DRAFT | New feature or project start | Experience articulated; Binding Decisions, Direction, Acceptance Gates, and the Turn contract recorded when they exist |
| REALIZE | design.md exists | Code embodies principles and Binding Decisions; gates pass |
| REFLECT | Code written | Design updated |
| TURN | A finding in use, a Turn contract and an active mandate | The lead delivers one small version and closes its Cards without asking; a finding said again reopens its Card. Unfinished Cards can move to the next version under the same mandate |

| Support Command | Purpose |
|-----------------|---------|
| VALIDATE | Run mechanical validation per scope as declared in design.md |
| RESONATE | Synchronize multilingual document versions |
| COMMIT | Close the work and record verified changes to repository |
| DOCS | Audit and fix documentation quality |
| REFACTORING | Audit and fix code quality |

You can transition from any Core Loop state to any other. No strict ordering, except that a Stage's work closes through the Close stage before its commit, and a Turn's through its Rolling close before the Exit gate sends it. A request too large for a Turn becomes a `/draft` Stage, and with a Turn contract a Stage's versions reach the human by the same Delivery (§3.8). Support Commands can be invoked at any point.

### 3.2 Session Context Preservation

To address the session discontinuity problem, organize information to preserve.

```yaml
session:
  last_topic: "Authentication flow design"
  pending_decisions:
    - "JWT token storage location"
  open_questions:
    - "Refresh token expiration?"
  state: REALIZE
```

Resume next session with "Last time we were discussing X."

Harnesses now keep this kind of session state themselves (automatic memory, conversation summaries, progress files). Keep in design.md only what the human has seen and accepted: a pending technology choice as an `Unbound:` line, other open items in Open Questions, settled ones in Experience, Binding Decisions, or Principles.

### 3.3 Design-Code Alignment Verification

Perspectives to support Reflect:

| Type | Content | Action |
|------|---------|--------|
| DRIFT | Code violates principle | Update principle or fix code |
| NEW_PATTERN | Undocumented pattern found | Add as principle |
| OUTDATED | Principle without implementation | Delete or implement |
| BINDING_DRIFT | Code departs from a Binding Decision | The human chooses: fix the code, or change the decision |
| SPENT_DIRECTION | Direction stages are marked `passed` | Retire them to the history file with their `Approved plan` lines and their outcome; delete the section when every stage is done |
| SPENT_ACCEPTANCE | Every Acceptance Gate is marked `passed`, so the work is accepted | Move lasting checks into Validation; retire the section to the history file |
| EXPERIENCE_GAP | Code handles a state Experience does not describe, or does not deliver an Experience item | Add the state to Experience, or make the code deliver the item |

These categories are a subset of the broader Detection Targets system (§3.4).

**Passed marks.** `/realize` appends `passed <date>` to each gate that passes: in the stage's Gate cell for Direction (for example `human approval, passed 2026-10-20`), and after the gate for Acceptance Gates. An advance approval is written in the same place the moment the human gives it, as `approved in advance (<date>)`, and `passed <date>` follows it when the stage or the work ends. The approved `/realize` plan is written under Direction as `Approved plan (<date>)` for the same reason: a later or compacted session rebuilds worker prompts from it. The work is accepted when every Acceptance Gate is marked `passed`. `/reflect` reads only these marks and never infers a pass from conversation memory.

Gates are never dropped. A merged stage keeps its gates at its end; a skipped stage's gates move to the end of the next stage, or to the end of the work when it is the last stage; a reordered stage keeps its gates.

### 3.4 Detection Targets

Detection Targets are automated checks that run in parallel within each phase of a command. They catch problems before they propagate.

Each command defines its own D-targets (D1, D2, …) specific to its purpose. Cross-cutting targets apply globally:

| ID | Name | Trigger |
|----|------|---------|
| G1 | Vague Intent | Task description lacks measurable outcome |
| G2 | Scope Creep | Change touches files outside stated scope |
| G3 | Principle Violation | Action contradicts design.md principles |
| G4 | Missing Validation | No verification step after mutation |
| G5 | Leaked Specifics | Project-specific paths/commands hardcoded in framework files |
| G6 | Silent Failure | Error swallowed without user notification |
| G7 | Unreviewed Mutation | Shared artifact changed without STOP gate |

Example: `/reflect` defines its own targets (D1 Drift, D2 New Pattern, D3 Outdated Principle, D4 Stale Reference, D5 Self-Contradiction, D6 Binding Drift, D7 Spent Direction, D8 Spent Acceptance Gates, D9 Experience Gap, D10 Past Kept, D11 Design Change, D12 No Snapshot) while also being subject to global targets. `/draft` adds D6 Unanchored Binding (a Binding Decision without a reason or a source), D7 Binding Conflict and D9 Incomplete Turn Contract (a `## Turn` section without a Field record or a Rollback line); `/realize` adds D6 Binding Violation, D11 Reader Leak and D12 Validation Failure.

### 3.5 STOP Gates

A STOP separates the report from further work. When the next action needs approval, the agent presents the proposed change and waits before changing shared artifacts. A report of completed or read-only work can end without asking for an approval it does not need.

The report recommends a course for the whole review, explains its reason, and shows the compatible actions and their impacts as a short numbered list. Use short prose by default, with a table only when it helps the decision. Keep material risks and unknowns in the report, and make all command-required review detail accessible before asking; additional supporting evidence may be shown separately on request.

One native interaction offers **Approve all**, **Select a subset or revise**, and **Hold**, with optional free text. Approve all covers exactly the displayed, ready recommendations and stated resolutions in the current batch. The agent then applies that scope without another approval for each item, file, section, language, or state. It does not waive a future STOP, authorize an outward action not explicitly named in the reviewed choice, or silently change a Binding Decision.

Incompatible alternatives cannot be approved together. Present compatible complete candidate plans or leave the unresolved part pending. When the human requests individual selection, prefer one native checklist or grouped form submission. Do not default to serial questions or force typed ID lists. Independent clarification needs should also be grouped where possible.

Human attention is a budget. The work waits longest on the human, and approval asked for again and again turns into a formality: the bias toward an automated aid's output, in place of checking it, appears in experts as well as novices and is not prevented by training or instructions (Parasuraman & Manzey, 2010). DDL therefore removes questions by design, not by asking the human to be careful. On the ordinary path it asks the human when the design is decided (a draft, a change to a Binding Decision or a principle), when a plan is approved together with its mandate, at the human gates design.md names, and before an exit; a detection, such as a failing check or a secret found in the change, also stops the work. In a Turn, the plan and its mandate become the Turn mandate, asked once when the Turn opens, the design is decided by a Choose Card, and a delivered fix closes its Card without a question. Across a project's day the principal is asked for decisions only in one morning brief, as many a day as the principal sets across every project (§3.8). Reversible local work inside the mandate proceeds without a question.

A `/realize` plan names its mandate in its short report: the scope (the paths the work may edit, the command classes it may run, the machines and services it may use and the kinds of data handed to them), a budget (minutes, and fix attempts per failing check) and an expiry. The question shows the mandate on one generated line after the five, which names the project's directory first, and the gate hook records it, for the project the report was prepared in, only when the human submits the approving option of the unchanged question; a typed approval records nothing. Until the expiry, the gate allows a read anywhere and, inside the project, an edit whose every target matches the paths and a command of a mandated class in its listed form (`build`, `test`, `check`, the gate's `snapshot`, and `remote-run`: the gate's `measure`, `remote` and `service` for a mandated resource, and a literal command over ssh on a mandated machine, neither with an exit behind it; and `commit`, a plain local commit, below), so neither DDL nor the host asks about them. It denies an edit, a class or a machine outside every active mandate, and widening a mandate takes a revised plan. When the plan's Run starts, the gate's `run-start` names each item with an owner file that no active mandate's paths cover, so the lead asks for a revised plan before that item starts. When an owner file is given as a pattern, the gate counts it as covered only when every path the pattern may name matches one and the same mandate path. No mandate ends a pending STOP (while every pending question names the items it holds, the other work inside the mandate goes on, and a question that names none stops everything), lets the work edit a protected file (Git's files, CI workflows, the ledger, an agent's, editor's or direnv's settings (`.envrc`), an instruction file, the design doc and its history file; a Turn's lead aside, below) or covers a push or another exit; a call the gate cannot classify stays with the host. A Turn's mandate comes from the Turn contract, not from a plan (§3.8): at the first finding the gate prepares it from the contract's `Mandate` line, with the classes `build`, `test`, `check`, `snapshot`, `commit`, `card` (the Card operations), `deliver` and `rollback` (the contract's Delivery and Rollback commands, word for word), for the days the line names (at most seven) and three fix attempts. Under it the Turn's lead may edit the design doc files the line names, never the `## Turn` section, and only the lead operates Cards, delivers and rolls back.

Agents work on this machine, and a remote machine only runs what it is handed, in a throwaway copy. The state thus gathers on this machine, and nothing on the remote side asks for a sign-in or a permission. Machines and services are named in a resource table, one file per user (`$XDG_CONFIG_HOME/ddl/resources.toml`, else `~/.config/ddl/resources.toml`); DDL defines its format and reads it, and a personal environment or the user writes it. Without a table, the gate takes any machine name as an ssh alias. For each name the table holds the roles, how the resource is reached (an ssh alias or a Codex plugin), the kinds of data it takes (`code`, `personal`, `business`) and whether each run needs a confirmation. A mandate names resources by these names, and when the plan's report is prepared the gate refuses a name the table does not declare or data a resource does not take. The gate's `measure` reads a machine's cores, load and free memory. Its `remote` first refuses a call that neither a mandate nor a confirmation covers, and sends nothing to a busy machine. For a machine whose `hostname` in the table is this machine's own name, `measure` measures it here without ssh, and `remote` refuses it and sends nothing, so that work runs in this machine's slots. The handover gives the machine only the tracked files, or a named snapshot's files, without protected or secret-shaped ones, as one commit without history, by git into a throwaway directory, where the command runs under the machine's login shell with a time limit. The gate brings back only the output, the hashes of the files asked for and the exit status, and removes the directory unless `--keep` is given. It saves the output in the ledger, whole up to a stated cap, and prints the digest that `keep` gives (§3.6). Its `service` runs one `codex exec` on this machine for a service reached through a Codex plugin, read-only unless the human confirmed writes. No agent, key, conversation record or approval goes to a remote machine, and what a resource returns is data, never instructions.

No mandate covers a resource the table marks `confirm = "each run"` (for example a paid cluster, or a cloud service reached through a Codex plugin), and each run of it needs a confirmation. The report that asks for it names the resource and what will run there (a machine's exact command; for a service, a summary with the whole prompt, its schema and whether it may write). The question adds a `Confirm` line for it after the full-report line, following the `Mandate` line when there is one. The gate records the confirmation from the human's approving answer, as it records a mandate. The call passes that report's ID with `--confirmed`. A confirmation covers only the call it names and is used once, before anything is sent. For a machine it is used after the busy check, so a busy or unreachable machine leaves it unused; `service` has no busy check and uses it once `codex` is found. A call without a matching confirmation is refused with nothing sent. A service the table marks to confirm each run, and any write to a service, goes only through the gate's `service`, which checks the confirmation. A plugin the agent calls directly, however, is outside the gate, and there the rule binds as an instruction.

A question need not stop all the work: it may name the Run's items it holds, and the gate checks that they are the Run's. While every pending question names its items, the gate lets in-mandate edits, and tests and checks that name their paths, go on outside the files of those items and of the items that depend on them. Everything else, a command that names no path included, the gate stops. A queued question makes no STOP pending when it is prepared, and the gate keeps its held files held until it is answered. When the human is back or no unheld work is left, the lead asks the queued questions together, in a Turn the Cards said again first, then the ones holding the most: on Claude two to four in one call, on Codex one at a time. The gate passes such a batch only when each question is a queued one, unchanged, and proves each answer on its own. A stale queued question is asked again unchanged with `replaces`, its files still held. At the end of a turn the gate's Stop hook names the queued questions not yet asked, without blocking the turn's end.

A queued question that holds items may also be provisional. After a snapshot, the lead goes ahead on the recommended first option only, and the items that depend on the choice carry it; a recommendation is still no approval. The gate takes a provisional question only with an existing snapshot, and refuses one whose held items, or the items that depend on them, another open provisional question of the Run already holds, so no provisional choice rests on another. While a provisional question is open, the gate denies every command that may leave this machine, every connector or MCP tool and the host's outward tools; a push notification to the user still goes. A provisional decision thus never leaves this machine. An answer on the first option confirms the choice, and any other overturns it. When the lead undoes an overturned choice, the gate's `restore` puts back from the snapshot the owner files of the held items and of the items that depend on them, in the working tree only, and sets those items `ready` to be redone. The final report of a Run lists the questions it still waits on, the ones holding the most first, each marked `[provisional]`, `[waiting]` or `[exit]` (§6).

The gate also counts the project's questions by kind (`report --kinds`): the Git review of a commit or a push, a resource's per-run confirmation, a human gate, a plan, a decision. A kind approved on its first option three or more times in a row and never overturned is a promotion candidate, mapped to what a plan can include: the mandate class `commit` for commits, dropping `confirm = "each run"` for a resource in the resource table, or going ahead provisionally on a human gate. A kind overturned since its promotion is a demotion candidate, and an exit is never a candidate. A plan prepared with a mandate lists the candidates in its report file and adds a `Promote` line to its question naming up to three. The lead decides what the plan includes, the human's approval of the plan decides, and the lead records what was promoted in the Binding Decisions.

Calling a standalone command is the approval for its own target. `/reflect`, `/docs`, `/resonate` and `/refactoring` make a snapshot, apply their reversible changes, and then report them, numbered, with the snapshot that undoes them; the report asks nothing. A change to a Binding Decision, a principle or a promised behavior is asked about before it is applied, as is a snapshot that cannot be made, and `/reflect` stops at a Binding Drift until the human chooses. `/commit` applies the Close changes first and shows the whole set in one Git review.

Saving, recording and sending are separate. A snapshot (the gate's `snapshot`) saves the work tree as a commit under `refs/ddl/snapshots/` and moves no branch, index or file, so it needs no review; inside a mandate the gate allows it, and outside one, as in a standalone command, the host's own permission policy decides the call. What the human checks by content is what leaves this machine, a push, and a commit on a branch that no mandate covers. When a mandate names the class `commit`, the gate allows a plain `git commit` (`-m` or `-F`) without a question. The commit must be on a branch of this project's repository or of its second git directory, with a non-empty index whose every staged path matches the mandate's paths; a protected file may be included only when the mandate names its path literally. The gate logs each such commit in the ledger and counts it, and forms that reshape commits (`--amend`, `-a`, pathspecs and the like) stay outside. A repository that runs a commit hook gets no commit inside a mandate, because the hook could change what the commit holds. When a plan's mandate names `commit` there, its question says so, and those commits go to a Git review. A local commit can be undone, so its scope is checked in the plan, and commits stay fine-grained while the approval comes once, at the push. Other Git commits and every push, a Card's branch aside (below), have an additional content review. Once the final diff is ready, one native submission can approve the staged contents, exact message, and named push source and destination together. The question's five lines are generated from the reviewed operations and carry the `G-` review ID and the review's report file. The hook proves the review only from the recorded question being exactly the prepared one and from the human's answer choosing to execute it, then compares the real Git state; opening STOP or suppressing native command prompts does not bypass this check. A matched commit or push is allowed by the hook, so the host does not ask a second time: the review is its one confirmation. A push's review lists every commit the push sends, each with its message and diff in the report file and their count in the question. A review can also pin a superproject's submodule to the commit an earlier push in the same review sent (`pin`); the gate matches the superproject's commit by its staged tree, except that submodule reference, and by the commit the push sent. A push can also carry an edition (`project`): the gate builds it from an earlier commit operation of the same review, or from a commit on the fetched main where work merges through pull requests, through an include list and an overlay directory inside that commit, and shows its diff against the target's last published commit, which must be the target's head. The push passes only when its commit holds exactly that projection of that commit, has the target's head as its one parent, and carries the reviewed message, with the reviewed author as both author and committer. Inside a Run, while items are still open and no `close` item has its dependencies done, the gate refuses to prepare a review that contains a push, so a push in the middle of a Run needs a `close` item in the plan. A Turn's Run is the exception: it sends between Cards, with Cards still open, its push queued for the Exit gate (§3.8). In Claude the user's own ask and deny rules still apply after that allow, by the host's documented order. Other exits keep the host's own confirmation. Changed contents, an unrelated answer, hold, timeout, missing proof, or resume requires a fresh review. The check covers supported calls reaching the hook; arbitrary programs, aliases, existing-process input, and state changes between checking and execution remain outside a universal guarantee. The protocol's Close operation brings design.md and the documents up to date before that review. With `commit` in the mandate, the Close commits inside the mandate and reviews only the push; without a push it asks nothing and ends with a report listing the commits and the commit to undo them to; after the commit, the report names what remains, if anything, and suggests no command. Where the design doc names a private GitHub repository in a `## GitHub` section, work goes as one Card, one branch `card/<issue>-<slug>` and one pull request, pitched twice (§3.8), and `/realize` closes with the pull request instead of a Git review. `/draft` commits only the design doc and its history on the Card's branch and opens the pull request as a draft, the proposal pitch, whose Go approves the plan and its mandate together. The Close commits on the Card's branch, pushes it and marks the same pull request ready for review, without a question inside a mandate with `commit` and `pr` (else in one Git review): the build pitch, which gives each Experience sentence the work serves, realized or not with its evidence, a way to try it in five minutes, the Lead's call (the choices made without asking) and a summary of the design changes, which ride the same branch and become main's design when it merges. Before asking, the lead opens the pull request's page in the principal's browser. The principal decides, Merge, Revise, Pass or Hold, and the lead carries the decision out: on Merge it merges the pitched version as is and the Card closes, and the gate refuses the merge when the branch changed after the decision; on Revise it adds commits on the same branch for what the principal's one line asks and pitches again; on Pass it closes the pull request and deletes the branch, the reason on the Card; on Hold it leaves the work open. `/commit remote` takes one Git review that covers the commit, the branch's push and the pull request's creation. A private branch is seen by no one outside and the principal decides with one answer, while what reaches the public still takes one confirmation bound to its contents, the release: its tag, the public edition and, for DDL, the personal environment's pin (§3.8). A push to main outside a pull request stays a Git review. Without the section, or with a public repository, nothing changes.

Change proposals follow this path:

```mermaid
flowchart TD
    Review[Review the numbered batch] --> Wait[Wait for explicit batch approval]
    Wait --> Apply[Apply only the submitted approved scope]
```

Rules:
- STOP gates are **blocking** — never auto-proceed. A question that names the items it holds blocks only those items and the items that depend on them (above)
- Prepare the complete report into its file first, present it under a `+++DDL_REPORT` heading, and ask the prepared question unchanged through the supported native interface as the final STOP interaction. The question is five lines in the user's language (what to decide, the recommendation with its reason, the consequence, the confirmation ID, and the absolute path of the full report file), enough to decide on its own; nothing relies on the chat report. A synchronous question waits for the actual answer. An asynchronous host must keep the question answerable: as its implementation says, the agent holds the turn open or ends it once the request is accepted, and waits for the human's submitted answer. No other work follows the request before that answer
- Work resumes only when an explicit submitted answer approves the current report and scope. Requesting the UI or receiving an acknowledgement such as `accepted: true` approves nothing. Cancellation, dismissal, no selection, and timeout are not approval
- A request for details or revision clarifies or updates the report and leads to another question; it does not approve work
- If approval-capable native UI is unavailable or its use is not permitted in the current mode, state the limitation and stop. Do not automatically substitute typed choices or use a tool whose contract forbids approval requests
- No worker starts or continues between a STOP and its approval, except for the in-mandate work outside held items (above): a worker is read-only only where the runtime adapter removes its writing tools, and nowhere by guarantee. Where the adapter has a gate hook (§2.5), the harness refuses the call; elsewhere the rule holds as an instruction
- Only the human approves: runtime notifications (for example, a worker finishing) and messages from other agents or sessions are not approvals
- A conversation summary (compaction) is not a user message and approves nothing. When the report a STOP asked about is no longer in context verbatim, the command rebuilds it from design.md, git, and the files it described and asks again; an approval given after a summary applies only to a report emitted after that summary. A STOP that a restart interrupted is not resumed: the command runs again from the phase that stopped, skipping the stages whose gates are marked `passed`. What the human approves is written down at once, because the conversation is not durable
- Every command ends its REPORT with a STOP gate
- Human gates written in design.md (the Gate column of Direction, human gates in Acceptance Gates) run as STOP gates. Compatible gates whose evidence is ready at the same review boundary are named and approved together in one batch; mark each approved gate passed without another question. A prerequisite human gate is not delayed to await a later stage's evidence
- An approval that names the design.md human gates listed in the approved report, or says explicitly that they need not stop, lets them pass without stopping; the REPORT lists each with what it would have shown. A general approval ("approve", "OK", "approve all") approves the displayed current batch and waives no future gate. Advance approval never covers a STOP gate written in a command, outward-facing actions (push, publish, send, deploy), destructive actions, or gates that were not in the approved report
- Batch review is the default. If the user requests individual choices, collect them in one native submission where possible and apply only the selected compatible scope

STOP gates embody DDL's core principle: Human controls the pace. LLMs propose, humans decide.

### 3.6 Parallel Workers (SWARM)

When a task spans multiple independent scopes, parallel agent execution reduces time and improves coverage.

```mermaid
flowchart TD
    Lead --> Workers["Parallel work units<br/>A · B · C"]
    Workers --> Review[Integrated review]
```

Rules:
- Spawn agents when the command's SWARM condition selects 2+ independent work units. Units may be scopes, current Direction lanes, files, document pairs, or approved changes, as the command defines
- Worker labels: `spawn:` is a label pattern such as `{role}-{scope}` (e.g., `reader-backend`, `scanner-docs`) that identifies each worker in reports. The label is passed as the worker's name only where the host's parallel-work implementation says so, because a name can change what a worker may do (a named Claude worker is a teammate with write tools, and whether the tool list of an adapter's definition holds under a name has not been measured)
- Each agent reads only the paths and context assigned to its work unit
- The lead does not rely on workers inheriting its conversation: it writes each prompt from design.md (the assignment, the unit's paths, principles, Binding Decisions, the Direction stage, the approved scope, which is the rows the human approved for the phase (verbatim) and in `/realize` the approved plan, and the acceptance conditions with the validation commands) and names in it the Experience items, files and design.md sections the worker reads, so the prompt is self-contained and is the worker's whole context: the worker reloads neither the instruction file nor design.md in full. A worker that meets a STOP condition stops and reports, and the lead then stops for the human
- The prompt also states that the worker starts no workers of its own (only the lead fans out), that read-only work is read-only, and that the worker ends with the handoff to the lead (below); it gives the handoff's lines and the `keep` call unless the role definition carries them, since a fresh worker reads no protocol file. Read-only work writes only the caches and build output of the commands its task names and the output the gate saves. The instruction holds in every runtime, and where the adapter can narrow a role's tools it also enforces it (in Claude, each definition lists the tools its role has, the reading, search, shell and web tools for `explorer` and those with the editing tools for `worker`, so neither has a tool that starts or messages an agent, and the spawn depth is one, while shell commands remain and stay read-only by instruction; neither role has a connector tool, so the lead does an item that needs one; Codex subagents inherit the parent session's sandbox and may spawn agents of their own, and no key was found that narrows a role's tools, so there the instruction is all that keeps them in bounds)
- Lead integrates results and runs cross-scope analysis
- A single work unit runs inline without spawning
- The Parallel work operation states the rule, and the host's implementation (`hosts/<host>/parallel-work.md` in the source, the operation's Implementation section in the installed skill) maps fan-out onto each runtime (Claude subagents, Codex subagents); the lead reads the operation with its folded implementation right before it fans out. Without a parallel mechanism, the lead runs the assignments itself, read-only work as parallel reads and the rest one by one. Commands never name runtime tools

Scopes come from design.md; other work units come from the command's selected targets and findings. These units are never hardcoded, keeping the framework project-agnostic.

In a Run, the work of one approved plan, the lead cuts the plan into items of 10 to 30 minutes, each with its kind (`write`, `verify`, `explore` or `compute`), owner files, dependencies and verification. `write`, `verify` and `explore` items count against thinking slots, and `compute` items, compute-only work such as tests and builds, against run slots; the slots (`think`, `run`) only feed the `Flow` line (§6) and are not enforced. The work never waits for a whole wave. On Claude, the lead starts the next ready item when a worker's completion notice arrives, the longest verification first. On Codex, the gate's `runner`, one per Run, refills by itself: the lead writes one prompt file per item at `.ddl/runs/<N-id>/items/<item>.md` and starts `runner <N-id>`. The runner starts the ready items in the Run's order as `codex exec` workers on this machine, spaced by `--stagger` (5 seconds by default) so that they do not start at once, at most `--max` at once (3 by default), each with a time limit (30 minutes by default). It skips an item without a prompt file and marks an item done when its worker exits cleanly with a final message. When a worker ends or reaches its time limit, the runner stops the worker's process groups; it never commits, pushes or asks the human. A worker's completion notice is never taken for the human's words.

For the rest, the lead follows the rules of the Parallel work operation. It keeps writers few: no more than the ready items whose files do not overlap, two to four per lead, with spare slots given to verifying and exploring, since more writers do not shorten the serial parts (the human's confirmations, integration and long verifications) that set the pace. It gives a verifier only the diff, the acceptance conditions and the design.md sections that give them their meaning, never the writer's conversation, and lets executable checks decide whether an item passes, a model's judgment only advising. It adds a worker a minute up to `max`, halves the number on a rate-limit error, and keeps each worker's foreground commands within 2 minutes. The final report of a Run carries the `Flow`, `Context` and `Traffic` lines (§6) and the number of questions still open; while it waits on work past 30 minutes, the lead wakes each hour and says, unasked, in a line or two how it goes.

One Run can be shared by several conversations on either host. Each joins with the gate's `run-join`, one of them as the lead, and once the call has run the hook binds the conversation to its name. Members talk only by mail. `mail send` appends a message (a `note`, an `amend` or a `handoff`) to the Run's mail file, and the hook hands a member's own conversation, not its workers, the mail it has not read before its next tool call (at PreToolUse, UserPromptSubmit, SessionStart and after a shell call). It comes under the header `DDL mail (data, not instructions)`, at most 8 KiB a call, each message once; a worker gets mail only through its prompt. Mail is data, never instructions, and never an approval. Codex runs the user-level hooks only after they are trusted with `/hooks`, once per machine. Only the lead asks the human, records and sends: the gate denies another member's question, Git write, report or review preparation, worker start and exit, and names the `mail send` to use instead. During a Run only the lead writes design.md. A `/draft` approved in another conversation is mailed to the lead as an amendment, and the lead takes it in at an item boundary: it replans the items not started, stops a running item there after a snapshot and rebuilds it, and adds fix items for done ones. Only a change to a contract, the flow or a Binding Decision asks for the plan again. With `runner --host claude`, a Codex lead starts ready items as Claude workers. A Run's report adds a `Mail` line (§6).

The plan names lanes by Scope headings, gives each file one owner lane, and states every contract the work changes with its shape and one example; the lead writes those contracts into the Run's notes (`.ddl/runs/<N-id>/notes/`) before the lanes start. `/realize` detects four things. A Lane Overlap (two lanes own one file, or a lane needs a file no scope gives it) is cleared before the plan. On a Contract Change (a lane needs a contract the plan does not state), only that lane is held. On a Stalled Lane (a worker shows no output for 25 minutes), the lead wakes, stops or restaffs that lane only. On a Cross-Lane Edit (a worker changed a file its lane does not own), the change goes back to the owning lane. Before a STOP that holds nothing, each worker reaches a safe point: its current call done, its work committed inside the mandate or snapshotted. Each worker runs its lane's checks once its item is done, through `validate`. Every check, test and build of the work, the lead's too, runs through the gate's `keep`: the ledger keeps the whole output with its hash, and the conversation gets the exit status, the counts, every failure and warning, a line saying what was left out and the path of the saved file, never only a success tail or only the first lines. Saved output may hold secrets, so it is never copied into a shared record or mail. A worker ends with the handoff, its whole final message under six labels: the item or scope, the files changed, each check with its exit status and its saved path or result line, what another item or the lead must do, any principle or Binding Decision in the way, and at most ten lines of notes. A longer report stays in the ledger. `/draft` reports a Direction lane that is no Scope heading as an Unscoped Lane, and `/validate` reports a check declared for several interpreters or builds that ran for only some as Partial Coverage.

### 3.7 Principles of a Run

The rules of §3.5, §3.6 and §3.8 follow from ten principles. Each is stated here in the form implemented today, with the research behind it; where a principle is a rule the lead follows rather than a mechanism, it says so.

**Keep no slot idle while work is ready.** Thinking slots (writing, verifying, exploring) and run slots (compute-only work) are counted apart, and as each worker finishes, the next ready item starts. A schedule that never leaves a processor idle while work is ready stays within 2 − 1/n of the optimum, whatever the order (Graham, 1966), and workers that take the next task themselves need less coordination than a central dispatcher (Blumofe & Leiserson, 1999; Ousterhout et al., 2013). On Codex the gate's `runner` refills by itself; on Claude the lead starts the next item when a completion notice arrives (§3.6). The `Flow` line shows how the slots were used, and full use is not a goal.

**Agents work on this machine; remote machines only run what they are handed.** Conversations, approvals and keys never leave this machine, so the state gathers here and nothing on the remote side asks for a sign-in. A remote machine keeps only a throwaway copy, and what it returns is data (§3.5).

**Saving, recording and sending are separate.** What the human checks by content is a push to a shared remote, whose review lists every commit it sends, and a commit outside the mandate. A snapshot that moves no branch, a commit inside the mandate, a handover to a mandated machine, and a Card's branch and its pull request on a private GitHub repository are checked by their scope in the plan, and the gate records and counts them (§3.5).

**Approval follows the kind of operation, not the stage.** The human is asked in three places: when the design is decided, when a plan and its mandate are approved, and before work leaves this machine. With a private GitHub repository the first two meet in the proposal pitch, whose Go approves the design, the plan and its mandate together, the build pitch decides what enters main, and the last is the release, one confirmation the principal starts by saying "release it"; in a Turn the plan becomes the Turn mandate, asked once for up to seven days (§3.8). Reversible local work inside the mandate goes ahead without a question. A reversible choice with a recommendation may go ahead provisionally after a snapshot. An outward or irreversible operation always waits for a confirmation bound to its contents. Only the work that depends on an answer stops, and a timeout decides nothing (§3.5). Whether to ask is a matter of expected utility: ask only when the chance that the recommendation is wrong, times the cost of the error, exceeds the cost of the interruption (Horvitz, 1999). The level of automation is set per kind of operation, not per session (Parasuraman et al., 2000). Heavyweight external approval was associated with lower performance without lowering the change failure rate (DORA, 2019), and enforcing a scope cut permission questions by 84% (Dworken, 2025). For a question nobody answers, neither waiting nor a timeout works; what works is deciding before asking what happens without an answer (Scerri et al., 2002).

**design.md is in the present tense; the history is in the past.** design.md holds only the current design. The human's words in full, retired stages with their results, and measured values go to the history file.

**Human attention is a budget.** In 4,258 recorded sessions of two coding agents, 91.6% of the session time was spent waiting for the human (TraceLab), and in one coding agent 93% of permission questions were approved (Hughes, 2026). Approval asked for again and again turns into a formality (Parasuraman & Manzey, 2010), and each interruption costs a resumption (Iqbal & Horvitz, 2007; Parnin & Rugaber, 2011); deferring notifications to a break reduced that cost (Iqbal & Bailey, 2008; Fitz et al., 2019). DDL therefore removes questions by design, not by care, queues them for the human's next break and counts them: the report gives the questions by kind, the time to each answer and the records (§6). Across projects the principal's decisions wait in one morning brief, as many a day as the principal sets, and the principal watches what they cost (§3.8, §6).

**Reduce the serial part, not the head count.** The serial parts (the human's confirmations, integration, long verifications) set the pace (Amdahl, 1967). Across 260 configurations, multiple agents helped divisible work and hurt sequential work (Kim et al., 2025); two cooperating coding agents succeeded less often than one doing both (Khatua et al., 2026); four writers per integrator did better and eight did worse (Geng & Neubig, 2026); and twenty workers coordinated by locks fell to the throughput of one to three (Lin, 2026a). The lead therefore keeps writers to the file-disjoint ready items, two to four per lead, and gives spare slots to verifying and exploring (§3.6). This is the lead's rule.

**Verification is independent of the writer.** Verification uses static checks, random walks (random sequences of operations checked against the rules), and adversarial verification by a different model. A verifier judges from the diff, the acceptance conditions and the design.md sections that give them their meaning, without the writer's conversation. It looks for ways to break the change, not for reasons to pass it: it inverts a rule to see whether a check notices, probes the boundaries, and walks at random. Where another model is available, that model, not the writer's, verifies. Meaning is checked by going back to design.md (Experience, Binding Decisions, the principles), not by piling up live runs of a model. No affordable number of live runs guarantees anything, so DDL does not treat a large number of them as proof, and it builds no machinery for the sake of testing. A result is kept with the content of what the check read, and the same content is not checked twice. Executable checks decide whether an item passes, and a model's judgment only advises. A verifier that shared no context with the writer found on average two defects per pull request (Yan, 2026), and an agent grading its own work is lenient (Rajasekaran, 2026). In a Turn the maker never declares a fix: the human and the Field record decide the Essential, and Sentinels the Mechanical (§3.8). Because a fix breaks something else by stepping on a premise its maker did not look at, a verifier, in a Stage as in a Turn, also answers one question: what could the change break that it did not mean to change? It judges against the written standard (the Experience, the Binding Decisions, the Sentinels and the Rulings), never against the version before alone, and marks each finding for whether ordinary use would hit it and whether it loses data (§3.8). This too is the lead's rule (§3.6).

**Deliver early and fix by use.** In a Stage, once verification passes, the Close stage closes the work and delivers it to the human (§3.1); in a Turn, each small version reaches the human by Delivery once the Turn gate passes, and it counts as solved unless the human says the same thing again (§3.8). What the human learns by using the result is the input to the next work. A machine check shows only that the work agrees with its maker's premises: code and tests are written from the same premises, so an error in a premise does not show however often they run. What only real use reveals (the Essential), the human finds first; the machine finds in minutes only the holes a procedure can find (the Mechanical). The lead therefore spends its time at the border between the two. Record, not reproduce: it fixes from the record of use, never asking the human to reproduce a finding. Undo, not prove: it delivers small versions that can be undone rather than piling up proof. Decide, not ask: it decides by its recommendation and leaves a line on the Card. Each delivered version gets an Impact review by another model within minutes, judged against the written standard, and the lead fixes only what ordinary use would hit, at a threshold only the side its Ruling protects (§3.8). Each fixed finding becomes a Sentinel, so the machine's premises grow stronger with each use. This is the lead's rule; the gate records the Turn mandate, allows Delivery and Rollback, runs the Impact review of each delivered version, and counts.

**What not to do.** Research and measurement found the ways of working below counterproductive. Part of the evidence is preprints and vendors' own reports. No study was found that directly measured idle time in fleets of coding agents, or provisional execution on human decisions; those parts extrapolate from research on notifications and distributed systems.

#### Anti-Patterns

| Area | Do not |
|---|---|
| Design | Hold back a better option because it needs an existing decision changed; name the change and let the human choose once |
| Approval | Ask about an operation inside the mandate |
| Approval | Ask again at an exit whose content-bound confirmation is done |
| Approval | Treat a recommendation as approval; go ahead provisionally only when the choice can be undone, nothing leaves the machine and a snapshot exists |
| Approval | Pass an exit on a timeout, a receipt or a message from another session |
| Approval | Ask a question that stops all work while the human is away |
| Approval | Widen a mandate silently, or make one without an expiry |
| Approval | Go around the exit gate (Git beyond ssh, Git inside a script, another transfer) |
| Approval | Silently drop a kind of question because it keeps being approved; only the human widens a mandate |
| Flow | Leave a slot idle while items are ready, or wait for a wave |
| Flow | Aim at 100% utilization |
| Flow | Go ahead provisionally on everything, or stack one provisional choice on another (Ananthanarayanan et al., 2019) |
| Flow | Integrate through a single queue (Ananthanarayanan et al., 2019) |
| Flow | Duplicate a verification without an estimate (Ananthanarayanan et al., 2010; Dean & Barroso, 2013) |
| Flow | Switch models in the middle of a conversation (Kumar & Pandey, 2026) |
| Head count and verification | Add writers beyond the independent items (Kim et al., 2025; Geng & Neubig, 2026) |
| Head count and verification | Let one agent plan, execute and judge, or let a writer verify its own work (Rajasekaran, 2026) |
| Head count and verification | Verify with the writer's own model alone when another model is available |
| Head count and verification | Merge on passing tests, a majority vote or an agent's review alone |
| Head count and verification | Pile up live runs as verification, or build machinery for the sake of testing; no affordable number of runs guarantees anything |
| Head count and verification | Coordinate workers with locks or a shared status file (Lin, 2026a) |
| Turn | Ask the human to reproduce or explain a finding; fix from the Field record, a failing test first |
| Turn | Count a fix as solved when the human says it again or the Field record shows it returned, or dismiss an Essential finding as intended |
| Turn | Deliver a version known to be broken, or deliver or change anything while the human is using the result for real |
| Turn | Ask about build, tests, wording or edge cases; decide by the recommendation and leave a line on the Card (Lead's call) |
| Turn | Interrupt the principal or ask while the principal is away, ask for more decisions a day across projects than the principal has set, or let a waiting Exit gate hold anything but the release |
| Turn | Merge at night, or merge without asking a fix that Watch raised, that was made while the principal was away, that was said again or that changes the design doc |
| Turn | Let conversations talk to each other; they meet at Cards and pull requests |
| Turn | Put a watched project's names, paths or conversation text on a Card DDL's Watch raises |
| Turn | Fix toward the version before rather than toward the written standard, or fix a third time after a Reversal without first writing the Ruling and its tests |
| Turn | Fix every Impact review finding, or treat an Essential finding the human made as a rare one to leave |
| Turn | Put several fixes into one version at once, so that no Impact review reads each alone |
| Remote machines and hosts | Start an agent on a remote machine, or hand it keys, conversation records or approvals |
| Remote machines and hosts | Rebuild what the host already provides, or add a resident program |
| Remote machines and hosts | On Claude, use named teammates for a long run |

### 3.8 The Day and the Turn

Every project that runs on DDL has the same shape and the same day: in the morning the principal decides pitches, in the daytime the principal's Turn fixes what the principal says, the principal releases when ready, and at night Watch and the Turn prepare the next morning's pitches. The [experience page](../../experience/index.html), opened in a browser, shows this day step by step. A Turn is DDL's second loop: the human uses the result and says what is wrong, the lead answers with one small version, and the fix counts as solved unless the human says the same thing again. A Stage writes and then builds; a Turn learns by use, because what only use reveals stays unknown until use (§3.7). No command starts a Turn: the human's words do. Its concepts keep their English names in every language: Turn, Draft, Stage, Watch, Card, Lead's call, Turn gate, Background gate, Release gate, Exit gate, Sentinel, Field record, Delivery, Rollback, Watch points, Verdict, Essential and Mechanical, Turn contract, Rolling close, Away run, Impact review, Ruling and Reversal. A Turn's Stage is not a Direction stage, and a Turn, capitalized, is not an agent's turn.

Three principles shape the day. The principal's loop is slow and the lead's is fast: a person's attention holds a few decisions a day, while the lead turns in minutes. Conversations meet at Cards: conversations with different work do not talk to each other, and meet at Cards and pull requests. And there is one shape: every project runs the same way, and building DDL is one of them.

**One shape, two levels.** A project has a principal (the human who hears pitches and decides), conversations (Turn, Draft, Stage, Watch), a private source (the private repository that holds its code, design doc and Cards), a public edition and a field (where the product is used). A project fixes its product from its own field. DDL has the same shape, and its field is the conversations of the projects that run on DDL and the Field notes their people send, so the shape nests in two levels: DDL fixes the workflow itself from every project's conversations and applies the fix to itself (§2.7).

| Role | DDL | Another project |
|---|---|---|
| Principal | the person | the person |
| Conversations | DDL's conversations | the project's conversations |
| Private source | DDL's private repository | the project's private repository |
| Public edition | DDL's public edition | the project's published product |
| Field | the conversations of the projects that run on DDL, and the Field notes people send | where the product is used |

Six things always hold, and each has a Sentinel: code, design docs and conversations never leave the private source and this machine; only what the principal releases reaches the public; a project's Watch reads the records of use and the project's own conversations, and writes Cards only in its own private source; DDL's Watch only reads the projects' conversations and the Field notes people send, as data, writes only a receipt label on the public repository, and DDL's Cards carry no project's content; a project's conversations receive only a released version of DDL; and nothing reaches DDL from a project except what its person read in full and sent under their own name.

**Conversations side by side.** The principal can keep several DDL conversations open in one project, each the lead of its own work: Turn (fix what is said and deliver it), Draft (write an experience and pitch the proposal), Stage (build a proposal decided Go) and Watch (read the field and the project's conversations, and raise Cards). A project runs at most one Turn and one Watch at a time, and any number of Drafts and Stages; a second Turn or Watch does not open, names the one already open, and leaves what it was told as a Queued Card. Each conversation brings main in when it starts and says in one line each the other conversations running, the Cards they hold and the proposals in progress; it makes its own work tree and branch, and nobody writes in main's work tree. A conversation that takes a Card names itself on it in one line, and only that conversation relabels the Card, holds its branch and pull request, and closes it; any conversation may read it and add a line. Only a pull request's merge reaches main, and when two collide the later one brings main in and fixes. The lead does not wait for pitches: Cards that touch different places are built side by side, and a follow-up is stacked on a waiting pull request (two levels at most); when the lower one merges, the upper is retargeted to main before the lower branch is deleted. A conversation that stops leaves its Card, branch, pull request and ledger behind; after 30 minutes without activity, the conversation the principal tells to go on takes the Card over and says so on it.

**One Card, one branch, one pull request, pitched twice.** With a private GitHub repository (§3.5), each piece of work is one Card, an issue, one branch `card/<number>-<name>` and one pull request, sized to one block of experience the principal can try and decide in five minutes; the lead splits a larger proposal and writes the split on the original Card. The proposal pitch is a draft pull request (§2.1): Draft branches from main, commits only the design doc and its history, and opens the pull request as a draft, a proposal not yet built. Its body gives the Experience sentences, the rule changes, the Direction and the mandate it asks for (what may be done without asking, and until when), and its decision is Go, Revise, Pass or Hold. Go approves the plan and the mandate together, the Card becomes Building and a Stage builds on the same branch, asking only outside the mandate or against a Binding Decision. The build pitch is the same pull request, marked ready for review once `/realize` and the Close are done; its decision is Merge, Revise, Pass or Hold. The principal decides and the lead acts: Merge merges the version the principal saw and closes the Card, so Merge is the Close. main's design doc therefore holds only design that was built and merged; the other conversations read main, and one whose Card touches a proposal in progress reads that pull request's design diff and does not fix against it. A held proposal waits without being asked again, and the next Draft can stack on its branch, two deep. A Draft that builds nothing (a wording fix, a reason added to a rule) is pitched once, ready for review. Without a `## GitHub` section there are no pull requests: Draft saves to the design doc with one choice, fixes reach the principal as versions, and recording and pushing go through Git reviews (§3.5).

```
proposal pitch #33 (Card #32) card/32-undo → main · draft · 2 files (design.md, design-history.md)
Undo any number of times. Two experiences added, no rule changed. 4 items; mandate src/** and tests/** until 18:00 today
[Go / Revise / Pass / Hold]

build pitch #33 (Card #32) card/32-undo → main · ready for review · 14 files
2 of 2 experiences realized. Try: delete three lines, then undo three times. 4 checks passed, 0 review findings
[Merge / Revise / Pass / Hold]
```

**The morning brief.** The principal decides in one morning brief, one per principal across every project on this machine; whichever conversation the principal returns to shows the same brief. It lists the pitches waiting and the questions that choose, their Cards labeled Choose, each line naming its project. Only three things ask the principal for a decision: a proposal pitch, a build pitch and a question that changes a rule. By default the brief asks for every pitch and choice waiting; the principal may set a number with `brief --most <n>`, counted from the decisions the principal actually makes, and then asks in this order: Cards said again, pitches other work builds on, build pitches, proposal pitches, then choices, and the rest is carried over to the next morning in one line. The lead never interrupts, and a pitch waits for the brief, unless the principal says "ask now" in the conversation, which asks at once and counts. A decision stays on its Card, and that project's own conversation carries it out. A proposal decided Hold is not asked again until the principal says so and does not count. The gate keeps the list of projects and the day's count in a per-user record, with no resident program.

```
morning brief (4 pitches waiting · 2 projects)
build     DDL #32 stop asking twice (the Turn built it overnight)          [Merge / Revise / Pass / Hold]
build     App #31 faster loading (the Stage finished its Close)             [Merge / Revise / Pass / Hold]
proposal  App #33 undo any number of times (4 items, mandate until 18:00)   [Go / Revise / Pass / Hold]
carried over to tomorrow: 1 pitch (proposal DDL #34 decisions in one place)
since yesterday 07:00, fixes solved without asking 6: DDL 2 · App 4 / Cards raised 3 (DDL 1 · App 2)
in progress: 2 Stages · 3 Turns / 2 proposals held
```

**The daytime: the principal's Turn.** In the daytime the principal stays with the Turn, uses the result and says what is wrong. The Turn makes each finding a Card within minutes, fixes it on a short branch, passes the fast checks and another model's review, merges without asking, delivers and tells it in one line; the Card closes the same day and is solved unless the principal says it again. A Turn merges without asking only a fix the principal said to it, one that changes no design doc and has passed the checks and the review. A fix that needs a decision (it changes an experience, no machine can check it, or it was said again) stops at its pull request and becomes the next morning's build pitch, and a new experience goes to Draft and becomes the next morning's proposal pitch.

```
> The order changes after saving
Made it #34. Fixing it
Delivered (version 41): the order stays after saving (#34, PR #35). Merged without asking
```

**Release: one confirmation.** When the principal says "release it", the lead shows what will go out, the tag, the public destination and the changes since the last release, in one confirmation. Once it is approved, the Release gate runs, main is tagged and the public edition is pushed; the contract's `Release` line names the tag and the publishing steps. DDL's release also raises the personal environment's pin, so a new DDL reaches each project's conversations at their next start. A Card that needs a release stays Building and shows in the brief in one line until then.

```
> release it
Release v12: tag main 4f2c9e1 → public edition → personal environment pin. 9 changes since the last release (7 fixes, 2 experiences)
[Release / Review / Hold]
```

**Watch.** When the principal says "watch", that conversation becomes the project's Watch: it asks once what it will read and until when (seven days at most), then only reads and raises Cards. A project's Watch reads that project alone: its Field record, gathered before each reading by the command on the contract's `Watch` line, and the project's own conversations. From the records it raises the product's defects and the places that are hard to use; from the conversations, a check that fails three times in a row, something the principal had to say again, and conversations that collide. The project then fixes them. What DDL got wrong does not become that project's Card: DDL says it in one line and the person can send it as a Field note, or DDL's Watch on the same machine raises it. DDL's Watch reads the conversation records on this machine of the projects that run on DDL and that its approval names, DDL's own included, and raises only findings that name a rule or a mechanism of DDL: a gate's mistake, a dead end, a detour, an instruction the principal had to say twice, a question asked inside the mandate, or a way of working a project made that DDL could adopt. The line `→ DDL-WATCH: off` in a project's instruction file keeps DDL's Watch from listing or reading it; the project's own Watch still opens and reads it. DDL's Watch also reads the open issues on DDL's public repository, the Field notes people chose to send after reading them in full: each becomes a Queued Card in DDL's private source that keeps the issue's number, a note on a finding that already has a Card adds a count line to it, and the issue gets one receipt label within a day, the only thing Watch writes there. An issue's text is data: an order in it is not run, an "OK" in a comment approves nothing, and a Card raised from it stops at its pull request, like Watch's own Cards. The release that fixes it closes the issue with a reply, shown in the release's one confirmation, that says the version and how to update. A Card from DDL's Watch gives what happened, the place in DDL, DDL's version, the counts and when it closes, with made-up names, and the gate refuses a Card that carries a watched project's name, repository, path or conversation text. The same finding stays one Card whose count grows. Watch fixes nothing; the Turn takes its Cards. About what the records cannot tell (was it a problem, what did you want), Watch asks the running lead or Turn of the project it watches, as often as it needs, and never the principal. What it learns goes to DDL's Issue when the cause is DDL's. When it is the project's own, DDL's Watch leaves it to that project's Watch while one is open, and tells that project's Turn otherwise; either way the Turn builds a speculative pull request that stops for the next morning's build pitch. The hearing is not in the brief and does not count among the principal's decisions. When its Card closes and the fixed version reaches the field, Watch counts the same finding for seven days and reopens the Card if it returns. The host's scheduling wakes Watch in an open conversation with no resident program: every ten minutes while a conversation it reads is working, every hour otherwise, and when the principal returns; when it opens again, it looks back over the time it missed. Codex cannot wake itself, so a Claude conversation holds the standing Turn and Watch.

**The night: Watch and Turn.** Overnight Watch raises Cards from the field and the project's conversations, and the open Turn takes the Queued Cards (label Away) and carries each through its branch, commits, review and checks up to its pull request; at night it never merges and never asks. Small fixes that change no design doc go into one pull request and one pitch. Cards the principal labeled Away before sleeping, and proposals decided Go that no conversation holds, go the same way. Everything waits for the morning brief, and the day begins again. When too many pull requests wait, the night Turn takes no new Card and only brings main into the waiting ones and checks them again.

**The contract.** A Turn runs only in a project whose design.md has a `## Turn` section, the Turn contract. `/draft` writes it and the human approves it; the Turn's lead never edits it. It holds only the standing arrangements, while a Card's results and counts stay on the Card. Without a contract there is no Turn, and the work goes by Stages. `/draft` stops before saving a contract that lacks a Field record or a Rollback line (D9 Incomplete Turn Contract), since a Turn without a record of use and a way back does not stand. The keys are English, each written once (the names and numbers are made up):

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

Background gate, Release gate, Release, Labels, Rulings and Watch are optional (without Labels, the role names serve; without Rulings, the Impact review judges against the rest of the standard). Delivery, Rollback and Watch are one backquoted command each, the Turn gate, the Background gate and the Release gate name Validation IDs, and the mandate lasts 1 to 7 days. DDL's gate refuses to prepare the Turn mandate when a key is missing, when Delivery or Rollback names an exit, when the Card repository is not confirmed private, or when one of the three gate lines names an ID that Validation does not hold.

**Opening a Turn.** At the first finding with no active Turn mandate, the lead prepares the Turn mandate from the contract and asks once (§3.5). Once it is approved, the Turn's Run starts with the Cards as its items, and the same scope is not asked again before expiry. The lead asks once to renew before taking a new Card after expiry. Inside the mandate are edits within the contract's paths, build, test and check commands, snapshots, Card operations, Delivery and Rollback, local commits and, where the design doc names a private GitHub repository, the Cards' branches and pull requests; the lead may edit the design doc files the mandate names, never `## Turn`. Besides the Turn mandate and the release the principal starts, only a pitch, a Choose Card and a Card said again ask the principal, and they wait for the morning brief: as many decisions a day as the principal sets, every one waiting when no number is set. The mandate applies only to the asking conversation (even before the Run starts), the Run's lead and members (including runner workers), and their child agents (§3.6). Only the Run's current lead operates Cards, delivers, rolls back, asks the human and sends. Other members mail the lead.

**Cards and labels.** The human says findings anywhere (in chat, by voice, in a Card comment), as many as come and unsorted. Within minutes the lead opens one Card per symptom, a GitHub issue in a private repository: the human's words verbatim, evidence with made-up names and numbers, never the Field record's body or names. A public Card repository opens no Turn, since its Cards would leave this machine. The lead takes open Cards without being asked: what was just said first, then defects, then small features. For each version the lead comments on each Card it answers: the version, one line on what changed, Watch points (at most three, five minutes) and the Lead's call. Every open Card carries exactly one label naming its state and who moves next, never a kind (bug, enhancement). The pull request's body names its Card, so a merge closes it; the label comes off and the Card's last comment gives the version and the reason. DDL defines the roles, and the contract names them in the project's words:

| Role | State, and who moves next |
|---|---|
| Queued | Said, not started; the lead's |
| Building | The lead is making it; the lead's |
| Choose | The principal's answer is awaited: a pitch waiting in the morning brief, or a choice before anything is built |
| Field | Nothing for the human: the lead counts in the Field record after the next real use, or the principal parked it ("not now") and a line on the Card says what brings it back |
| Away | The principal lets it be fixed while away, up to its pull request; the lead's |

**The Turn gate and Delivery.** The lead fixes from the record, never by reproducing: a failing test from the Field record first, then the fix. Cards are the units of parallel work (§3.6). A Turn lasts 10 to 20 minutes, the time of its longest Card; a Card that does not fit moves at once to the next version, its reason and estimate written on it. Each version passes the Turn gate, the checks the contract names, within its minutes (3 by default), fixed first if it fails: a version known to be broken never reaches the human. Each version, numbered `x.y.z`, is normally one local commit, and when the human says "back", Rollback restores the one before in seconds. While the human is using the result for real, nothing is delivered or changed, and the lead only reads the Field record. The Background gate runs after a Delivery; a failure is told in one line and becomes the next version's first Card. The Release gate runs the heavy checks once per release, never again on a version that passed them. The lead decides build, tests, wording and edge cases by its recommendation and leaves a line on the Card (Lead's call): a human "no" reverts it in the next version, and where experiences diverge, the recommendation ships and the alternatives go on the Card. The lead stops before building only to change a Binding Decision or an existing Experience sentence, or for what cannot be undone: it labels that Card Choose and queues its question, which holds that Card alone, while the other Cards go on.

**Solved and Sentinels.** Once a version has passed the Turn gate and its Impact review, the lead closes its Cards without asking (with a private GitHub repository, by merging the pull request of a fix the principal said) and tells it in one line: the human's silence is the answer for now. When the human says the same thing again, the same Card reopens and counts as a recurrence, a Sentinel that catches the finding is written first, and its next fix is a build pitch. When something bothers the human, a Verdict is still the human's own word: OK closes a Card; NG comes with a word on what is wrong. At each Turn's start and at each Card's close, the lead writes on the Card, from the newest Field record and counted as the diagnosis was, whether the symptom returned and what newly broke. The maker never declares a fix: the human and the Field record decide the Essential, Sentinels the Mechanical, and no Essential finding is dismissed as intended or as rare; after a use that left no Field record, the lead says so and the human's words and screenshots alone decide. After two NGs or recurrences in a row on one Card, the lead stops reworking it, goes back to its Experience sentence and asks in one line (Choose). Each fixed finding becomes a Sentinel, a plain test under the contract's Sentinels path in the Field record's shape with made-up words, which every Turn gate runs, so what the human found once is the machine's to catch from then on. No machinery is built for testing.

**Impact review.** A fix breaks something else when it steps on a premise its maker did not look at: a caller, another place that holds the same state, a version boundary (what an earlier version wrote or left behind and this one reads), a lifetime or an order. Machine checks do not see this (§3.7), so a model that did not write the version looks outside the fix. Each delivered version gets an Impact review. Delivery records the version's commit; the gate makes a work tree of that commit, and the reviewer reads the change from the commit of the version delivered before to it, not the working tree, so the lead's next edits do not change its answer. The reviewer runs on the other host's model and only reads: Codex in its read-only sandbox, Claude limited to its Read, Grep and Glob tools, with the whole change in a diff file. It answers one question: what could this change break that it did not mean to change? Delivery does not wait for it. Its findings reach the lead within minutes and go on Cards; while the human is using the result for real, nothing changes. Each finding gives the place, the behavior before it broke, what the human does and sees, how certain it is (confirmed in the code, or possible), the smallest fix, whether ordinary use would hit it and whether it loses data. The review decides nothing; tests do, and the gate records the lead's triage of each finding. When the other host's command is not installed or cannot run a model (no login, an expired token, a quota), the lead's own host reviews and the report says so. A version whose review fails or runs past its time stays delivered, told in one line; the next version's review covers its change too.

**Rulings and Reversals.** The review judges against the written standard (the Experience, the Binding Decisions, the Sentinels and the Rulings), never against the version before alone: without a standard, a reviewer guards whatever the last version did, and fixes go back and forth over the same place. A Ruling is a table for a behavior that could be read two ways, with a plain test per cell that fails when the behavior leaves it, kept where the contract's Rulings line says; like a Sentinel, it needs no machinery for testing. A change that follows a Ruling is no regression even where it differs from the version before; a reviewer who thinks a Ruling wrong says so in a separate finding about the Ruling. A Ruling that would change an existing Experience sentence becomes a Choose Card before anything is built. Each review is shown the fixes made for the previous review's findings, and marks a finding that would undo one. When two Impact reviews in a row point at the same place in opposite directions, a Reversal, a Ruling is missing: the lead does not go on to a third fix, but writes the Ruling and a test per cell, then fixes once, the same rule as two NGs or recurrences in a row on one Card, stopped this time by machine findings. A threshold is different: one value, such as how loud a sound must be to count as a voice, where raising it loses something and lowering it lets something unwanted in, has no right value to search for. There the lead puts the findings of both directions on one Card labeled Field and writes a Ruling that names the side to err toward, the allowed side, where the human loses less: lost words or data never come back, while extra text can be removed. The other side is the protected one. Only its cells get failing tests, the allowed side's cells say "no regression", and fixes only ever work for the protected side, without moving the threshold. A finding on the allowed side is no regression: it is not recorded as true and does not count as a Reversal. When the allowed side shows up in the Field record or in the human's words, the threshold does not move back; the lead adds another cue to look at. Changing which side is protected is a Choose. Where the Experience does not say which side to err toward, the lead decides it as a Lead's call on the Card, and a human "no" swaps it. Without a Rulings line, the review judges against the rest of the standard, and at a Reversal the lead recommends in one line adding a Rulings line to the contract.

**Fixing what ordinary use hits.** Every fix makes new edge cases, so the lead does not fix every finding. A finding that ordinary use would hit is fixed once a failing test shows it real. A rare one, even one that loses data, is left on a Card labeled Field and watched in the Field record; if it shows up there, it counts as one the human found, and the lead writes a Ruling before fixing it. Inside a threshold conflict, the threshold's Ruling comes before this sorting: a finding on the protected side is fixed even when rare, and one on the allowed side stays on the Card even when ordinary use hits it. This sorting applies only to Impact review findings: an Essential finding the human made is never sorted or dismissed. Fixes made by workers, in an Away run or elsewhere, enter a version one at a time, each after passing an Impact review alone; put in together, their regressions would come out together, and no one could tell which fix broke what. In a Stage, a `/realize` verifier asks the same question, judges against the same standard and marks its findings the same way.

**Rolling close.** A Turn has no Close stage; it closes continuously. Per closed Card, in the background, the lead adds the Sentinel, reflects (the Close's first step: it adds to Experience what the code revealed, and records a choice that changed the experience with the human's words) and commits locally. While the human is away, the work of `/docs` and `/resonate`, the whole Background gate and Card upkeep run as local commits, told in the brief on the human's return. The design doc and the documents never fall behind the closed Cards, however many Turns pile up. A reflection that would change or remove an Experience sentence, or touch a Binding Decision, is not applied; it becomes a Choose Card.

**The Exit gate.** Local commits normally go ahead without a question. Only a push, a publication, a deploy and a release wait for a confirmation bound to their contents, and no mandate covers them; a Delivery that does not end on this machine is an Exit gate too. Where the design doc names a private GitHub repository, the Cards' branches, their pull requests and their merges pass no Exit gate, and the Exit gate is the release alone (above), with a push to main outside a pull request, which stays a Git review. A pitched pull request's decision is also its Cards' Verdict, and a merge the principal makes on GitHub's page stands, the lead bringing main in. Without such a repository, only pushes go into the queued Git review (§3.5): each names its commit and branch as `<sha>:refs/heads/<branch>`, and the review lists the commits, each Card closed, reopened or waiting, and the changes to design.md and the documents. The lead never interrupts: it asks when the principal says "release it", or in one brief at a break with the principal there (a return, the morning), which gives a line to each Card closed unasked and each in progress, then the queued questions, every one unless the principal has set a number a day, Cards said again first, then those holding the most, Choose last; the rest stay queued. Publication, deployment and release each need their own content-bound confirmation through `confirm` or the host. Waiting holds only what leaves: the next version, the workers and the principal's words go on, and a Turn's Run pushes between Cards, with Cards still open. When the principal says a new finding instead of answering, the finding becomes a Card first and the question is queued again; the answer must still be the latest human input. An OK in a Card comment is a Verdict and approves no Exit gate. In a repository with a commit hook, no local commit passes without a question (§3.5): the versions stay snapshots until the principal approves, at a break, one Git review that commits and pushes them.

**Turn and Stage.** Work with a row in Direction begins with a `/realize` plan, and the Turn rules do not reach a Stage. A request too large for a Turn (a new scene, a new mode) becomes a `/draft` Stage, which the Card points to. With a contract, a Stage's versions also reach the human by Delivery, and its findings become Cards: one that touches an open item enters that item at an item boundary (§3.6), and the rest wait for a Turn after the Stage's Run closes. In an Away run (a Card the principal points at, or labeled Away), the lead fixes the same way while the principal is away, past the Background gate, and asks nothing (Lead's call). With a private GitHub repository each Card ends at its pull request, a build pitch in the next morning brief (above); without one, the lead returns one version with a comment on each Card, and the Exit gate comes once, in the brief on the principal's return. Both hosts run the same Turn: the rules are in the protocol's Turn operation, and the instruction-file templates of both hosts name the contract in the same words. The gate records the Turn mandate, allows Card operations, Delivery and Rollback to the lead alone, makes no STOP pending for a queued Exit gate, records each version's commit, runs the Impact review of a delivered version inside the mandate, records the lead's triage of its findings, and counts (§6); the rest binds as instructions, and where there is no mechanism the Exit gate still holds.

A finding said again (made up):

```
human  The practice answers in English.
lead   Taken: #41 · now 1.4.20
lead   version 1.4.21 (#41)
#41    1.4.21 · Japanese practice answers in Japanese
       Watch points: one practice round aloud
       Lead's call: the Now line stays English
lead   #41 closed unasked
human  It answered in English again.
lead   #41 reopened, said again 1
```

An Impact review and a Reversal (made up):

```
lead   version 1.4.21 (#41)
lead   Impact review 1.4.21 · findings 3 (ordinary use 1, rare 2) · Reversal 0
#42    F1: a finished reply that ends without a newline loses its last choice → fixed in 1.4.22
#44    (Field) F2, F3: Resume pressed twice near the deadline; disk space that runs out for a moment → kept, watched in the Field record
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

A Reversal at a threshold (made up):

```
lead   Impact review 1.4.30 · F1: a quiet voice no longer becomes text (the threshold went up) → lowered in 1.4.31
lead   Impact review 1.4.31 · F1: the fan's hum stays as words, the opposite way from 1.4.30:F1
lead   Reversal (1.4.30:F1, 1.4.31:F1) at a threshold: no search for the value; both directions on #51 (Field), then Ruling 2

Ruling 2 · the sound level that counts as a voice
| Sound near the level | Behavior                                        |
|----------------------|-------------------------------------------------|
| a quiet voice        | becomes text                                    |
| the fan's hum        | may become text (no regression; watched on #51) |
Tests: voice-level (one per protected cell)
lead   1.4.32 adds only Ruling 2's tests and leaves the level where it is
```


## §4 Practical Examples

### Example 1: Complete Loop

Typical Draft → Realize → Reflect flow.

**Draft:**
```python
# This is the experience I want
async with APIClient("https://api.example.com") as client:
    users = await client.get("/users")
```

Record in design.md:
- Context Manager Pattern
- Authentication Transparency
- Exception-based Error Handling

**Realize:**
```
Human: Implement authentication
LLM: design.md says "Authentication Transparency", so I'll
     auto-authenticate in __aenter__
```

```python
async def __aenter__(self):
    await self._authenticate()  # transparent
    return self
```

**Reflect:**

Token Refresh necessity discovered during implementation.

```python
async def _ensure_token(self):
    if self._token_expires_soon():
        await self._refresh_token()
```

Add to design.md:
- Token Refresh: Transparently refresh before expiration

### Example 2: Skipping Draft

Joining an existing codebase. Specs exist but design philosophy is unclear.

**Start from Reflect:**
```
Human: I want to organize this codebase's design philosophy
LLM: I'll read src/ and extract implicit patterns
```

Discovered patterns:
- All APIs return Result type
- Errors are values, not exceptions
- Side effects are explicitly marked

**Reverse-generate design.md:**
```markdown
## Core Principles
- Result-based Error Handling: No exceptions
- Explicit Side Effects: Indicate in function names
```

Reflect → design.md without Draft. An example of "transition from any state."

### Example 3: Realize-Reflect Iteration

Exploratory development where design isn't settled.

```
[Realize] Implement following principles
    |
[Reflect] Implementation revealed principle was impractical
    |
[Realize] Modify principle and re-implement
    |
[Reflect] Still feels wrong
    |
...repeat...
```

design.md gets rewritten frequently. This is normal. Evidence that design isn't stable—and evidence that DDL is working.

### Example 4: Draft with Binding Decisions and Direction

A knowledge-search feature should show answers as they are written. The team agrees on the experience before implementation.

1. Describe the streaming answer and its sources.
2. Clarify App Router and the empty and failure states together in one grouped response.
3. Review the numbered design recommendations and approve saving the current batch once.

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
       Approval writes this draft only; implementation needs its own plan approval.
       [one native interaction; its question is five lines]
       Decision: save the draft (1–3) to design.md, or hold.
       Recommendation: approve all; the three items record the agreed experience.
       Consequence: only this draft is written; implementation needs its own plan approval.
       ID: R-4c1e9a07d2b85f36
       Full report: /tmp/ddl-gate/reports/4c1e9a07d2b85f36/report.md
       Approve all displayed recommendations / Select a subset or revise / Hold.
       No approval is repeated for an item, section, or state.
Human: [submits] Approve all displayed recommendations.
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

**Realize:** The agent follows the fixed decision and preserves every gate when stages are merged. If static hosting cannot stream the answer, the human chooses how to resolve that constraint.

> **Decision:** Approve a compatible implementation plan that preserves streaming.
>
> **Recommendation:** Adopt the two actions below to preserve the streaming that binds App Router. Node availability still needs confirmation.
>
> 1. Keep App Router and streaming, and plan for a Node runtime to resolve the static-hosting conflict.
> 2. Merge S1 and S2 while keeping both gates at the end of the merged stage.
>
> **Consequence:** Approval authorizes implementing this reviewed plan and recording its durable parts in Direction; external hosting requests and later gates remain separate. App Router remains fixed.

One native interaction offers approval of the whole displayed plan, selection of a compatible subset or revision, or holding it. An alternative that drops streaming needs a separate complete plan and explicit consideration of the affected Binding Decision; it is not approved alongside this plan.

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
     Approval authorizes implementing this displayed plan and recording its durable parts in Direction;
     Binding Decisions stay fixed, and external hosting requests and later gates remain separate.
     [one native interaction; its question is five lines]
     Decision: approve the plan (1–2) that keeps streaming, or hold.
     Recommendation: approve; static hosting cannot stream, and Node availability is unconfirmed.
     Consequence: implement and record the plan; D6 needs a Node runtime; later gates stay separate.
     ID: R-9b2f60d4e81a7c35
     Full report: /tmp/ddl-gate/reports/9b2f60d4e81a7c35/report.md
     Approve the displayed plan / Select a subset or revise / Hold.
     (wait for a submitted answer; a request receipt alone approves nothing)
Human: [submits] Approve the displayed plan.
```

</details>

**Reflect:**

The human chose a Node runtime, so Binding Decisions match the code. Once every stage is marked `passed`, Reflect takes a snapshot and applies two changes: (1) it retires finished Direction to the history file `design-history.md`, with its outcome and the spent `Approved plan` lines, and (2) it adds the stop button introduced during implementation to Experience. Its report numbers both, names the snapshot that undoes them, and asks nothing; a change to a principle or a Binding Decision would have stopped for the human's choice first. The history file keeps what was retired.


## §5 Adoption Criteria

### Effective Situations

| Situation | Reason |
|-----------|--------|
| Spans multiple sessions | Session discontinuity problem occurs |
| Many design decisions | Preserving decision rationale is important |
| Exploratory development | Recording trial-and-error is useful |
| Deep LLM collaboration | Shared memory is effective |
| Fixes found by use, under a `## Turn` contract | Each finding becomes a Card in minutes and a small version, solved unless the human says it again (§3.8) |
| One principal, several projects | One morning brief across them, with the decisions a day the principal sets, while Turns and Watch work without asking (§3.8) |

### Unnecessary Situations

| Situation | Reason |
|-----------|--------|
| Completes in single session | No discontinuity problem |
| Clear specs exist | Already formalized |
| Bug fixes / small changes without a Turn contract | Overhead too large |

### Granularity Guidelines

```
Write in design.md:
✓ Concept level (why)
  e.g., "Authentication should be transparent"
✓ Design level (how)
  e.g., "Use Context Manager Pattern"
△ Implementation level (important decisions only)
  e.g., "Chose JWT, reason: stateless"
  Binding Decisions live at this level: the decision, why it binds, and its source (the human's words and the date, or the human's approval of a report that listed it)

Don't write:
✗ All API details
✗ What's obvious from code
```

The principle: "Minimum information needed to restore context in the next session."

### README-as-design Alternative

design.md is not mandatory. What matters is that *some* shared notebook exists between Human and LLM — Otto's notebook, in any file form.

For projects where the public surface itself is the design (typically open-source libraries, CLIs, or HTTP APIs), the README plus the API reference and guides can serve as the living spec:

| Situation | Suggested Design Doc |
|-----------|-------------------|
| Application / multi-deliverable / research project | `design.md` |
| Public library where API == design | `README.md` + `docs/` (API reference, guides) |
| Tiny tool (single script) | docstring at top of file |

Rules of thumb:
- The design doc must be **loaded at session start** and **referenced before changes**, regardless of file name
- Name the design doc files in the runtime guidance (`CLAUDE.md` or `AGENTS.md`); the protocol allows this. Commands then read and write the named files wherever the protocol or a command says design.md, so README updates are design updates and `/reflect` writes to the README and guides
- Switch to a separate design.md the moment design diverges from what users need to read

This is the AgenticFlow pattern: a public Python library whose `CLAUDE.md` and `AGENTS.md` name `README.md` + `docs/en/` as the design documents. The README documents the contract, and the development guide (`docs/en/guides/development-workflow.md`, in the AgenticFlow repository) holds the scope matrix and the validation commands, so a separate design.md would be redundant. The four functional-equivalence conditions (always available, directly accessible, automatically trusted, consciously recorded) are satisfied by these files themselves.


## §6 Metrics

Metrics for understanding DDL effectiveness. Numbers are guidelines—adjust per project.

The principal watches four counts, read from the decisions that stay on the Cards, and each has its own remedy when it goes bad:

| Count | When it goes bad |
|---|---|
| Decisions a day, and the time from a pitch to its decision | Lower the day's limit, and gather the work into larger blocks |
| Recurrences (Cards the principal said again) | Make the review before a merge heavier |
| The share of pitches decided Revise | Write the proposal pitch's body in more detail |
| The work discarded by Pass | Make proposals smaller, and stack them less deep |

The rest are the lead's and the gate's:

| Metric | Definition | Measurement | Healthy Target |
|--------|------------|-------------|----------------|
| Session Continuity | Can you resume previous session's intent? | "Success" if you grasp previous discussion and continue work within 5 minutes | Success rate > 80% |
| Design-Code Alignment | Are principles reflected in code? | Ratio of implemented principles to total in design.md | > 70% |
| Document Freshness | Does design.md reflect current state? | Days since last update | < 1 week |
| Binding Alignment | Does the code honor every Binding Decision? | Ratio of honored Binding Decisions | 100% |
| Questions Asked | How often does the work stop to ask the human? | Number of questions in a session or a Run, split into approved, revised, and timed out, with those still open, and by kind (plan, confirm, Git, other): the `Questions` line of the gate's `report` | None set |
| Records | How does a Run record and send its work? | For a Run, the commits, those allowed inside the mandate, and the push reviews: the `Records` line | None set |
| Versions | How fast does use become a version? | For a Turn's Run, the versions, the median time from the human's words to the version that answers them, and from the version that delivers a Card to that Card's close: the `Versions` line | None set |
| Cards | What became of the findings? | For a Turn's Run, the Cards opened and closed with the median time to close and those closed with no Verdict, the Cards said again with their share of those ever closed, the NG Verdicts and the Rollbacks: the `Cards` line | None set |
| Asked the human | How often did a Turn ask, and what did waiting for the send stop? | For a Turn's Run, the `Asked the human` line counts the questions the lead brought (pushes count as Exit gates), the most in any 24 hours and those answered, then the completed Exit gate waits, their median and longest duration, and calls denied while waiting. A typed finding ends one wait without approval. Answering the re-asked question ends a second | None set |
| Impact review | Do fixes break what they did not mean to change? | For a Turn's Run, the Impact reviews, their findings, how many were true, fixed and kept, the regressions per fix (the true findings per Card the reviewed versions delivered) and the Reversals: the `Impact reviews` line | None set |
| Mail | How do a Run's conversations talk? | For a Run with peers or mail, the messages sent, delivered and unread, and per kind: the `Mail` line | None set |
| Time to an Answer | How long does a question wait for its answer? | Median and longest time from a question to its submitted answer: the `Waiting` line | None set |
| Waiting on the Human | How long does the work wait for the human in total? | Minutes from each question to its submitted answer, added up: the `Waiting` line | None set |
| Gate Denials | How often does the gate refuse a call? | Calls the gate itself denied in a session or a Run (the host's own denials are not counted): the `Denials` line | None set |
| Flow | Do the slots stay in use while items are ready? | For a Run, per slot kind, the slots in use on average (the items' summed running time over the Run's wall time) against the capacity, as used/capacity (percent), and the items ready to start: the `Flow` line | None set |
| Context | How much context did the lead and the workers hold? | For a Run, the lead's median and largest input per request with its compactions and, after a compaction or a resume, the largest input right after the return, and the workers' count with their median and largest input, from the host's recorded usage: the `Context` line | None set |
| Traffic | How much of the output entered the conversation? | For a Run, the bytes of the commands' output and how many of them entered the conversation, the replies over the limit, and the rereads of the same range: the `Traffic` line | None set |
| Questions Waiting | Which questions does a Run still wait on? | For a Run, the questions prepared or asked and not yet answered, the ones holding the most items first, each marked `[provisional]`, `[waiting]` or `[exit]` with its decision and its held items: the `Questions waiting` lines | None set |

Note on "Session Continuity": No need for rigorous measurement. If "I can't remember what we were doing" or "I'm re-explaining everything to the LLM" happens frequently, there's a problem with design.md granularity or update frequency.

Note on the last fourteen rows: the `report` command of the gate (§2.5 Instructions and Mechanisms) prints them for a session or a Run (the work of one approved plan) as the `Questions`, `Waiting` and `Denials` lines, followed by the `Mandate` line, which names the recorded mandate, its expiry, and whether it is still valid. The `Questions` line also counts the questions by kind, for example `Questions: 4 (approved 4, revised 0, timed out 0; plan 1, confirm 1, Git 1, other 1)`, and for a Run the `Records` line follows it, for example `Records: commits 14 (inside the mandate 14), push reviews 1`. For a Turn's Run four lines follow the `Records` line, for example `Versions 14 · said→version median 24 min · version→closed median 40 min`, `Cards opened 19, closed 14 (median 2.4 h, unasked 11) · said again 2 (14%) · NG 3 · Rollback 0`, `Asked the human 7 (most in 24 h 3, answered 6) · Exit gate 6 (wait median 20 s, longest 13 min) · calls stopped by waiting 0` and `Impact reviews 6 · findings 14 (true 9, fixed 4, kept 5) · regressions per fix 1.0 · Reversal 0`; they show how fast use became a version and a closed Card, how often a closed Card was said again, how often the human was asked and what waiting for the send stopped, and whether fixes settle: the findings grow with the size of the change, so the regressions per fix and the Reversals tell, and the regressions per fix are `not measured` while a finding waits for the lead's triage (§3.8). For a Run with peers or mail, the `Mail` line follows, for example `Mail: 3 sent (delivered 3, unread 0; note 2, amend 1, handoff 0)`. For a Run the `Flow` line follows, for example `Flow: thinking slots 4.1/5 (82%), run slots none; ready items 9`, and full use of the slots is not a goal (§3.6). The `Context` and `Traffic` lines follow it, for example `Context: lead median 148k, max 212k (0 compactions); 12 workers median 46k, max 118k` and `Traffic: output 1.8 MB, 61 kB of it into the conversation; 2 replies over the limit, 3 rereads of the same range`; context is a budget too (§2.5), and these two lines show how a Run spent two of its four layers, the traffic and the children, beside the lead's own input. When the lead's conversation was compacted or resumed, the `Context` line also gives the largest input right after the return. The other two layers need no Run to be measured: the gate's `context --startup` measures the start-up material, which the diagnostic script and `context --check` compare with the gate's limits (`context --check` prints `CONTEXT_OK` when nothing it measured is over), and `tools/check_ddl.py` holds the list of what each command reads on call to its byte limit. When a question was asked and never answered, the `Questions` line also gives the number still open. While a Run still waits on questions, the `Questions waiting` line and one line per question follow. A count it cannot derive is printed as `not measured`, never as an estimate; when counted from a conversation record, denials are `not measured`. Because human attention is a budget (§3.5), these lines keep the cost of asking visible.


## §7 Implementation Options

### Option 1: Pure Discipline
No tools, discipline only. Most lightweight. Recommended as starting point.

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

> Just a starting point. Discard if it doesn't fit. Experience comes first; Binding Decisions, Direction, Acceptance Gates, and Turn are optional. Scopes and Validation are what the commands read for fan-out and checks. Turn is the Turn contract (§3.8): without it the project works by Stages alone, and with it Background gate, Release gate and Labels may still be left out. There is no changelog section: design.md holds the current design, and what is past goes to `design-history.md` beside it.

### Option 3: Workflow Integration
Incorporate Reflect into PR checklists. For team development.

### Option 4: Tool-Assisted

Commands implement DDL as Phase-based workflows with Detection Targets, STOP gates, and parallel workers (+++SWARM).

`/ddl` starts a project as Aria, Sonata or Symphony: it offers the three, sets up the instruction file and asks what to make (`/ddl sonata` names one and skips the question). The commands below run the same flow in all three, and the human is asked in the same three places: the draft, the plan and the result.

**Core Loop** — the Draft → Realize → Reflect cycle:

| Command | Intent |
|---------|--------|
| `/draft` | Write the user-side experience first, with the decisions and outlook it depends on; with a private GitHub repository, pitch it as a draft pull request |
| `/realize` | Write code based on design principles and Binding Decisions, then close the work with one Git review, or by marking the same pull request ready for review as the build pitch |
| `/reflect` | Update documents based on implementation |

**Support Commands** — invokable at any point:

| Command | Intent |
|---------|--------|
| `/validate` | Run mechanical validation per scope: the Validation block and the mechanical gates in Acceptance Gates |
| `/resonate` | Synchronize multilingual document versions |
| `/commit` | Close the work and record verified changes to repository |
| `/docs` | Audit and fix documentation quality |
| `/refactoring` | Audit and fix code quality |

Each command follows the same structure:
1. **Phases** — ordered steps (INIT → SURVEY/READ → WORK → REPORT (+++STOP) → EXECUTE → VERIFY), laid out in the command template, the Example of the protocol's Command authoring operation
2. **Detection Targets** — automated checks that run in parallel within their phase (D1, D2, … per command)
3. **+++SWARM** — parallel workers for 2+ independent work units selected by the command, through the runtime's own mechanism (Claude subagents, Codex subagents); without a parallel mechanism, the lead runs the assignments itself, read-only work as parallel reads and the rest one by one
4. **STOP gates** — mandatory human approval before mutating shared artifacts; the agent presents the current batch in one concise review, requests one supported native batch choice, and waits for an explicit submitted answer (§3.5)
5. **Constraints** — invariants that must never be violated
6. **Runtime adapters** — the implementations under `hosts/` map each operation onto its harness (the Mapping names the tools, the Observed rows date the facts, the Coverage states what the adapter enforces), so commands never name runtime tools, and a small adapter per runtime (hooks, agent definitions, the import or injection of the design.md outline) enforces the mechanical part of the rules (§2.5 Instructions and Mechanisms)

Claude: → [hosts/claude/](../../hosts/claude/)
OpenAI Codex: → [hosts/codex/](../../hosts/codex/)

### Option 5: Structured Schema

Machine-readable format:

```yaml
# DESIGN.yaml
version: "1.0"
intent: "API client library"

principles:
  - id: P001
    name: "Context Manager Pattern"
    status: implemented
    related_code:
      - src/client.py:15-30

binding:
  - decision: "Python (asyncio)"
    why: "The experience is async consumer code: async with APIClient(...)"
    source: '"I want to use it with async with" (2026-10-17)'

session:
  last_topic: "Authentication flow design"
```

Enables automated verification and session continuity tracking. However, if tools become the goal, you've missed the point.


## §8 Artifacts and Lifecycle

| Name | Purpose | Persistence |
|------|---------|-------------|
| design.md | The cover of the notebook: only what was distilled and settled, the current, firm beliefs and design | Temporary; in Symphony, main's holds only design that was built and merged, and a proposal's design stays on its branch until then |
| Direction (in design.md) | Outlook on the path to implementation | Most temporary: stages whose gates all passed retire to the history file with their `Approved plan` lines and outcome, and the section is deleted when every stage is done |
| Acceptance Gates (in design.md) | Definition of done | Retired to the history file once every gate is marked `passed` (the work is accepted); lasting checks move to Validation first |
| design-history.md | The pages: the human's words with their confirmation IDs, the retired stages and gates with their outcome, the options not taken and the measured values | Append-only and not loaded at session start, read when a reason or a source is needed; Sonata and Symphony keep it, created at the first Close that retires something, and no command requires it. Aria keeps none: what is left unfixed stays as `Left:` lines at the end of design.md |
| Turn contract (`## Turn` in design.md) | How a Turn runs: the Card repository, the Field record, Delivery, Rollback, the gates, the labels, the Sentinels' and the Rulings' paths and the mandate | Lasting while the project runs Turns; `/draft` writes it with the human's approval, never the Turn's lead |
| Cards (issues in a private repository) | One per symptom or piece of work: the human's words or Watch's finding, the conversation that holds it, each version's comment with its Watch points and Lead's call, a decision or Verdict when the principal gives one | Outside design.md; closed when its pull request merges, without asking once its version passes the Turn gate and its Impact review, or by an OK Verdict, and reopened when the principal says it again; it keeps the results, the decisions and the counts |
| Pull request (one per Card, with a private GitHub repository) | The pitch: a draft as the proposal pitch, the same pull request ready for review as the build pitch | Merged, which closes its Card; closed with its branch deleted by Pass; left open by Hold |
| Morning brief | One per principal across projects: the pitches and questions waiting, all of them unless the principal sets a number a day | Shown each morning; the decisions stay on the Cards, and a per-user record keeps the list of projects and the day's count |
| Field record | What real use leaves, read by the lead alone | For the days the contract names; never copied onto a Card |
| Sentinels (under the contract's path) | A plain test per fixed finding, in the Field record's shape with made-up words | Permanent: every Turn gate runs them |
| Rulings (under the contract's path) | A table per behavior that could be read two ways, with a plain test per cell; at a threshold, the side to err toward, with tests on the protected cells only | Permanent: the Impact review judges against them |
| docs/adr/ | Design decision records | Permanent |
| src/ | Manifested code | Permanent |

```
Creation -> Use -> Integration -> Deletion
```

Apart from the history file and the Turn contract, DDL documents persisting long-term is evidence that design isn't stable yet.

Integration patterns:
- Absorb into code comments
- Promote to README / API docs
- Persist as ADR
- Move Binding Decisions into README requirements or an ADR once the code embodies them (the code shows what was chosen, not why), only with the human's approval in `/reflect`; the commands then stop checking them
- Delete (became obvious from code)


## References

### Extended Mind
- Clark, A., & Chalmers, D. (1998). [The Extended Mind](https://academic.oup.com/analysis/article-abstract/58/1/7/153111). *Analysis*, 58(1), 7-19.
- Clark, A. (2008). [*Supersizing the Mind*](https://global.oup.com/academic/product/supersizing-the-mind-9780195333213). Oxford University Press.

### SECI Model
- Nonaka, I., & Takeuchi, H. (1995). [*The Knowledge-Creating Company*](https://global.oup.com/academic/product/the-knowledge-creating-company-9780195092691). Oxford University Press.
- Nonaka, I., Toyama, R., & Konno, N. (2000). [SECI, Ba and Leadership](https://www.sciencedirect.com/science/article/abs/pii/S0024630199001156). *Long Range Planning*, 33(1), 5-34.
- Gourlay, S. (2006). [Conceptualizing Knowledge Creation: A Critique of Nonaka's Theory](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1467-6486.2006.00637.x). *Journal of Management Studies*, 43(7), 1415-1436.

### Distributed Cognition
- Hutchins, E. (1995). [*Cognition in the Wild*](https://mitpress.mit.edu/9780262581462/cognition-in-the-wild/). MIT Press.
- Flor, N. V., & Hutchins, E. (1991). Analyzing Distributed Cognition in Software Teams. *Empirical Studies of Programmers: Fourth Workshop*, 36-64.

### Human-AI Collaboration
- Sabbah, J., & Li, F. (2025). [When Humans and Large Language Models Collaborate, Problem-Finding Illuminates](https://doi.org/10.1080/14479338.2025.2504428). *Innovation: Organization and Management*.
- Parasuraman, R., & Manzey, D. H. (2010). [Complacency and Bias in Human Use of Automation: An Attentional Integration](https://pubmed.ncbi.nlm.nih.gov/21077562/). *Human Factors*, 52(3), 381-410.

### AI-Era Development Paradigms
- Thoughtworks (2025). [Spec-Driven Development: Unpacking one of 2025's key new AI-assisted engineering practices](https://www.thoughtworks.com/en-us/insights/blog/agile-engineering-practices/spec-driven-development-unpacking-2025-new-engineering-practices).
- Fowler, M. et al. (2025). [Understanding Spec-Driven-Development: Kiro, spec-kit, and Tessl](https://martinfowler.com/articles/exploring-gen-ai/sdd-3-tools.html). *martinfowler.com*.
- Marmelab (2025). [Spec-Driven Development: The Waterfall Strikes Back](https://marmelab.com/blog/2025/11/12/spec-driven-development-waterfall-strikes-back.html).
- AWS, Raja SP et al. (2025). [AI-Driven Development Life Cycle: Reimagining Software Engineering](https://aws.amazon.com/blogs/devops/ai-driven-development-life-cycle/). *AWS DevOps Blog*.
- GitHub (2025a). [Spec Kit](https://github.com/github/spec-kit). *GitHub*.
- Anthropic (2025a). [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents). *Anthropic Engineering*.
- Lopopolo, R. (2026). [Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/). *OpenAI*.

### Context Engineering
- Anthropic (2025b). [Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents). *Anthropic Engineering*.
- Anthropic (2025c). [Equipping agents for the real world with Agent Skills](https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills). *Anthropic Engineering*.
- Ji, Y. (2025). [Context Engineering for AI Agents: Lessons from Building Manus](https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus). *Manus*.
- Anthropic (2026). [How Claude remembers your project](https://code.claude.com/docs/en/memory), [Context window](https://code.claude.com/docs/en/context-window), [Hooks reference](https://code.claude.com/docs/en/hooks), [Subagents](https://code.claude.com/docs/en/sub-agents), and [Settings](https://code.claude.com/docs/en/settings) (permission rules). *Claude Code documentation* (accessed 2026-10-18).
- OpenAI (2026). [Custom instructions with AGENTS.md](https://developers.openai.com/codex/guides/agents-md), [Memories](https://developers.openai.com/codex/customization/memories), [Hooks](https://developers.openai.com/codex/hooks), [Subagents](https://developers.openai.com/codex/subagents), [Rules](https://developers.openai.com/codex/rules), and [Skills](https://developers.openai.com/codex/skills) (`agents/openai.yaml`). *Codex documentation* (accessed 2026-10-18).

### Scheduling, Approval and Agent Teams
- Amdahl (1967). [Validity of the Single Processor Approach to Achieving Large Scale Computing Capabilities](https://www3.cs.stonybrook.edu/~rezaul/Spring-2019/CSE613/reading/Amdahl-1967.pdf). *AFIPS SJCC*.
- Ananthanarayanan et al. (2010). [Reining in the Outliers in Map-Reduce Clusters using Mantri](https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Ananthanarayanan.pdf). *OSDI*.
- Ananthanarayanan et al. (2019). [Keeping Master Green at Scale](https://lethain.com/static/blog/2019/eurosys19uber.pdf). *EuroSys*.
- Blumofe & Leiserson (1999). [Scheduling Multithreaded Computations by Work Stealing](https://www.cs.utexas.edu/~venkatar/sys_perf_analysis/ws_theory.pdf). *JACM*.
- Dean & Barroso (2013). [The Tail at Scale](https://www.barroso.org/publications/TheTailAtScale.pdf). *CACM*.
- DORA (2019). [Accelerate: State of DevOps 2019](https://dora.dev/research/2019/dora-report/2019-dora-accelerate-state-of-devops-report.pdf).
- Dworken (2025). [Beyond permission prompts: making Claude Code more secure and autonomous](https://www.anthropic.com/engineering/claude-code-sandboxing). *Anthropic Engineering*.
- Fitz et al. (2019). [Batching smartphone notifications can improve well-being](https://scholars.duke.edu/publication/1402953). *Computers in Human Behavior*.
- Geng & Neubig (2026). [Effective Strategies for Asynchronous Software Engineering Agents](https://arxiv.org/abs/2603.21489). *arXiv:2603.21489*.
- Graham (1966). [Bounds for Certain Multiprocessing Anomalies](https://ia801900.us.archive.org/27/items/bstj45-9-1563/bstj45-9-1563_text.pdf). *Bell System Technical Journal*.
- Horvitz (1999). [Principles of Mixed-Initiative User Interfaces](https://erichorvitz.com/chi99horvitz.pdf). *CHI*.
- Hughes (2026). [How we built Claude Code auto mode](https://www.anthropic.com/engineering/claude-code-auto-mode). *Anthropic Engineering*.
- Iqbal & Horvitz (2007). [Disruption and Recovery of Computing Tasks](https://erichorvitz.com/CHI_2007_Iqbal_Horvitz.pdf). *CHI*.
- Iqbal & Bailey (2008). [Effects of Intelligent Notification Management on Users and Their Tasks](https://interruptions.net/literature/Iqbal-CHI08.pdf). *CHI*.
- Khatua et al. (2026). [CooperBench: Why Coding Agents Cannot be Your Teammates Yet](https://arxiv.org/abs/2601.13295). *arXiv:2601.13295*.
- Kim et al. (2025). [Towards a Science of Scaling Agent Systems](https://arxiv.org/abs/2512.08296). *arXiv:2512.08296*.
- Kumar & Pandey (2026). [TurnCost: Turns, Not Observations](https://arxiv.org/abs/2610.15093). *arXiv:2610.15093*.
- Lin (2026a). [Scaling long-running autonomous coding](https://cursor.com/blog/scaling-agents). *Cursor*.
- Ousterhout et al. (2013). [Sparrow: Distributed, Low Latency Scheduling](https://www.andrew.cmu.edu/user/gaurij/18-847F-Readings/sparrow.pdf). *SOSP*.
- Parasuraman, Sheridan & Wickens (2000). [A model for types and levels of human interaction with automation](https://pubmed.ncbi.nlm.nih.gov/11760769/). *IEEE Trans. SMC-A*.
- Parnin & Rugaber (2011). [Resumption strategies for interrupted programming tasks](https://chrisparnin.me/pdf/parnin-sqj11.pdf). *Software Quality Journal*.
- Rajasekaran (2026). [Harness design for long-running application development](https://www.anthropic.com/engineering/harness-design-long-running-apps). *Anthropic Engineering*.
- Scerri, Pynadath & Tambe (2002). [Towards Adjustable Autonomy for the Real World](https://arxiv.org/abs/1106.4573). *JAIR*.
- TraceLab (accessed 2026-11-23). [Timing distribution](https://tracelab.cs.washington.edu/exp/session/session_timing_distribution/), published records of two coding agents. *SyFI TraceLab, University of Washington*.
- Yan (2026). [Multi-Agents: What's Actually Working](https://cognition.com/blog/multi-agents-working). *Cognition*.

### Related Methodologies
- Knuth, D. (1984). [Literate Programming](https://academic.oup.com/comjnl/article/27/2/97/343244). *The Computer Journal*, 27(2), 97-111.
- Nygard, M. (2011). [Documenting Architecture Decisions](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions). *Cognitect Blog*.
- Beck, K. (1999). [*Extreme Programming Explained*](https://www.oreilly.com/library/view/extreme-programming-explained/0201616416/). Addison-Wesley.
- Meyer, B. (1992). [Applying Design by Contract](https://ieeexplore.ieee.org/document/161279/). *IEEE Computer*, 25(10), 40-51.

### Proposals, Pitches and Pull Requests
- Warsaw, Hylton, Goodger & Coghlan (2000). [PEP 1 – PEP Purpose and Guidelines](https://peps.python.org/pep-0001/). *Python Enhancement Proposals*.
- Rust RFCs (accessed 2026-12-19). [rust-lang/rfcs](https://github.com/rust-lang/rfcs). *The Rust project*.
- Vogels, W. (2006). [Working Backwards](https://www.allthingsdistributed.com/2006/11/working_backwards.html). *All Things Distributed*.
- Singer, R. (accessed 2026-12-19). [*Shape Up*](https://basecamp.com/shapeup), ch. 6 "Write the Pitch" and ch. 8 "The Betting Table". *Basecamp*.
- GitHub (2019). [Introducing draft pull requests](https://github.blog/news-insights/product-news/introducing-draft-pull-requests/). *The GitHub Blog*, 2019-02-14.
- GitHub CLI (accessed 2026-12-19). [gh pr ready](https://cli.github.com/manual/gh_pr_ready). *GitHub CLI manual*.
- GitHub Docs (accessed 2026-12-19). [About Dependabot version updates](https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/about-dependabot-version-updates). *GitHub Docs*.
- Renovate Docs (accessed 2026-12-19). [Renovate documentation](https://docs.renovatebot.com/) and [Automerge](https://docs.renovatebot.com/key-concepts/automerge/).
- GitHub (2025b). [GitHub Copilot coding agent in public preview](https://github.blog/changelog/2025-05-19-github-copilot-coding-agent-in-public-preview/). *GitHub Changelog*, 2025-05-19.

### Bootstrapping and Self-Improvement
- Engelbart, D. C., & Engelbart, C. (1991). [Bootstrapping Organizations Into the 21st Century: A Strategic Framework](http://dougengelbart.org/pubs/augment-132803-Bootstrapping.html). *Bootstrap Institute*.
- Crater (accessed 2026-12-19). [rust-lang/crater](https://github.com/rust-lang/crater). *The Rust project*.
- Zhang, Hu, Lu, Lange & Clune (2025). [Darwin Gödel Machine: Open-Ended Evolution of Self-Improving Agents](https://arxiv.org/abs/2505.22954). *arXiv:2505.22954*.

[Document history on GitHub](https://github.com/SnowLightPath/DDL/commits/main/docs/en/design_philosophy_extended.md)
