# Codex: approval

## Read when

Read with Approval before a STOP or design.md human gate: the choice tool, receipt and selector limits, mutating tools, permitted hook calls.

## Mapping

| Concern | Implementation |
|---|---|
| Choice tool | GUI first: `request_user_input_async` where exposed for approval beside `sleep` (Timeout), one whole-set question with the prepared `nativeRequest` (`questions`, the prepared lines as `title`, `options`: a pitch's four by its `pitch`); `request_user_input` is Plan-only in some hosts and barred from permission requests in Default; a batch goes one question at a time, back to back at one break, nothing else between, or compatible decisions share one report. |
| Subset | Async has no multi-select field; no invented `multiSelect`. |
| Receipt | Async `accepted: true` is a receipt, not an answer: give no final message after it and hold the turn with `sleep` (`duration_ms`, at most 12 hours a call, again when one runs out) until the reply arrives in the same turn. |
| Timeout | Turn completion can clear the question (Observed): a screen without `sleep` cannot collect approval (`interface unavailable`). |
| Mutating tools | `apply_patch`, writing shell commands, starting, messaging or resuming an agent (MCP: entry's Pending STOP). |
| Human input boundary | An `item_completed` `UserMessage`: the reply, in the held turn or recognized by `UserPromptSubmit` after a turn's end, or a mid-turn message (Observed). Not one, so the wait stays: a prompt whose payload names a child agent (`agent_id`; ledger rule `agent`), a Card comment `gh` returns, and a turn that `codex exec` or its `resume` started (trigger `exec`, Observed; rule `exec`), where a reply envelope is never an answer. An unknown trigger is the human's. |
| Prepare | `python3 "$HOME/.codex/hooks/ddl_gate.py" prepare-report --runtime codex <<'EOF'`, input JSON (Formats), `EOF`; or project copy (start: Adapter paths). |
| Hook | `.codex/hooks/ddl_gate.py` in `.codex/hooks.json` (`--runtime codex`; also PermissionRequest); while pending permits `view_image`, `list_agents`, both choice tools, input-free polling (`wait`, `wait_agent`, `sleep` with `duration_ms` alone, `write_stdin` with empty `chars`, no `terminate`), and `shell`, `exec_command`, `local_shell`, `shell_command` or `Bash` for preparation and literal reads (Approval Implementation); under an asked Exit gate, calls inside the Turn grant pass too (Turn). |

## Observed

| Fact | Version | Date |
|---|---|---|
| `codex exec`: same-turn `apply_patch` and `echo hi > file` denied with a visible reason; `git status --short` passed | codex-cli 0.163.0 | 2026-10-18 |
| Default's async question and receipt were real; its selector cleared at turn completion before any answer | Codex CLI 0.166.0 | 2026-11-01 |
| GUI click replies arrived after turn completion as `send_user_message_question_reply` (question ID, question, answer) and a `UserMessage` boundary | Codex GUI (version unrecorded) | 2026-11-01 |
| Async reached `PreToolUse`: an ID-less question was denied; the exact prepared question passed. The user saw all five lines; the reply's `question` equaled the prepared `title`, including LF; `apply_patch` and `echo hi > file` were denied under the pending report, then passed after the native answer | Codex Desktop 0.167.0-alpha.3.2 | 2026-11-07 |
| Local rollouts from 2026-11-01 held mid-turn messages as further `UserMessage`s of their turn: 86 plain, 43 question replies, 17 wrapping human input (`<realtime_delegation>`, a voice transcript; `<in-app-browser-context>`, then the request) | codex-cli 0.166.0 to 0.171.0 | 2026-11-25 |
| A click reply after turn completion started a turn of its own (trigger `send_user_message_async_question`): 76 such turns in local records from 2026-11-01 to 2026-11-09, none in later versions' records | Codex Desktop 0.166.0-alpha.5.1, 0.167.0-alpha.3.2 | 2026-12-05 |
| `task_started` rows carry `turn_attribution.turn_trigger`: `exec` for `codex exec` and its `resume`; `composer`, `realtime`, `edit_user_message` for human input | Codex Desktop 0.171.0-alpha.13.2, 0.173.0-alpha.4.1; codex exec 0.172.0, 0.173.0 | 2026-12-05 |
| Of 19 async report questions in Default mode, 13 ended the turn first and were never answered, 3 were answered in the same turn (2.1 to 21.2 s after the call, before the final message) and 3 were refused re-asks | Codex Desktop 0.171.0-alpha.13.2, 0.173.0-alpha.4.1 | 2026-12-05 |
| The tool definitions describe `sleep` as "Pause execution for a specified duration. The sleep ends early when new input arrives for the active turn. Returns the elapsed wall-clock time.", its one argument `duration_ms` as "Must be between 1 and 43200000" | Codex Desktop 0.173.0-alpha.4.1 | 2026-12-05 |
| After none of 33 async receipts was a wait (`sleep`, `wait`, `wait_agent`) called before the answer, typed input, final message or turn end; after 11 the model went on with other tool calls, and answers that came then arrived mid-turn as a `UserMessage` (two measured: 37.5 s and 215.9 s after the call) | Codex Desktop 0.171.0-alpha.13.2, 0.173.0-alpha.4.1; codex exec 0.172.0, 0.173.0 | 2026-12-05 |
| In two `codex exec` sessions the model's tools were `functions.wait`, `clock.sleep` (one argument, `duration_ms`) and, under `collaboration.`, `spawn_agent`, `wait_agent`, `list_agents`, `interrupt_agent`; PreToolUse got a namespaced tool by its flattened name, namespace and name joined without a separator (`clocksleep`, `collaborationlist_agents`), a default-namespace tool by its bare name; the turn's `task_started` row (trigger `exec`) was stamped 1.25 s before the UserPromptSubmit hook ran, the prompt's own row written after it | codex exec 0.171.0 | 2026-12-05 |

## Coverage

- Untested: synchronous choice and independent host-cwd behavior; on the real host, that the selector stays while `sleep` runs and an answer ends it early (from the tool descriptions and public source, rust-v0.171.0).
- Stamping the `task_started` row before UserPromptSubmit runs (Observed, `codex exec`) is unverified on Codex Desktop and for a hook running before the row is flushed; without the row the prompt counts as the human's.
- Where the host flattens namespaced names (Observed), `sleep`, `wait_agent` and `list_agents` pass under both names (`clocksleep`, `collaborationwait_agent`, `collaborationlist_agents`); any other namespaced name is held while pending.
- Outside DDL projects (a working-directory-to-repository-root instruction file, below `$HOME`, carries `→ DDL-PROTOCOL`), each hook event returns at once.
