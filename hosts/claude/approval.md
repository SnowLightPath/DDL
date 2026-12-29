# Claude: approval

## Read when

Read with the Approval operation before a STOP or a design.md human gate; it names the Claude choice tool, its timeout field, the mutating tools and the hook's permitted calls.

## Mapping

| Concern | Implementation |
|---|---|
| Choice tool | `AskUserQuestion` with the prepared `nativeRequest`: the prepared lines in `questions[0].question`, header `DDL`, the action options (a pitch: those the gate sets, Approval Formats); a batch, 2–4 prepared `questions` in one call. |
| Subset | `multiSelect` (a preparation input) where the exposed schema has it. |
| Receipt | An empty or dismissed result is no submission. |
| Timeout | `afkTimeoutMs` in the result, `answers` empty or not: nobody answered. The host's "Proceed using your best judgment" is no yes and allows nothing: do what Approval says of a timeout. The time: the gate's `question-time`. |
| Mutating tools | Edit, Write, NotebookEdit, writing Bash, TaskCreate, TaskUpdate, other `Agent`, `SendMessage` (MCP: the entry's Pending STOP). |
| Human input boundary | An answered `AskUserQuestion`, an approved plan or a mid-turn message (`queued_command` attachment, `origin.kind` `human`); a message from another session or an agent of this one (`SendMessage`; a prompt beginning `<cross-session-message `, `<agent-message ` or `<teammate-message `; ledger rule `notification`) or a scheduled prompt (a `user` entry with `isMeta` true and `turnOrigin` `scheduled`, as a Rolling close's) is not one and keeps the wait, nor is a Card comment `gh` prints. |
| Prepare | `python3 "$HOME/.claude/hooks/ddl_gate.py" prepare-report --runtime claude <<'EOF'`, the input JSON (Formats), `EOF`; or the project copy (start: Adapter paths). |
| Hook | `.claude/hooks/ddl_gate.py` in `.claude/settings.json` (`--runtime claude`); permitted while pending: Read, Grep, Glob, LS, NotebookRead, WebFetch, WebSearch, ToolSearch, ListAgents, ReadNotifications, TaskGet, TaskList, `AskUserQuestion`, an unnamed `Agent` with no writing tool (`web-fetch`, `Explore`, `explorer`), Bash to prepare and for literal reads; beside an asked Exit gate, the Turn grant's calls. |

## Observed

| Fact | Version | Date |
|---|---|---|
| The 60 s timeout returned selected answers plus `afkTimeoutMs`, a submission omitted it; no timer under Remote Control | Claude Code 2.1.316 | 2026-11-01 |
| Under Remote Control 38 reports were recorded only as thinking and a summary, question and answer verbatim | Claude Code 2.1.317 | 2026-11-07 |
| 205 mid-turn messages left no `user` entry; UserPromptSubmit fired after one | Claude Code 2.1.311 to 2.1.331 | 2026-11-25 |
| 86 scheduled prompts came only while idle, each a new turn with `promptSource` `system` | Claude Code 2.1.325 to 2.1.331 | 2026-11-25 |
| Messages from another session or an agent came as prompts so marked (Mapping), mid-turn as `queued_command` attachments with `origin.kind` `peer` and `isMeta` true | Claude Code 2.1.337 | 2026-12-05 |

## Coverage

- Outside a DDL project every event returns at once.
- A DDL project has `→ DDL-PROTOCOL` in an instruction file up to the repository root or `$HOME`.