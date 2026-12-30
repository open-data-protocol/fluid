# Changelog

Human-readable summaries of what changed between consecutive versions of the FLUID schema. Each entry links to the full auto-generated change list on GitHub. **0.7.7 is the latest stable version** (see [Versions](/fluid/schema/versions#stable-and-preview-versions)).

"No narrowing change" below means that `python3 scripts/check-compat.py --from <a> --to <b>` reports none: every document valid under the earlier version stays valid under the later one (once it declares the later `fluidVersion`). Each summary lists the property paths present in the later schema and absent in the earlier one, plus new enum values.

## 0.7.7 to 0.8.0-preview.1

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.7.7-to-0.8.0-preview.1.md) · [Release note →](/fluid/releases/0.8.0-preview.1)

This is a numbered preview. It never changes, and the next one can be different. A contract that is valid as 0.7.6 stays valid, and so does a contract for 0.7.7 that uses no [experimental part](/fluid/design/0.8#what-0-8-takes-from-0-7-7).

**Added**

- `requiredExtensions`, and `extensions` on `exposes[]`, its `binding` and its columns, on `build(s)`, `consumes[]` and `consumers[]`, and in `environments`.
- `binding.location.workspace` and `binding.location.branch`.
- `consumers[].type` values `agent` and `other`, and the `sensorType` value `GCSObjectExistenceSensor`.
- `sovereignty.jurisdiction` values for all two-letter codes of ISO 3166-1.

**Changed**

- These members take any name: `binding.platform`, `binding.format`, `binding.serialization.key` and `binding.serialization.value`, `build(s).engine`, `execution.runtime.platform`, `orchestration.engine` (also under `execution`), the `language` of an embedded-logic build, the values in `materializations` of a hybrid-reference build, `machineLearning.framework`, `notifications[].type`, `alert.channels[].kind` and `onBreach[].type` of `observability`, `sovereignty.regulatoryFramework[]` and `sovereignty.transferMechanisms[]`. In an acquisition build: `source.reader.format`, `sink.format`, `sink.catalog`, `delivery.dlq.sink.format`, `catalog.register[]`, and `managed.target` of a deployment. `packaging.containers` takes any kind of container.
- A column `type` is any text that is not blank and has no control character.
- `consumes[].upstreamDigest` and `contract.schemaSignature` can use SHA-384 and SHA-512 too.
- A duration can have a fraction of a second, such as `PT0.2S`.
- `binding.icebergConfig.writeVersion` is any whole number from 1 on.
- What 0.7.7 refuses and 0.7.6 accepts gives advice: some forms of a secret reference, `keyEnv` and `saltEnv` without `FLUID_PII_`, and a column restriction with neither `columns` nor a `tag`.

**Removed**

- The [experimental parts](/fluid/releases/0.7.7#experimental-parts) of 0.7.7. A few of their members stand in objects that take any member, such as `computeClass`. They are accepted there, have no meaning, and give the advice `experimental-part`.

## 0.7.6 to 0.7.7: Recursive Streaming Types

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.7.6-to-0.7.7.md) · [Release note →](/fluid/releases/0.7.7)

Narrowings in secret references (see **Changed**). `keyEnv` and `saltEnv` must start with `FLUID_PII_`, and a column restriction needs `columns` or a `tag`. Sixteen members that took any value have a type now: `deployment.auth.token`, `connection.password`, `poolPerOutputTable`, `taskRunner`, `binding.properties.registry`, `binding.properties.topic` of a Kafka topic, `parameters.spark`, `iceberg.maintenance`, `resources.computeClass`, and `family`, `minPercent`, `maxPercent`, `minDays`, `maxDays`, `secretEnv` and `secretKeyring` in `masking[].params`. Each narrowing protects secrets or access, or belongs to an [experimental part](/fluid/design/0.8#what-0-8-takes-from-0-7-7). Everything else is additive. 0.7.7 was a preview until it became stable with forge-cli 0.59.0. The file published here was re-vendored from forge-cli v0.57.0; it was first published from v0.27.0, and the items under "Added since the v0.27.0 copy" came after that.

**Added**

- Nested columns: `column.fields` (a non-empty list of columns), `column.element`, `column.key` and `column.value`, the last three each a new closed `nestedType` (`type` required; `required`, `fields`, `element`, `key` and `value` optional, nesting again).
- `build(s).properties.stream`, a new closed `streamSource` definition: `kind` (`kafka`), `topic`, `format` (`json` | `avro-confluent`) and `schema` required; `key` (`format` `raw` | `json` | `avro-confluent`, `schema`, `prefix`) and `metadata[]` (`name`, `from`: `topic` | `partition` | `offset` | `timestamp` | `timestamp-type` | `headers` | `leader-epoch`) optional.
- `build(s).properties.mapping`, a new closed `recordMapping` definition: `explode` (`path` and `as`, both required) and `columns[]` (`name` and `from` required; `cast` optional).
- `fluidVersion` accepts `"0.7.7"`.
- Added since the v0.27.0 copy:
  - Rules about valid data: `exposes[].contract.invariants[]` (the new `invariant`, `invariantAggregate` and `invariantDependency` definitions, with `fluidSqlText` and `violationBound`), and on a column `identifierFormat`, `placeholders` and `sharedAttribute`.
  - `exposes[].semantics.relationships[]` (a new `semanticRelationship` definition, with `sharedColumns`) and `dimensions[].typeParams.validityParams`; the entity type `natural` gains a description.
  - `$defs/schemaRegistry` (`kind` `glue` | `confluent`), used at `stream.registry` and `binding.properties.registry`; `stream.trigger`, `stream.watermark`, `stream.checkpoint` and `stream.startingOffsets`.
  - `mapping.columns[].maskAtIngest` (`hash`), and `embeddedLogicPattern.properties.parameters.spark`, a new `sparkParameters` definition (`runtime` required).
  - `column.protobuf.field`, for a topic whose value is Protobuf.
  - `build.engine` value `lakeflow`.
  - `packaging.containers` keys `lfTagVocabulary`, `emrApplication`, `schemaRegistry`, `athenaWorkgroup`, `kmsKey` and `mwaaEnvironment`.
  - `connection.password` and `auth.token` as `writeOnly` members, on an acquisition source and on an acquisition build's `deployment.auth`.
  - Alerts: the top-level `alerts` (`sla`, `defaults`, `routes[]`) with the new `alerts` and `alertRoute` definitions; a route needs `name` and `kind`, and takes `events`, `connection`, `to`, `from`, `format`, `severity` and `options`.
  - Iceberg maintenance: `exposes[].iceberg.maintenance`, with the new `icebergMaintenance`, `icebergMaintenanceCompaction` and `icebergMaintenanceAction` definitions (`backend` `spark` | `glue`, `schedule`, `timezone`, `build`, `roleArn`, `runEveryHours`, `compaction`, `rewriteManifests`, `expireSnapshots`, `removeOrphanFiles`, `actions[]`).
  - Spark: `parameters.spark.runtime` value `local`; a `releaseLabel` that names an image on `emr-eks` and the release itself on `emr-serverless` and `emr-ec2`; and `build(s).properties.package`, a new `sparkPackage` definition (`uri`, `sha256` and `entryPoint` required; `arguments`, `deadLetter`) with `sparkPackageDeadLetter`.
  - Streams: `stream.maxOffsetsPerTrigger` and `stream.deadLetter` (`enabled`, `sink` `table` | `topic`, `table`, `topic`, `maxRecordsBeforeAbort`, `alertOn`).
  - `orchestration.airflow.poolPerOutputTable`.
  - Iceberg maintenance on a runtime of its own: `icebergMaintenance.runtime`, a new closed `sparkRuntime` definition, in place of `build` for a table no forge build writes. `runtime` is `emr-serverless`, `emr-ec2`, `emr-eks` or `local` (not `glue`), with `executionRoleArn` required for an EMR runtime and `applicationId`, `clusterId` or `virtualClusterId` required for `emr-serverless`, `emr-ec2` or `emr-eks`; `releaseLabel` and `sparkConf` are optional. A maintenance names `build` or `runtime`, never both.
  - A data profile as an output: `exposes[].kind` value `data_profile` with `exposes[].profile`, the new `exposeProfile`, `exposeProfileWindow`, `exposeProfileColumn` and `exposeProfileDisclosure` definitions. Such an output needs `profile` and `version`; every other kind still needs `contract`.
  - Privacy: the top-level `privacy` (`privacyPolicy`, `privacyColumn`), the masking strategies `scale`, `shift` and `permute` with their parameters, and `policy.privacy.contributorKey`, `sensitiveSums` and `perturbation`.
  - Quality rules of type `condition`: `check`, `when` and `group` on a rule of `contract.dq.rules`, with the new `dqGroup` and `dqSummary` definitions.
  - Semantic model: `relationships[].asOf` and `minChildren`, `validityParams.openEnd` and `chain`, and `entities[].lifecycle` with the new `columnValue` definition.
  - A `version` of the contract as a whole, `exposes[].producer` for an output that something else writes, `consumers[].audience` and `clearance`, and a `tag` that selects the columns of a column restriction.
  - `binding.properties.topic`, `orchestration.airflow.taskRunner`, `sink.changes` of an acquisition build, and `execution.runtime.resources.computeClass`.
  - Quoted levels in an `enum` column type, such as `enum('Dr.', '>10000', 'O''Brien', 'a, b')`: a level is a word list or a quoted string that may hold any character but a control character, with its own quote doubled as SQL writes it. The `type` of a nested `element`, `key` and `value` is the same definition, so it accepts them too.

**Changed:**

- The column `type` pattern no longer has the flag `(?i)`, so a validator in JavaScript can load the schema. It accepts the same types.
- The conditions of `airflowTask` for `fluid_execute`, `bash` and `python` require the member that they test, so a task with `params` no longer needs both `type` and `operator`. The conditions of `build` for `embedded-logic`, `multi-stage` and `acquisition` require `pattern`, so a build without one counts as `hybrid-reference`.
- `embeddedLogicPattern` no longer lists `sql` as unconditionally required. It requires `sql` unless the build has a `stream` and either `parameters.flink` declares `management`, or it has a `mapping` and `parameters.spark`, or it has a `package` and `parameters.spark`; `mapping` requires `stream` (`dependentRequired`). Every document that carried `sql` is unaffected.
- `secretRef` (an acquisition source's `connection`, the `auth` of an acquisition build's `deployment`, and the `kafka-connect` `schema_registry.auth`) is now the shared `$defs/secretRef`: one pattern per scheme (`env`, `file`, `vault`, `aws-sm`, `gcp-sm`, `azure-kv`, and other lower-case schemes). In a source's `connection` it was any string of the form `<scheme>://<anything>`, and in the other two places any text. This is a narrowing: a reference that does not fit the form of its scheme is refused. A `vault://` one needs a `#field`, so `vault://secret/data/crm-db` is refused and `vault://secret/data/crm-db#password` is valid. `scripts/check-compat.py` reports it and `scripts/compat-waivers.txt` records it. See the [0.7.7 notes](/fluid/releases/0.7.7#secret-references).
- The parameters of an `enum` column `type` can now also be a comma-separated list of quoted levels, where 0.7.6 accepted only a run of letters, digits, underscores, spaces, commas, quotes and hyphens. What 0.7.6 accepted is still valid, also when it cannot be read as a list of levels, such as `enum(a,,b)`. A tool warns then. Every other type keeps its characters. `scripts/check-compat.py` reports the pattern as changed and `scripts/compat-waivers.txt` records the comparison that settled it. See the [0.7.7 notes](/fluid/releases/0.7.7#enum-levels).
- `dagId` (`orchestration.airflow`) and `taskId` (an Airflow task) follow the ASCII part of Airflow's own rule, `^[A-Za-z0-9_.-]+(?![\s\S])` with `minLength` 1, where 0.7.6 required lower case and no leading or trailing dot or dash. The pattern ends in `(?![\s\S])` instead of `$` so that every validator reads it the same way: in Python's `re`, `$` also matches before a final newline, in ECMA-262 it does not. Airflow itself takes at most 250 characters, so a tool warns about a longer id. The pattern is no narrowing for an ECMA-262 validator, which never accepted an id that ends in a newline; a Python validator accepted one under 0.7.6 (`"abc\n"`) and refuses it under 0.7.7. Every other id 0.7.6 accepted is still valid. `orchestration.airflow` no longer requires `dagId`.
- Some fields take the same values and have a new description. `lifecycle.expire` also deletes rows of Snowflake tables. The steps of `preLand` run only with `duckdb` and change no value. An empty `grants[].resources` names no output. `bucketPolicy` and `registerLocation` say more. [Details →](/fluid/releases/0.7.7#fields-with-a-new-description)

## 0.7.5 to 0.7.6: Declarative Packaging Modes

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.7.5-to-0.7.6.md) · [Release note →](/fluid/releases/0.7.6)

One narrowing, found later: four parameters in `masking[].params` have a type now ([details](/fluid/schema/versions#contracts-that-a-later-version-refuses)). Everything else is additive.

**Added**

- Top-level `packaging` (`mode`, `pool`, `poolManifest`, `containers`) and its per-binding override `exposes[].binding.packaging`.
- Top-level `consumers[]` (`name` and `type` required; `label`, `owner`, `url`, `maturity`, `description`, `exposeIds`).
- `consumes[].upstreamWorkspace` and `consumes[].upstreamDigest` (`sha256:` + 64 lowercase hex), with `dependentRequired: {upstreamWorkspace: [upstreamDigest]}` — the first JSON Schema keyword in a FLUID schema that Draft 7 does not have.
- `exposes[].semantics.measures[].aggParams` (`percentile`, `useDiscretePercentile`).
- `exposes[].binding.encryption.kms`, with platform rules: no AWS key reference on a `gcp` binding, no Cloud KMS name on an `aws` binding.
- `exposes[].binding.principals`, with identity patterns for `gcp` (IAM members) and `aws` (IAM ARNs).
- `exposes[].binding.governance.lakeFormation.bucketPolicy` (`cross-account` | `none` | `all-grantees`; `cross-account` is the default). Its description says that an emitted `aws_s3_bucket_policy` is authoritative and replaces every other statement on the bucket; see the [0.7.6 notes](/fluid/releases/0.7.6#binding-fields-encryption-principals-lake-formation-bucket-policy).
- `exposes[].lifecycle` now refers to a new `exposeLifecycle` definition: the root `lifecycle` fields plus `expire` (default `false`).
- Typed `exposes[].policy.privacy.masking[].params`: `keepFirst`, `keepLast`, `saltEnv`, `keyEnv`.
- `exposes[].policy.authz.rowFilters[]` (`principal` and `where` required; `name` a lowercase identifier; `description`).
- `exposes[].policy.authz.columnRestrictions[].access` value `mask`, with `columnRestrictions[].mask` (`last_four` | `first_four` | `nullify`), required with `access: mask` and refused without it.
- `exposes[].binding.governance.lakeFormation.maskedViews` (`definer` and `validationConnection`, both required).
- `build(s).engine` value `flink`; see the [0.7.6 notes](/fluid/releases/0.7.6#engine-flink).
- `build(s).properties.sink.catalog` values `lakekeeper` and `polaris`, and `build(s).properties.sink.catalogAuth` (`type`: `oauth2` | `bearer`), which names the environment variables holding a REST catalog's credentials.
- `exposes[].binding.location.host` (the host or endpoint; for Kafka, the bootstrap servers) and `exposes[].binding.serialization` (`value` and `key`, each `json` | `avro` | `protobuf` | `xml` | `avro-confluent` | `json-confluent`).
- `metadata.team` (`name`, `members[]`), with each member a new `teamMember` definition: `username` required; `name`, `role` and `email` optional; closed.
- The root `description` accepts a plain string or a new closed `descriptionObject` (`purpose`, `usage`, `limitations`).
- `consumes[].contractId` and `consumes[].contractVersion` (a semantic version).
- `exposes[].contract.id` (at least one character).
- `exposes[].contract.schema[].quality`: a list of ODCS-shaped rules. Each item needs at least one member and is open; `id`, `type` (`text` | `library` | `sql` | `custom`), `metric`, `dimension` and the other common keys are typed.
- `build(s).execution.trigger.type` value `continuous`. A continuous trigger takes no other trigger: `cron`, `schedule`, `datasets`, `event` and `timetable` are each refused next to it. See the [0.7.6 notes](/fluid/releases/0.7.6#trigger-type-continuous).
- `fluidVersion` accepts `"0.7.6"`.

**Described:** `exposes[].policy.authz.columnRestrictions` gains a description of its semantics (deny beats allow; a restriction never grants access; principals are logical).

**Re-published.** The 0.7.6 schema was first published here from forge-cli v0.21.0, while 0.7.6 was a preview. It has since gained the additions listed under "Added" from `binding.location.host` down to `trigger.type: continuous`, and its root `description` became `oneOf`. The published file has been re-vendored from forge-cli v0.27.0, which carries the stable 0.7.6. Every document the earlier copy accepted is still accepted. One conformance case, which used `binding.location.host` as an example of an undocumented addressing property, now uses another name.

## 0.7.4 to 0.7.5: Streaming Kafka to Iceberg Sink & Confluent Tableflow

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.7.4-to-0.7.5.md) · [Release note →](/fluid/releases/0.7.5)

One narrowing, found later: four members of `kafka-connect` have a type now ([details](/fluid/schema/versions#contracts-that-a-later-version-refuses)). Everything else is additive.

**Added**

- On the `kafka-connect` acquisition engine (`build(s).properties.kafka-connect`): `iceberg_sink_enabled`, `sink_topics`, `streamingSink`, `iceberg_catalog_overrides`.
- `binding.platform` values `confluent` and `pgvector`; `binding.format` value `pgvector_table`; `binding.vectorConfig`.
- `binding.location` fields: `environment_id`, `kafka_cluster_id`, `confluent_role_arn` (Confluent Tableflow); `catalog`, `warehouse`, `uri`, `partitionBy` (Iceberg catalogs); `namespace`, `workgroup`, `iam_role_arn`, `external_schema`, `glue_database` (Redshift Serverless and external schemas); `stream` (Kinesis).
- `fluidVersion` accepts `"0.7.5"`.

**Re-published.** The 0.7.5 schema first published here was a snapshot taken while 0.7.5 was still a preview in the reference implementation. It lacked `pgvector`, `pgvector_table`, `vectorConfig` and the Iceberg-catalog, Redshift Serverless and Kinesis location fields, which the stable 0.7.5 has. The published file has been re-vendored from forge-cli v0.18.1, which carries the stable 0.7.5; every document the snapshot accepted is still accepted.

## 0.7.3 to 0.7.4: Runtime agentPolicy Enforcement at the MCP Gateway

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.7.3-to-0.7.4.md) · [Release note →](/fluid/releases/0.7.4)

No narrowing change. `fluidVersion` became an enum that still holds `"0.7.3"`.

**Added**

- `exposes[].mcp` (`sampling.maxRows`, `classification.dataClass`).
- `binding.platform` value `postgres`; `binding.format` values `postgres_table`, `athena_table`, `glue_table`.
- Acquisition `catalog.register` values `glue`, `snowflake_horizon`, `unity`.
- `fluidVersion` becomes `enum: ["0.7.3", "0.7.4"]`.

`policy.agentPolicy` is unchanged in shape; 0.7.4's headline change is how the reference implementation's MCP gateway enforces it.

## 0.7.2 to 0.7.3: Source-Aligned Acquisition

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.7.2-to-0.7.3.md) · [Release note →](/fluid/releases/0.7.3)

No narrowing change. The gate flags the identifier pattern (upper-case letters became allowed) and the new rule for `acquisition` builds; the waivers record why neither refuses a contract that was valid.

**Added**

- `build.pattern` value `acquisition`, the acquisition properties (`source`, `sink`, `delivery`, `schemaEvolution`, `preLand`, `quality`, `cost`, `catalog`, `concurrency`, `lineage`, and one key per engine: `duckdb`, `airbyte`, `meltano`, `dlt`, `kafka-connect`, `debezium`), the matching `build.engine` values, and `build.capabilities`.
- Top-level `retention`, `governance` (AWS Lake Formation `admins` and `tagDefinitions`) and `extensions`.
- `exposes[].binding.governance` (per-resource Lake Formation settings).
- `metadata.productType`, `metadata.classification`, `metadata.experimental`.
- `exposes[].contract.schemaPolicy`, `exposes[].observability.alert`.
- `binding.format` values `snowflake_view`, `redshift_table`, `redshift_serverless`, `redshift_external_schema`; `runtime.platform` values `athena`, `glue`, `redshift`.

## 0.7.1 to 0.7.2: Semantic Truth Engine

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.7.1-to-0.7.2.md) · [Release note →](/fluid/releases/0.7.2)

**Two narrowing changes.** A column `type` must be one of the type names the schema lists, where 0.7.1 took any text, so `array<string>` is refused; this was found later. And `$defs/notification` gained `additionalProperties: false`, so an extra member on a `notifications[]` entry that 0.7.1 accepted is rejected by 0.7.2. Both shipped before the gate existed and are recorded in `scripts/compat-waivers.txt`.

**Added**

- `exposes[].semantics` (entities, measures, dimensions, metrics).
- `exposes[].binding.icebergConfig`, `exposes[].binding.properties`, and `binding.format` value `iceberg`.
- Top-level `orchestration` (an open object; see the note under [Cheatsheet: orchestration](/fluid/schema/cheatsheet#orchestration)).
- `exposes[].description`, `exposes[].crawler`, `exposes[].iceberg`, `exposes[].contract.quality`.
- `metadata.provenance`, `metadata.tags`.
- `hybrid-reference` build properties `models`, `select`, `target`.
- `build.engine` accepts adapter-qualified dbt engines matching `^dbt-[a-z0-9]+([_-][a-z0-9]+)*$` (for example `dbt-databricks`).
- `accessPolicy.grants[].permissions` value `create`.

## 0.5.7 to 0.7.1: Agentic Governance & Provider-First Orchestration

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.5.7-to-0.7.1.md) · [Release note →](/fluid/releases/0.7.1)

One narrowing, found later: nine members of a build's `execution.runtime` and `execution.trigger` have a type now ([details](/fluid/schema/versions#contracts-that-a-later-version-refuses)). Everything else is additive. 0.7.1 is the first version the compatibility promise covers; the gate runs from here on.

**Added**

- `exposes[].policy.agentPolicy`, top-level `sovereignty`, top-level `accessPolicy`.
- `build(s).execution.orchestration`, including Airflow DAG settings and `provider_action` tasks under `airflow.tasks[]`.
- Runtime fields (`platform`, `image`, `executor`, `serviceAccount`) and trigger fields (`cron`, `timezone`, `datasets`, `datasetsOperator`, `timetable`); trigger types `dataset`, `schedule_and_dataset`, `timetable`.

---

## Before 0.7.1: history before the compatibility promise

These versions predate the promise, and several transitions removed or narrowed fields. The gate is not run over them in CI; the result of running it by hand is given for each.

### 0.4.0 to 0.5.7 (breaking)

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.4.0-to-0.5.7.md)

`check-compat` reports breaking changes. The contract was restructured around today's shape: `exposes[]` gains `exposeId`, `kind`, `contract` and `binding`; `consumes[]` gains `productId`, `exposeId` and `versionConstraint`; `build` gains `id`, `pattern`, `engine` and `properties`. Added at the top level: `builds`, `tags`, `labels`, `lineage`, `schemaEvolution`, `machineLearning`, `environments`, `lifecycle`, `docs`. **Removed** at the top level: `accessPolicy`, `governance`, `operations`, `security`, `slo` (`accessPolicy` returns in 0.7.1 and a different `governance` in 0.7.3).

### 0.3.0 to 0.4.0 (breaking)

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.3.0-to-0.4.0.md)

Apart from the `$id`, the only change is in `build.transformation`: its `properties` are now chosen by `pattern` through `if`/`then` rules instead of a `oneOf`. `check-compat` reports it as breaking: 0.4.0 refuses `properties` that do not fit the `pattern` the build names.

### 0.2.0 to 0.3.0 (breaking)

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.2.0-to-0.3.0.md)

`check-compat` reports breaking changes. `build` is restructured into `build.transformation` (with build patterns) and `build.execution`, replacing `build.engine`, `runtime`, `trigger`, `retries` and `notifications` at the `build` level. `governance` gains `lineage`, `regulatory` and `stewardship` in place of `rules`.

### 0.1.1 to 0.2.0 (breaking)

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.1.1-to-0.2.0.md)

`check-compat` reports breaking changes: patterns are added to ids, `domain`, column names and access principals, bounds to SLA and lifecycle numbers, and a pattern to cron triggers. `exposes[].mappings` is added.

### 0.1.0 to 0.1.1

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.1.0-to-0.1.1.md)

No narrowing change. Note that 0.1.0 and 0.1.1 declare the same `$id` (see [Versions](/fluid/schema/versions#_0-4-0-and-earlier-ids-that-do-not-resolve)).

### 0.0.1 to 0.1.0 (breaking)

[Full diff →](https://github.com/open-data-protocol/fluid/blob/main/schema-diffs/diff-0.0.1-to-0.1.0.md)

`check-compat` reports breaking changes. Top-level `conformance`, `dynamicPolicies` and `extensions` are removed (`extensions` returns in 0.7.3), and `slo` is added. `consumes` and `build` exist from 0.0.1 on.

---

## Corrections to published schemas

- **Lake Formation `admins` (0.7.3, 0.7.4, 0.7.5).** These schemas were first published with a description of `governance.lakeFormation.admins` saying that principals not listed are not removed. That is the opposite of what applying it does: the list is **authoritative**, and an admin not listed — including the identity running the apply — loses Lake Formation admin. The description was corrected in the reference implementation and the published files carry the corrected text. Only the description changed; the same documents validate.
- **0.7.5** was re-published with the stable content (above).
- **Lake Formation tags (0.7.3, 0.7.4, 0.7.5, 0.7.6).** These schemas were first published with a description of `exposes[].binding.governance.lakeFormation.tags` saying that its keys must reference tag definitions in the contract's top-level `governance.lakeFormation.tagDefinitions`. The schema never required that, and a key the contract does not define names a tag owned outside it, such as a platform's central LF-tag ontology, which must already exist in the account. The descriptions of `tags` and `tagDefinitions` were corrected in the reference implementation, and the published files carry the corrected text. Only the descriptions changed; the same documents validate.
