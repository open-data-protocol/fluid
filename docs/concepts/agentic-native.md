---
title: Contracts for AI Agents
description: Four questions an AI agent must answer before it uses a data product, where a FLUID contract holds the answers, and what a contract cannot do.
---

# Contracts for AI Agents

An AI agent must answer four questions before it uses a data product. A person can ask a colleague. An agent needs the answers in a form that it can read. This page shows where a FLUID contract holds them, and what a contract cannot do.

## Four questions

| Question | What goes wrong without an answer | Where FLUID 0.7.7 holds it |
|---|---|---|
| Which columns are personal or confidential, and how must they be treated? | The agent shows personal data in an answer | `exposes[].contract.schema[].sensitivity` and `exposes[].policy.privacy.masking` |
| May I use this data for this task? | A model is trained on data that must not be used for training | `exposes[].policy.agentPolicy`: use cases, models and token limits |
| What does a measure such as revenue mean? | The agent invents a calculation, and the number is wrong | `exposes[].semantics`: measures, dimensions and metrics |
| Where may the data be kept and processed? | Data leaves the region it must stay in | `sovereignty`: jurisdiction and allowed or denied regions |

All of these parts are optional. A contract without them is valid, and the question stays open.

<!-- fluid-check: merge-into=minimal@0.7.7 -->
```yaml
sovereignty:
  jurisdiction: EU
  allowedRegions: [eu-west-1, eu-central-1]
  enforcementMode: strict

exposes:
  - exposeId: customers
    # kind, binding and the rest are left out here
    policy:
      agentPolicy:
        allowedUseCases: [qa, summarization]
        deniedUseCases: [training, fine_tuning]
      privacy:
        masking:
          - column: email
            strategy: hash
    contract:
      schema:
        - name: email
          type: string
          sensitivity: pii
```

The [Cheatsheet](/fluid/schema/cheatsheet) lists the fields and their values.

## What a contract cannot do

- **It states rules. It does not enforce them.** That is the work of the tool that serves the data. The reference implementation checks the model lists, use cases and token limits of `agentPolicy` on every read in its MCP gateway, for outputs that have an `mcp` block ([0.7.4](/fluid/releases/0.7.4)).
- **It does not say who is asking.** `allowedModels` and `deniedModels` are lists of names. The specification does not define how a tool learns which model is calling, so a tool must get that from a source it can trust.
- **`purposeLimitation` is free text.** People can read it, and a tool cannot check it.
- **The list of use cases names techniques**, such as `rag` or `training`. It has no words for business purposes, such as credit scoring.
- **It is only as good as what its author wrote.** A measure that nobody described is still a guess.

## Related specifications

| Name | What it is for | In a FLUID contract |
|---|---|---|
| [Model Context Protocol](https://modelcontextprotocol.io/) | How AI applications reach tools and data | An `mcp` block marks an output as readable over the protocol |
| [Apache Ossie](https://ossie.apache.org/), formerly Open Semantic Interchange | Exchange of semantic models between tools | `semantics` describes measures, dimensions and metrics in a similar way |
| [OpenLineage](https://openlineage.io/) | Events that say what a run read and wrote | `lineage` states what a product depends on. It is a declaration, not a record of runs |

For the specifications that describe data products and data contracts, see [FLUID, ODPS and ODCS](/fluid/concepts/comparisons).
