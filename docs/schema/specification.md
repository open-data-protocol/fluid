---
pageClass: wide-tables
---

# FLUID Specification

::: tip Versions
**Latest stable: 0.7.7.** This page specifies the structure of a FLUID document as defined by the **0.7.7** JSON Schema. For every version's schema and generated field-by-field reference, see [**Versions**](/fluid/schema/versions).
:::

FLUID (Federated Layered Universal Build Interchange Definition) is an open, declarative specification for **data products**, written in YAML or JSON and kept in version control. It is not a platform or a single tool: it is a shared language that tools read to build, deploy, govern and serve a data product.

A FLUID document describes one data product: what it **consumes** (its inputs), what it **exposes** (its output ports, each with a contract and a binding to where the data lives), how it is **built**, and the policies around it — access, sovereignty, AI-agent use, retention. This page is for anyone implementing a FLUID-aware tool or checking that one conforms.

**What defines conformance.** The published JSON Schemas define which documents are valid FLUID documents, and the [conformance corpus](https://github.com/open-data-protocol/fluid/blob/main/tests/README.md) pins that behaviour case by case, so that "FLUID-conformant" can be checked without any particular implementation ([GOVERNANCE.md](https://github.com/open-data-protocol/fluid/blob/main/GOVERNANCE.md)). [`data-product-forge`](/fluid/concepts/forge-cli) is the reference implementation: implementation #1 under test, not the referee. Where this page and a schema disagree, the schema is authoritative and this page is wrong.

---

## Core principles

- **Data as a product** — data is a first-class asset with an owner, a versioned interface and a machine-readable contract.
- **Declarative, not imperative** — a document states the desired end state; FLUID-aware tools decide how to reach it.
- **Contracts as code** — schema, quality, build and policy live in version-controlled files, so they can be checked automatically.
- **Federated ownership** — data products are owned by the domain teams that know the data.

---

## Documents and files

A FLUID document is a single YAML or JSON object. **The file name is not normative.** Pages on this site name files `*.fluid.yml`; the reference implementation scaffolds and looks for `contract.fluid.yaml`. Either is fine.

## Validation semantics

A FLUID document is validated against the published JSON Schema whose version matches its `fluidVersion`. Every published schema declares `"$schema": "https://json-schema.org/draft/2020-12/schema"`, so JSON Schema Draft 2020-12 defines the meaning of every keyword except where this section says otherwise.

### `format` is an annotation, never an assertion

A validator **MUST NOT** reject a FLUID document solely because a string does not match the `format` named for it. A validator **MAY** surface the mismatch as a warning, and a governance or linting layer built on FLUID **MAY** treat it as an error of its own; neither affects whether the document is a valid FLUID document.

The consequence is worth stating plainly rather than leaving for a reader to discover: **a document that validates is not thereby guaranteed to carry a well-formed `metadata.owner.email`.** Three formats appear across the published schemas — `uri`, `date-time` and `email` — and all three are descriptive.

This is the Draft 2020-12 default, and FLUID keeps it for two reasons of its own.

The first is that conformance must not depend on which validator you run. `format` vocabularies are optional in Draft 2020-12 and implementations differ widely in which formats they recognise and what they pull in to check them. Were FLUID to make `format` assertive, the same document could be conformant in one language and non-conformant in another, which would defeat the purpose of publishing a conformance corpus at all.

The second is that the choice is not symmetric. Declaring `format` assertive would invalidate documents that are valid today. That is a narrowing. [GOVERNANCE.md](https://github.com/open-data-protocol/fluid/blob/main/GOVERNANCE.md) forbids it between stable versions, except to protect secrets or access, and `scripts/check-compat.py` checks this on every pull request. Annotation-only is therefore the only reading available to a pre-1.0 specification that has already published many schema versions. A future version may add assertive checking behind a new, opt-in keyword; it may not retroactively sharpen this one.

Implementations that do want to assert formats are served by the conformance corpus rather than left to guess: the cases that depend on assertion live in [`tests/optional/`](https://github.com/open-data-protocol/fluid/tree/main/tests/optional), separated from the core tier for exactly this reason, and `conformance/run.py` runs them under a format-asserting validator.

### FLUID's own `format` field is unrelated

FLUID defines a **field** named `format` in several places — `exposes[].binding.format` (`bigquery_table`, `snowflake_table`, `gcs_file`, …) and the `format` keys in the acquisition blocks. These are ordinary FLUID fields constrained by `enum`, and `enum` **is** assertive: a `binding.format` outside the enumerated set makes the document invalid.

The collision of names is unfortunate and is called out here because it is easy to read "`format` is an annotation" as applying to them. It does not. The sentence above is about the JSON Schema *keyword*; this paragraph is about a FLUID *field* that happens to share its spelling.

### The declared `fluidVersion` selects the schema

Because the schema is chosen by the document's own `fluidVersion`, a later schema accepting an earlier `fluidVersion` value is not a verdict on documents that declare that earlier version. The 0.7.7 schema's `fluidVersion` enum lists `"0.7.3"` to `"0.7.7"`; a document declaring `"0.7.6"` is still validated against the 0.7.6 schema, so it cannot use a field that only 0.7.7 defines. See [Choosing `fluidVersion`](/fluid/schema/versions#choosing-fluidversion).

### Known interoperability issue: one `pattern` is not an ECMA-262 regular expression

Draft 2020-12 says a `pattern` SHOULD be a valid ECMA-262 regular expression. In the 0.7.2 to 0.7.6 schemas, the second alternative of the column `type` (`$defs/column/properties/type`) begins with the inline flag `(?i)`, which ECMA-262 does not have: JavaScript's `RegExp` rejects it as an invalid group. Python's `re`, which the conformance tooling in this repository uses, accepts it and matches case-insensitively. A validator that compiles patterns as ECMA-262 may therefore refuse that pattern, or the schema, where a Python-based validator does not. 0.7.7 has the pattern without the flag, so a validator in JavaScript can load it. The older schemas keep it, because a published stable schema does not change.

---


## Composing a document from several files

FLUID defines **one document**. The standard does not define how a document may be assembled from several files; any such mechanism is **implementation-defined**, and nothing in this section is normative.

What follows from the rest of this specification:

1. **A composed root is not a FLUID document.** The published schemas have no `$ref` property in a document, and the root object and most nested objects are closed (`additionalProperties: false`), so a file that stands in `{ $ref: ... }` for a block fails validation. Splitting a valid contract into fragments with the reference implementation's `fluid split` and validating the root file directly against the schema gives errors such as `Additional properties are not allowed ('$ref' was unexpected)`.
2. **Validate the resolved document.** Conformance is a property of the single document a composition mechanism produces. Resolve first, then validate that result against the schema of its `fluidVersion`.

### How the reference implementation composes contracts (non-normative)

`data-product-forge` resolves `$ref` nodes before it validates, plans or applies a contract, so the rest of its pipeline sees one document. As of data-product-forge 0.18:

- A `$ref` node is an object whose only key is `$ref`; its value is a path to a YAML or JSON file, resolved relative to the file that contains it, optionally followed by `#` and an [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901) JSON Pointer. A referenced YAML file must hold an object, not a list. Same-document refs (`#/...`) are left as written; cycles and nesting deeper than 20 levels are errors.
- **Refs are confined to the root contract's directory tree.** A ref that resolves outside it — through `..` or a symlink — is refused, as are absolute paths and URLs (`https://`, `file://`, `s3://`, …). Setting `FLUID_REF_ROOT` (or passing `ref_root=` to the loader) widens the root to a directory that contains the contract, for monorepos that share fragments; a `FLUID_REF_ROOT` that does not contain the contract is ignored with a `ref_root_env_ignored` warning.
- `fluid split` turns a single-file contract into a root plus a `fragments/` directory (`fragments/exposes/<exposeId>.yaml`, `fragments/builds/<id>.yaml`, `fragments/sovereignty.yaml`, `fragments/access-policy.yaml`); `fluid bundle` resolves a root back into one document.
- Its `.fluid/` directories hold the tool's own runtime state (receipts, run records, staging data), which its generated `.gitignore` partly excludes from version control. They are not a place for contract fragments.

Details: [Composing a contract from fragments](https://agenticstiger.github.io/forge_docs/concepts/contract-refs.html), [`fluid split`](https://agenticstiger.github.io/forge_docs/cli/split.html) and [`fluid bundle`](https://agenticstiger.github.io/forge_docs/cli/bundle.html) in the reference implementation's documentation.

---

## 1. Document structure (0.7.7)

The tables name every member of the objects that they are about. A script takes the type and the requirement from the 0.7.7 schema, and a check compares them on every pull request. The [generated reference](/fluid/specs/0.7.7/fluid-spec.html) has every object with all its rules, and the [Cheatsheet](/fluid/schema/cheatsheet) says since which version a member exists.

- **Closed** means `additionalProperties: false`: a member that the table does not list makes the document invalid.
- **Required** is ✅ when the member is always required. *One of* means that one of several members is required, and *sometimes* that it depends on another member. The text at the table says on which. In a list of members, ✅ marks those that are always required there.
- A **default** is what a tool takes when the member is not there, but the object that it belongs to is. The schema only names it: a validator does not fill it in.
- An [experimental](/fluid/releases/0.7.7#experimental-parts) part works, but a later version can change or move it.
- An **identifier** matches `^[A-Za-z0-9_][A-Za-z0-9_.-]*[A-Za-z0-9_]$`, or is a single letter, digit or underscore. A **duration** is an ISO-8601 duration in whole numbers, such as `P30D` or `PT15M`. A **version** is a semantic version such as `1.4.0`. A **tag** matches `^[a-z0-9][a-z0-9-]*[a-z0-9]$`, or is a single small letter or digit.

### 1.1 Root

The root object is **closed**. A document can have one `build` or several `builds[]`. The schema also accepts both, or none.

<!-- fields: . -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `fluidVersion` | `0.7.3` \| `0.7.4` \| `0.7.5` \| `0.7.6` \| `0.7.7` | ✅ | The version of the schema that the document declares. It selects the schema that the document is validated against. |
| `kind` | `DataProduct` \| `MLPipeline` | ✅ | What the contract describes. |
| `id` | `identifier` | ✅ | The globally unique id of the product, such as `finance.gold.customer_360`. |
| `name` | `string` | ✅ | The name of the product, for people. |
| `metadata` | `object` | ✅ | Ownership and classification (§1.2). |
| `exposes` | `object[]` | ✅ | The outputs of the product (§1.3). |
| `version` | `version` | | The version of the contract as a whole, such as `1.4.0`. |
| `description` | `string` \| `object`: `purpose`, `usage`, `limitations` | | What the product is, as a text or as an object with three parts. |
| `domain` | `string` | | The business domain, such as HR or Finance. |
| `consumes` | `object[]` | | The inputs from other data products (§1.4). |
| `build` | `object` | | How the product is made (§1.5). |
| `builds` | `object[]` | | Several builds for one product (§1.5). |
| `orchestration` | `object` | | Scheduling and the settings of a workflow engine (§1.6). |
| `consumers` | `object[]`: `name` ✅, `label`, `type` ✅, `owner`, `url`, `maturity`, `description`, `exposeIds`, `audience` (experimental), `clearance` (experimental) | | What is built on this product, such as dashboards and notebooks. |
| `accessPolicy` | `object`: `grants` | | Who gets access to the product (§1.7). |
| `sovereignty` | `object` | | Jurisdiction and where the data may be (§1.7). |
| `governance` | `object`: `lakeFormation` | | Settings for a whole AWS account, for Lake Formation (§1.7). |
| `retention` | `object`: `runState`, `runLogs`, `lineage`, `dlq` | | How long the records about the runs are kept. The data itself has `lifecycle.retention`. |
| `packaging` | `object`: `mode`, `pool`, `poolManifest`, `containers` | | Who owns the containers, such as buckets and databases. |
| `lifecycle` | `object`: `state`, `retention`, `deprecationPolicy`, `tags`, `labels` | | The state of the product, how long its data is kept, and what happens at its end. |
| `lineage` | `object`: `granularity`, `upstream`, `downstream`, `tags`, `labels` | | Where the data comes from and where it goes. |
| `schemaEvolution` | `object`: `strategy`, `compatibility`, `changePolicy`, `tags`, `labels` | | How the schema of the product may change. |
| `machineLearning` | `object`: `enabled`, `framework`, `models`, `tags`, `labels` | | The models, for a contract of the kind `MLPipeline`. |
| `environments` | `map` of `object`: `metadata`, `exposes`, `tags`, `labels` | | What differs in an environment, such as dev or prod. |
| `docs` | `object`: `homepage`, `runbook`, `dictionary`, `changeLog`, `tags`, `labels` | | Links to the documentation of the product. |
| `extensions` | `object` | | Settings for a tool or a vendor. An open object: the schema does not check it. |
| `alerts` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object`: `sla`, `defaults`, `routes` | | Who hears about runs that fail, are tried again, succeed or are late. |
| `privacy` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object`: `unit`, `maxRho`, `formalDpRequired`, `minimumCell`, `sensitiveColumns` | | The rules for releases of this product's data. |
| `tags` | `tag[]` | | Words to find and group the product. Each stands there once. |
| `labels` | `map<string, string>` | | Names with values, for tools. |

### 1.2 `metadata`

**Closed.** `owner` is required. The schema requires no member of `owner`, so `owner: {}` is valid.

<!-- fields: metadata -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `owner` | `object`: `team`, `email`, `slack`, `oncall` | ✅ | Who is responsible for the product. `email` has `format: email`, which is an annotation (see [Validation semantics](#validation-semantics)). |
| `layer` | `string` | | The layer. Any text: `Bronze`, `Silver` and `Gold` are a convention. With `productType`, both must agree: `Bronze` with `SDP`, `Silver` with `ADP`, `Gold` with `CDP`. The schema does not check this. |
| `productType` | `SDP` \| `ADP` \| `CDP` | | Source-aligned (`SDP`), aggregated (`ADP`) or consumption-aligned (`CDP`). |
| `classification` | `public` \| `internal` \| `confidential` \| `restricted` | | How sensitive the product is, for catalogs and access policies. |
| `experimental` | `string[]` | | The unfinished features that the contract opts into, by name. |
| `team` | `object`: `name`, `members` | | The team behind the product. |
| `createdAt` | `string` (date-time) | | When the data product was created, such as `2024-03-15T09:00:00Z`. |
| `businessContext` | `object`: `domain`, `subdomain`, `businessCapability`, `valueStream` | | The place of the product in the business. |
| `provenance` | `object`: `schema_version`, `kind`, `generated_at`, `generated_by` | | How the contract was generated. A tool writes this. |
| `tags` | `tag[]` | | Tags. |

### 1.3 `exposes[]`: outputs

Each output is **closed**. An output of the kind `data_profile` requires `profile` and `version`. Every other output requires `contract`.

<!-- fields: exposes[] -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `exposeId` | `identifier` | ✅ | The id of the output, unique within the product. |
| `kind` | `table` \| `view` \| `api` \| `file` \| `stream` \| `topic` \| `feature_store` \| `model` \| `vector` \| `graph` \| `time_series` \| `data_profile` (experimental) \| `other` | ✅ | What the output is. |
| `binding` | `object` | ✅ | Where the output is (§1.3.4). |
| `contract` | `object` | sometimes | The columns or the API, and the promises (§1.3.1). |
| `title` | `string` | | The name of the output, for people. |
| `description` | `string` | | What the output is, in words. |
| `version` | `version` | sometimes | The version of the output. Required for a `data_profile`. |
| `producer` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object`: `kind` ✅, `system`, `description` | | What writes the output, when nothing in this contract does. Only for a topic or a stream. |
| `policy` | `object` | | Who may use the output and how (§1.3.5). |
| `qos` | `object`: `availability`, `freshnessSLO`, `dataLossSLO`, `latencyP95`, `completenessTarget`, `errorBudget`, `tags`, `labels` | | The service levels that the publisher promises. |
| `semantics` | `object`: `name`, `description`, `defaultAggTimeDimension`, `entities`, `relationships`, `measures`, `dimensions`, `metrics`, `tags`, `labels` | | The business meaning: entities, measures, dimensions and metrics. |
| `mcp` | `object`: `sampling`, `classification` | | Serves the output to AI agents over the Model Context Protocol (MCP). An empty block does nothing. |
| `lifecycle` | `object`: `state`, `retention`, `expire`, `deprecationPolicy`, `tags`, `labels` | | The state of the output, and how long its data is kept. `expire: true` deletes data older than `retention`: in S3, in BigQuery tables and in plain Snowflake tables. In S3, it replaces all other lifecycle rules of the bucket, and on a `shared` bucket it does nothing. On a BigQuery table that exists already, it replaces the table. A Snowflake table needs the date column in `location.partitionBy`. |
| `observability` | `object`: `metrics`, `onBreach`, `defaultSLIs`, `alert`, `tags`, `labels` | | What is measured while the output is in use, and who gets a message. |
| `docs` | `object`: `homepage`, `runbook`, `dictionary`, `changeLog`, `tags`, `labels` | | Links to the documentation of the output. |
| `crawler` | `object`: `name`, `role`, `schedule`, `classifiers`, `schemaChangePolicy` | | An AWS Glue crawler that finds the schema of files in S3. |
| `iceberg` | `object`: `writeFormat`, `snapshotRetention`, `compaction`, `maintenance` (experimental) | | How an Iceberg table is looked after, such as its old snapshots. |
| `profile` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object`: `source` ✅, `entity`, `window` ✅, `columns` ✅, `families` ✅, `quantiles`, `pairs`, `groupBy`, `sequence`, `disclosure` ✅, `announce` | sometimes | Statistics about another output. Required for a `data_profile`, and only for that. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

The schema cannot compare two outputs. So it accepts two with the same `exposeId`, although consumers could not tell them apart.

#### 1.3.1 `contract`

**Closed.** It contains `schema` or `openapiRef`, or both.

<!-- fields: exposes[].contract -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `schema` | `object[]` | one of | The columns (§1.3.2). |
| `openapiRef` | `string` (uri) | one of | The address of an OpenAPI document, for an API. |
| `id` | `string` | | An id for this contract that stays when names change. Two outputs cannot share one. |
| `dq` | `object`: `rules`, `monitoring`, `tags`, `labels` | | The rules for the quality of the data (§1.3.3). |
| `quality` | `object[]`: `rule` ✅, `expression` ✅, `severity` ✅ | | Quality rules as SQL expressions, a shorter form of `dq.rules`. |
| `schemaPolicy` | `strict` \| `discover_and_freeze` \| `evolve_safe` \| `evolve_all`, default `strict` | | Which changes of the schema are accepted: none (`strict`), none after the first run (`discover_and_freeze`), new columns (`evolve_safe`) or all (`evolve_all`). |
| `schemaSignature` | `string` | | A digest of the schema: `sha256:` and 64 hexadecimal digits. |
| `guarantees` | `object`: `compatibility`, `evolution` | | What the publisher promises about changes. |
| `invariants` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object[]`: `id` ✅, `description`, `check`, `derive`, `expr`, `aggregate`, `dependency`, `when`, `severity`, `mustBe`, `mustBeLessThan`, `mustBeLessOrEqualTo`, `mustBeGreaterThan`, `mustBeGreaterOrEqualTo`, `mustBeBetween`, `unit` | | Rules about valid data, in an expression language. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

#### 1.3.2 `contract.schema[]`: a column

**Closed.** `type` is one of 79 names, such as `string`, `int64`, `numeric`, `timestamp` or `json`. Capital and small letters count as the same. Three more names have several words: `double precision`, `timestamp with time zone` and `timestamp without time zone`. A type can have parameters after its whole name: `varchar(255)`, `decimal(10,2)`, `enum(small, large)`. Any other type is refused.

<!-- fields: exposes[].contract.schema[] -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `name` | `string` | ✅ | The name of the column. |
| `type` | one of 79 values \| another text in a fixed form | ✅ | The type of the values, such as `string`, `int64` or `decimal(18,4)`. Capital and small letters count as the same. |
| `required` | `boolean` | | Whether there must always be a value. |
| `description` | `string` | | What the column holds, in words. |
| `sensitivity` | `none` \| `internal` \| `confidential` \| `restricted` \| `pii` \| `phi` \| `cleartext` \| `treated` \| `anonymized` \| `pseudonymized` \| `tokenized` \| `encrypted` | | How sensitive the values are, or how they were treated. |
| `semanticType` | `string` | | What the values are, such as `email` or `phone`. |
| `businessName` | `string` | | The name of the column for people in the business. |
| `businessDefinition` | `string` | | What the column means in the business. |
| `validationRules` | `object[]`: `type`, `constraint`, `message` | | Limits for the values, such as a range. |
| `quality` | `object[]`: `id`, `type`, `metric`, `arguments`, `query`, `engine`, `implementation`, `dimension`, `description`, `severity`, `unit` | | Quality rules for this column, in the shape of the Open Data Contract Standard (ODCS). In an ODCS export, they take the place of the rules that the other settings of the column give. |
| `fields` | `object[]` | | The columns inside a struct. |
| `element` | `object`: `type` ✅, `required`, `fields`, `element`, `key`, `value` | | The type of the elements of an array. |
| `key` | `object`: `type` ✅, `required`, `fields`, `element`, `key`, `value` | | The type of the keys of a map. |
| `value` | `object`: `type` ✅, `required`, `fields`, `element`, `key`, `value` | | The type of the values of a map. |
| `identifierFormat` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object[]`: `prefixes`, `mask` ✅ | | The formats that an identifier can have. |
| `placeholders` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object`: `values`, `prefixes`, `mustBe`, `mustBeLessThan`, `mustBeLessOrEqualTo`, `mustBeGreaterThan`, `mustBeGreaterOrEqualTo`, `mustBeBetween`, `unit` | | Stand-ins for a real value that is not known yet, such as `TBD_0042`. The column's own checks skip them, and all other rules count them. A text that means "no value" is not one. |
| `sharedAttribute` | [experimental](/fluid/releases/0.7.7#experimental-parts) `string` | | An attribute in which several columns have to agree. |
| `protobuf` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object`: `field` ✅ | | The number of the field, when the topic is written as Protobuf. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

A struct has its columns in `fields`, an array the type of its elements in `element`, and a map its types in `key` and `value`. The schema does not check that these members fit the `type`.

#### 1.3.3 `contract.dq.rules[]`

**Closed.** A rule of the type `condition` requires `check` and takes no `selector` and no `window`. Its `threshold` is a share from 0 to 1, its `operator` is not `!=`, and its `id` begins with a letter and has only letters, digits and `_`. Every other rule takes no `check`, `when` or `group`.

<!-- fields: exposes[].contract.dq.rules[] -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `id` | `string` | ✅ | The name of the rule. |
| `type` | `freshness` \| `completeness` \| `uniqueness` \| `valid_values` \| `accuracy` \| `schema` \| `anomaly_detection` \| `drift_detection` \| `condition` (experimental) | ✅ | What the rule is about. 0.7.7 defines only `condition` (§1.8). |
| `severity` | `info` \| `warn` \| `error` \| `critical` | ✅ | How serious a failure is. |
| `selector` | `string` | | What the rule looks at, such as the name of a column. |
| `threshold` | `number` | | The number that the measured value is compared with. |
| `operator` | `>=` \| `>` \| `<=` \| `<` \| `==` \| `!=` | | How it is compared. |
| `window` | `duration` | | The time window of the rule, such as `PT15M`. |
| `description` | `string` | | What the rule says, in words. |
| `check` | [experimental](/fluid/releases/0.7.7#experimental-parts) `string` | sometimes | The condition. Required for the type `condition`, and only allowed there. |
| `when` | [experimental](/fluid/releases/0.7.7#experimental-parts) `string` | | The rows that a condition is about. |
| `group` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object`: `by` ✅, `orderBy`, `summaries` ✅ | | The groups of rows that a condition compares. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

#### 1.3.4 `binding`

**Closed.** No member of `location` is required by the schema. With the platform `gcp` or `aws`, the names in `encryption.kms` and `principals` have the form of that platform.

<!-- fields: exposes[].binding -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `platform` | `gcp` \| `aws` \| `azure` \| `snowflake` \| `databricks` \| `kafka` \| `confluent` \| `local` \| `kubernetes` \| `postgres` \| `pgvector` \| `other` | ✅ | The platform that holds or serves the output. |
| `format` | `bigquery_table` \| `snowflake_table` \| `snowflake_view` \| `gcs_file` \| `s3_file` \| `http_api` \| `grpc_api` \| `pubsub_topic` \| `kafka_topic` \| `delta_table` \| `iceberg` \| `parquet` \| `csv` \| `json` \| `redshift_table` \| `redshift_serverless` \| `redshift_external_schema` \| `postgres_table` \| `athena_table` \| `glue_table` \| `pgvector_table` \| `other` | ✅ | The form of the output on this platform. |
| `location` | `object` | ✅ | The address on the platform. |
| `icebergConfig` | `object`: `writeVersion`, `fileFormat`, `partitionSpec`, `sortOrder`, `properties` | | Settings of an Iceberg table. |
| `vectorConfig` | `object`: `dimensions` ✅, `embeddingModel`, `vectorType`, `indexType`, `distanceMetric`, `table`, `sourceKeyColumn`, `hnsw`, `ivfflat` | | Settings for vectors, for the platform `pgvector`. |
| `properties` | `object`: `registry` (experimental) | | More settings for the platform. An open object. On a Kafka topic, it also has `topic` (experimental). |
| `governance` | `object`: `lakeFormation` | | Rights for this output in AWS Lake Formation. Settings for the whole account are in the top-level `governance`. |
| `packaging` | `object`: `mode`, `pool`, `poolManifest`, `containers` | | Who owns the containers of this output. It wins over the top-level `packaging`. |
| `encryption` | `object`: `kms` | | How stored data is encrypted, in S3 or BigQuery. A later change of `kms` can make data in S3 unreadable, and replaces a table in BigQuery. |
| `principals` | `map` of `string` \| `string[]` | | Which user or role on the platform stands for a principal of the contract. With this block, each principal that the contract names for this output must be in it, or it is refused. An empty list gives it nothing here. |
| `serialization` | `object`: `value`, `key` | | How the messages of a topic are written. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

`location` is closed too:

<!-- fields: exposes[].binding.location -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `account` | `string` | | The id of the cloud account. |
| `project` | `string` | | The id of the Google Cloud project. |
| `dataset` | `string` | | The BigQuery dataset, or the database. |
| `database` | `string` | | The database. |
| `schema` | `string` | | The schema in the database. |
| `table` | `string` | | The table. |
| `bucket` | `string` | | The bucket. |
| `path` | `string` | | The path of a file or an object. |
| `gateway` | `string` | | The API gateway. |
| `host` | `string` | | The host. For Kafka, the bootstrap servers. |
| `baseUrl` | `string` (uri) | | The first part of the address of an API. |
| `topic` | `string` | | The Kafka or Pub/Sub topic. |
| `subscription` | `string` | | The Pub/Sub subscription. |
| `region` | `string` | | The region of the cloud. |
| `zone` | `string` | | The zone in the region. |
| `environment_id` | `string` | | The Confluent Cloud environment, such as `env-xxxxx`. |
| `kafka_cluster_id` | `string` | | The Confluent Cloud cluster, such as `lkc-xxxxx`. |
| `confluent_role_arn` | `string` | | The AWS role with which Confluent Tableflow writes to your bucket. |
| `stream` | `string` | | The Amazon Kinesis stream. |
| `namespace` | `string` | | The Redshift Serverless namespace. |
| `workgroup` | `string` | | The Redshift Serverless workgroup. |
| `iam_role_arn` | `string` | | The AWS role of the Redshift Serverless namespace. |
| `external_schema` | `string` | | The external schema in Redshift. |
| `glue_database` | `string` | | The AWS Glue database behind the external schema. |
| `catalog` | `string` | | The Iceberg catalog of the table. On AWS, a catalog other than `glue` gets no Glue table and no Glue grant. |
| `warehouse` | `string` | | The warehouse of the Iceberg catalog: an address in an object store, or its name in a REST catalog. |
| `uri` | `string` | | The address of an Iceberg REST catalog. |
| `partitionBy` | `string[]` | | The columns that divide an Iceberg table. For a BigQuery or Snowflake table with `lifecycle.expire`: the one date or timestamp column that tells how old a row is. Careful: rows that are too old when they arrive do not stay. |

#### 1.3.5 `policy`

**Closed.** It stands beside `contract`, not in it.

<!-- fields: exposes[].policy -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `authn` | `oidc` \| `oauth2` \| `api_key` \| `none` \| `custom` \| `iam` \| `jwt` | | How a user or a program proves who it is. |
| `authz` | `object`: `readers`, `writers`, `columnRestrictions`, `tags`, `labels`, `rowFilters` | | Who may read and write, and which columns and rows. |
| `authz.readers` | `string[]` | | Who may read the output, such as `group:analysts`. |
| `authz.writers` | `string[]` | | Who may write the output. |
| `authz.columnRestrictions` | `object[]`: `principal`, `columns`, `tag`, `access`, `tags`, `labels`, `mask` | | Who may read certain columns, named one by one or by a tag. `deny` beats `allow`, and a restriction never grants access. |
| `authz.rowFilters` | `object[]`: `principal` ✅, `name`, `where` ✅, `description` | | Which rows a principal may read, with one filter for each principal. A reader that no filter names reads every row. |
| `privacy` | `object`: `masking`, `contributorKey` (experimental), `sensitiveSums` (experimental), `perturbation` (experimental), `rowLevelPolicy`, `tags`, `labels` | | How columns are treated, and which rows can be read. |
| `privacy.masking` | `object[]`: `column` ✅, `strategy` ✅, `params`, `tags`, `labels` | | The columns to treat before the data is stored, and how. The engine of the build has to do it. In the reference implementation, only an acquisition with DuckDB does, and its MCP gateway leaves these columns out. |
| `privacy.masking[].params` | `object`: `saltEnv`, `keyEnv`, `keepFirst`, `keepLast`, `family` (experimental), `secretEnv` (experimental), `secretKeyring` (experimental), `minPercent` (experimental), `maxPercent` (experimental), `minDays` (experimental), `maxDays` (experimental) | | The settings of the strategy. `mask` takes `keepFirst` and `keepLast`, `hash` takes `saltEnv`, and `tokenize` and `encrypt` take `keyEnv`. `saltEnv` and `keyEnv` name a variable of the environment that begins with `FLUID_PII_`. |
| `privacy.rowLevelPolicy` | `object`: `expression` ✅, `tags`, `labels` | | A condition on the rows, as an `expression` for the platform. |
| `classification` | `Public` \| `Internal` \| `Confidential` \| `Restricted` | | How sensitive the data of the output is. |
| `agentPolicy` | `object` | | Which AI models may use the data, and for what. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

A column restriction names either `columns` or a `tag`. A tool refuses a `tag` that no column carries, because it would protect nothing. The restriction should also name a `principal`: the schema does not require one, and does not say what a restriction without one means. With `access: mask` it requires `mask`, and `mask` goes with no other `access`. A column that any restriction names is restricted: `deny` takes the right to read it away, and `allow` leaves it only to the principals that an `allow` names. With `mask`, the principal reads the columns masked by the platform. `deny` beats `allow` and `mask`, and `mask` beats `allow` for the principal that it names. A restriction never grants access.

`agentPolicy` is closed, except for its member `retentionPolicy`. It exists only for an output, not at the root:

<!-- fields: exposes[].policy.agentPolicy -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `allowedModels` | `string[]` | | The AI models that may read the output, such as `gpt-4`. Small letters only. An empty list allows none. |
| `deniedModels` | `string[]` | | The AI models that may not. This list beats `allowedModels`. |
| `maxTokensPerRequest` | `integer` ≥ 1 | | The most tokens for one request. |
| `maxTokensPerDay` | `integer` ≥ 1 | | The most tokens for one day. |
| `allowedUseCases` | list of `inference` \| `reasoning` \| `analysis` \| `summarization` \| `classification` \| `embedding` \| `search` \| `qa` \| `code_generation` \| `fine_tuning` \| `training` \| `rag` | | What the data may be used for. |
| `deniedUseCases` | list of `inference` \| `reasoning` \| `analysis` \| `summarization` \| `classification` \| `embedding` \| `search` \| `qa` \| `code_generation` \| `fine_tuning` \| `training` \| `rag` | | What it may not be used for. |
| `canReason` | `boolean`, default `false` | | Whether an agent may use the data to reason in several steps. |
| `canStore` | `boolean`, default `false` | | Whether an AI system may keep the data. |
| `retentionPolicy` | `object`: `maxRetentionDays`, `requireDeletion` | | How long an AI system may keep the data, and whether it must delete it. It must, unless `requireDeletion` is `false`. |
| `auditRequired` | `boolean`, default `true` | | Whether each use by AI is recorded. |
| `purposeLimitation` | `string` | | The allowed purpose, in words. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

### 1.4 `consumes[]`: inputs

**Closed.** Each entry names the other product and one of its outputs. `upstreamWorkspace` requires `upstreamDigest`.

<!-- fields: consumes[] -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `productId` | `identifier` | ✅ | The `id` of the other product. |
| `exposeId` | `identifier` | ✅ | The output of the other product. |
| `versionConstraint` | `version range` | | The versions that this product accepts, such as `^2.0.0`. |
| `contractVersion` | `version` | | The exact version that this product was built with. |
| `contractId` | `string` | | The own id of the other contract, for a product that was not made with FLUID. |
| `qosExpectations` | `object`: `freshnessMax`, `maxStaleness`, `minCompleteness`, `tags`, `labels` | | The service levels that this product needs. |
| `requiredPolicies` | `string[]` | | The policies that the input must have, by name. |
| `purpose` | `string` | | Why this product reads the input. |
| `upstreamWorkspace` | `string` | | The other data mesh that owns the input. It needs `upstreamDigest`. |
| `upstreamDigest` | `string` | sometimes | The digest of the other contract: `sha256:` and 64 hexadecimal digits. Required with `upstreamWorkspace`. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

### 1.5 `build` and `builds[]`

**Closed.** No member is required.

<!-- fields: build -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `id` | `identifier` | | The id of the build. Give one to each of several builds. |
| `description` | `string` | | What the build does. |
| `pattern` | `hybrid-reference` \| `embedded-logic` \| `multi-stage` \| `acquisition`, default `hybrid-reference` | | How the build is described. It selects the shape of `properties`. |
| `engine` | `dbt` \| `sql` \| `python` \| `spark` \| `glue` \| `custom` \| `duckdb` \| `airbyte` \| `meltano` \| `dlt` \| `kafka-connect` \| `debezium` \| `flink` \| `lakeflow` \| `dbt-…`, default `dbt` | | What runs the build. `dbt` can name its adapter, as in `dbt-databricks`. For the pattern `acquisition`, name one of `duckdb`, `airbyte`, `meltano`, `dlt`, `kafka-connect` and `debezium`. |
| `capabilities` | list of `full_refresh` \| `incremental_append` \| `incremental_dedup` \| `incremental_merge` \| `cdc` \| `streaming` \| `schema_discovery` \| `schema_evolution` \| `dlp_scan` \| `at_most_once` \| `at_least_once` \| `exactly_once` | | What the build asks of its engine. |
| `repository` | `string` | | Where the code is. |
| `properties` | `object` | | The settings of the pattern, see below. |
| `execution` | `object`: `trigger`, `runtime`, `retries`, `notifications`, `orchestration` | | When and where the build runs. |
| `execution.trigger` | `object`: `type`, `schedule`, `event`, `condition`, `datasets`, `datasetsOperator`, `cron`, `timezone`, `timetable` | | What starts a run. |
| `execution.runtime` | `object`: `resources`, `timeout`, `environment`, `platform`, `executor`, `image`, `serviceAccount` | | Where the build runs, and what it needs there. |
| `execution.runtime.resources` | `object`: `cpu`, `memory`, `disk`, `computeClass` (experimental) | | What the run gets, such as `cpu` and `memory`. |
| `execution.retries` | `object`: `maxAttempts`, `backoffStrategy`, `initialDelay`, `maxDelay` | | How often a failed run is tried again, and how long to wait. |
| `execution.notifications` | `object[]`: `type`, `target`, `condition` | | Who gets a message about a run. |
| `outputs` | `identifier[]` | | The `exposeId` of each output that the build makes. Without it, the build makes all of them. |
| `dependencies` | `object[]`: `buildId`, `condition` | | The builds that this one waits for. |
| `transformations` | `object[]`: `name` ✅, `model`, `outputs`, `tags`, `labels` | | An older way to name models. Use `properties`. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

A trigger of the type `continuous` takes no `cron`, `schedule`, `datasets`, `event` or `timetable`.

`properties` has the shape that `pattern` names. A build without a `pattern` counts as `hybrid-reference`. Each shape is closed.

With `hybrid-reference`, the build refers to a model that is kept elsewhere, such as in a dbt project:

<!-- fields: build.properties(hybrid-reference) -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `model` | `string` | ✅ | The model that makes the output, by name or path, such as a dbt model. |
| `target` | `string` | | The dbt target, as in `dbt --target`. When the dbt profile does not have it, the build runs on the default target of the profile. |
| `select` | `string` \| `string[]` | | The dbt nodes to run, as in `dbt --select`. |
| `models` | `string` \| `string[]` | | An older name for `select`. |
| `vars` | `object` | | Values for the variables of dbt. |
| `materializations` | `map` of `table` \| `view` \| `incremental` \| `ephemeral` | | How each result is kept. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

With `embedded-logic`, the logic stands in the document. `sql` is required, except in some builds with an experimental `stream` or `package` (see [the rule](/fluid/releases/0.7.7#sql-or-a-stream)):

<!-- fields: build.properties(embedded-logic) -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `sql` | `string` | sometimes | The logic, as text. Required, except in some builds with an experimental `stream` or `package`: on managed Flink, and on Spark with a `mapping` or a `package`. |
| `language` | `sql` \| `flink_sql` \| `pyspark` \| `scala` \| `python` \| `r` | | The language of the logic. |
| `parameters` | `object`: `spark` (experimental) | sometimes | Settings for the engine. Required when a `stream` or a `package` takes the place of `sql`. |
| `stream` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object`: `kind` ✅, `topic` ✅, `format` ✅, `schema` ✅, `key`, `metadata`, `registry`, `trigger`, `watermark`, `checkpoint`, `startingOffsets`, `maxOffsetsPerTrigger`, `deadLetter` | sometimes | The Kafka stream that the build reads. Required with a `mapping`. |
| `mapping` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object`: `explode`, `columns` | | How the records of the stream become rows. |
| `package` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object`: `uri` ✅, `sha256` ✅, `entryPoint` ✅, `arguments`, `deadLetter` | | A finished PySpark package that runs in place of `sql`. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

With `multi-stage`, the build has several stages. A stage without a `pattern` has the pattern `hybrid-reference` by default:

<!-- fields: build.properties(multi-stage) -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `stages` | `object[]`: `name`, `pattern`, `properties`, `dependsOn`, `outputs`, `tags`, `labels` | | The stages of the build. |
| `orchestration` | `object`: `parallelism`, `retryPolicy` | | How the stages run. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

With `acquisition`, the build brings in data from another system. The settings of an engine stand under its name:

<!-- fields: build.properties(acquisition) -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `source` | `object`: `kind` ✅, `connection`, `mode` ✅, `cursor_field`, `watermark`, `streams`, `reader` | ✅ | Where the data comes from. `kind` and `mode` are required. |
| `sink` | `object`: `changes` (experimental), `format`, `catalog`, `partitionBy`, `catalogAuth` | | The form in which the data is stored. |
| `delivery` | `object`: `guarantee`, `idempotencyKey`, `dlq` | | What is promised about each record, and where bad records go. |
| `schemaEvolution` | `object`: `policy`, `onAddedColumn`, `onRemovedColumn`, `onTypeChange`, `sourceFingerprint` | | What happens when the schema of the source changes. When `policy` and a member such as `onTypeChange` say different things, the stricter one counts. |
| `preLand` | list of `dlp_scan` \| `tokenize_pii` \| `quality_gate` \| `emit_lineage_input` | | Extra steps of a build with DuckDB, and of no other engine. `dlp_scan` and `tokenize_pii` look at a sample of the rows that are stored already, and name the columns that look like personal data. No step changes a value: `policy.privacy.masking` does. |
| `quality` | `object`: `gates`, `onError`, `anomalies` | | Checks before the data is stored. |
| `cost` | `object`: `budget`, `chargeback` | | A budget, and who pays. |
| `catalog` | `object`: `register`, `documentation` | | Catalogs that list the output. |
| `concurrency` | `object`: `lock` | | What happens when two runs meet. |
| `lineage` | `object`: `emit` | | Whether the lineage is reported. |
| `duckdb` | `object`: `extensions` | | Settings for DuckDB. |
| `airbyte` | `object`: `connector_image`, `version`, `normalization`, `image_signature`, `deployment` | | Settings for Airbyte. |
| `meltano` | `object`: `tap`, `project_dir`, `deployment` | | Settings for Meltano. |
| `dlt` | `object`: `source_module`, `pipeline_name` | | Settings for dlt. |
| `debezium` | `object`: `connector_class`, `snapshot_mode`, `deployment` | | Settings for Debezium. |
| `kafka-connect` | `object`: `connector_class`, `connector_name`, `tasks_max`, `schema_registry`, `sink_connector_name`, `sink_connector_config`, `image_signature`, `deployment`, `iceberg_sink_enabled`, `sink_topics`, `iceberg_catalog_overrides`, `streamingSink` | | Settings for Kafka Connect, also for its Iceberg sink. |

A document must not contain a password or a token. The schema says so at `connection.password` and `auth.token`, and still accepts a text there. A `secretRef` names the place where the secret is: `env://DB_PASSWORD`, `file:///run/secrets/db`, `vault://secret/crm#password`. Each scheme has a [form](/fluid/releases/0.7.7#secret-references) of its own, also `aws-sm`, `gcp-sm` and `azure-kv`, and the schema checks it.

### 1.6 `orchestration`

<!-- fields: orchestration -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `engine` | `airflow` \| `dagster` \| `prefect` \| `kubeflow` \| `custom` \| `none` | ✅ | What runs the workflow. |
| `mode` | `generated` \| `manual` \| `hybrid`, default `generated` | | Who writes the workflow: a tool, people, or both. |
| `generateOnChange` | `boolean`, default `true` | | Whether it is written again when the contract changes. |
| `airflow` | `object` | | Settings for Airflow. |
| `dagster` | `object` | | Settings for Dagster. |
| `prefect` | `object` | | Settings for Prefect. |

The object is **open**: it does not set `additionalProperties`. So a member that the table does not list, such as a list `orchestration.tasks`, is accepted **without being checked**. `airflow` and its tasks are open too, but the members in these tables are checked:

<!-- fields: orchestration.airflow -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `dagId` | `string` | | The id of the DAG: letters, digits, `_`, `.` and `-`. Airflow takes at most 250. |
| `dagConfig` | `object`: `description`, `schedule`, `startDate`, `endDate`, `catchup`, `maxActiveRuns`, `dagRunTimeout`, `defaultArgs`, `tags`, `onSuccessCallback`, `onFailureCallback`, `slaCallback` | | Settings of the DAG, such as its schedule. |
| `taskDefaults` | `object`: `retries`, `retryDelay`, `executionTimeout`, `pool`, `queue`, `priority`, `triggerRule`, `errorHandling` | | Settings for all tasks. A task can have its own. |
| `tasks` | `object[]`: `taskId` ✅, `type`, `operator`, `provider`, `action`, `buildStepRef`, `dependencies`, `params`, `produces`, `dataProductDependencies`, `overrides`, `doc`, `docMd`, `uiColor`, `uiFgcolor`, `xcom`, `accessControl`, `costEstimate` | | The tasks, see below. An empty list is refused. |
| `sensors` | `object[]`: `taskId` ✅, `sensorType` ✅, `params`, `pokInterval`, `timeout`, `mode`, `dependencies` | | Tasks that wait for something, such as a file. |
| `taskGroups` | `object[]`: `groupId` ✅, `description`, `tasks` | | Groups of tasks. |
| `poolPerOutputTable` | [experimental](/fluid/releases/0.7.7#experimental-parts) `boolean`, default `false` | | Whether two DAGs that write one table wait for each other. |
| `taskRunner` | [experimental](/fluid/releases/0.7.7#experimental-parts) `object`: `kind`, `image`, `release` | | Where a scheduled task runs. |

A task of the type `provider_action` requires `provider`, `action` and `params`. Three other types require something when the task has `params`: `fluid_execute` requires `contract_path`, `bash` requires `bash_command` or `command`, and `python` requires `python_callable` or `callable`. The [Cheatsheet](/fluid/schema/cheatsheet#orchestration-airflow-tasks) lists the members of a task.

### 1.7 Access and governance

`accessPolicy` is closed and has one member, `grants[]`. Each grant is closed:

<!-- fields: accessPolicy.grants[] -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `principal` | `string` | ✅ | Who gets access, such as `group:analysts@example.com`. |
| `permissions` | list of `read` \| `select` \| `query` \| `write` \| `insert` \| `update` \| `delete` \| `create` \| `admin` \| `manage` | | What they may do. |
| `resources` | `string[]` | | The outputs that it is about, as JSONPath. Without it, all of them. An empty list means none. |
| `conditions` | `object` | | When it holds, such as from which addresses. An open object, so check that your tool enforces what you write. |

`sovereignty` is closed:

<!-- fields: sovereignty -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `jurisdiction` | `EU` \| `US` \| `UK` \| `CA` \| `AU` \| `JP` \| `CN` \| `IN` \| `BR` \| `Global` \| `Multi-Region` | | The jurisdiction in which the data is stored and processed. |
| `allowedRegions` | `string[]` | | The cloud regions that are allowed. |
| `deniedRegions` | `string[]` | | The cloud regions that are not. This list beats `allowedRegions`. |
| `dataResidency` | `boolean`, default `true` | | Whether the data has to stay in the jurisdiction, at rest and in transit. |
| `crossBorderTransfer` | `boolean`, default `false` | | Whether the data may leave the jurisdiction. |
| `transferMechanisms` | list of `SCCs` \| `BCRs` \| `Adequacy` \| `DPF` \| `Consent` \| `Derogation` | | The legal ways to do that. |
| `regulatoryFramework` | list of `GDPR` \| `CCPA` \| `CPRA` \| `HIPAA` \| `PIPEDA` \| `LGPD` \| `PDPA` \| `POPIA` \| `DPA` \| `APPI` | | The laws that apply. |
| `enforcementMode` | `strict` \| `advisory` \| `audit`, default `strict` | | What happens when a binding breaks a rule: the deployment is blocked (`strict`), there is a warning (`advisory`), or it is only recorded (`audit`). |
| `validationRequired` | `boolean`, default `true` | | Whether the location of each output is checked before the deployment. |
| `tags` | `tag[]` | | Tags. |
| `labels` | `map<string, string>` | | Labels. |

`governance.lakeFormation` is closed:

<!-- fields: governance.lakeFormation -->
| Member | Type | Required | Meaning |
|---|---|:-:|---|
| `admins` | `string[]` | | The administrators, as ARNs. Read the warning below. |
| `tagDefinitions` | `map` of `string[]` | | The keys of tags, each with its allowed values. The deployment creates these tags, so nothing else may create them. |

`admins` is **authoritative**: applying it replaces the account's list of Lake Formation administrators. The schema's description adds that applying it also clears the account's create-database and create-table default permissions, trusted resource owners and parameters, and that destroying the emitted `aws_lakeformation_data_lake_settings` resource empties the list and resets `CROSS_ACCOUNT_VERSION` to 1.

### 1.8 What 0.7.7 leaves open

0.7.7 names some things and does not define them. A tool decides. Three examples: what the types of quality rules measure (all but `condition`), what a rule says about an output without rows, and what the severity `warn` changes in an acquisition build. The first preview of 0.8.0 defines them: see [what gets a meaning](/fluid/releases/from-0.7.7-to-0.8.0#what-gets-a-meaning) and [fields that were unclear](/fluid/releases/from-0.7.7-to-0.8.0#fields-that-were-unclear). This page does not take these definitions over, because they are not part of 0.7.7.

---

## Further reading

- [Anatomy](/fluid/schema/anatomy) — a guided tour of the blocks, with examples.
- [Cheatsheet](/fluid/schema/cheatsheet) — one row per field.
- [Changelog](/fluid/schema/changelog) — what changed in each version.
- *FLUID Data Products* (book) is [available on Amazon](https://amzn.eu/d/ikMlWNV).
