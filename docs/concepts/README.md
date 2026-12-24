# What FLUID Is (and Is Not)

FLUID — **Federated Layered Universal Build Interchange Definition** — is a **declarative specification** (YAML/JSON, version-controlled) that defines a data product's complete lifecycle. It is not an execution engine. It is a universal contract language for the data ecosystem.

One `.fluid.yml` separates **interface** (what you get) from **implementation** (how it's built) — making reliable data ecosystems possible for both humans and AI agents.

---

## What FLUID Is: A Declarative Protocol for Data Products

A FLUID contract describes a data product end to end: its schema, build logic, dependencies, quality rules, orchestration, and governance — all in a single, machine-readable file. Tools read that file and configure themselves; FLUID itself runs nothing.

### Core philosophy (F.L.U.I.D)

| Letter | Pillar | Meaning |
|---|---|---|
| **F** | **Federated** | Distributed ownership and governance. Domain teams own their data products while participating in a unified ecosystem. No central bottlenecks — each team controls its own data destiny. |
| **L** | **Labeled** | Rich metadata and semantic tagging throughout the spec, making data products discoverable, categorizable, and governable at scale. Every asset carries its context. |
| **U** | **Universal Build** | One contract builds the same data product on any platform; only where it lives changes. A single declarative contract consolidates interface definitions, dependencies, build logic, quality rules, and access policies. One source of truth eliminates scattered configuration. |
| **I** | **Interoperable** | Data products follow common standards for contracts, quality, and access, so systems fit together without custom integration. The contract is the implementation blueprint every tool reads the same way. |
| **D** | **Declarative** | You specify *what* you want, not *how* to achieve it. Tools interpret the spec to determine the optimal execution strategy, so the implementation can improve without breaking consumers. |

### Key components

| Block | What it declares |
|---|---|
| **`exposes`** | What data this product provides — schema, location, quality guarantees, and (since 0.7.2) semantics. |
| **`consumes`** | What data this product depends on — other FLUID products or external sources. |
| **`build`** | How the data gets created — dbt, SQL, Python, multi-stage pipelines, or source-aligned acquisition. |
| **`metadata`** | Ownership, business context, and governance information. |
| **`agentPolicy`** | AI/LLM usage governance and control (per-expose, under `exposes[].policy.agentPolicy`). |
| **`sovereignty`** | Data residency and jurisdictional compliance. |
| **`accessPolicy`** | Root-level access control with automated IAM binding generation. |
| **`orchestration`** | Provider-first task orchestration (Airflow, Dagster, Prefect, Kubeflow). |

This structure separates **interface** (what you get) from **implementation** (how it's built), enabling reliable data ecosystems ready for both humans and AI agents.

> The latest stable schema version is **0.7.6**; **0.7.7** is a preview that a contract uses only by declaring it. Each stable release adds to the one before, with [a few narrow exceptions](/fluid/schema/versions#contracts-that-a-later-version-refuses). See [What's New](/fluid/releases/) and [Versions](/fluid/schema/versions).

---

## What FLUID Is Not: A Monolithic Executor

FLUID is **not** a new central tool or platform. It does not replace Airflow, dbt, or Snowflake. It does **not** require a monolithic "Agentic Executor."

Instead, FLUID fosters a **decentralized, compliant ecosystem**. Tools become *FLUID-aware*: Airflow dynamically generates DAGs from FLUID files, data catalogs ingest lineage from FLUID repositories, and ingestion services configure themselves from the contract. FLUID is the shared language, not the central brain.

---

## Where to go next

- **[Core Principles](/fluid/concepts/principles)** — the five principles that shape every FLUID contract.
- **[Contracts for AI Agents](/fluid/concepts/agentic-native)** — four questions an agent must answer, and where a contract holds the answers.
- **[FLUID, ODPS and ODCS](/fluid/concepts/comparisons)** — what each specification is for, and how they are used together.
