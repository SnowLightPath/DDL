# Codex: parallel work

## Read when

Read before step 3 (Spawn) of the Parallel work operation; it maps `type`, `spawn`, background and completion onto Codex subagents (`agent_type`, `task_name`, `fork_turns`) and the adapter's agent files.

## Mapping

| Concern | Implementation |
|---|---|
| Team primitive | None; the session's subagents form one implicit team, and without a task list the lead holds the `batch: none` overflow queue. |
| `type: Explore` | `agent_type: explorer` when `.codex/agents/explorer.toml` (`name`, `description`, `developer_instructions`; no key narrows the role) is installed as a regular file (the user-level install copies it under `$HOME/.codex/agents/` behind one marker comment line: Codex does not follow a symlinked role file); else, or refused at spawn (`agent type is currently not available`), an available `default` agent with the read-only contract in its prompt, and the report says so. |
| `type: general-purpose` | `agent_type: worker` when `.codex/agents/worker.toml` is installed likewise; else, or refused likewise, an available `default` agent with the writer contract in its prompt, and the report says so. |
| `spawn` | One spawn per worker with the label as `task_name` and `fork_turns = "none"`. |
| Background | Separate threads (`agents.enabled`, on by default) inheriting the session's sandbox and approval settings; a subagent may spawn agents of its own. |
| Completion | In a Run, the gate's `runner` refills (Flow); otherwise the agent result, waited for with `wait_agent`, not by polling. The lead blocks in that wait and talks with no one (Turn). |
| Nesting | No mechanism; the roles' `developer_instructions` repeat the no-workers rule. |
| Concurrency | `[agents] max_concurrent_threads_per_session = 5` in `.codex/config.toml` matches `max: 5` (by hand in `~/.codex/config.toml`; doctor reports it missing); respect a smaller host limit. |
| Fallback | No subagents: parallel shell reads for read-only work (Exceptions). |
| Verifier | In a Run, write prompt files only for the ready `verify` items (an item without one is skipped) and run the gate's `runner <N-id> --host claude` as a pass of its own (Flow), a Claude worker per prompt: each states the read-only contract, since the runner does not make a Claude worker read-only. Without a Run or without Claude, an `explorer` agent, on another model where the spawn call can name one; the report says which model verified. |

## Observed

| Fact | Version | Date |
|---|---|---|
| `fork_turns` was accepted on spawn; `"none"` started the subagent without the lead's conversation | codex-cli 0.160.1 | 2026-10-17 |
| `codex exec --json`: a small task took 10.9 s; three at once had no rate error, one racing at start on the shared `~/.codex`; past `timeout 60` (no `turn.completed`) a child lived on in its own process group; DDL's hooks ran without a rollout (`--ephemeral`) | codex-cli 0.171.0 | 2026-11-24 |
| A persistent run confirmed two default workers' exit 0 after the custom `explorer` symlink failed with `ELOOP`; ephemeral JSON output did not establish the child results | Codex 0.166.0 | 2026-11-02 |
| A spawned child forked the parent's context by default; `[skills] include_instructions = false` in a role file removed nothing | codex-cli 0.171.0 | 2026-11-29 |
| A spawned child's call fired PreToolUse, PostToolUse and, where it prompted, PermissionRequest, with the parent's `session_id` plus `agent_id` and `agent_type`; its `transcript_path` named the child's own record, a fork of the parent's up to the spawn, without what the parent recorded later; SessionStart, UserPromptSubmit and Stop fired only for the parent | codex-cli 0.171.0 | 2026-11-29 |
| `spawn_agent` with `agent_type` `explorer` (18 times) and `worker` (4 times) was refused with `agent type is currently not available` while the roles were listed and `default` succeeded, the role files being symlinks; the public issue openai/codex#40131 gives the cause since 0.149.0 | Codex Desktop 0.171.0-alpha.13.2, 0.173.0-alpha.4.1 | 2026-12-05 |

## Coverage

- The adapter supplies the two roles as agent files and the concurrency cap; the agent files enforce nothing inside a subagent, as an agent file cannot remove a tool, narrow the sandbox or block nesting.
- The gate decides a child's call (a payload with `agent_id`) against the parent's pending decision, found through the payload's `session_id`, not through the child's record alone (Observed).
- Unmeasured: a host thread cap, resuming a worker.
- Unverified: a spawn of the copied role files. A symlinked one is refused at spawn or fails to load (Observed), so confirm the `agent_type` actually used.
- Which model verified is not checked by the gate; the rule is an instruction.
