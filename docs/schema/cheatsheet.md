---
pageClass: wide-tables
---

# Schema Cheatsheet

The fields of FLUID **0.7.7**, the latest stable version: what each one is for, whether it is required, the version that brought it, and its type or values.

> 🧭 For a guided tour with context per block, read the [**Schema Anatomy**](/fluid/schema/anatomy).
> 📚 For every field with all its rules, see [`specs/0.7.7/fluid-spec.html`](/fluid/specs/0.7.7/fluid-spec.html).

How to read the tables:

- **Required** is ✅ when the field is always required in its object, "one of" when one of several fields is, and "sometimes" when it depends on something else. The text then says on what.
- **Default** is what a tool takes when the field is not there, but the object that it belongs to is. A validator does not fill it in.
- **Since** is the version from which the field has been in the schema without a gap. A contract that uses the field names this version or a later one in `fluidVersion`. Contracts before 0.5.7 had another shape (see the [Changelog](/fluid/schema/changelog#before-0-7-1-history-before-the-compatibility-promise)).
- **Experimental** parts work, but a later version can change or move them. The [release notes](/fluid/releases/0.7.7#experimental-parts) list them all.
- **An object without a table of its own** shows its members in the last column. ✅ marks those that are always required in it. A version marks those that came later than the field.
- **`tags` and `labels`** are allowed in most objects. The tables leave them out, except the first one.

Most objects are closed: a field that the schema does not know makes the contract invalid. Some are open, and there the schema does not notice a wrong name. These are mainly the trigger, the runtime and the retries of a build, the connection and the engine settings of an acquisition, and nearly everything about orchestration.

---

## Top-level fields

<!-- fields: . -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `fluidVersion` | The version of FLUID that the contract is written for. It decides which schema checks it. See [Choosing `fluidVersion`](/fluid/schema/versions#choosing-fluidversion). | ✅ | 0.0.1 | `0.7.3` \| `0.7.4` \| `0.7.5` \| `0.7.6` \| `0.7.7` |
| `kind` | What the contract describes. | ✅ | 0.0.1 | `DataProduct` \| `MLPipeline` |
| `id` | The id of the product, such as `gold.hr.employee_360_v1`. It never changes. | ✅ | 0.0.1 | `identifier` |
| `name` | The name of the product, for people. | ✅ | 0.0.1 | `string` |
| `metadata` | Facts about the product as a whole: who owns it, its layer, its type. | ✅ | 0.0.1 | `object` |
| `exposes` | The outputs of the product: what others can use, such as a table, an API or a stream. | ✅ | 0.0.1 | `object[]` |
| `version` | The version of the contract as a whole, such as `1.4.0`. | | 0.7.7 | `version` |
| `description` | What the product is, as a text or as an object with three parts. | | 0.0.1 | `string` \| `object`: `purpose` (0.7.6), `usage` (0.7.6), `limitations` (0.7.6) |
| `domain` | The business domain, such as HR or Finance. | | 0.0.1 | `string` |
| `consumes` | The inputs that come from other data products. | | 0.0.1 | `object[]` |
| `build` | How the product is made. | | 0.0.1 | `object` |
| `builds` | Several builds for one product, with the same fields as `build`. | | 0.5.7 | `object[]` |
| `orchestration` | When and by which orchestrator the build runs. An open object, see [below](#orchestration). | | 0.7.2 | `object` |
| `consumers` | What is built on this product, such as dashboards and notebooks. | | 0.7.6 | `object[]` |
| `accessPolicy` | Who gets access to the product. | | 0.7.1 | `object`: `grants` |
| `sovereignty` | Where the data must stay, and which laws apply to it. | | 0.7.1 | `object` |
| `governance` | Settings for a whole AWS account, for Lake Formation. | | 0.7.3 | `object`: `lakeFormation` |
| `retention` | How long the records about the runs are kept. The data itself has `lifecycle.retention`. | | 0.7.3 | `object` |
| `packaging` | Who owns the containers, such as buckets and databases. | | 0.7.6 | `object` |
| `lifecycle` | The state of the product, how long its data is kept, and what happens at its end. | | 0.5.7 | `object` |
| `lineage` | Where the data comes from and where it goes. | | 0.5.7 | `object` |
| `schemaEvolution` | How the schema of the product may change. | | 0.5.7 | `object` |
| `machineLearning` | The models, for a contract of the kind `MLPipeline`. | | 0.5.7 | `object` |
| `environments` | What differs in an environment, such as dev or prod. | | 0.5.7 | `map` of `object` |
| `docs` | Links to the documentation of the product. | | 0.5.7 | `object` |
| `extensions` | Settings for a tool or a vendor. An open object. | | 0.7.3 | `object` |
| `alerts` | Who hears about runs that fail, are tried again, succeed or are late. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object`: `sla`, `defaults`, `routes` |
| `privacy` | The rules for releases of this product's data. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object`: `unit`, `maxRho`, `formalDpRequired`, `minimumCell`, `sensitiveColumns` |
| `tags` | Words to find and group the product: small letters, digits and hyphens. | | 0.5.7 | `tag[]` |
| `labels` | Names with values, for tools. | | 0.5.7 | `map<string, string>` |

## `metadata`

`metadata` is required, and inside it only `owner` is. The schema requires **no** member of `owner`, so `owner: {}` validates. Name at least a `team`.

<!-- fields: metadata without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `owner` | Who is responsible for the product. | ✅ | 0.0.1 | `object`: `team`, `email`, `slack`, `oncall` |
| `layer` | The layer. Any text: `Bronze`, `Silver` and `Gold` are a convention. With `productType`, both must agree: `Bronze` with `SDP`, `Silver` with `ADP`, `Gold` with `CDP`. The schema does not check this. | | 0.0.1 | `string` |
| `productType` | Source-aligned (`SDP`), aggregated (`ADP`) or consumption-aligned (`CDP`). | | 0.7.3 | `SDP` \| `ADP` \| `CDP` |
| `classification` | How sensitive the product is, for catalogs and access policies. | | 0.7.3 | `public` \| `internal` \| `confidential` \| `restricted` |
| `experimental` | The unfinished features that the contract opts into, by name. | | 0.7.3 | `string[]` |
| `team` | The team behind the product. | | 0.7.6 | `object`: `name`, `members` |
| `team.members` | The people on the team. Each needs a `username`. | | 0.7.6 | `object[]`: `username` ✅, `name`, `role`, `email` |
| `createdAt` | When the data product was created, such as `2024-03-15T09:00:00Z`. | | 0.5.7 | `string` (date-time) |
| `businessContext` | The place of the product in the business. | | 0.5.7 | `object`: `domain`, `subdomain`, `businessCapability`, `valueStream` |
| `provenance` | How the contract was generated. A tool writes this. | | 0.7.2 | `object`: `schema_version`, `kind`, `generated_at`, `generated_by` |

---

## `exposes[]`

<!-- fields: exposes[] without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `exposeId` | The id of the output. Consumers and builds use it. | ✅ | 0.5.7 | `identifier` |
| `kind` | What the output is. | ✅ | 0.5.7 | `table` \| `view` \| `api` \| `file` \| `stream` \| `topic` \| `feature_store` \| `model` \| `vector` \| `graph` \| `time_series` \| `data_profile` (experimental) \| `other` |
| `binding` | Where the output is: the platform, the format and the address. | ✅ | 0.5.7 | `object` |
| `contract` | What a consumer can rely on: the columns or the API, and the promises. Required, except for a `data_profile`. | sometimes | 0.5.7 | `object` |
| `title` | The name of the output, for people. | | 0.5.7 | `string` |
| `description` | What the output is, in words. | | 0.7.2 | `string` |
| `version` | The version of the output. Required for a `data_profile`. | sometimes | 0.5.7 | `version` |
| `producer` | What writes the output, when nothing in this contract does. Only for a topic or a stream. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object`: `kind` ✅, `system`, `description` |
| `policy` | Who may use the output and how, and how its data is protected. It stands beside `contract`, not in it. | | 0.5.7 | `object` |
| `qos` | The service levels that the publisher promises. | | 0.5.7 | `object` |
| `semantics` | The business meaning: entities, measures, dimensions and metrics. | | 0.7.2 | `object` |
| `mcp` | Serves the output to AI agents over the Model Context Protocol (MCP). An empty block does nothing. | | 0.7.4 | `object`: `sampling`, `classification` |
| `mcp.sampling.maxRows` | The most rows that an agent gets as a sample. Without it: 100. | | 0.7.4 | `integer` ≥ 1 |
| `mcp.classification.dataClass` | Tells an agent how to handle the data. Only a hint: `policy.agentPolicy` decides about access. | | 0.7.4 | `public` \| `internal` \| `confidential` \| `restricted` |
| `lifecycle` | The state of the output, and how long its data is kept. | | 0.5.7 | `object`: `state`, `retention`, `expire` (0.7.6), `deprecationPolicy` |
| `lifecycle.retention` | How long the data of the output is kept, such as `P7Y`. Only a statement, unless `expire` is `true`. | | 0.5.7 | `duration` |
| `lifecycle.expire` | Whether data older than `retention` is deleted: in S3, in BigQuery tables and, since 0.7.7, in plain Snowflake tables. In S3, it replaces all other lifecycle rules of the bucket, and on a `shared` bucket it does nothing. On a BigQuery table that exists already, it replaces the table. A Snowflake table needs the date column in `location.partitionBy`. | | 0.7.6 | `boolean`, default `false` |
| `observability` | What is measured while the output is in use, and who gets a message. | | 0.5.7 | `object`: `metrics`, `onBreach`, `defaultSLIs`, `alert` (0.7.3) |
| `docs` | Links to the documentation of the output. | | 0.5.7 | `object` |
| `crawler` | An AWS Glue crawler that finds the schema of files in S3. | | 0.7.2 | `object`: `name`, `role`, `schedule`, `classifiers`, `schemaChangePolicy` |
| `iceberg` | How an Iceberg table is looked after, such as its old snapshots. | | 0.7.2 | `object`: `writeFormat`, `snapshotRetention`, `compaction`, `maintenance` (0.7.7, experimental) |
| `profile` | Statistics about another output. Required for a `data_profile`, and only for that. | sometimes | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object`: `source` ✅, `entity`, `window` ✅, `columns` ✅, `families` ✅, `quantiles`, `pairs`, `groupBy`, `sequence`, `disclosure` ✅, `announce` |

### `exposes[].contract`

<!-- fields: exposes[].contract without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `schema` | The columns, for a table, a view or a file. | one of | 0.5.7 | `object[]` |
| `openapiRef` | The address of an OpenAPI document, for an API. | one of | 0.5.7 | `string` (uri) |
| `id` | An id for this contract that stays when names change. Two outputs cannot share one. | | 0.7.6 | `string` |
| `dq` | The rules for the quality of the data. | | 0.5.7 | `object`: `rules`, `monitoring` |
| `quality` | Quality rules as SQL expressions, a shorter form of `dq.rules`. | | 0.7.2 | `object[]`: `rule` ✅, `expression` ✅, `severity` ✅ |
| `schemaPolicy` | Which changes of the schema are accepted: none (`strict`), none after the first run (`discover_and_freeze`), new columns (`evolve_safe`) or all (`evolve_all`). | | 0.7.3 | `strict` \| `discover_and_freeze` \| `evolve_safe` \| `evolve_all`, default `strict` |
| `schemaSignature` | A digest of the schema: `sha256:` and 64 hexadecimal digits. | | 0.5.7 | `string` |
| `guarantees` | What the publisher promises about changes. | | 0.5.7 | `object`: `compatibility`, `evolution` |
| `guarantees.compatibility` | Which changes the publisher promises not to make. | | 0.5.7 | `none` \| `patch` \| `minor` \| `backward` \| `forward` \| `strict` |
| `invariants` | Rules about valid data, in an expression language. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object[]`: `id` ✅, `description`, `check`, `derive`, `expr`, `aggregate`, `dependency`, `when`, `severity`, `mustBe`, `mustBeLessThan`, `mustBeLessOrEqualTo`, `mustBeGreaterThan`, `mustBeGreaterOrEqualTo`, `mustBeBetween`, `unit` |

### `exposes[].contract.schema[]`: a column

<!-- fields: exposes[].contract.schema[] without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `name` | The name of the column. | ✅ | 0.5.7 | `string` |
| `type` | The type of the values, such as `string`, `int64` or `decimal(18,4)`. Capital and small letters count as the same. | ✅ | 0.5.7 | one of 79 values \| another text in a fixed form |
| `required` | Whether there must always be a value. | | 0.5.7 | `boolean` |
| `description` | What the column holds, in words. | | 0.5.7 | `string` |
| `sensitivity` | How sensitive the values are, or how they were treated. | | 0.5.7 | `none` \| `internal` \| `confidential` \| `restricted` \| `pii` \| `phi` \| `cleartext` \| `treated` \| `anonymized` \| `pseudonymized` \| `tokenized` \| `encrypted` |
| `semanticType` | What the values are, such as `email` or `phone`. | | 0.5.7 | `string` |
| `businessName` | The name of the column for people in the business. | | 0.5.7 | `string` |
| `businessDefinition` | What the column means in the business. | | 0.5.7 | `string` |
| `validationRules` | Limits for the values, such as a range. | | 0.5.7 | `object[]`: `type`, `constraint`, `message` |
| `quality` | Quality rules for this column, in the shape of the Open Data Contract Standard (ODCS). In an ODCS export, they take the place of the rules that the other settings of the column give. | | 0.7.6 | `object[]`: `id`, `type`, `metric`, `arguments`, `query`, `engine`, `implementation`, `dimension`, `description`, `severity`, `unit` |
| `fields` | The columns inside a struct. | | 0.7.7 | `object[]` |
| `element` | The type of the elements of an array. | | 0.7.7 | `object`: `type` ✅, `required`, `fields`, `element`, `key`, `value` |
| `key` | The type of the keys of a map. | | 0.7.7 | `object`: `type` ✅, `required`, `fields`, `element`, `key`, `value` |
| `value` | The type of the values of a map. | | 0.7.7 | `object`: `type` ✅, `required`, `fields`, `element`, `key`, `value` |
| `identifierFormat` | The formats that an identifier can have. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object[]`: `prefixes`, `mask` ✅ |
| `placeholders` | Stand-ins for a real value that is not known yet, such as `TBD_0042`. The column's own checks skip them, and all other rules count them. A text that means "no value" is not one. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object`: `values`, `prefixes`, `mustBe`, `mustBeLessThan`, `mustBeLessOrEqualTo`, `mustBeGreaterThan`, `mustBeGreaterOrEqualTo`, `mustBeBetween`, `unit` |
| `sharedAttribute` | An attribute in which several columns have to agree. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `string` |
| `protobuf` | The number of the field, when the topic is written as Protobuf. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object`: `field` ✅ |

### `exposes[].contract.dq.rules[]`

<!-- fields: exposes[].contract.dq.rules[] without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `id` | The name of the rule. | ✅ | 0.5.7 | `string` |
| `type` | What the rule is about. 0.7.7 defines only `condition`. [0.8 defines the others](/fluid/design/0.8#smaller-changes). | ✅ | 0.5.7 | `freshness` \| `completeness` \| `uniqueness` \| `valid_values` \| `accuracy` \| `schema` \| `anomaly_detection` \| `drift_detection` \| `condition` (experimental) |
| `severity` | How serious a failure is. | ✅ | 0.5.7 | `info` \| `warn` \| `error` \| `critical` |
| `selector` | What the rule looks at, such as the name of a column. | | 0.5.7 | `string` |
| `threshold` | The number that the measured value is compared with. | | 0.5.7 | `number` |
| `operator` | How it is compared. | | 0.5.7 | `>=` \| `>` \| `<=` \| `<` \| `==` \| `!=` |
| `window` | The time window of the rule, such as `PT15M`. | | 0.5.7 | `duration` |
| `description` | What the rule says, in words. | | 0.5.7 | `string` |
| `check` | The condition. Required for the type `condition`, and only allowed there. | sometimes | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `string` |
| `when` | The rows that a condition is about. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `string` |
| `group` | The groups of rows that a condition compares. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object`: `by` ✅, `orderBy`, `summaries` ✅ |

### `exposes[].qos`

<!-- fields: exposes[].qos without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `availability` | The share of the time in which the output can be read, such as `99.9%`. | | 0.5.7 | `percentage` |
| `freshnessSLO` | How old the data may be at most, such as `PT1H`. | | 0.5.7 | `duration` |
| `latencyP95` | 95 of 100 requests are answered within this time, such as `PT2S`. | | 0.5.7 | `duration` |
| `dataLossSLO` | How much data may be lost after a failure, in words, such as `0 rows`. | | 0.5.7 | `string` |
| `completenessTarget` | The share of the data that should be present, from 0 to 1. | | 0.5.7 | `number` 0 to 1 |
| `errorBudget` | The share of errors that is accepted, from 0 to 1. | | 0.5.7 | `number` 0 to 1 |

### `exposes[].semantics`

<!-- fields: exposes[].semantics without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `name` | The name of the semantic model. | | 0.7.2 | `string` |
| `description` | What the model represents. | | 0.7.2 | `string` |
| `defaultAggTimeDimension` | The time dimension that a measure uses when it names none. | | 0.7.2 | `string` |
| `entities` | The keys that join this output with others. | | 0.7.2 | `object[]`: `name` ✅, `type` ✅, `expr`, `description`, `lifecycle` (0.7.7, experimental) |
| `relationships` | Named joins to an output of the contract, written at the side with many rows. | | 0.7.7 | `object[]`: `name` ✅, `to` ✅, `fromColumns` ✅, `toColumns` ✅, `cardinality` ✅, `joinType`, `sharedColumns`, `asOf`, `minChildren` (experimental) |
| `measures` | Values with a function that combines them, such as `sum` or `count`. | | 0.7.2 | `object[]`: `name` ✅, `description`, `agg` ✅, `expr`, `aggParams` (0.7.6), `aggTimeDimension`, `nonAdditiveDimension`, `createMetric` |
| `dimensions` | What the data is grouped by, such as a country or a day. | | 0.7.2 | `object[]`: `name` ✅, `type` ✅, `expr`, `description`, `typeParams` |
| `metrics` | Figures made from measures, such as a ratio. | | 0.7.2 | `object[]`: `name` ✅, `description`, `type` ✅, `measure`, `filter`, `inputMetrics`, `expr`, `numerator`, `denominator`, `owner` |

### `exposes[].policy`

<!-- fields: exposes[].policy without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `authn` | How a user or a program proves who it is. | | 0.5.7 | `oidc` \| `oauth2` \| `api_key` \| `none` \| `custom` \| `iam` \| `jwt` |
| `authz` | Who may read and write, and which columns and rows. | | 0.5.7 | `object`: `readers`, `writers`, `columnRestrictions`, `rowFilters` (0.7.6) |
| `authz.readers` | Who may read the output, such as `group:analysts`. | | 0.5.7 | `string[]` |
| `authz.writers` | Who may write the output. | | 0.5.7 | `string[]` |
| `authz.columnRestrictions` | Who may read certain columns, named one by one or by a tag. `deny` beats `allow`, and a restriction never grants access. | | 0.5.7 | `object[]`: `principal`, `columns`, `tag` (0.7.7), `access`, `mask` (0.7.6) |
| `authz.rowFilters` | Which rows a principal may read, with one filter for each principal. A reader that no filter names reads every row. | | 0.7.6 | `object[]`: `principal` ✅, `name`, `where` ✅, `description` |
| `privacy` | How columns are treated, and which rows can be read. | | 0.5.7 | `object`: `masking`, `contributorKey` (0.7.7, experimental), `sensitiveSums` (0.7.7, experimental), `perturbation` (0.7.7, experimental), `rowLevelPolicy` |
| `privacy.masking` | The columns to treat before the data is stored, and how. The engine of the build has to do it. In the reference implementation, only an acquisition with DuckDB does, and its MCP gateway leaves these columns out. | | 0.5.7 | `object[]`: `column` ✅, `strategy` ✅, `params` |
| `privacy.masking[].strategy` | How the values are changed. A build with `k_anonymity` is refused. | ✅ | 0.5.7 | `mask` \| `hash` \| `tokenize` \| `encrypt` \| `k_anonymity` \| `scale` (experimental) \| `shift` (experimental) \| `permute` (experimental) |
| `privacy.masking[].params` | The settings of the strategy. `mask` takes `keepFirst` and `keepLast`, `hash` takes `saltEnv`, and `tokenize` and `encrypt` take `keyEnv`. `saltEnv` and `keyEnv` name a variable of the environment that begins with `FLUID_PII_`. | | 0.5.7 | `object`: `saltEnv` (0.7.6), `keyEnv` (0.7.6), `keepFirst` (0.7.6), `keepLast` (0.7.6), `family` (0.7.7, experimental), `secretEnv` (0.7.7, experimental), `secretKeyring` (0.7.7, experimental), `minPercent` (0.7.7, experimental), `maxPercent` (0.7.7, experimental), `minDays` (0.7.7, experimental), `maxDays` (0.7.7, experimental) |
| `privacy.rowLevelPolicy` | A condition on the rows, as an `expression` for the platform. | | 0.5.7 | `object`: `expression` ✅ |
| `classification` | How sensitive the data of the output is. | | 0.5.7 | `Public` \| `Internal` \| `Confidential` \| `Restricted` |
| `agentPolicy` | Which AI models may use the data, and for what. See [below](#exposes-policy-agentpolicy). | | 0.7.1 | `object` |

### `exposes[].policy.agentPolicy`

`agentPolicy` belongs to one output. It is not a top-level field. When the output also has an `mcp` block that is not empty, a gateway that implements 0.7.4 enforces the lists of models and uses on every read. The gateway of the reference implementation does.

<!-- fields: exposes[].policy.agentPolicy without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `allowedModels` | The AI models that may read the output, such as `gpt-4`. Small letters only. An empty list allows none. | | 0.7.1 | `string[]` |
| `deniedModels` | The AI models that may not. This list beats `allowedModels`. | | 0.7.1 | `string[]` |
| `maxTokensPerRequest` | The most tokens for one request. | | 0.7.1 | `integer` ≥ 1 |
| `maxTokensPerDay` | The most tokens for one day. | | 0.7.1 | `integer` ≥ 1 |
| `allowedUseCases` | What the data may be used for. | | 0.7.1 | list of `inference` \| `reasoning` \| `analysis` \| `summarization` \| `classification` \| `embedding` \| `search` \| `qa` \| `code_generation` \| `fine_tuning` \| `training` \| `rag` |
| `deniedUseCases` | What it may not be used for. | | 0.7.1 | list of `inference` \| `reasoning` \| `analysis` \| `summarization` \| `classification` \| `embedding` \| `search` \| `qa` \| `code_generation` \| `fine_tuning` \| `training` \| `rag` |
| `canReason` | Whether an agent may use the data to reason in several steps. | | 0.7.1 | `boolean`, default `false` |
| `canStore` | Whether an AI system may keep the data. | | 0.7.1 | `boolean`, default `false` |
| `retentionPolicy` | How long an AI system may keep the data, and whether it must delete it. It must, unless `requireDeletion` is `false`. | | 0.7.1 | `object`: `maxRetentionDays`, `requireDeletion` |
| `auditRequired` | Whether each use by AI is recorded. | | 0.7.1 | `boolean`, default `true` |
| `purposeLimitation` | The allowed purpose, in words. | | 0.7.1 | `string` |

### `exposes[].binding`

<!-- fields: exposes[].binding without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `platform` | The platform that holds or serves the output. | ✅ | 0.5.7 | `gcp` \| `aws` \| `azure` \| `snowflake` \| `databricks` \| `kafka` \| `confluent` \| `local` \| `kubernetes` \| `postgres` \| `pgvector` \| `other` |
| `format` | The form of the output on this platform. | ✅ | 0.5.7 | `bigquery_table` \| `snowflake_table` \| `snowflake_view` \| `gcs_file` \| `s3_file` \| `http_api` \| `grpc_api` \| `pubsub_topic` \| `kafka_topic` \| `delta_table` \| `iceberg` \| `parquet` \| `csv` \| `json` \| `redshift_table` \| `redshift_serverless` \| `redshift_external_schema` \| `postgres_table` \| `athena_table` \| `glue_table` \| `pgvector_table` \| `other` |
| `location` | The address on the platform. See [below](#exposes-binding-location). | ✅ | 0.5.7 | `object` |
| `icebergConfig` | Settings of an Iceberg table. | | 0.7.2 | `object`: `writeVersion`, `fileFormat`, `partitionSpec`, `sortOrder`, `properties` |
| `vectorConfig` | Settings for vectors, for the platform `pgvector`. | | 0.7.5 | `object`: `dimensions` ✅, `embeddingModel`, `vectorType`, `indexType`, `distanceMetric`, `table`, `sourceKeyColumn`, `hnsw`, `ivfflat` |
| `vectorConfig.dimensions` | The length of the vectors, such as 1536. | ✅ | 0.7.5 | `integer` 1 to 16000 |
| `properties` | More settings for the platform. An open object. On a Kafka topic, it also has `topic` (experimental). | | 0.7.2 | `object`: `registry` (0.7.7, experimental) |
| `governance` | Rights for this output in AWS Lake Formation. Settings for the whole account are in the top-level `governance`. | | 0.7.3 | `object`: `lakeFormation` |
| `governance.lakeFormation` | What Lake Formation does for this output: its location, grants, tags, a row filter and masked views. It can also write the policy of the bucket, which replaces all other statements there: for grants to another account, and with `bucketPolicy: all-grantees` for every grant. Only `none` rules that out. | | 0.7.3 | `object`: `registerLocation`, `bucketPolicy` (0.7.6), `grants`, `rowFilter`, `maskedViews` (0.7.6) |
| `packaging` | Who owns the containers of this output. It wins over the top-level `packaging`. | | 0.7.6 | `object` |
| `encryption` | How stored data is encrypted, in S3 or BigQuery. | | 0.7.6 | `object`: `kms` |
| `encryption.kms` | The key: `product` for one of its own, `none` for the default of the cloud, or the name of a key on the platform. Without an `encryption` block, the default of the cloud applies. Careful with a later change: when `product` goes, its key is deleted, and data in S3 can become unreadable. In BigQuery, a new key replaces the table. | | 0.7.6 | `product` \| `none` \| `alias/…` \| `arn:aws…` \| `projects/…`, default `product` |
| `principals` | Which user or role on the platform stands for a principal of the contract. With this block, each principal that the contract names for this output must be in it, or it is refused. An empty list gives it nothing here. | | 0.7.6 | `map` of `string` \| `string[]` |
| `serialization` | How the messages of a topic are written. | | 0.7.6 | `object`: `value`, `key` |
| `serialization.value` | The form of the values. | | 0.7.6 | `json` \| `avro` \| `protobuf` \| `xml` \| `avro-confluent` \| `json-confluent` |
| `serialization.key` | The form of the keys. | | 0.7.6 | `json` \| `avro` \| `protobuf` \| `xml` \| `avro-confluent` \| `json-confluent` |

### `exposes[].binding.location`

The schema requires none of these members. Which ones an output needs depends on its platform and format.

<!-- fields: exposes[].binding.location -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `account` | The id of the cloud account. | | 0.5.7 | `string` |
| `project` | The id of the Google Cloud project. | | 0.5.7 | `string` |
| `dataset` | The BigQuery dataset, or the database. | | 0.5.7 | `string` |
| `database` | The database. | | 0.5.7 | `string` |
| `schema` | The schema in the database. | | 0.5.7 | `string` |
| `table` | The table. | | 0.5.7 | `string` |
| `bucket` | The bucket. | | 0.5.7 | `string` |
| `path` | The path of a file or an object. | | 0.5.7 | `string` |
| `gateway` | The API gateway. | | 0.5.7 | `string` |
| `host` | The host. For Kafka, the bootstrap servers. | | 0.7.6 | `string` |
| `baseUrl` | The first part of the address of an API. | | 0.5.7 | `string` (uri) |
| `topic` | The Kafka or Pub/Sub topic. | | 0.5.7 | `string` |
| `subscription` | The Pub/Sub subscription. | | 0.5.7 | `string` |
| `region` | The region of the cloud. | | 0.5.7 | `string` |
| `zone` | The zone in the region. | | 0.5.7 | `string` |
| `environment_id` | The Confluent Cloud environment, such as `env-xxxxx`. | | 0.7.5 | `string` |
| `kafka_cluster_id` | The Confluent Cloud cluster, such as `lkc-xxxxx`. | | 0.7.5 | `string` |
| `confluent_role_arn` | The AWS role with which Confluent Tableflow writes to your bucket. | | 0.7.5 | `string` |
| `stream` | The Amazon Kinesis stream. | | 0.7.5 | `string` |
| `namespace` | The Redshift Serverless namespace. | | 0.7.5 | `string` |
| `workgroup` | The Redshift Serverless workgroup. | | 0.7.5 | `string` |
| `iam_role_arn` | The AWS role of the Redshift Serverless namespace. | | 0.7.5 | `string` |
| `external_schema` | The external schema in Redshift. | | 0.7.5 | `string` |
| `glue_database` | The AWS Glue database behind the external schema. | | 0.7.5 | `string` |
| `catalog` | The Iceberg catalog of the table. On AWS, a catalog other than `glue` gets no Glue table and no Glue grant. | | 0.7.5 | `string` |
| `warehouse` | The warehouse of the Iceberg catalog: an address in an object store, or its name in a REST catalog. | | 0.7.5 | `string` |
| `uri` | The address of an Iceberg REST catalog. | | 0.7.5 | `string` |
| `partitionBy` | The columns that divide an Iceberg table. For a BigQuery or Snowflake table with `lifecycle.expire`: the one date or timestamp column that tells how old a row is. Careful: rows that are too old when they arrive do not stay. | | 0.7.5 | `string[]` |

---

## `consumes[]`

<!-- fields: consumes[] without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `productId` | The `id` of the other product. | ✅ | 0.5.7 | `identifier` |
| `exposeId` | The output of the other product. | ✅ | 0.5.7 | `identifier` |
| `versionConstraint` | The versions that this product accepts, such as `^2.0.0`. | | 0.5.7 | `version range` |
| `contractVersion` | The exact version that this product was built with. | | 0.7.6 | `version` |
| `contractId` | The own id of the other contract, for a product that was not made with FLUID. | | 0.7.6 | `string` |
| `qosExpectations` | The service levels that this product needs. | | 0.5.7 | `object`: `freshnessMax`, `maxStaleness`, `minCompleteness` |
| `requiredPolicies` | The policies that the input must have, by name. | | 0.5.7 | `string[]` |
| `purpose` | Why this product reads the input. | | 0.5.7 | `string` |
| `upstreamWorkspace` | The other data mesh that owns the input. It needs `upstreamDigest`. | | 0.7.6 | `string` |
| `upstreamDigest` | The digest of the other contract: `sha256:` and 64 hexadecimal digits. Required with `upstreamWorkspace`. | sometimes | 0.7.6 | `string` |

## `consumers[]`

<!-- fields: consumers[] -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `name` | The id of the consumer in this contract. | ✅ | 0.7.6 | `identifier` |
| `type` | What it is. | ✅ | 0.7.6 | `dashboard` \| `notebook` \| `analysis` \| `ml` \| `application` |
| `label` | Its name for people. | | 0.7.6 | `string` |
| `owner` | Who is responsible for it. | | 0.7.6 | `object`: `team`, `email` |
| `url` | Its address. | | 0.7.6 | `string` |
| `maturity` | How mature it is. | | 0.7.6 | `high` \| `medium` \| `low` |
| `description` | What it is used for. | | 0.7.6 | `string` |
| `exposeIds` | The outputs that it reads. Without it, all of them. | | 0.7.6 | `identifier[]` |
| `audience` | Whether the consumer is inside of the organization that owns the data. Without it: `internal`. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `internal` \| `external` |
| `clearance` | The highest classification that the consumer may read in full. Without it, there is no such limit. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `public` \| `internal` \| `confidential` \| `restricted` |

---

## `build` and `builds[]`

A contract can have one `build`, or several `builds[]` with the same fields.

<!-- fields: build without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `id` | The id of the build. Give one to each of several builds. | | 0.5.7 | `identifier` |
| `description` | What the build does. | | 0.5.7 | `string` |
| `pattern` | How the build is described. It decides the shape of `properties`. Without it, a build counts as `hybrid-reference`. | | 0.5.7 | `hybrid-reference` \| `embedded-logic` \| `multi-stage` \| `acquisition`, default `hybrid-reference` |
| `engine` | What runs the build. `dbt` can name its adapter, as in `dbt-databricks`. For the pattern `acquisition`, name one of `duckdb`, `airbyte`, `meltano`, `dlt`, `kafka-connect` and `debezium`. | | 0.5.7 | `dbt` \| `sql` \| `python` \| `spark` \| `glue` \| `custom` \| `duckdb` \| `airbyte` \| `meltano` \| `dlt` \| `kafka-connect` \| `debezium` \| `flink` \| `lakeflow` \| `dbt-…`, default `dbt` |
| `capabilities` | What the build asks of its engine. | | 0.7.3 | list of `full_refresh` \| `incremental_append` \| `incremental_dedup` \| `incremental_merge` \| `cdc` \| `streaming` \| `schema_discovery` \| `schema_evolution` \| `dlp_scan` \| `at_most_once` \| `at_least_once` \| `exactly_once` |
| `repository` | Where the code is. | | 0.5.7 | `string` |
| `properties` | The settings of the pattern, see the next tables. | | 0.5.7 | `object` |
| `execution` | When and where the build runs. | | 0.3.0 | `object`: `trigger`, `runtime`, `retries`, `notifications`, `orchestration` (0.7.1) |
| `execution.trigger` | What starts a run. | | 0.3.0 | `object`: `type`, `schedule`, `event`, `condition`, `datasets` (0.7.1), `datasetsOperator` (0.7.1), `cron` (0.7.1), `timezone` (0.7.1), `timetable` (0.7.1) |
| `execution.trigger.type` | The kind of start. `continuous` is for a build that never ends. It takes no `cron`, `schedule`, `event`, `datasets` or `timetable`. | | 0.3.0 | `schedule` \| `event` \| `manual` \| `dependency` \| `dataset` \| `schedule_and_dataset` \| `timetable` \| `continuous` |
| `execution.runtime` | Where the build runs, and what it needs there. | | 0.3.0 | `object`: `resources`, `timeout`, `environment`, `platform` (0.7.1), `executor` (0.7.1), `image` (0.7.1), `serviceAccount` (0.7.1) |
| `execution.runtime.resources` | What the run gets, such as `cpu` and `memory`. | | 0.3.0 | `object`: `cpu`, `memory`, `disk`, `computeClass` (0.7.7, experimental) |
| `execution.runtime.platform` | The platform that it runs on. | | 0.7.1 | `gcp` \| `aws` \| `azure` \| `local` \| `kubernetes` \| `composer` \| `mwaa` \| `databricks` \| `snowflake` \| `athena` \| `glue` \| `redshift` |
| `execution.retries` | How often a failed run is tried again, and how long to wait. | | 0.3.0 | `object`: `maxAttempts`, `backoffStrategy`, `initialDelay`, `maxDelay` |
| `execution.notifications` | Who gets a message about a run. | | 0.3.0 | `object[]`: `type`, `target`, `condition` |
| `execution.orchestration` | The same block as the top-level [`orchestration`](#orchestration). | | 0.7.1 | `object`: `engine` ✅, `mode`, `generateOnChange`, `airflow`, `dagster`, `prefect` |
| `outputs` | The `exposeId` of each output that the build makes. Without it, the build makes all of them. | | 0.5.7 | `identifier[]` |
| `dependencies` | The builds that this one waits for. | | 0.5.7 | `object[]`: `buildId`, `condition` |
| `transformations` | An older way to name models. Use `properties`. | | 0.5.7 | `object[]`: `name` ✅, `model`, `outputs` |

### `build.properties` with `pattern: hybrid-reference`

<!-- fields: build.properties(hybrid-reference) without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `model` | The model that makes the output, by name or path, such as a dbt model. | ✅ | 0.5.7 | `string` |
| `target` | The dbt target, as in `dbt --target`. When the dbt profile does not have it, the build runs on the default target of the profile. | | 0.7.2 | `string` |
| `select` | The dbt nodes to run, as in `dbt --select`. | | 0.7.2 | `string` \| `string[]` |
| `models` | An older name for `select`. | | 0.7.2 | `string` \| `string[]` |
| `vars` | Values for the variables of dbt. | | 0.5.7 | `object` |
| `materializations` | How each result is kept. | | 0.5.7 | `map` of `table` \| `view` \| `incremental` \| `ephemeral` |

### `build.properties` with `pattern: embedded-logic`

<!-- fields: build.properties(embedded-logic) without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `sql` | The logic, as text. Required, except in some builds with an experimental `stream` or `package`: on managed Flink, and on Spark with a `mapping` or a `package`. | sometimes | 0.5.7 | `string` |
| `language` | The language of the logic. | | 0.5.7 | `sql` \| `flink_sql` \| `pyspark` \| `scala` \| `python` \| `r` |
| `parameters` | Settings for the engine. Required when a `stream` or a `package` takes the place of `sql`. | sometimes | 0.5.7 | `object`: `spark` (0.7.7, experimental) |
| `stream` | The Kafka stream that the build reads. Required with a `mapping`. | sometimes | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object`: `kind` ✅, `topic` ✅, `format` ✅, `schema` ✅, `key`, `metadata`, `registry`, `trigger`, `watermark`, `checkpoint`, `startingOffsets`, `maxOffsetsPerTrigger`, `deadLetter` |
| `mapping` | How the records of the stream become rows. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object`: `explode`, `columns` |
| `package` | A finished PySpark package that runs in place of `sql`. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object`: `uri` ✅, `sha256` ✅, `entryPoint` ✅, `arguments`, `deadLetter` |

### `build.properties` with `pattern: multi-stage`

<!-- fields: build.properties(multi-stage) without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `stages` | The stages of the build. | | 0.5.7 | `object[]`: `name`, `pattern`, `properties`, `dependsOn`, `outputs` |
| `stages[].pattern` | How the stage is built. | | 0.5.7 | `hybrid-reference` \| `embedded-logic`, default `hybrid-reference` |
| `stages[].properties` | The settings of the stage. | | 0.5.7 | `object` |
| `stages[].dependsOn` | The stages that come before it, by name. | | 0.5.7 | `string[]` |
| `stages[].outputs` | What the stage makes. | | 0.5.7 | `identifier[]` |
| `orchestration` | How the stages run. | | 0.5.7 | `object`: `parallelism`, `retryPolicy` |

### `build.properties` with `pattern: acquisition`

<!-- fields: build.properties(acquisition) -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `source` | Where the data comes from, and how it is read. | ✅ | 0.7.3 | `object` |
| `sink` | The form in which the data is stored. | | 0.7.3 | `object` |
| `delivery` | What is promised about each record, and where bad records go. | | 0.7.3 | `object` |
| `schemaEvolution` | What happens when the schema of the source changes. When `policy` and a member such as `onTypeChange` say different things, the stricter one counts. | | 0.7.3 | `object` |
| `preLand` | Extra steps of a build with DuckDB, and of no other engine. `dlp_scan` and `tokenize_pii` look at a sample of the rows that are stored already, and name the columns that look like personal data. No step changes a value: `policy.privacy.masking` does. | | 0.7.3 | list of `dlp_scan` \| `tokenize_pii` \| `quality_gate` \| `emit_lineage_input` |
| `quality` | Checks before the data is stored. | | 0.7.3 | `object` |
| `cost` | A budget, and who pays. | | 0.7.3 | `object`: `budget`, `chargeback` |
| `cost.budget` | How much the build may use in a month, and what happens when it uses more. | | 0.7.3 | `object`: `monthly`, `onExceed` |
| `cost.chargeback` | Who pays for the build. | | 0.7.3 | `object`: `team`, `project`, `costCenter` |
| `catalog` | Catalogs that list the output. | | 0.7.3 | `object`: `register`, `documentation` |
| `catalog.register` | The catalogs, by name. | | 0.7.3 | list of `datahub` \| `openmetadata` \| `datamesh_manager` \| `unity` \| `glue` \| `snowflake_horizon` |
| `concurrency` | What happens when two runs meet. | | 0.7.3 | `object`: `lock` |
| `concurrency.lock` | A lock, so that only one run works at a time. | | 0.7.3 | `object`: `scope`, `timeout`, `onContended` |
| `lineage` | Whether the lineage is reported. | | 0.7.3 | `object`: `emit` |
| `lineage.emit` | Switches this on or off. | | 0.7.3 | `boolean`, default `true` |
| `duckdb` | Settings for DuckDB. | | 0.7.3 | `object`: `extensions` |
| `airbyte` | Settings for Airbyte. | | 0.7.3 | `object`: `connector_image`, `version`, `normalization`, `image_signature`, `deployment` |
| `meltano` | Settings for Meltano. | | 0.7.3 | `object`: `tap`, `project_dir`, `deployment` |
| `dlt` | Settings for dlt. | | 0.7.3 | `object`: `source_module`, `pipeline_name` |
| `debezium` | Settings for Debezium. | | 0.7.3 | `object`: `connector_class`, `snapshot_mode`, `deployment` |
| `kafka-connect` | Settings for Kafka Connect, also for its Iceberg sink. | | 0.7.3 | `object`: `connector_class`, `connector_name`, `tasks_max`, `schema_registry`, `sink_connector_name`, `sink_connector_config`, `image_signature`, `deployment`, `iceberg_sink_enabled` (0.7.5), `sink_topics` (0.7.5), `iceberg_catalog_overrides` (0.7.5), `streamingSink` (0.7.5) |
| `kafka-connect.deployment.mode` | Who runs the engine: the tool itself, a server of yours, or the tool sets one up. Airbyte, Meltano and Debezium have the same field. | ✅ | 0.7.3 | `embedded` \| `bring-your-own` \| `managed` |

### `build.properties.source` of an acquisition

<!-- fields: build.properties(acquisition).source -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `kind` | The kind of system, such as `postgres`, `kafka` or `salesforce`. | ✅ | 0.7.3 | `string` |
| `mode` | What a run reads, and what it does with the rows that are there already. | ✅ | 0.7.3 | `full_refresh` \| `incremental_append` \| `incremental_dedup` \| `incremental_merge` \| `cdc` \| `streaming` |
| `connection` | How to connect. A contract must not hold a password: `secretRef` names the place where it is, such as `vault://secret/crm#password`. | | 0.7.3 | `object`: `uri`, `host`, `port`, `database`, `instance_url`, `secretRef`, `password` (0.7.7), `user`, `schema`, `schemas` |
| `cursor_field` | The column that shows what is new. | | 0.7.3 | `string` |
| `watermark` | How far the build has read, and how late a row may come. | | 0.7.3 | `object`: `strategy`, `allowedLateness` |
| `streams` | The tables, objects or streams to read. | | 0.7.3 | `string[]` |
| `reader` | How files are read. | | 0.7.3 | `object`: `format`, `options` |

### `build.properties.sink` of an acquisition

<!-- fields: build.properties(acquisition).sink -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `format` | The form in which the data is stored. | | 0.7.3 | `iceberg` \| `delta` \| `parquet` \| `csv` \| `json` \| `snowflake_table` \| `bigquery_table` \| `redshift_table` \| `duckdb_table` |
| `catalog` | The catalog of an Iceberg table. | | 0.7.3 | `rest` \| `glue` \| `nessie` \| `unity` \| `snowflake-managed` \| `hive` \| `lakekeeper` \| `polaris` |
| `partitionBy` | What divides the data, as texts such as `day(ingested_at)`. | | 0.7.3 | `string[]` |
| `catalogAuth` | How a streaming sink signs in to an Iceberg REST catalog. | | 0.7.6 | `object`: `type` ✅, `credentialEnv`, `oauth2ServerUri`, `scope`, `audience`, `resource`, `tokenEnv` |
| `changes` | What an Iceberg sink does with an update or a deletion. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `append` \| `apply` |

### `build.properties.delivery` of an acquisition

<!-- fields: build.properties(acquisition).delivery -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `guarantee` | Whether a record can get lost or come twice when something fails. | | 0.7.3 | `at_most_once` \| `at_least_once` \| `exactly_once`, default `at_least_once` |
| `idempotencyKey` | The template of the key that tells whether a record came before. | | 0.7.3 | `string`, default `{run_id}:{stream}:{record_pk}` |
| `dlq` | The place for records that cannot be stored (dead-letter queue, DLQ). | | 0.7.3 | `object`: `enabled`, `sink`, `maxRecordsBeforeAbort`, `alertOn` |
| `dlq.enabled` | Whether such records are kept. | | 0.7.3 | `boolean`, default `true` |
| `dlq.sink` | Where they are kept, and in which form. | | 0.7.3 | `object`: `format`, `location` |
| `dlq.maxRecordsBeforeAbort` | The run stops when there are more. | | 0.7.3 | `integer` ≥ 0, default `10000` |
| `dlq.alertOn` | The failures that send a message. | | 0.7.3 | list of `pii_classification_failed` \| `schema_violation` \| `destination_write_failed` \| `quality_gate_failed` |

### `build.properties.schemaEvolution` of an acquisition

<!-- fields: build.properties(acquisition).schemaEvolution -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `policy` | Which changes of the source are accepted: none (`strict`), none after the first run (`discover_and_freeze`), new columns (`evolve_safe`) or all (`evolve_all`). | | 0.7.3 | `strict` \| `discover_and_freeze` \| `evolve_safe` \| `evolve_all`, default `strict` |
| `onAddedColumn` | What happens with a new column. | | 0.7.3 | `include` \| `warn` \| `fail` |
| `onRemovedColumn` | What happens when a column is gone. | | 0.7.3 | `drop` \| `warn` \| `fail` |
| `onTypeChange` | What happens when a type changes. | | 0.7.3 | `cast` \| `warn` \| `fail` |
| `sourceFingerprint` | Whether a fingerprint of the source's schema is kept. | | 0.7.3 | `required` \| `optional` \| `disabled`, default `required` |

### `build.properties.quality` of an acquisition

<!-- fields: build.properties(acquisition).quality -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `gates` | The checks. | | 0.7.3 | `object[]`: `rule` ✅, `columns`, `column`, `pattern`, `min`, `max`, `algorithm`, `sensitivity`, `severity` ✅ |
| `gates[].rule` | What is checked. | ✅ | 0.7.3 | `not_null` \| `unique` \| `regex` \| `range` \| `row_count_anomaly` \| `freshness` |
| `gates[].severity` | How serious a failure is. | ✅ | 0.7.3 | `info` \| `warn` \| `error` |
| `onError` | What happens when a check fails. | | 0.7.3 | `route_to_dlq` \| `abort_run` \| `best_effort`, default `route_to_dlq` |
| `anomalies` | Signs that a run is unusual. | | 0.7.3 | `object[]`: `signal` ✅, `algorithm`, `sensitivity`, `severity` ✅ |

---

## `orchestration`

The same block can stand under `build.execution.orchestration`.

<!-- fields: orchestration -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `engine` | What runs the workflow. | ✅ | 0.7.2 | `airflow` \| `dagster` \| `prefect` \| `kubeflow` \| `custom` \| `none` |
| `mode` | Who writes the workflow: a tool, people, or both. | | 0.7.2 | `generated` \| `manual` \| `hybrid`, default `generated` |
| `generateOnChange` | Whether it is written again when the contract changes. | | 0.7.2 | `boolean`, default `true` |
| `airflow` | Settings for Airflow. | | 0.7.2 | `object` |
| `dagster` | Settings for Dagster. | | 0.7.2 | `object` |
| `prefect` | Settings for Prefect. | | 0.7.2 | `object` |

### `orchestration.airflow`

<!-- fields: orchestration.airflow -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `dagId` | The id of the DAG: letters, digits, `_`, `.` and `-`. Airflow takes at most 250. | | 0.7.2 | `string` |
| `dagConfig` | Settings of the DAG, such as its schedule. | | 0.7.2 | `object`: `description`, `schedule`, `startDate`, `endDate`, `catchup`, `maxActiveRuns`, `dagRunTimeout`, `defaultArgs`, `tags`, `onSuccessCallback`, `onFailureCallback`, `slaCallback` |
| `taskDefaults` | Settings for all tasks. A task can have its own. | | 0.7.2 | `object`: `retries`, `retryDelay`, `executionTimeout`, `pool`, `queue`, `priority`, `triggerRule`, `errorHandling` |
| `tasks` | The tasks. An empty list is refused. | | 0.7.2 | `object[]` |
| `sensors` | Tasks that wait for something, such as a file. | | 0.7.2 | `object[]` |
| `taskGroups` | Groups of tasks. | | 0.7.2 | `object[]`: `groupId` ✅, `description`, `tasks` |
| `poolPerOutputTable` | Whether two DAGs that write one table wait for each other. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `boolean`, default `false` |
| `taskRunner` | Where a scheduled task runs. | | 0.7.7, [experimental](/fluid/releases/0.7.7#experimental-parts) | `object`: `kind`, `image`, `release` |

### `orchestration.airflow.tasks[]`

<!-- fields: orchestration.airflow.tasks[] -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `taskId` | The id of the task. | ✅ | 0.7.2 | `string` |
| `type` | What the task does. | | 0.7.2 | `provider_action` \| `fluid_validate` \| `fluid_plan` \| `fluid_apply` \| `fluid_execute` \| `fluid_verify` \| `fluid_dq_check` \| `bash` \| `python` \| `branch_python` \| `sensor` \| `email` \| `http` \| `snowflake_query` \| `bigquery_query` \| `bigquery_job` \| `glue_job` \| `databricks_job` \| `custom` |
| `operator` | The operator of Airflow, an older way to say the type. Up to 0.7.6, a task with `params` needs both. | | 0.7.2 | `string` |
| `provider` | The platform. Required for a `provider_action`. | sometimes | 0.7.2 | `aws` \| `gcp` \| `azure` \| `snowflake` \| `databricks` \| `kafka` \| `kubernetes` \| `local` \| `custom` |
| `action` | What the platform does, such as `s3.ensure_bucket`. Required for a `provider_action`. | sometimes | 0.7.2 | `string` |
| `params` | The settings of the task. Required for a `provider_action`. When a `fluid_execute` task has them, they need `contract_path`. For `bash` it is `bash_command` or `command`, and for `python` it is `python_callable` or `callable`. | sometimes | 0.7.2 | `object` |
| `dependencies` | The tasks that come before it. | | 0.7.2 | `string[]` |
| `buildStepRef` | The step of a build that the task runs. | | 0.7.2 | `string` |
| `produces` | The outputs that the task makes. | | 0.7.2 | `object[]`: `exposeId` ✅, `dataset`, `updateStrategy` |
| `dataProductDependencies` | Other data products that the task waits for. | | 0.7.2 | `object[]`: `productId` ✅, `exposeId` ✅, `versionConstraint`, `awaitFreshness` |
| `overrides` | Settings that differ from `taskDefaults`. | | 0.7.2 | `object` |
| `doc` | A note, as plain text. | | 0.7.2 | `string` |
| `docMd` | A note, in Markdown. | | 0.7.2 | `string` |
| `uiColor` | The color of the task in Airflow. | | 0.7.2 | `string` |
| `uiFgcolor` | The color of its text. | | 0.7.2 | `string` |
| `xcom` | What the task gives to other tasks. | | 0.7.2 | `object`: `push`, `pull` |
| `accessControl` | Who may run or approve the task. | | 0.7.2 | `object`: `requiredRoles`, `approvalRequired`, `approvers` |
| `costEstimate` | What the task is expected to cost. | | 0.7.2 | `object`: `compute`, `storage`, `total`, `trackActual`, `alertThreshold`, `budget` |

> ⚠️ **`orchestration.tasks` is not checked.** `orchestration` is an open object, so a list `orchestration.tasks` is accepted without any check. What stands in it depends on the tool.
>
> **Up to 0.7.6, a task with `params` needs both `type` and `operator`.** The rules for `fluid_execute`, `bash` and `python` tasks also applied to a task in which one of the two was missing, so it was refused. 0.7.7 repairs this.

### `orchestration.airflow.sensors[]`

<!-- fields: orchestration.airflow.sensors[] -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `taskId` | The id of the sensor. | ✅ | 0.7.2 | `string` |
| `sensorType` | What it waits for. | ✅ | 0.7.2 | `FileSensor` \| `ExternalTaskSensor` \| `TimeSensor` \| `HttpSensor` \| `S3KeySensor` \| `GCSObjectSensor` \| `custom` |
| `params` | Its settings, such as the path of the file. | | 0.7.2 | `object` |
| `pokInterval` | The seconds between two checks. | | 0.7.2 | `integer` ≥ 1, default `60` |
| `timeout` | The seconds after which it gives up. | | 0.7.2 | `integer` ≥ 1, default `3600` |
| `mode` | Whether it keeps its place between two checks (`poke`) or frees it (`reschedule`). | | 0.7.2 | `poke` \| `reschedule`, default `poke` |
| `dependencies` | The tasks that come before it. | | 0.7.2 | `string[]` |

---

## `sovereignty`

<!-- fields: sovereignty without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `jurisdiction` | The jurisdiction in which the data is stored and processed. | | 0.7.1 | `EU` \| `US` \| `UK` \| `CA` \| `AU` \| `JP` \| `CN` \| `IN` \| `BR` \| `Global` \| `Multi-Region` |
| `allowedRegions` | The cloud regions that are allowed. | | 0.7.1 | `string[]` |
| `deniedRegions` | The cloud regions that are not. This list beats `allowedRegions`. | | 0.7.1 | `string[]` |
| `dataResidency` | Whether the data has to stay in the jurisdiction, at rest and in transit. | | 0.7.1 | `boolean`, default `true` |
| `crossBorderTransfer` | Whether the data may leave the jurisdiction. | | 0.7.1 | `boolean`, default `false` |
| `transferMechanisms` | The legal ways to do that. | | 0.7.1 | list of `SCCs` \| `BCRs` \| `Adequacy` \| `DPF` \| `Consent` \| `Derogation` |
| `regulatoryFramework` | The laws that apply. | | 0.7.1 | list of `GDPR` \| `CCPA` \| `CPRA` \| `HIPAA` \| `PIPEDA` \| `LGPD` \| `PDPA` \| `POPIA` \| `DPA` \| `APPI` |
| `enforcementMode` | What happens when a binding breaks a rule: the deployment is blocked (`strict`), there is a warning (`advisory`), or it is only recorded (`audit`). | | 0.7.1 | `strict` \| `advisory` \| `audit`, default `strict` |
| `validationRequired` | Whether the location of each output is checked before the deployment. | | 0.7.1 | `boolean`, default `true` |

## `accessPolicy.grants[]`

<!-- fields: accessPolicy.grants[] -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `principal` | Who gets access, such as `group:analysts@example.com`. | ✅ | 0.7.1 | `string` |
| `permissions` | What they may do. | | 0.7.1 | list of `read` \| `select` \| `query` \| `write` \| `insert` \| `update` \| `delete` \| `create` \| `admin` \| `manage` |
| `resources` | The outputs that it is about, as JSONPath. Without it, all of them. An empty list means none. | | 0.7.1 | `string[]` |
| `conditions` | When it holds, such as from which addresses. An open object, so check that your tool enforces what you write. | | 0.7.1 | `object` |

## `governance.lakeFormation`

<!-- fields: governance.lakeFormation -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `admins` | The administrators, as ARNs. **This list replaces the one of the account.** An administrator who is missing here loses these rights, also the one that runs the deployment. See the [warning](/fluid/schema/anatomy#_7-governance-sovereignty-accesspolicy-governance-and-exposes-policy-agentpolicy). | | 0.7.3 | `string[]` |
| `tagDefinitions` | The keys of tags, each with its allowed values. The deployment creates these tags, so nothing else may create them. | | 0.7.3 | `map` of `string[]` |

## `retention`

<!-- fields: retention -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `runState` | How long the records of runs are kept. Without it: `P30D`. | | 0.7.3 | `duration` |
| `runLogs` | How long the logs are kept. Without it: `P90D`. | | 0.7.3 | `duration` |
| `lineage` | How long the lineage events are kept. Without it: `P365D`. | | 0.7.3 | `duration` |
| `dlq` | How long bad records are kept. Without it: `P180D`. | | 0.7.3 | `duration` |

## `lifecycle`

<!-- fields: lifecycle without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `state` | The state of the product. It has nothing to do with a preview of the schema. | | 0.5.7 | `preview` \| `active` \| `deprecated` \| `retired` |
| `retention` | How long the data is kept, such as `P7Y`. Only a statement: it deletes nothing. | | 0.5.7 | `duration` |
| `deprecationPolicy` | What consumers need to know when the product ends. | | 0.5.7 | `object`: `noticePeriod`, `contact`, `replacement` |

## `packaging`

<!-- fields: packaging -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `mode` | `isolated`: the product makes and owns its containers. `shared`: they are there already, in a pool of the platform. Without it: `isolated`. | | 0.7.6 | `isolated` \| `shared` |
| `pool` | The id of the pool. Required as soon as one container is `shared`. The schema does not check this. | | 0.7.6 | `string` |
| `poolManifest` | The file in which the platform team describes the pool. | | 0.7.6 | `string` |
| `containers` | A different `mode` for one kind of container. | | 0.7.6 | `object`: `bucket`, `database`, `dataset`, `schema`, `warehouse`, `cluster`, `lfTagVocabulary` (0.7.7), `emrApplication` (0.7.7), `schemaRegistry` (0.7.7), `athenaWorkgroup` (0.7.7), `kmsKey` (0.7.7), `mwaaEnvironment` (0.7.7) |
| `containers.bucket` | The same for each kind, except `cluster` and `mwaaEnvironment`: they are always `shared`. | | 0.7.6 | `isolated` \| `shared` |

## `lineage`

<!-- fields: lineage without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `granularity` | How exact the lineage is. | | 0.5.7 | `table_level` \| `field_level`, default `table_level` |
| `upstream` | Where the data comes from. | | 0.5.7 | `object[]`: `productId` ✅, `exposeId` ✅, `fieldMappings`, `relationship` |
| `downstream` | What uses the data. | | 0.5.7 | `object[]`: `consumer`, `impact` |

## `schemaEvolution`

<!-- fields: schemaEvolution without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `strategy` | How versions are counted. | | 0.5.7 | `semantic_versioning` \| `date_based` \| `sequential` |
| `compatibility` | What a new version may break. | | 0.5.7 | `backward_compatible` \| `forward_compatible` \| `full_compatible` \| `breaking` |
| `changePolicy` | How a change is announced and approved. | | 0.5.7 | `object`: `changeWindowDays`, `approvalRequired`, `approvers` |

## `machineLearning`

<!-- fields: machineLearning without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `enabled` | Whether the product is used for machine learning. | | 0.5.7 | `boolean`, default `false` |
| `framework` | What manages the models. | | 0.5.7 | `mlflow` \| `kubeflow` \| `sagemaker` \| `vertex_ai` \| `custom` |
| `models` | The models. | | 0.5.7 | `object[]`: `name` ✅, `version` ✅, `type` ✅, `algorithm`, `features`, `target`, `validation` |

## `environments`

<!-- fields: environments{} without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `metadata` | Changes to `metadata`. | | 0.5.7 | `object`: `owner` |
| `exposes` | Changes to the outputs. | | 0.5.7 | `object[]`: `exposeId`, `binding`, `qos` |

## `docs`

<!-- fields: docs without tags, labels -->
| Field | Purpose | Required | Since | Type |
|---|---|:-:|:-:|---|
| `homepage` | The main page. | | 0.5.7 | `string` (uri) |
| `runbook` | What to do when something goes wrong. | | 0.5.7 | `string` (uri) |
| `dictionary` | What the columns mean. | | 0.5.7 | `string` (uri) |
| `changeLog` | What has changed. | | 0.5.7 | `string` (uri) |
