# Read about Design-Doc Loop

Start with the short explanation of DDL. Read the extended version for the reasoning, examples, and related ideas.

| Read | English | 日本語 |
|---|---|---|
| **The core idea** | [Start here](./en/design_philosophy.md) | [ここから読む](./ja/design_philosophy.md) |
| **The deeper explanation** | [Rationale and examples](./en/design_philosophy_extended.md) | [背景と実践例](./ja/design_philosophy_extended.md) |

## Put it to work

At a required STOP, review the current numbered recommendations together and approve the displayed set in one native interaction. Choosing a subset or requesting changes is optional; approval does not trigger another question for every item. Work ends with one Git review of the final diff; no command chain follows a commit. A Turn, the use-and-fix loop of a notebook with a `## Turn` section, normally records each version as a local commit. Each delivered version then gets an Impact review from a model that did not write it, which reads what changed, alters nothing and never holds up the delivery. With a commit hook, versions stay snapshots until you approve one Git review that commits and pushes them. The Exit gate requires confirmation before a push, publication, deployment or Release.

Choose the setup guide for your tool:

- [Codex](../hosts/codex/README.md): use the GUI with native choices; the guide explains the known CLI limit.
- [Claude](../hosts/claude/README.md): install DDL and start with `/draft`.

For a quick overview and command mapping, return to the [project README](../README.md).

<details>
<summary>Maintaining DDL?</summary>

The [maintainer reference](./maintainers/README.md) covers adapters, generation, validation, and translation references.

</details>
