# From 0.7.7 to 0.8.0

This page is for people who write contracts and for people who build tools. It is about the first preview, `0.8.0-preview.1`, published on 1 January 2027.

## Do you have to move?

No. `0.8.0-preview.1` is a preview. It is for trying out.

A contract changes its version only when you change `fluidVersion`. A contract that says 0.7.6 or 0.7.7 is still checked against the version that it names.

## Try it on your computer

You need Python 3.11 or newer. Everything runs on your computer, without an account.

**1. Install the reference implementation** in version `0.58.0` or newer, with its part for local work. A virtual environment keeps it apart from your other tools:

```bash
python3 -m venv fluid-preview
source fluid-preview/bin/activate
pip install "data-product-forge[local]>=0.58.0"
```

On Windows, the second line is `fluid-preview\Scripts\activate`.

**2. Make a new folder with two files.** The data is `trips.csv`:

```text
station,minutes
Central,12
Harbour,31
Central,8
```

The contract is `contract.fluid.yaml`. DuckDB runs its SQL:

```yaml
fluidVersion: 0.8.0-preview.1
kind: DataProduct
id: demo.bike_trips
name: Bike trips
metadata:
  owner: { team: demo }

exposes:
  - exposeId: trips_per_station
    kind: table
    contract:
      schema:
        - { name: station, type: string, required: true }
        - { name: trips, type: bigint, required: true }
        - { name: minutes, type: double }
    binding:
      platform: local
      format: csv
      location: { path: ./out/trips_per_station.csv }

build:
  pattern: embedded-logic
  engine: duckdb
  properties:
    language: sql
    sql: |
      SELECT station, count(*) AS trips, avg(minutes) AS minutes
      FROM read_csv('trips.csv')
      GROUP BY station
      ORDER BY station
```

**3. Check the contract, look at the plan, and run it.** Do this in the new folder:

```bash
fluid validate contract.fluid.yaml
fluid plan contract.fluid.yaml
fluid apply contract.fluid.yaml --yes
```

Open the result, `out/trips_per_station.csv`, in any editor. It says how many trips began at each station, and how many minutes they took on average:

```text
station,trips,minutes
Central,2,10.0
Harbour,1,31.0
```

**4. Compare it with 0.7.7.** Change only the first line to `fluidVersion: 0.7.7`, and run the three commands again. The result is the same. Then add these two lines at the end:

<!-- fluid-check: merge-into=prev -->
```yaml
sovereignty:
  jurisdiction: CH
```

0.7.7 refuses them, because Switzerland is not in its list. With `fluidVersion: 0.8.0-preview.1`, the contract is valid: a new name needs no new version of FLUID.

To try one of your own contracts, change its `fluidVersion` and read on. Does something not work? Please [open an issue](https://github.com/open-data-protocol/fluid/issues).

## For authors

### 1. Look for experimental parts

0.7.7 has parts that are marked as experimental. 0.8 does not have them in its core. A contract for 0.7.6 does not need this step, because 0.8 keeps all of 0.7.6.

| Topic | Experimental in 0.7.7 |
|---|---|
| Builds | How the reference implementation runs Spark, and its compute classes. How it reads Kafka and writes the rows. The `changes` of an acquisition sink |
| Outputs | In `binding.properties`: `registry`, and the `topic` of a Kafka topic. `protobuf` of a column. A Kafka topic as an output is not experimental. The upkeep of Iceberg tables. `producer`, for an output whose records come from outside the product |
| Schedules | Pools and task runners of Airflow. Alerts |
| Rules about data | Rules about valid data and conditions, with their expression language. The life cycle of an entity. `minChildren` of a relationship. `identifierFormat`, `placeholders` and `sharedAttribute` of a column |
| Data profiles | All of them |
| Privacy | The privacy of releases, with the masking strategies `scale`, `shift` and `permute`. `audience` and `clearance` of a consumer |

The full list is in [`scripts/experimental-parts.json`](https://github.com/open-data-protocol/fluid/blob/main/scripts/experimental-parts.json).

Does your contract use one of these parts? From version `0.60.0` on, the reference implementation has a place for each of them, in [extensions of its own](https://agenticstiger.github.io/forge_docs/advanced/forge-extensions.html). This command shows what would change in your contract, and writes nothing:

```bash
fluid contract upgrade contract.fluid.yaml
```

With `--write`, it changes the contract and the files that belong to it, such as its overlays. It changes `fluidVersion` too, so step 2 is done then. When the new contract does not pass the checks of the tool, it writes nothing and says why.

These extensions belong to one tool, and not to FLUID. If you use another tool, or an older version of this one, stay on 0.7.7 for now.

Do not rely on the validator for this step. 0.8 refuses most experimental parts. A few stand in objects where 0.7.6 accepts anything, such as `computeClass`. 0.8 accepts them there and gives them no meaning. The [advice](#_4-read-the-advice) `experimental-part` names them.

### 2. Change `fluidVersion`

<!-- fluid-check: merge-into=minimal@0.8.0-preview.1 -->
```yaml
fluidVersion: 0.8.0-preview.1
```

Name the preview in full. The schema of this preview refuses `0.8.0`.

If your contract says 0.7.6 or less today, first read [Fields with a new description](/fluid/releases/0.7.7#fields-with-a-new-description). 0.8 describes these fields like 0.7.7. One of them can delete data: `lifecycle.expire` now also works for Snowflake tables.

Write a text in quotes when it is one of the words yes, no, on, off, y or n, such as `jurisdiction: "NO"`. Without quotes, some YAML readers make `false` of it.

### 3. Validate

Check the contract against [the schema of the preview](/fluid/schema/fluid-schema-0.8.0-preview.1.json). A contract that is valid as 0.7.6 is valid here. So is a contract for 0.7.7 that uses no experimental part. The reference implementation supports this preview from version `0.58.0` on, so `fluid validate` checks it too. So does the [example tool](/fluid/guide/test-your-tool#start-with-the-smallest-tool).

`fluid validate` also asks whether the reference implementation can run the contract. So it can refuse a contract that is valid, for example one with a platform that it does not know. `fluid validate --spec-only` checks only the rules of FLUID.

Valid means valid by the rules of JSON Schema. For 0.7.6 and 0.7.7, a validator in Python also accepts an id that ends in a line break, an identity in `binding.principals` with a carriage return in it, and a duration with digits of another script. 0.8 refuses all three.

Five rules cannot be written in a schema. A contract that breaks one is not consistent, and a tool treats that as an error:

- Each `exposeId` is unique.
- Each build id is unique.
- A build names only outputs that exist.
- Each required extension is used.
- Where an extension stands in for a missing `contract` or `sql`, at least one extension at that place is required.

### 4. Read the advice

The [advice](/fluid/schema/0.8.0-preview.1/advice.json) is a second schema. It never makes a contract invalid. `fluid validate` shows it under "Advice". In the file, each piece of advice has an id, such as `unknown-name`.

Some things that 0.7.7 refuses get advice in 0.8, such as the form of a secret reference.

## What gets a meaning

Until now, quality rules had names and no definitions. 0.8 [defines them](https://github.com/open-data-protocol/fluid/blob/main/source/core/quality.json). These four changes do not make a contract invalid. They change what it says.

### `accuracy` is a share of rows

The `threshold` of `accuracy` is the share of rows that are right. It is not a limit for the values.

A rule that already names a share, such as `0.999`, needs no change.

Before, a rule used it as a limit for the values. This is a part of the `contract` of an output:

<!-- fluid-check: merge-into=minimal@0.7.7 at=exposes/0/contract -->
```yaml
dq:
  rules:
    - id: minutes_not_negative
      type: accuracy
      selector: minutes
      threshold: 0
      operator: ">="
      severity: error
```

After, the limit is in the `validationRules` of the column, and a `valid_values` rule checks it:

<!-- fluid-check: merge-into=minimal@0.8.0-preview.1 at=exposes/0/contract -->
```yaml
schema:
  - name: minutes
    type: integer
    validationRules:
      - type: range
        constraint: ">= 0"
dq:
  rules:
    - id: minutes_not_negative
      type: valid_values
      selector: minutes
      severity: error
```

This rule has no `threshold`, so the share has to be 1.

### A `selector` names columns

The `selector` of a rule is the name of a column, several names with commas between them, or `*` for the whole output. FLUID gives an expression, such as `minutes >= 0`, no meaning. A tool that does not understand it reports the rule as not checked. Write the limit in the `validationRules` of the column, as in the example above.

### An output without rows

Most rules are not measured when an output has no rows. Only `schema` and a rule about the number of rows are measured. A rule that is not measured is not a pass, and it does not stop a run. A tool says that it did not measure it.

### A threshold that is no share

For `completeness`, `uniqueness`, `valid_values` and `accuracy`, the threshold is more than 0 and at most 1. Write 99 percent as `0.99`. Another number gets the advice `share-out-of-range`.

## Fields that were unclear

0.8 also says what these fields mean. No contract becomes invalid.

| Field | What it means now |
|---|---|
| A stage of a multi-stage build without a `pattern` | With `sql` in its `properties`, it counts as `embedded-logic`. Any other stage counts as `hybrid-reference` |
| `always` in the `dependencies` of a build | The build does not wait for the other one |
| `rowLevelPolicy` and `rowFilters` at one output | Both count. A reader sees only the rows that pass both |
| `nonAdditiveDimension` of a measure | It names a dimension of the type time |
| `createdAt` in `metadata` | The time when the data product was created. The contract can be newer |
| An output without a `schemaPolicy` | It counts as `strict`: the run stops when the schema of the source changes, for example with a new column |
| The checks `range`, `regex` and `unique` of an acquisition build | A record without a value passes. `not_null` requires a value |
| `severity` of a check in an acquisition build | `warn` and `info` only report a failure, and the data is stored. With `error`, `onError` decides |
| `delivery.dlq.enabled: false` in an acquisition build | A record that fails a check with `error` stops the run, unless `quality.onError` is `best_effort` |
| A check of a whole run, such as `row_count_anomaly` | When it fails with `error`, the run stops, unless `quality.onError` is `best_effort` |
| `readers` and `writers` in `policy.authz` | These names get the access. A tool that does not give it says so |
| `privacy.masking`, and `approvalRequired` of a task | A tool that cannot do this stops |
| `privacy.rowLevelPolicy` | A tool that cannot apply it grants nobody access, as with `rowFilters` |
| An `agentPolicy` without `canStore`, `canReason` or `retentionPolicy.requireDeletion` | For each missing word, the careful answer counts: an AI system must not keep the data, an agent must not reason over it in several steps, and the data must be deleted after use |
| A check that a tool cannot do, such as a `freshness` rule without a `window` | The tool reports it as not checked, never as passed, and the run goes on |
| `selector` of a `freshness` rule | It names the column with the time |
| `freshnessSLO` in `qos` | The longest time since the output was last written. It says nothing about the age of the data. For that, use a quality rule of the type `freshness` |
| `concurrency.lock.timeout` in an acquisition build | The longest time that a run waits for another one |

Three things to know about the reference implementation in the previews:

- It compares the columns of the source with the contract only when the engine is `duckdb`. With another engine, a new column is stored. When the contract asks for a stop, the run says that the columns were not checked.
- With `duckdb` and without a `schemaPolicy`, it stores a new column. From the stable 0.8.0 on, it stops the run. To stop the run now, write `schemaPolicy: strict`.
- With `duckdb` and a source of several CSV or Parquet files, it sees a column that is only in a later file from version `0.60.0` on. Older versions can leave it out, and the run does not say so.

Its [upgrade notes](https://agenticstiger.github.io/forge_docs/upgrading.html) name its known issues, version by version.

## What you can write now that was refused before

Each of these is refused as 0.7.6 and as 0.7.7, and valid as `0.8.0-preview.1`. The reference implementation cannot run all of them yet, so check them with `fluid validate --spec-only`.

| What | Place |
|---|---|
| A platform outside the old lists, such as `palantir-foundry` | `exposes[].binding.platform` |
| A country outside the old list, such as `CH` | `sovereignty.jurisdiction` |
| A column type such as `vector(768)` | `exposes[].contract.schema[].type` |
| A `workspace` and a `branch` | `exposes[].binding.location` |
| `agent` as the type of a consumer | `consumers[].type` |
| An extension at an output | `exposes[].extensions` |
| A SHA-512 digest | `consumes[].upstreamDigest` |
| A time below one second, such as `PT0.2S` | `exposes[].qos.latencyP95` |
| The sensor `GCSObjectExistenceSensor`, as Airflow calls it | `orchestration.airflow.sensors[].sensorType` |

## For tool makers

### Compare version numbers

- From 0.8 on, the third number is only for corrections. A correction changes no rule. A tool that knows one `0.8.x` knows them all.
- A change to the rules of the core gets a new second number, such as 0.9.0.
- A preview is a version of its own. The reference implementation will support only the newest one.
- Versions sort in this order: `0.8.0-preview.2`, `0.8.0-preview.10`, `0.8.0`, `0.8.1` ([code](https://github.com/open-data-protocol/fluid/blob/main/scripts/schema_versions.py)).

### Handle what you do not know

| You meet | What your tool does |
|---|---|
| An unknown version | Says so and does not act on the contract |
| An unknown name | Does not guess. Says which part it cannot act on. It stops an action that it cannot do right without the name |
| An unknown extension | Says so. Keeps it when it writes the contract |
| An unknown extension in `requiredExtensions` | Does not act on the contract: runs no build, creates, changes and deletes nothing, publishes nothing and gives no access |
| A protection that it cannot give, such as masking or an approval | Stops |
| A check that it cannot do | Reports it as not checked, never as passed |
| A build that names nothing to run | Says so, and never reports it as run |
| `NO`, `yes` or `on` without quotes, and its reader makes a boolean of it | Says which word needs quotes. In 0.8, such a word is in quotes when it is a text, and a boolean is only `true` or `false` |

A check that cannot finish is no success.

### Published files

From 0.8 on, a published file never changes. A change makes the next version. Copy the files from the tag `v0.8.0-preview.1` and compare them with [`scripts/published.json`](https://github.com/open-data-protocol/fluid/blob/main/scripts/published.json).

### Run the test cases

The cases are data, so you can use them in any language. [`tests/README.md`](https://github.com/open-data-protocol/fluid/blob/main/tests/README.md) explains the format and what a tool does with each case. The cases of this preview are in its release, in the folder `tests/0.8.0/`:

```bash
git clone --depth 1 --branch v0.8.0-preview.1 https://github.com/open-data-protocol/fluid
cd fluid
```

In Python:

```bash
pip install "jsonschema[format]>=4.22"
python3 conformance/run.py --version 0.8.0-preview.1
```

In JavaScript, with the validator Ajv:

```bash
npm ci --prefix conformance
python3 scripts/build_schema.py --out /tmp/fluid
python3 scripts/build_advice.py --out /tmp/fluid
node conformance/run.mjs /tmp/fluid
```
