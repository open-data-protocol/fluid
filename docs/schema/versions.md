# Schema Versions

Every published version of the FLUID JSON Schema. Point your validator at a version's JSON Schema; read its generated HTML reference for the field-by-field detail.

- **Latest stable: 0.7.6.** Use it for new contracts.
- **Preview: 0.7.7.** Published so that it can be read and validated against. It can still change before it is promoted. See [Stable and preview versions](#stable-and-preview-versions).
- **Next.** The plan is that 0.7.7 becomes stable on the day when the first preview of 0.8.0 appears. There is no date yet. The parts of 0.7.7 that describe how one tool works, or that are not settled, will be marked as experimental: they keep working, and they can change or move later. A [design draft for 0.8](/fluid/design/0.8) is open for comments. Nothing in it is released.

| Version | Status | JSON Schema | HTML Reference |
|---|---|---|---|
| **0.7.7** | **Preview** | [`fluid-schema-0.7.7.json`](/fluid/schema/fluid-schema-0.7.7.json) | [`0.7.7/fluid-spec.html`](/fluid/specs/0.7.7/fluid-spec.html) |
| **0.7.6** | **Stable (latest)** | [`fluid-schema-0.7.6.json`](/fluid/schema/fluid-schema-0.7.6.json) | [`0.7.6/fluid-spec.html`](/fluid/specs/0.7.6/fluid-spec.html) |
| 0.7.5 | Stable | [`fluid-schema-0.7.5.json`](/fluid/schema/fluid-schema-0.7.5.json) | [`0.7.5/fluid-spec.html`](/fluid/specs/0.7.5/fluid-spec.html) |
| 0.7.4 | Stable | [`fluid-schema-0.7.4.json`](/fluid/schema/fluid-schema-0.7.4.json) | [`0.7.4/fluid-spec.html`](/fluid/specs/0.7.4/fluid-spec.html) |
| 0.7.3 | Stable | [`fluid-schema-0.7.3.json`](/fluid/schema/fluid-schema-0.7.3.json) | [`0.7.3/fluid-spec.html`](/fluid/specs/0.7.3/fluid-spec.html) |
| 0.7.2 | Stable | [`fluid-schema-0.7.2.json`](/fluid/schema/fluid-schema-0.7.2.json) | [`0.7.2/fluid-spec.html`](/fluid/specs/0.7.2/fluid-spec.html) |
| 0.7.1 | Stable — [see note](#_0-7-1-two-documents-share-one-id) | [`fluid-schema-0.7.1.json`](/fluid/schema/fluid-schema-0.7.1.json) | [`0.7.1/fluid-spec.html`](/fluid/specs/0.7.1/fluid-spec.html) |
| 0.5.7 | Historical | [`fluid-schema-0.5.7.json`](/fluid/schema/fluid-schema-0.5.7.json) | [`0.5.7/fluid-spec.html`](/fluid/specs/0.5.7/fluid-spec.html) |
| 0.4.0 | Historical | [`fluid-schema-0.4.0.json`](/fluid/schema/fluid-schema-0.4.0.json) | [`0.4.0/fluid-spec.html`](/fluid/specs/0.4.0/fluid-spec.html) |
| 0.3.0 | Historical | [`fluid-schema-0.3.0.json`](/fluid/schema/fluid-schema-0.3.0.json) | [`0.3.0/fluid-spec.html`](/fluid/specs/0.3.0/fluid-spec.html) |
| 0.2.0 | Historical | [`fluid-schema-0.2.0.json`](/fluid/schema/fluid-schema-0.2.0.json) | [`0.2.0/fluid-spec.html`](/fluid/specs/0.2.0/fluid-spec.html) |
| 0.1.1 | Historical | [`fluid-schema-0.1.1.json`](/fluid/schema/fluid-schema-0.1.1.json) | — |
| 0.1.0 | Historical | [`fluid-schema-0.1.0.json`](/fluid/schema/fluid-schema-0.1.0.json) | — |
| 0.0.1 | Historical | [`fluid-schema-0.0.1.json`](/fluid/schema/fluid-schema-0.0.1.json) | — |

For what changed between any two versions, see the [**Changelog**](/fluid/schema/changelog). For the release notes, see [**What's New**](/fluid/releases/).

---

## Stable and preview versions

| Status | Meaning |
|---|---|
| **Stable** | Published and settled. Each stable version is checked on every pull request by [`scripts/check-compat.py`](https://github.com/open-data-protocol/fluid/blob/main/scripts/check-compat.py): a document valid under one version must stay valid under the next (see [GOVERNANCE.md](https://github.com/open-data-protocol/fluid/blob/main/GOVERNANCE.md#versioning-and-compatibility)). There is one exception: a rule that protects secrets or access may become stricter, announced in a preview first. A part that is listed as experimental is outside this rule. No stable version has one yet. |
| **Preview** | Published so that its `$id` resolves and a document that declares it can be validated by any JSON Schema validator. It is **not settled**: until it is promoted to stable, its fields and their meaning can still change, and the file at its URL is replaced when they do. This is about 0.7.7. From 0.8.0 on, previews are numbered, and a published one never changes. |
| **Historical** | 0.5.7 and earlier. These predate the compatibility promise, which the gate enforces from 0.7.1 on. Several of those transitions removed or narrowed fields; the [Changelog](/fluid/schema/changelog) marks which. |

### What "preview" means for you

- **A contract opts in explicitly**, by declaring `fluidVersion: "0.7.7"`. Nothing else selects a preview.
- **Expect to re-validate.** The compatibility gate compares two *versions*. It cannot compare one revision of the 0.7.6 file with an earlier revision of the same file, so a contract written against an earlier revision of 0.7.7 may need changes after a later one. The schemas up to 0.7.7 are authored in the reference implementation, [forge-cli](https://github.com/Agenticstiger/forge-cli), where `fluid_build/schemas/fluid-schema-0.7.7.json` can change while 0.7.7 is a preview; its history is the record of those changes.
- **Promotion** makes a preview the latest stable version and is announced in its release notes. 0.7.5 went through the same path: it was an opt-in preview in forge-cli from 0.9.0 and was promoted to stable in forge-cli 0.12.0, when 0.7.6 opened as the next preview. 0.7.6 followed: promoted in forge-cli 0.26.0, when 0.7.7 opened as the next preview.

### How the reference implementation treats a preview (non-normative)

[`data-product-forge`](/fluid/concepts/forge-cli) bundles 0.7.7 and validates a contract that declares it (`✅ Valid FLUID contract (schema v0.7.7)`), but never chooses it on its own: its newest *stable* bundled version, 0.7.6, is its default. This describes one implementation. The standard's rule is only the one in [Validation semantics](/fluid/schema/specification#validation-semantics): a document is validated against the schema of the version it declares.

---

## Choosing `fluidVersion`

A document is validated against the schema whose version matches its `fluidVersion` ([Validation semantics](/fluid/schema/specification#validation-semantics)). Three consequences are easy to miss:

1. **To use a field, declare the version that defines it.** The 0.7.5 schema's own `fluidVersion` enum also accepts `"0.7.3"` and `"0.7.4"`. That does not make a document declaring `"0.7.4"` valid when it uses a 0.7.5 field: its matching schema is 0.7.4, which rejects the field. For example, `binding.platform: confluent` (added in 0.7.5) in a contract declaring `"0.7.4"` is invalid, although the 0.7.5 schema alone would accept it. The reference implementation agrees: it reports `'confluent' is not one of [...]` against schema v0.7.4.
2. **Point your editor at the matching schema.** In a `# yaml-language-server: $schema=…` line, use the URL of the version the file declares. Pointing an older file at a newer schema hides exactly the mistake in (1).
3. **To upgrade, change the number.** In almost every case nothing else is needed: a later stable version is meant to accept every valid document of the version before. The few exceptions are in the next section.

### Contracts that a later version refuses

A contract that keeps its `fluidVersion` is not affected by anything here: it is always checked against the version it declares.

The stable versions were released as additive. The compatibility check later found these exceptions, most of them when it became stricter. A published schema does not change, so these exceptions stay:

- **0.5.7 to 0.7.1.** Nine members of a build's `execution` took any value and now have a type: `platform`, `image`, `executor` and `serviceAccount` under `runtime`, and `cron`, `timezone`, `datasets`, `datasetsOperator` and `timetable` under `trigger`. `platform`, `executor` and `datasetsOperator` take only the listed values. This step is older than the [compatibility promise](https://github.com/open-data-protocol/fluid/blob/main/GOVERNANCE.md#versioning-and-compatibility).
- **0.7.1 to 0.7.2.** An entry of `notifications[]` no longer takes extra members. A column `type` must be one of the type names the schema lists, with or without simple parameters in round brackets, such as `varchar(255)`. 0.7.1 took any text, so `array<string>`, `bigint unsigned` or `map(string, array(int))` is refused. See the [release note](/fluid/releases/0.7.2#backward-compatibility-with-0-7-1-two-narrowing-changes).
- **0.7.4 to 0.7.5.** On an acquisition build, four members of `kafka-connect` took any value and now have a type. `sink_topics` is a list of texts, `iceberg_sink_enabled` is true or false, `iceberg_catalog_overrides` is an object whose values are texts, and `streamingSink` is an object with a fixed set of members.
- **0.7.5 to 0.7.6.** In `exposes[].policy.privacy.masking[].params`, four members took any value and now have a type. `keepFirst` and `keepLast` are whole numbers from 0 to 64. `keyEnv` and `saltEnv` are names of environment variables in upper case, with at most 128 characters.

0.7.7 is stricter than 0.7.6 in more places. The plan is that three of its rules become wider again before it is stable: the length of Airflow ids, the levels of an `enum` column and the length of a version. What is stricter after that protects secrets or access, or belongs to an experimental part. The release notes will name each place with its reason.

[`scripts/compat-waivers.txt`](https://github.com/open-data-protocol/fluid/blob/main/scripts/compat-waivers.txt) records each one from 0.7.1 on, with a value that shows it. It also records what the 0.7.7 preview narrows.

---

## 0.7.1: two documents share one `$id`

The 0.7.1 file published here and the 0.7.1 file the reference implementation bundles carry the same `$id` (`…/schema/fluid-schema-0.7.1.json`) but are different documents, and they disagree in both directions:

- The reference implementation's copy accepts fields the published file rejects — for example top-level `orchestration`, `binding.icebergConfig` and `exposes[].contract.quality`.
- It also rejects documents the published file accepts — for example an extra member on a `notifications[]` entry, or a column `type` outside its list of type names.

This repository does not re-synchronise 0.7.1 (see [CONTRIBUTING.md](https://github.com/open-data-protocol/fluid/blob/main/CONTRIBUTING.md#where-the-schema-is-written)), so the file above is the 0.7.1 that this site documents. If a 0.7.1 result has to be reproducible across tools, validate against this file, or move the contract to 0.7.2 or later, where the published files and the reference implementation's copies agree on which documents are valid.

## 0.4.0 and earlier: `$id`s that do not resolve

The schemas from 0.0.1 to 0.4.0 declare `$id`s on `open-data-protocol.org`, a host that does not resolve, and their `$id`s do not follow the FLUID version (0.1.0 and 0.1.1 both declare `…/fluid.schema.v2.0.json`, 0.2.0 declares `…/fluid.schema.v2.3.json`). Two different documents sharing an `$id` cannot both be registered in a validator that keys schemas by `$id`. Load these files by their URL on this site instead. They are kept unchanged as history; from 0.5.7 on, every `$id` is the file's own URL here.
