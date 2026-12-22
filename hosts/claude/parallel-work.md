# Claude: parallel work

## Read when

Read before step 3 (Spawn) of the Parallel work operation; it maps the operands and completion onto the `Agent` tool and the adapter's roles.

## Mapping

| Concern | Implementation |
|---|---|
| Team primitive | `TeamCreate` / `TeamDelete` where provided, else one implicit team; with a team, spawn with `team_name` and queue work in `TaskCreate` / `TaskList` (`batch: none`). |
| `type: Explore` | `Agent`, `subagent_type: explorer` when `.claude/agents/explorer.md` is installed (`tools`: Read, Grep, Glob, Bash, WebFetch, WebSearch; `omitClaudeMd: true`), else the built-in `Explore`. |
| `type: general-purpose` | `Agent`, `subagent_type: worker` when `.claude/agents/worker.md` is installed (`tools`: those and Edit, Write, NotebookEdit; `omitClaudeMd: true`), else the built-in `general-purpose`. |
| `model` | The `Agent` call's `model` (`haiku`, `sonnet`, `opus`), always named: neither role sets one; a runner pass or `turn review` takes one `--model` (`--host claude` for Claude workers). |
| `spawn` | One `Agent` call per worker; the label goes in `name` only for writers or workers to continue with `SendMessage`, since a named spawn is a teammate with write tools even under `subagent_type: Explore`. |
| Background | `run_in_background` where the tool accepts it; a `fork` worker inherits the lead's conversation, others start fresh; definitions added mid-session load only after a reload. |
| Completion | The background completion notification, on which the lead refills (step 4); `SendMessage` only when needed. A worker's prompt carries no mail call: its calls reach the gate as the lead's, whose mail a child agent may not send, so its handoff is its whole report (Observed). |
| Nesting | `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` in the settings `env`, and neither role lists `Agent`. |
| Concurrency | No cap observed (Observed); hold at `max`. |
| Fallback | No `Agent` tool: Exceptions, `no primitive`. |
| Verifier | In a Run, write prompt files only for the ready `verify` items and run the gate's `runner <N-id> --host codex` as their own pass (Flow): each prompt states the read-only contract (the runner's sandbox allows writes), the one question, the Rulings and both triage answers. Without a Run or Codex, an unnamed `explorer` worker on another Claude model. |

## Observed

| Fact | Version | Date |
|---|---|---|
| A named spawn with `subagent_type: Explore` ran as a teammate with write tools; an unnamed `Explore` worker could not edit but had Bash; a `general-purpose` worker had `Agent` itself | Claude Code (version not recorded) | 2026-10-17 |
| 38 workers in one session, at most 7 at once, no cap error; notices came as queued commands (tokens, tool uses, duration), those of a human wait after the answer; a pending STOP denied the workers' writing calls | Claude Code 2.1.330 | 2026-11-24 |
| A subagent's PreToolUse payload carried the parent's `transcript_path` and `session_id`, plus `agent_id` and `agent_type`; no key named a child's own record | Claude Code 2.1.332 | 2026-11-29 |
| In a fresh session neither role received `CLAUDE.md` or design.md; both saw the depth variable | Claude Code 2.1.302 | 2026-10-18 |
| Unnamed spawns of the roles from a project's `.claude/agents/` (`claude -p`): `worker` listed Read, Bash, WebFetch, WebSearch, Edit, Write, NotebookEdit and wrote a file, `explorer` listed Read, Bash, WebFetch, WebSearch and had no Write; neither listed Grep or Glob (not tools in this build) or a tool to start or message an agent or to create or update a task; an allowlist cut a subagent's first request from 24,654 to 8,800 input tokens, with no skills listing, deferred tool list or connector; the user `CLAUDE.md` stayed unless the definition omitted it | Claude Code 2.1.332 | 2026-11-29 |
| Workers given a Run's mail call were refused by the gate, with and without `--as`, and wrote the report in `Notes` | Claude Code 2.1.352 | 2026-12-21 |

## Coverage

- Enforced: the `tools`, `omitClaudeMd` and depth settings above, once `.claude/agents/` and the settings `env` are installed and loaded.
- Neither role has a connector tool (Observed): the lead does an item that needs one.
- Unmeasured: a host cap, resuming a worker with `SendMessage`, the workflow tool, a named spawn of an adapter role under its `tools` list.
- Bash stays in both roles, so read-only shell use is an instruction, and a built-in `Explore` or `general-purpose` worker has no mechanical read-only guarantee.
- No gate checks a worker's model; naming it is an instruction.
