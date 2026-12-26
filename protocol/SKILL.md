---
name: ddl-protocol
user-invocable: false
description: "Use when executing or authoring a command of the Design-Doc Loop (DDL): its phases, DETECT, STOP and SWARM directives, and the design in design.md."
---

# DDL protocol

Design-Doc Loop: a way for people and AI to shape a better experience together.
The principal is the person who says what experience they want, says what they
notice in use, and decides. Agents propose and do not choose.

## Start

1. Links resolve relative to the selected protocol file (Phase 0 selects it).
2. A missing, unreadable or version-uncertain protocol file stops the
   affected operation: say what is unconfirmed, never fill it from another
   installation.
3. Read the host's start implementation, [{Host}](../hosts#start)
   (installed, the entry's Host section); another host uses its
   documented capabilities. Never invent a tool.
4. Only implementations and the adapter name tools.

## Instruction set

Commands are programs: the processor (the LLM) runs each `+++` directive by the
operation defined here.

| Directive | Syntax | Count | Placement | Rule |
|---|---|---|---|---|
| `# header` | `# command-name` and a one-line intent | 1 | command file | Names the command and its purpose. |
| `## Usage` | `## Usage` and a dash list of invocations | 1+ | command file | One item per form, with its behavior. |
| `### Phase` | `### Phase N: NAME` | 3+ | command file | N from 0, ascending by one. Phase 0 reads only what is not in context, in its shared lines' order; roles and template: Command authoring. |
| `+++DETECT` | `+++DETECT:` then indented `D1: name — trigger` lines | 1+ | phase body; `G<n>` in the guidance file binds every command | D from 1, unique and ascending per command; check a phase's targets in parallel. |
| `+++STOP` | `+++STOP: always` / `+++STOP: on D<n>` | 1+ | phase body | `always` is required at REPORT; `on D<n>` halts when that detection fires. A STOP is an executable halt: run Approval, never auto-proceed; the phase after `always` opens with the `**Pre-condition.**` line (Command authoring Formats). |
| `+++SWARM` | `+++SWARM: <condition>` then a fenced operand block (Parallel work Syntax) | 0+ | phase body | Fan `each` out to workers, one per unit or batch. |
| `+++NEVER` | `+++NEVER: <prohibition in the imperative>` | 1+ | command `## Constraints`; global in the guidance file | Binds this command, or every command from the guidance file; refuse the action in every phase. |
| `+++Report` | `+++Report:` then labeled lines (labels: Approval Formats) | 0+ | body of a phase with `+++STOP: always` (REPORT, or a REVIEW filling its role: Command authoring Operands) | The command says what the principal reviews; Approval says how to present and ask. |
| `+++DDL_PHASE` | `+++DDL_PHASE: <PhaseName>` | 0+ | output | On the first line of a mutating phase, paired with its heading; required or not: Host. |
| `+++DDL_REPORT` | `+++DDL_REPORT` alone on a line, then the report | 0+ | output | Before the decision report at every STOP, once prepared (Approval). |

Markdown headings mark document structure, never instructions.

## Pending STOP

- While a decision STOP is pending, call no tool that mutates the work (an MCP
  or connector tool that creates, updates, sends, publishes or deletes included)
  and start or continue no worker; phase momentum ("I already presented the
  plan, I might as well execute") never overrides this.
- The exceptions are the report's preparation and its prepared question; neither
  grants work permission. Before the question, or after an actual request for
  clarification, read-only tools may clarify the report, never begin the next phase.
- While every pending question has `holds` or is a queued Exit gate (Turn),
  mandated edits, tests and checks naming their paths outside held files go on,
  in a Turn also commits, Card calls, Delivery and workers' calls; exits wait;
  with `holds`, other Cards' work goes on (Approval).

## Reading map

| Operation | Read before | Implementation |
|---|---|---|
| [Approval](approval.md) | A decision report or a human gate at a STOP | [{Host}](../hosts#approval) |
| [Parallel work](parallel-work.md) | A `+++SWARM` selecting two or more units | [{Host}](../hosts#parallel-work) |
| [Notebook](notebook.md) | Writing notebook sections, decisions, plans, gates, marks; section rules a command names | [{Host}](../hosts#start) (at Start) |
| [Close](close.md) | The Close stage or scan | Git review's: [{Host}](../hosts#git-review) |
| [Git review](git-review.md) | An ordinary commit or push in any command, a Field note | [{Host}](../hosts#git-review) |
| [Run](run.md) | A plan's mandate; the Run it starts and reports | [{Host}](../hosts#run) |
| [Flow](flow.md) | A runner, a resource (`measure`, `remote`, `service`), mail or a `restore` | [{Host}](../hosts#flow) |
| [Turn](turn.md) | `/turn`, `/watch`, a finding, Verdict or release in a `## Turn` notebook; a Rolling close; the morning brief | [{Host}](../hosts#turn) |
| [Command authoring](command-authoring.md) | Creating or changing a command | [{Host}](../hosts#start) (at Start) |

Read the operation before the action unless in context. Search sources first,
then read only the ranges needed, in the original; make a repeated procedure
a program with arguments. No hit or a stale index proves no absence: read the
original or state the doubt. Reread after an edit.

**Saved output:** Run the notebook's Validation and mechanical gates through
the gate's `validate` (Host) and every other check, test and build but a quick
check of one's own edit (`git diff --check`) through its `keep`: the ledger
keeps the whole output and its hash; the conversation gets the exit status,
the counts, every failure and warning, the omission and the path, never only a
success tail or first lines. Saved output may hold secrets and stays
untracked: never copy it into a shared record or mail. Bound other long output
at its source (a count, a search, a range), saying what was omitted and where
the whole is.

**Snapshot:** The gate's `snapshot` (Host), a commit of the work tree at
`refs/ddl/snapshots/<run id | adhoc>/<UTC stamp>-<item | snap>`; it moves no
branch, index or file; `--git-dir` and `--work-tree` inside the root.

**Clock:** The gate gives the time in the principal's clock in a line at each
boundary (start, prompt, wake, hourly when unattended). Now and elapsed time
come only from it, `clock` (Host; a record's stamp too) or records, never
estimated; no line, run `clock` before a time word. A day turns at the principal's
morning time (`clock --morning`). Where read later, write dates and times, not
"tomorrow".

**Reader's words:** The notebook (its reasons, technologies, labels) and an
agent's instructions are context for deciding, never a reader's text. What a
reader sees (screen, message, document, code comment, test name, commit
message, report) comes from the Experience's outputs and the reader's state,
in their words; a technology they must use, choose or meet is content. A
Card's or pull request's title says what people will see or do, no state. A
notebook label may follow the words it stands for, never replace them, and
stays out of commit subjects and all published text.

## Interruption

- After compaction or restart, or a typed `/draft #<n>` or `/realize #<n>` in a
  cleared or new conversation, go on from the gate's handover (the Card's state
  from the ledger and Git; none: read them), the outline, passed marks and the
  files, never from memory or an earlier conversation's record. Read again only
  what the work needs and the context lacks; rebuild a pending report not
  present verbatim before presenting it. The first reply to such a command says
  the next step in a line, a failed handover and what is needed but missing.
- What is needed across a cut (a pull request's text, a prepared question, a
  page's place) lives on the Card, in the pull request or the work tree, never
  only in a temporary folder. Before stopping to wait, the lead writes on the
  Card why, the next step and where its work is.
- A rule no adapter enforces stays an instruction; claim no broader coverage.
