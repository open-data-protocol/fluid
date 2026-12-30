# Schema Anatomy

A FLUID contract is one YAML file. This page walks through the blocks of **0.7.7**, the latest stable version, in the order in which you usually write them. For each block it says what it is, when you need it and why.

> 📋 If you just want a table with one line per field, see the [**Cheatsheet**](/fluid/schema/cheatsheet).
> 🟢 If you want a small example to copy, see the [**Minimal Valid Contract**](/fluid/schema/minimal-contract).
> 📚 For every field with all its rules, see [`specs/0.7.7/fluid-spec.html`](/fluid/specs/0.7.7/fluid-spec.html).

- ⭐ with a number, or "since" in the picture, names the version that brought a block. A contract that uses the block needs this version or a later one in `fluidVersion`.
- Some parts of 0.7.7 are [experimental](/fluid/releases/0.7.7#experimental-parts): they work, and a later version can change or move them. This page names some of them and does not explain them. The list has all.

Put together, the YAML blocks of the sections 1 to 9 form one contract that is valid as 0.7.7. Section 11 has a second contract, which brings in data. A script checks the blocks on every pull request.

---

## The mental model in one picture

```
┌────────────────────────── IDENTITY ──────────────────────────┐
│  fluidVersion  kind  id  name  version (since 0.7.7)         │
│  description  domain  tags  labels                           │
│  metadata { owner, layer, productType, businessContext }     │
└──────────────────────────────────────────────────────────────┘

┌────── INTERFACE (what you publish) ───────┐  ┌── INTAKE ────┐
│  exposes[]                                │  │  consumes[]  │
│    ├─ contract  (schema, dq, schemaPolicy)│  │              │
│    ├─ policy    (authz, privacy, agent…)  │  ├── USAGE ─────┤
│    ├─ semantics (entities, measures, …)   │  │  consumers[] │
│    ├─ mcp   (AI agents, since 0.7.4)      │  │  since 0.7.6 │
│    └─ binding   (platform, location, …)   │  │              │
└───────────────────────────────────────────┘  └──────────────┘

┌────── IMPLEMENTATION (how it's built) ───────────────────────┐
│  build { pattern, engine, properties, capabilities, … }      │
│    └─ acquisition (source-aligned ingestion)   since 0.7.3   │
│  orchestration { engine, airflow, … }          since 0.7.2   │
│  packaging     (who owns the containers)       since 0.7.6   │
└──────────────────────────────────────────────────────────────┘

┌────── GOVERNANCE (rules around the product) ─────────────────┐
│  sovereignty   (jurisdiction)          top-level  since 0.7.1│
│  accessPolicy  (IAM grants)            top-level  since 0.7.1│
│  retention     (records of the runs)   top-level  since 0.7.3│
│  governance    (AWS Lake Formation)    top-level  since 0.7.3│
│  exposes[].policy.agentPolicy (AI/LLM) per output since 0.7.1│
│  lineage  schemaEvolution  observability                     │
└──────────────────────────────────────────────────────────────┘

┌────── LIFECYCLE & ENVIRONMENTS ──────────────────────────────┐
│  lifecycle { state }  environments { dev, staging, prod }    │
│  machineLearning { ... }   docs { ... }   extensions { ... } │
└──────────────────────────────────────────────────────────────┘

  Experimental in 0.7.7: alerts, privacy, and parts of other blocks
```

---

## 1. Identity: *who is this product?*

<!-- fluid-check: merge-into=minimal@0.7.7 -->
```yaml
fluidVersion: "0.7.7"           # required
kind: DataProduct               # required — DataProduct | MLPipeline
id:   finance.gold.customer_360 # required — globally unique, often with dots
name: "Customer 360"            # required — display name
version: "2.1.0"                # ⭐ 0.7.7 — the version of the contract as a whole
description: "Unified customer profiles across billing, support, and product."
domain: "Customer Experience"
tags:   [pii, gold-layer, customer-data]
labels: { team: customer-analytics, criticality: high, cost-center: engineering }
```

**What:** how the contract identifies itself in the data mesh.
**When:** always — `fluidVersion`, `kind`, `id`, `name` are required.
**Why:** the `id` is the join key for every catalog, lineage graph, and `consumes:` reference. Pick it carefully — it's the public address of this product forever.

`version` (0.7.7) is the version of the contract as a whole. Each output can also have a `version` of its own.

---

## 2. `metadata`: *who owns it, where does it sit in the medallion?*

<!-- fluid-check: merge-into=prev -->
```yaml
metadata:                                            # required (only metadata.owner is required inside)
  owner:                                             # required — no member of owner is required by the schema
    team:  customer-analytics                        # name a team: tools route alerts and ownership by it
    email: customer-analytics@company.com
    slack: "#customer-analytics-eng"
  layer: Gold                                        # free-form string; convention: Bronze | Silver | Gold. It must agree with productType
  productType: CDP                                   # SDP | ADP | CDP (source-aligned, aggregated, consumption-aligned)
  businessContext:
    domain:    "Customer Experience"
    subdomain: "Customer Intelligence"
```

**What:** ownership and business context that doesn't fit in `id`.
**When:** always — `metadata` is required, and inside it only `owner` is. The schema requires no member of `owner`, so `owner: {}` validates; name at least a `team`.
**Why:** alerts, catalog pages and audits start here. Give `owner` an address too (`email`, `slack` or `oncall`), so that somebody can be reached when the product is broken.

Since 0.7.6, `metadata.team` can also name the people behind the product, each with a role.

> 💡 `metadata.layer` is a **free-form string** (not an enum). `Bronze`/`Silver`/`Gold` is the conventional medallion vocabulary, but the schema doesn't enforce it. When `productType` is there too, both must agree: `Bronze` with `SDP`, `Silver` with `ADP`, `Gold` with `CDP`. The schema does not check this either.

---

## 3. `consumes`: *what upstream products do I need?*

<!-- fluid-check: merge-into=prev -->
```yaml
consumes:
  - productId: finance.bronze.raw_payments
    exposeId: payment_events
  - productId: crm.silver.customer_master
    exposeId: customer_data
    versionConstraint: "^2.0.0"
```

**What:** explicit dependencies on other FLUID products, with a range of versions if you like.
**When:** any product that isn't strictly source-aligned (i.e. not `build.pattern: acquisition`).
**Why:** it says what the product relies on. A tool can use it to wait for an input, and to show where the data comes from. Each entry can also state `qosExpectations` (`freshnessMax`, `maxStaleness`, `minCompleteness`) and `requiredPolicies`.

Since 0.7.6, `contractVersion` names the exact version that the product was built with. `upstreamWorkspace` and `upstreamDigest` pin an upstream in another data mesh, and the first requires the second. See [0.7.6](/fluid/releases/0.7.6#cross-mesh-pins-on-consumes).

---

## 4. `exposes`: *what does this product publish?*

This is the heart of the contract. A product can expose multiple ports (e.g. a Snowflake table **and** a Kafka stream **and** an API).

<!-- fluid-check: merge-into=prev -->
```yaml
exposes:
  - exposeId: customer_profiles                  # required
    kind: table                                  # required — table | view | api | file | stream | topic | feature_store | model | vector | graph | time_series | other | data_profile (experimental)
    description: "Unified customer profile records, refreshed nightly."
    version: "2.1.0"
    tags:   [pii, customer-facing]

    # ── 4a. CONTRACT ──────────────────────────────────────────
    contract:                                    # required, except for a data_profile; must define schema or openapiRef
      schema:
        - { name: customer_id, type: STRING,  required: true,  description: "Stable customer key", tags: [identifier, primary-key] }
        - { name: email,       type: STRING,  required: true,  sensitivity: pii, tags: [pii] }
        - { name: ssn,         type: STRING,  sensitivity: pii, tags: [pii] }
        - { name: ltv,         type: NUMERIC, required: false, description: "Lifetime value in USD", validationRules: [ { type: range, constraint: ">= 0" } ] }
        - { name: created_at,  type: TIMESTAMP, description: "When the customer signed up" }
        - name: address                          # ⭐ 0.7.7 — a nested column
          type: STRUCT
          fields:
            - { name: city,    type: STRING }
            - { name: country, type: STRING }
      dq:
        rules:
          - id: ltv_non_negative
            type: valid_values                   # type ∈ freshness | completeness | uniqueness | valid_values | accuracy | schema | anomaly_detection | drift_detection | condition (experimental)
            selector: ltv                        # a column; its validationRules say which values are allowed
            severity: error                      # severity ∈ info | warn | error | critical
      schemaPolicy: evolve_safe                  # strict | discover_and_freeze | evolve_safe | evolve_all

    # ── POLICY — a sibling of contract, not inside it ─────────
    policy:
      authn:   iam
      authz:
        readers: ["group:analytics-team@company.com", "group:ml-agents@company.com"]
        columnRestrictions:                      # a restriction never grants access
          - { principal: "group:ml-agents@company.com", tag: pii, access: deny }   # ⭐ 0.7.7 — every column with this tag

    # ── QoS ───────────────────────────────────────────────────
    qos:
      availability: "99.9%"                      # a percentage string
      freshnessSLO: PT1H                         # ISO-8601 durations
      latencyP95: PT2S

    # ── 4b. SEMANTICS (⭐ 0.7.2) ─────────────────────────────
    semantics:
      entities:
        - { name: customer, type: primary, expr: customer_id }
      measures:
        - { name: total_ltv, agg: sum, expr: ltv, createMetric: true }   # also a metric of this name
        - { name: customer_count, agg: count_distinct, expr: customer_id, createMetric: true }
      dimensions:
        - { name: signup_month, type: time, expr: "TIMESTAMP_TRUNC(created_at, MONTH)" }
      metrics:
        - { name: avg_ltv_per_customer, type: ratio, numerator: total_ltv, denominator: customer_count }   # both are names of metrics

    # ── 4c. MCP (⭐ 0.7.4) ─────────────────────────────────────
    mcp:                                         # presence opts this expose into the Fluid MCP gateway
      sampling: { maxRows: 100 }                 # hard cap for the `sample` tool (integer ≥1, default 100)
      classification: { dataClass: confidential }# public | internal | confidential | restricted

    # ── 4d. BINDING ───────────────────────────────────────────
    binding:
      platform: gcp                              # gcp | aws | azure | snowflake | databricks | kafka | confluent ⭐0.7.5 | local | kubernetes | postgres ⭐0.7.4 | pgvector ⭐0.7.5 | other
      format:   bigquery_table                   # bigquery_table | snowflake_table | iceberg | delta_table | parquet | http_api | kafka_topic | postgres_table ⭐0.7.4 | athena_table ⭐0.7.4 | glue_table ⭐0.7.4 | pgvector_table ⭐0.7.5 | …
      location: { project: company-data, dataset: gold_customer, table: profiles_v1, region: europe-west1 }
```

### `contract`: *the data shape and the rules around it*

- **`schema`**: columns, types, nested columns (`fields` of a struct, `element` of an array, `key` and `value` of a map, 0.7.7), `required`, sensitivity (`cleartext` | `tokenized` | `pseudonymized` | `encrypted` | `pii` | …), tags.
- **`dq.rules`**: declarative data-quality assertions (`valid_values`, `freshness`, `completeness`, `uniqueness`, `accuracy`, `anomaly_detection`, `drift_detection`, `schema`).
- **`schemaPolicy`** (0.7.3+): how the output schema may change.
- **`id`** (0.7.6+): an id for this contract that stays when names change.

`contract` is closed: `policy` is **not** a member of it. Privacy treatments, readers/writers, column restrictions and the per-expose `agentPolicy` go in **`exposes[].policy`**, next to `contract` (see §7). `qos` states service levels for the port: `availability`, `freshnessSLO`, `dataLossSLO`, `latencyP95`, `completenessTarget`, `errorBudget`.

### `semantics` (0.7.2): *the business meaning layer*

`entities`, `measures`, `dimensions`, `metrics` — the same primitives as dbt MetricFlow and Snowflake Semantic Views. An LLM or BI tool reading this block can answer *"what is our MRR?"* without inventing SQL.

Since 0.7.7, `relationships` names the joins to an output of the contract, also with several key columns. A time dimension can say that it begins or ends the validity of a row (`validityParams`), for tables that keep old versions. See [0.7.7](/fluid/releases/0.7.7#what-is-new).

### `mcp` (0.7.4): *opt this expose into the MCP output-port gateway*

**What:** the `exposes[].mcp` block declares this expose as agent-consumable over MCP. Its two sub-blocks are `sampling.maxRows` (integer ≥1, default 100 — a hard cap on the `sample` tool so an over-curious agent can't pull petabyte-scale rows) and `classification.dataClass` (`public` | `internal` | `confidential` | `restricted` — an advisory hint surfaced on the `describe` tool so consumer agents can declare downstream handling).

**When:** any expose you want served through `fluid mcp output-port serve` and reachable by AI agents over MCP.

**Why:** the *presence* of a (non-empty) `mcp` block switches the enforcement on. Once present, the expose's `policy.agentPolicy` (`allowedModels` / `deniedModels`, `allowedUseCases` / `deniedUseCases`) is enforced **on every read** by an MCP gateway that implements 0.7.4 (the reference implementation's does) — where before those fields were declarative metadata only. The `agentPolicy` shape itself is unchanged from 0.7.3; 0.7.4 makes it a runtime gate.

> 🔗 See [**Example 11**](/fluid/examples/#_11-agent-consumable-output-port-mcp) for a complete contract that serves an expose over MCP.

### `binding`: *where the data physically lives*

Platform, format and location are required. The other members depend on the platform:

- `icebergConfig` (0.7.2) for the format `iceberg`: write version, file format, `partitionSpec`, `sortOrder`.
- `governance` (0.7.3): rights for this output in AWS Lake Formation. A `bucketPolicy` that a tool writes from it is **authoritative** and replaces every other statement on the bucket.
- `vectorConfig` (0.7.5) for the platform `pgvector`.
- `encryption.kms`, `principals` (which role on the platform stands for a principal of the contract), `packaging` and `serialization` (how the messages of a topic are written), all since 0.7.6. See [0.7.6](/fluid/releases/0.7.6#binding-fields-encryption-principals-lake-formation-bucket-policy).

---

## 5. `build`: *how the product is produced*

Four patterns, validated conditionally:

| `pattern` | Use when |
|---|---|
| `hybrid-reference` | dbt-style: contract references a model in another repo. A build without a `pattern` counts as this one. |
| `embedded-logic` | The SQL / Python / Spark code lives in the contract itself. |
| `multi-stage` | Multi-step pipeline (bronze → silver → gold) in one product. |
| `acquisition` ⭐ 0.7.3 | Source-aligned ingestion from external systems (Postgres, Salesforce, Kafka, files, …). |

<!-- fluid-check: merge-into=prev -->
```yaml
build:
  pattern: hybrid-reference                    # the logic stands elsewhere, here in a dbt project
  engine:  dbt-bigquery                        # dbt | dbt-<adapter> | sql | python | spark | glue | custom | duckdb | airbyte | meltano | dlt | kafka-connect | debezium | flink ⭐0.7.6 | lakeflow ⭐0.7.7
  repository: https://github.com/company/customer-360
  properties:
    model: customer_profiles
    target: prod                               # as in `dbt --target`
  outputs: [customer_profiles]                 # without it, the build makes every output
```

> 🧭 **`build.properties` has another shape for each `pattern`.** In the schema, these are the definitions `hybridReferencePattern`, `embeddedLogicPattern`, `multiStagePattern` and `acquisitionPattern`. The key is always `properties`.

A product that brings in data from another system uses the pattern `acquisition`. [Section 11](#_11-a-second-contract-data-from-another-system) shows one.

How a build reads Kafka, runs Spark or uses a finished package is [experimental](/fluid/releases/0.7.7#experimental-parts) in 0.7.7.

**When:** any product that is built rather than virtual. Use `build` for one build, or `builds[]` for several, and give each an `id`. Both have the same shape.

---

## 6. `orchestration`: *who actually runs the build?*

<!-- fluid-check: merge-into=prev -->
```yaml
orchestration:
  engine: airflow                              # required — airflow | dagster | prefect | kubeflow | custom | none
  mode: generated                              # generated | manual | hybrid
  generateOnChange: true
  airflow:
    dagId: customer_360                        # optional since 0.7.7
    dagConfig: { schedule: "0 2 * * *", catchup: false }
    tasks:
      - taskId: ensure_dataset
        type: provider_action                  # provider_action | fluid_validate | fluid_plan | fluid_apply | fluid_execute | fluid_verify | fluid_dq_check | bash | python | sensor | …
        provider: gcp                          # aws | gcp | azure | snowflake | databricks | kafka | kubernetes | local | custom
        action: bq.ensure_dataset              # <service>.<action>
        params: { project: company-data, dataset: gold_customer, location: europe-west1 }
      - taskId: build_profiles
        type: fluid_execute
        params: { contract_path: contract.fluid.yaml }
        dependencies: [ensure_dataset]
```

**What:** how the build is scheduled and run. The top-level `orchestration` key exists from 0.7.2; the same block can sit under `build.execution.orchestration` (from 0.7.1).
**Why:** the orchestrator config used to be the part most likely to drift from the contract. Embedding it keeps "what runs" and "what gets produced" in one file.

> ⚠️ **`orchestration.tasks` is not checked.** `orchestration` is an open object, so a top-level `orchestration.tasks` list — which some FLUID tooling reads — is accepted with **no validation at all**: a typo in it is not reported. What stands in such a list depends on the tool.
>
> Up to 0.7.6, a task with `params` needs both a `type` and an `operator`, such as `operator: ProviderActionOperator`. The rules for `fluid_execute`, `bash` and `python` tasks applied there to a task without one of them, so it was refused. 0.7.7 repairs this.

---

## 7. Governance: `sovereignty`, `accessPolicy`, `governance`, and `exposes[].policy.agentPolicy`

The agentic-era governance layer is mostly 0.7.1 (`sovereignty`, `accessPolicy`, `agentPolicy`), plus the top-level `governance` block (AWS Lake Formation, since 0.7.3; an unrelated `governance` block existed from 0.0.1 to 0.4.0 and was removed in 0.5.7). **Three blocks are top-level (`sovereignty`, `accessPolicy`, `governance`); `agentPolicy` is per-expose** — it lives inside `exposes[].policy.agentPolicy`, not at the root (earlier versions of the 0.7.1 release note showed it at the top level).

<!-- fluid-check: merge-into=prev -->
```yaml
sovereignty:                                   # ⭐ 0.7.1 — where data may live (top-level)
  jurisdiction: EU
  allowedRegions: [europe-west1, europe-west3]
  deniedRegions:  [us-central1]
  dataResidency:  true
  crossBorderTransfer: false
  regulatoryFramework: [GDPR, HIPAA]
  enforcementMode: strict                      # strict | advisory | audit
  validationRequired: true

accessPolicy:                                  # ⭐ 0.7.1 — IAM grants generated from this (top-level)
  grants:
    - principal: "group:data-analytics@company.com"
      permissions: [read, select, query]
      resources:   ["$.exposes[?(@.exposeId=='customer_profiles')]"]   # JSONPath. Without it: every output
    - principal: "serviceAccount:pipeline@project.iam.gserviceaccount.com"
      permissions: [write, insert, update]
      conditions:  { ipRanges: ["10.0.0.0/8"] }

exposes:
  - exposeId: customer_profiles
    # ...
    policy:                                    # exposes[].policy is the expose-level governance block
      authn: iam                               # oidc | oauth2 | api_key | none | custom | iam | jwt
      authz: { readers: ["group:analytics-team@company.com", "group:ml-agents@company.com"] }
      agentPolicy:                             # ⭐ 0.7.1 — who/what AI can read this expose
        allowedModels: [gpt-4, claude-3-opus]
        maxTokensPerRequest: 4096
        maxTokensPerDay: 100000
        # allowedUseCases / deniedUseCases use a CONTROLLED VOCABULARY — not free strings:
        # inference | reasoning | analysis | summarization | classification |
        # embedding | search | qa | code_generation | fine_tuning | training | rag
        allowedUseCases: [inference, qa, rag, summarization]
        deniedUseCases:  [training, fine_tuning]
        canReason:  false                      # allow chain-of-thought reasoning?
        canStore:   false                      # allow caching the data?
        retentionPolicy: { maxRetentionDays: 0, requireDeletion: true }
        auditRequired: true                    # log all AI consumption
        purposeLimitation: "Customer support chatbot only — not for marketing."
```

**Why:** the contract becomes the source of truth for compliance reviewers, and drift between "what the contract says" and "what IAM bindings exist" becomes checkable.

**This contract masks nothing.** The dbt model has to treat `email` and `ssn` itself. `policy.privacy.masking` names columns that the engine treats before the data is stored, and in the reference implementation only an acquisition with DuckDB does that. [Section 11](#_11-a-second-contract-data-from-another-system) shows it.

**`governance.lakeFormation`** (0.7.3) holds settings for a whole AWS account: the administrators (`admins`) and the definitions of tags (`tagDefinitions`). This product runs on Google Cloud, so its contract has no such block. The rights for a single output are in `binding.governance`.

::: danger `governance.lakeFormation.admins` replaces the admin list
`admins` is **authoritative, not additive**. Applying it sets the account's Lake Formation admins to exactly this list, so any admin you do not list is **removed** — including the role or user that runs the apply, after which Lake Formation grants and registrations that need an admin can fail. List every principal that must stay an admin, the deploying identity included. (The 0.7.3–0.7.5 schemas were first published with a description saying the opposite; see the [Changelog](/fluid/schema/changelog#corrections-to-published-schemas).) In the reference implementation, applying this block also clears the account's other data-lake settings that it does not set: the create-database and create-table default permissions, trusted resource owners and parameters. Destroying the emitted `aws_lakeformation_data_lake_settings` resource empties the admin list and resets `CROSS_ACCOUNT_VERSION` to 1. See the field's description in the [schema](/fluid/specs/0.7.7/fluid-spec.html).
:::

Two things came later. Since 0.7.6, `binding.principals` maps the principals named here to the identities of each platform, `authz.rowFilters` limits the rows that a principal reads, and the schema says what `columnRestrictions` means: `deny` beats `allow`, and a restriction never grants access. Since 0.7.7, a restriction can name a `tag` in place of `columns`.

> ⭐ **0.7.4 — runtime enforcement.** When an expose also carries an [`mcp` block](#mcp-0-7-4-opt-this-expose-into-the-mcp-output-port-gateway), the `agentPolicy` above stops being passive metadata: an MCP gateway that implements 0.7.4, such as the reference implementation's, enforces `allowedModels` / `deniedModels` and `allowedUseCases` / `deniedUseCases` on every read. The `agentPolicy` shape is unchanged — 0.7.4 only changes *when* it bites.

---

## 8. `retention` (0.7.3): *TTLs for everything around the product*

<!-- fluid-check: merge-into=prev -->
```yaml
retention:                                     # ISO-8601 durations; defaults shown
  runState: P30D
  runLogs:  P90D
  lineage:  P365D
  dlq:      P180D
```

**What:** how long the platform retains operational records — run state, run logs, lineage events, dead-letter records. It does not govern the product's data; that is `lifecycle.retention`.
**Why:** before 0.7.3 these settings were scattered across tools. One block in the contract states them once.

---

## 9. `consumers` and `packaging` (0.7.6): *who uses it, and who owns the infrastructure?*

<!-- fluid-check: merge-into=prev -->
```yaml
consumers:                                     # ⭐ 0.7.6 — what is built on this product
  - name: churn_dashboard                      # required
    type: dashboard                            # required — dashboard | notebook | analysis | ml | application
    owner: { team: customer-analytics, email: customer-analytics@company.com }
    exposeIds: [customer_profiles]

packaging:                                     # ⭐ 0.7.6 — who owns buckets, databases and other containers
  mode: isolated                               # isolated: this product makes and owns them | shared: a pool of the platform
  pool: customer-platform                      # the id of the pool. A tool needs it as soon as one container is shared
  containers:
    dataset: shared                            # another mode for one kind of container
```

**What:** `consumers` names the dashboards, notebooks and applications that depend on the product. `packaging` says whether the product owns its containers or writes into those of the platform.
**Why:** before a change, you can see who is affected. And a tool knows what it may create and delete.

---

## 10. `lineage`, `schemaEvolution`, `observability`, `machineLearning`, `environments`, `lifecycle`, `docs`

You need these blocks less often, and all of them are optional:

- **`lineage`** — `granularity` (`table_level` | `field_level`), `upstream[]` (with optional `fieldMappings`) and `downstream[]`.
- **`schemaEvolution`** — `strategy` (`semantic_versioning` | `date_based` | `sequential`), `compatibility` (`backward_compatible` | `forward_compatible` | `full_compatible` | `breaking`) and `changePolicy`.
- **`observability`** (per expose) — `metrics`, `onBreach` actions, `defaultSLIs`, and (0.7.3+) `alert` channels.
- **`machineLearning`** — `enabled`, `framework` (`mlflow` | `kubeflow` | `sagemaker` | `vertex_ai` | `custom`), `models[]`.
- **`environments`** — per-environment overrides of `metadata` and `exposes`.
- **`lifecycle`** — `state: preview | active | deprecated | retired`, `retention` (an ISO-8601 duration) and `deprecationPolicy` (`noticePeriod`, `contact`, `replacement`). Note that `preview` here is a *product's* state; it has nothing to do with preview *schema versions*. Since 0.7.6, the `lifecycle` of an output also takes `expire: true`. It deletes data older than `retention`, in S3, in BigQuery tables and, since 0.7.7, in plain Snowflake tables. In S3, it replaces all other lifecycle rules of the bucket, and on a `shared` bucket the owner of the pool has to hold the rule. On a BigQuery table that exists already, it replaces the table. A Snowflake table needs the date column in `binding.location.partitionBy`.
- **`docs`** — `homepage`, `runbook`, `dictionary`, `changeLog`.
- **`extensions`** (0.7.3+) — settings for a tool or a vendor. The schema does not check them.
- **`alerts`** and **`privacy`** (0.7.7) — [experimental](/fluid/releases/0.7.7#experimental-parts): messages about scheduled runs, and rules for releases of the data.

For the field-by-field detail on each, see the generated reference: [`specs/0.7.7/fluid-spec.html`](/fluid/specs/0.7.7/fluid-spec.html).

---

## 11. A second contract: *data from another system*

The contract above builds on other products. A source-aligned product brings in data from outside, with the pattern `acquisition` (0.7.3). This is a contract of its own:

```yaml
fluidVersion: "0.7.7"
kind: DataProduct
id:   crm.bronze.customers
name: "CRM customers"
metadata:
  owner: { team: data-platform, email: data-platform@company.com }
  layer: Bronze
  productType: SDP                             # source-aligned

exposes:
  - exposeId: customers
    kind: table
    contract:
      schema:
        - { name: customer_id, type: STRING, required: true, tags: [primary-key] }
        - { name: email,       type: STRING, sensitivity: tokenized, tags: [pii] }
        - { name: updated_at,  type: TIMESTAMP }
    policy:
      privacy:
        masking:                               # the engine does it before the data is stored: in the reference implementation, only DuckDB
          - { column: email, strategy: tokenize }   # needs a key of 32 bytes or more in FLUID_PII_TOKENIZATION_KEY, or the build is refused
    binding:
      platform: gcp
      format:   bigquery_table
      location: { project: company-data, dataset: crm_raw, table: customers, region: europe-west1 }

build:
  pattern: acquisition
  engine:  duckdb                              # duckdb | airbyte | meltano | dlt | kafka-connect | debezium
  capabilities: [full_refresh, schema_discovery, at_least_once]   # what the build asks of its engine
  properties:
    source:
      kind: postgres
      mode: full_refresh                       # full_refresh | incremental_append | incremental_dedup | incremental_merge | cdc | streaming
      connection:
        host: crm-db.company.com
        port: 5432
        database: crm
        user: fluid_reader
        secretRef: "vault://secret/crm#password"   # the place of the password, never the password: vault://…#field, env://NAME, …
      streams: [public.customers]
    sink:
      format: bigquery_table                   # iceberg | delta | parquet | csv | json | snowflake_table | bigquery_table | redshift_table | duckdb_table
      partitionBy: ["day(updated_at)"]         # texts, not the objects of binding.icebergConfig.partitionSpec
    delivery:
      guarantee: at_least_once                 # at_most_once | at_least_once | exactly_once
      idempotencyKey: "{run_id}:{stream}:{record_pk}"
      dlq:                                     # where records go that cannot be stored
        enabled: true
        sink: { format: parquet, location: "gs://company-dlq/customers/" }
        maxRecordsBeforeAbort: 10000
    schemaEvolution:
      policy: evolve_safe                      # strict | discover_and_freeze | evolve_safe | evolve_all
      onAddedColumn: include                   # include | warn | fail
      onRemovedColumn: warn                    # drop | warn | fail
      onTypeChange: fail                       # cast | warn | fail
    preLand: [dlp_scan]                        # only with duckdb: looks at a sample of the stored rows, and names columns that look like personal data
    duckdb:                                    # each engine has its settings under its own name
      extensions: [postgres]
```

Airbyte, Meltano, Kafka Connect and Debezium also have a `deployment`, which says who runs the engine (`embedded`, `bring-your-own` or `managed`). For Airbyte and Kafka Connect, `image_signature` says how the image of the connector is checked. [0.7.3](/fluid/releases/0.7.3) has an example.

---

## Reading order recommendation

If you've never written a FLUID contract:

1. Skim §1–§4 here (identity → metadata → consumes → exposes).
2. Copy the [Minimal Valid Contract](/fluid/schema/minimal-contract) and run it.
3. Walk through the [**Examples**](/fluid/examples/) — each example adds one block from this anatomy until you reach a production-grade source-aligned acquisition product.
4. Use the [**Cheatsheet**](/fluid/schema/cheatsheet) as a lookup table when you're authoring.
5. Drop into the generated [`fluid-spec.html`](/fluid/specs/0.7.7/fluid-spec.html) for exact types and enums.
