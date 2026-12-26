# Claude: parallel work

## Read when

Read before step 3 (Spawn) of the Parallel work operation; it maps the operands and completion onto the `Agent` tool and the adapter's roles.

## Mapping

| Concern | Implementation |
|---|---|
| Team primitive | `TeamCreate` / `TeamDelete` where provided, else one implicit team; with a team, spawn with `team_name` and queue work in `TaskCreate` / `TaskList` (`batch: none`). |
| `type: Explore` | `Agent`, `subagent_type: explorer` when `.claude/agents/explorer.md` is installed (`tools`: Read, Grep, Glob, Bash, WebFetch, WebSearch; `omitClaudeMd: true`), else the built-in `Explore`. |
| `type: general-purpose` | `Agent`, `subagent_type: worker` when `.claude/agents/worker.md` is installed (`tools`: those and Edit, Write, NotebookEdit; `omitClaudeMd: true`), else the built-in `general-purpose`. |
| `model` | The definition has `model`, `effort`, `autoCompactWindow`; the `Agent` call's `model` stands above: name one only for that or a built-in worker. The runner (`--host claude`) starts an item as its kind's role (`verify`: none, the host's model); `--model` overrides. After a failed check, redo the work an effort step up: the call's `effort`; the runner does it itself. `turn review` takes one too. |
| `spawn` | One `Agent` call per worker; the label goes in `name` only for writers or workers to continue with `SendMessage`, since a named spawn is a teammate with write tools even under `subagent_type: Explore`. |
| Background | `run_in_background` where the tool accepts it; a `fork` worker inherits the lead's conversation, others start fresh; definitions added mid-session load only after a reload. |
| Completion | The background notification, on which the lead refills (step 4). A worker's prompt carries no mail call, which the gate refuses a child agent (Observed): its handoff is its whole report. |
| Nesting | `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` in the settings `env`, and neither role lists `Agent`. |
| Concurrency | No cap met (Observed); hold at `max`. |
| Fallback | No `Agent` tool: Exceptions, `no primitive`. |
| Verifier | In a Run, write prompt files only for the ready `verify` items and run the gate's `runner <N-id> --host codex` as their own pass (Flow): each prompt states the read-only contract (the runner's sandbox allows writes), the one question, the Rulings and both triage answers. Without a Run or Codex, an unnamed `explorer` worker on another Claude model. |

## Observed

| Fact | Version | Date |
|---|---|---|
| A named spawn with `subagent_type: Explore` ran as a teammate with write tools; an unnamed `Explore` worker could not edit but had Bash; a `general-purpose` worker had `Agent` itself | Claude Code (version not recorded) | 2026-10-17 |
| 38 workers in one session, at most 7 at once, no cap error; notices came as queued commands, during a question only after its answer; a pending STOP denied their writing calls | Claude Code 2.1.330 | 2026-11-24 |
| A subagent's PreToolUse payload carried the parent's `transcript_path` and `session_id`, plus `agent_id` and `agent_type`; no key named a child's own record | Claude Code 2.1.332 | 2026-11-29 |
| Neither role received `CLAUDE.md` or design.md; both saw the depth variable | Claude Code 2.1.302 | 2026-10-18 |
| Spawned unnamed, `explorer` listed Read, Bash, WebFetch, WebSearch, `worker` also Edit, Write, NotebookEdit; neither listed Grep or Glob or a tool for agents or tasks; an allowlist cut the first request from 24,654 to 8,800 tokens; the user `CLAUDE.md` stayed unless omitted | Claude Code 2.1.332 | 2026-11-29 |
| A definition's `model`, `effort` and `autoCompactWindow` held in a child, above the user's; `claude -p --agent <role>` took only model and tools (`CLAUDE_CODE_EFFORT_LEVEL`, `CLAUDE_CODE_AUTO_COMPACT_WINDOW` set the rest) and every instruction file, until `--settings` `claudeMdExcludes` (first input 3,456 tokens, not 37,159); hooks saw the launcher's environment | Claude Code 2.1.358, Sonnet 5.6 | 2026-12-25 |
| The gate refused workers a Run's mail call, with and without `--as` | Claude Code 2.1.352 | 2026-12-21 |

## Coverage

- Enforced: the definitions' settings and the depth setting above, once installed and loaded.
- Neither role has a connector tool (Observed): the lead does an item that needs one.
- Unmeasured: a host cap, resuming a worker with `SendMessage`, the workflow tool, a named spawn of an adapter role under its `tools` list.
- Bash stays in both roles and the built-in workers: read-only shell use is an instruction.
- No gate checks the `model` an `Agent` call names.
