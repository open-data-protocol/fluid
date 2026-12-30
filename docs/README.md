---
home: true
title: Home
heroText: FLUID
tagline: One declarative contract for trustworthy, governable, agent-ready data products.
actions:
  - text: Get Started →
    link: /guide/
    type: primary
  - text: Minimal Contract
    link: /schema/minimal-contract
    type: secondary
  - text: FLUID, ODPS and ODCS
    link: /concepts/comparisons
    type: secondary
features:
  - title: Contract-First
    details: One .fluid.yml is the source of truth — schema, quality, build, lineage, governance. Version-controlled and schema-validated.
  - title: Agentic-Native
    details: agentPolicy, sovereignty, and semantics give LLM agents machine-readable answers to PII, allowed-use, metric, and residency questions — and an MCP gateway can enforce agentPolicy on every read.
  - title: Build and Operations
    details: Holds the build, orchestration and source-aligned acquisition next to the data contract and its governance.
  - title: Interoperable
    details: The reference implementation publishes a contract as ODCS, as Bitol's Open Data Product Standard and as ODPS, for catalogs and consumers that read those formats.
  - title: Federated by Design
    details: Built for Data Mesh — decentralized ownership, globally unique product ids, one unified fabric.
  - title: Open & Apache 2.0-Licensed
    details: An open specification under the Apache License 2.0, with a public conformance corpus and no CLA.
footer: Licensed under the Apache License 2.0 | Copyright 2025 The FLUID Authors
---

> **Your agents are only as trustworthy as the data products they consume.**

FLUID is one YAML file that describes a data product end to end — **schema, build, orchestration, agentic governance, sovereignty, and semantics**. Write it once; validate it, compile it, and deploy it anywhere.

## The shape of a contract

```yaml
fluidVersion: "0.7.7"
kind: DataProduct
id: demo.bronze.hello_world
name: Hello World
metadata:
  owner:
    team: data-platform
exposes:
  - exposeId: hello
    kind: table
    contract:
      schema:
        - name: id
          type: STRING
          required: true
    binding:
      platform: local
      format: parquet
      location:
        path: ./hello.parquet
```

→ Build it up step by step in **[FLUID by Example](/fluid/examples/)**.

## Where to go next

- **[Guide](/fluid/guide/)** — what FLUID is, the quickstart, and the FAQ.
- **[Concepts](/fluid/concepts/)** — contracts for AI agents, and how FLUID, ODPS and ODCS fit together.
- **[Schema Reference](/fluid/schema/anatomy)** — every top-level block, a cheatsheet, and the full specification.
- **[What's New in 0.7.7](/fluid/releases/0.7.7)** — the latest stable version: nested columns, relationships and validity windows in the semantic model, Kafka streams and record mappings, a column restriction by tag, and a version for the contract.
- **[The first preview of 0.8.0](/fluid/releases/0.8.0-preview.1)** — for trying out: new names without a new version, extensions in more places, and advice for valid contracts.
- **[What's New in 0.7.6](/fluid/releases/0.7.6)** — packaging modes, declared consumers, cross-mesh pins, row filters and masked columns, Flink builds, and a continuous trigger.
- **[See the deck](/fluid/deck/)** — the FLUID story in slides.
- **[Contributing & governance](/fluid/contributing/)** — how the standard is maintained, and how to take part.
