# Codex: parallel work

## Read when

Read before step 3 (Spawn) of the Parallel work operation; it maps the operands onto Codex subagents, the runner and agent files.

## Mapping

| Concern | Implementation |
|---|---|
| Team primitive | None; one implicit team, and the lead holds the `batch: none` overflow queue (no task list). |
| `type: Explore` | `agent_type: explorer` when `.codex/agents/explorer.toml` (`name`, `description`, `developer_instructions`; no key narrows the role) is installed as a regular file (the user-level install copies it under `$HOME/.codex/agents/` behind one marker comment line: Codex does not follow a symlinked role file); else, or refused at spawn (`agent type is currently not available`), an available `default` agent with the read-only contract in its prompt, and the report says so. |
| `type: general-purpose` | `agent_type: worker` when `.codex/agents/worker.toml` is installed likewise; else, or refused likewise, an available `default` agent with the writer contract in its prompt, and the report says so. |
| `model` | The role table sets no Codex model or effort: the user's hold unless a spawn or the runner's `--model` names one. The role files carry a light start (no skills list, memories, apps, plugins); the runner passes it and the table's limits as `-c`. `--host claude`: the kind's role; `verify` none: `--model` or the host's. |
| `spawn` | One spawn per worker with the label as `task_name` and `fork_turns = "none"`; no `$<command>` in a worker's prompt: Codex loads it. |
| Background | Separate threads (`agents.enabled`, on by default) inheriting the session's sandbox and approvals. |
| Completion | In a Run, the gate's `runner` refills (Flow); else the agent result, awaited with `wait_agent`, not polled. The lead blocks in that wait (Turn). |
| Nesting | No mechanism; the roles' `developer_instructions` repeat the no-workers rule. |
| Concurrency | `[agents] max_concurrent_threads_per_session = 5` in `.codex/config.toml` matches `max: 5` (at home by the gate's `setup threads`; doctor says if missing); respect a smaller host limit. |
| Fallback | No subagents: parallel shell reads for read-only work (Exceptions). |
| Verifier | In a Run, write prompt files only for the ready `verify` items and run the gate's `runner <N-id> --host claude` as its own pass (Flow), each prompt stating the read-only contract (a Claude worker can write and starts with this prompt alone), the one question, the Rulings, both triage answers. Outside a Run or Claude, an `explorer` agent on a model other than the writer's where the spawn can name one; the report says which model verified. |

## Observed

| Fact | Version | Date |
|---|---|---|
| `fork_turns` was accepted on spawn; `"none"` started the subagent without the lead's conversation | codex-cli 0.160.1 | 2026-10-17 |
| `codex exec --json`: three at once had no rate error, one racing at start on the shared `~/.codex`; past `timeout 60` (no `turn.completed`) a child lived on in its own process group; DDL's hooks ran without a rollout (`--ephemeral`) | codex-cli 0.171.0 | 2026-11-24 |
| A symlinked `explorer` role failed with `ELOOP`; two default workers then ran | Codex 0.166.0 | 2026-11-02 |
| A spawned child's call fired PreToolUse, PostToolUse and, where it prompted, PermissionRequest, with the parent's `session_id` plus `agent_id` and `agent_type`; its `transcript_path` named the child's own record, a fork of the parent's up to the spawn; SessionStart, UserPromptSubmit and Stop fired only for the parent | codex-cli 0.171.0 | 2026-11-29 |
| `spawn_agent` as `explorer` (18 times) and `worker` (4 times) was refused with `agent type is currently not available` while the roles were listed and `default` succeeded, the role files being symlinks (openai/codex#40131, since 0.149.0) | Codex Desktop 0.171.0-alpha.13.2, 0.173.0-alpha.4.1 | 2026-12-05 |
| A role file's light start reached a child of that role (13,906 input tokens at first, not 28,007), not `codex exec`, whose `-c` cut 21,953 to 14,051; its hooks saw the launcher's environment | codex-cli 0.180.0, gpt-6-luna | 2026-12-25 |

## Coverage

- The adapter supplies the two role files and the concurrency cap; an agent file lightens a subagent's start (Observed) but cannot remove an editing tool, narrow the sandbox or block nesting.
- The gate decides a child's call (a payload with `agent_id`) against the parent's pending decision, found through the payload's `session_id`, not through the child's record alone (Observed).
- Unmeasured: a host thread cap; resuming a worker; a worker reaching its size limit.
- Unverified: a spawn of the copied role files; a symlinked one is refused or fails to load (Observed): confirm the `agent_type` used.
- No gate checks the model a spawn names.
