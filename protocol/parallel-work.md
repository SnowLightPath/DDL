# Parallel work

## Read when

Read when a `+++SWARM` condition holds for 2+ units, before assigning work.

## Syntax

````
+++SWARM: 2+ scopes in design.md

```
  team: command-phase
  spawn: role-{scope}
  type: Explore
  max: 5
  batch: auto
  each: |
    Task per worker; {scope} resolves at runtime.
  collect: lead synthesizes the results
```
````

## Operands

| Operand | Position | Required | Default | Meaning |
|---|---|---|---|---|
| `condition` | after `+++SWARM:` | yes | none | Predicate over design.md's scopes or the units the command names; a scope or path argument selects which count |
| `team` | block | yes | none | Fan-out name, `command-phase` (Formats): the host's team where it has one, else the worker set's label |
| `spawn` | block | yes | none | Worker label, `role-{scope}` (Formats), naming the worker in reports; the implementation says when it is also its name |
| `type` | block | no | `general-purpose` | `Explore` is read-only: no edits, no workers, and only the caches and build output of the commands its task names, inside its scope, plus the output the gate saves; `general-purpose` may write |
| `model` | block | no | the role's | A model name, `verify` (the other host's) or `away` (Away Cards: a cheaper one), only to stand above the role, whose settings the gate's role table holds |
| `max` | block | no | 5 | Maximum concurrent workers |
| `batch` | block | no | `auto` | When the units exceed `max`: `auto` batches them, `none` queues the overflow (step 2) |
| `each` | block | yes | none | Prompt template per worker, `{scope}` or `{scopes}` (Formats) resolved at runtime (step 3) |
| `collect` | block | no | synthesize | How the lead integrates the results (synthesize: present in the next phase) |

## Operation

Execute the steps in order; the implementation names each step's tool; when a listed tool is missing, use the next option in the same cell or run sequentially.

1. **Create team:** `{team}` where the host has a team primitive; else record the unit assignment locally.
2. **Scale:** Count the units that match the condition:
   ```
   0           skip the SWARM
   1           inline in the lead
   ≤ max       one worker per unit
   > max, auto at most `max` batches by proximity or dependency, about ceil(count / max) units each
   > max, none the first `max` units start; the rest queue
   ```
   Units whose changes depend on each other go in one assignment; name the merged units and the dependency in the report. In a Run, a unit is an item of 10–30 minutes with its verification. Writers never exceed the file-disjoint ready units, 2–4 per lead; spare slots verify and explore. Add a worker a minute up to `max`; halve on a rate-limit error.
3. **Spawn:** Per assignment, start one worker of the `type` role with the host's parallel primitive, labeled `{spawn}` resolved, in the background where the host allows. The prompt is the assignment (`each` resolved) plus what a worker without the lead's conversation cannot see: the unit's paths from design.md, the Experience sentences it serves, word for word, the principles that apply, its Binding Decisions, the Direction stage, the approved scope (the rows an apply or fix phase applies, verbatim; in `/realize`, the approved plan) and the acceptance conditions with its check IDs. It names the files and design.md sections the worker reads (no reload of the guidance file or design.md in full) and states the contract: the worker starts no workers of its own, works read-only for `Explore` and ends with the handoff to the lead; the prompt gives the handoff's lines (Formats), the `validate` and `keep` calls (the entry's Host) and, in a Run, the mail call (Flow) for a longer report, unless the role definition carries them. A verifier gets only the diff, the Experience sentences it serves, the acceptance conditions and the design.md sections that give them their meaning; it works adversarially (inverted rules, boundaries, random walks) and on another model where the host can start one (Implementation), also answering what the diff could break that it did not mean to change, against Rulings, Sentinels (Turn) and the notebook, never the previous version alone, each finding marked ordinary use and data loss, yes or no; executable checks decide, a model only advises. A worker's foreground commands end within 2 minutes.
   - A named `model` is chosen from both hosts' by the usage per Card and whether the rules held; the report says which model did what.
4. **Monitor:** Wait for the host's completion signal; do not poll. As each worker finishes, start the next ready assignment, longest verification first (for Flow's runner, first in the Run's items), never waiting for a wave. Once a worker reports a STOP condition, start no queued assignment: collect the running workers, then step 5. In a Turn, a Choose Card's STOP holds that Card alone (Turn).
   - In a fan-out, keep the lead's context small: workers read, the lead takes in only handoffs and reads the protocol once (after a compaction: the entry's Interruption). Each assignment (an item, a Card, a batch) and the work after a wait past the prompt cache (a review, a long test) gets a new worker.
5. **Collect:** Integrate the handoffs as `collect` instructs. A worker that failed, returned nothing or was never launched is not done; never infer success from an attempted spawn or wait. A worker never ends the principal's turn or approves anything: one that meets a STOP condition stops and reports it, and the lead executes that STOP after collecting ([Approval](approval.md)).
6. **Shutdown:** Release what step 1 created (team, workers).

## Formats

- `{scope}`: in `spawn` and `each`, the unit's name at runtime.
- `{scopes}`: in a batch's `each` (step 2), its unit names, comma-separated.
- `team`: `command-phase`, command and phase names joined by a hyphen (`realize-implement`).
- `spawn`: `role-{scope}`, a role word and the unit (`reader-{scope}`).

The handoff is a worker's whole final message: one `Needs` line per finding or request (a command's `each` may say what a line holds), `Files` may be `none`. A longer report stays in the ledger: the runner saves its worker's final message; another worker of a Run mails its own text, never saved output, to the lead (kind `handoff`, as the name its prompt gives) and names the mail ID in `Notes`.

```
Handoff: <item or scope>
Files: <path> (+n −m) …
Checks: <command> → exit <n>, <saved path or result line>
Needs: <what another item or the lead must do | none>
Stopped: <the Experience sentence, principle or Binding Decision in the way | none>
Notes: at most 10 lines
```

## Example

The READ fan-out of `/realize`, resolved:

```
+++SWARM: 2+ scopes in design.md → api, web, docs
  team: realize-read
  spawn: reader-api, reader-web, reader-docs
  type: Explore
  each: Read api (web, docs) for what this phase needs.
  collect: the lead merges the findings before the plan STOP
```

## Exceptions

| Situation | Behavior |
|---|---|
| `0 units`; `1 unit` or a false condition; 2+ `up to max`; over `max` with `batch: auto` or `batch: none` | Step 2 decides each case |
| `dependent` units | One assignment (step 2); never give conflicting edits to different workers |
| A worker meets a `STOP` | Steps 4 and 5 |
| A worker `failed` or returned nothing | Not done (step 5); when no worker can run it, do it in the lead under the same scope and report the host limitation, or report it as not run |
| `no primitive` | The lead runs the assignments under the same contract, sequentially or with the implementation's parallel reads |

## Implementation

The host's implementation, [{Host}](../hosts#parallel-work), is folded in below once installed. `each` and `collect` state the work; this operation authorizes nothing beyond an approved scope.
