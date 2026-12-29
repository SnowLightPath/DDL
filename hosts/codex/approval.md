# Codex: approval

## Read when

Read with Approval before a STOP or design.md human gate: choice tool, receipt, limits, hook calls.

## Mapping

| Concern | Implementation |
|---|---|
| Choice tool | GUI first: `request_user_input_async` where exposed for approval beside `sleep` (Timeout), the prepared `nativeRequest` (`questions`, the prepared lines as `title`, `options`: a pitch's set by the gate); `request_user_input` left Default in 0.177; a batch goes one question at a time, back to back at one break, or compatible decisions share one report. |
| Subset | Async has no multi-select; invent none. |
| Receipt | Async `accepted: true` is a receipt, not an answer: give no final message after it; wait with `sleep` (`duration_ms`) until the reply arrives in the same turn (Timeout). |
| Timeout | Turn completion clears the question (Observed): the Stop hook holds the turn while an asked question waits, for `question-time`, then says it closed and what comes next; at the next prompt, answer, then offer one still in the list again in a line. |
| Mutating tools | `apply_patch`, writing shell commands, starting, messaging or resuming an agent (MCP: entry's Pending STOP). |
| Human input boundary | An `item_completed` `UserMessage`: the reply, in the held turn or recognized by `UserPromptSubmit` after a turn's end, or a mid-turn message. Not one, so the wait stays: a prompt whose payload names a child agent (`agent_id`; ledger rule `agent`), a Card comment `gh` returns, an `automation_…` start (rule `scheduled`), and a turn `codex exec` or its `resume` started (trigger and rule `exec`), whose reply ends saying a question waits. An unknown trigger is the principal's. |
| Prepare | `python3 "$HOME/.codex/hooks/ddl_gate.py" prepare-report --runtime codex <<'EOF'`, input JSON (Formats), `EOF`; or project copy (start: Adapter paths). |
| Hook | `.codex/hooks/ddl_gate.py` in `.codex/hooks.json` (`--runtime codex`; also PermissionRequest); while pending permits `view_image`, `list_agents`, `update_up_next`, both choice tools, input-free polling (`wait`, `wait_agent`, `sleep` with `duration_ms` alone, `write_stdin` with empty `chars`, no `terminate`), and `shell`, `exec_command`, `local_shell`, `shell_command` or `Bash` for preparation and literal reads (Approval Implementation); under an asked Exit gate, calls inside the Turn grant pass too (Turn). |

## Observed

| Fact | Version | Date |
|---|---|---|
| Default's async selector cleared at turn completion before any answer | Codex CLI 0.166.0 | 2026-11-01 |
| GUI clicks after turn completion arrived as `send_user_message_question_reply` and a `UserMessage` boundary | Codex GUI | 2026-11-01 |
| Async reached `PreToolUse`: an ID-less question was denied, the prepared one passed, all five lines seen; the reply's `question` equaled the `title`, LF included; writes were denied while pending, passed after the answer | Codex Desktop 0.167.0-alpha.3.2 | 2026-11-07 |
| Mid-turn messages were further `UserMessage`s of their turn: 86 plain, 43 question replies, 17 wrapping human input (`<realtime_delegation>`, `<in-app-browser-context>`) | codex-cli 0.166.0 to 0.171.0 | 2026-11-25 |
| `task_started` rows carry `turn_attribution.turn_trigger`: `exec` for `codex exec` and its `resume`; `composer`, `realtime`, `edit_user_message` for human input; `automation_heartbeat_scheduled` for the app's schedule (no `UserMessage`) | Codex Desktop 0.171.0-alpha.13.2, 0.173.0-alpha.4.1; codex exec 0.172.0, 0.173.0 | 2026-12-05 |
| Of 19 async report questions 13 ended the turn first and were never answered, 3 were answered in the same turn, 3 were refused re-asks | Codex Desktop 0.171.0-alpha.13.2, 0.173.0-alpha.4.1 | 2026-12-05 |
| `sleep` "ends early when new input arrives for the active turn"; `duration_ms` is 1 to 43200000 (tool definition) | Codex Desktop 0.173.0-alpha.4.1 | 2026-12-05 |
| PreToolUse got a namespaced tool by its flattened name (`clocksleep`, `collaborationlist_agents`), a default-namespace tool by its bare name; the turn's `task_started` row (trigger `exec`) was stamped 1.25 s before UserPromptSubmit ran, the prompt's own row after it | codex exec 0.171.0 | 2026-12-05 |

## Coverage

- Untested: independent host-cwd behavior; live, the hold and the offer again (Timeout).
- That stamping order (Observed) is unverified on Codex Desktop; without the row the prompt counts as the principal's.
- `sleep`, `wait_agent` and `list_agents` pass under their flattened names too (Observed); any other namespaced name is held while pending.
- Outside a DDL project (no `→ DDL-PROTOCOL` in an instruction file up to the repository root, below `$HOME`) each hook event returns at once.
