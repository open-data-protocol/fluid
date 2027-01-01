# The FLUID conformance corpus

This directory is the operative definition of "FLUID-conformant".

A schema tells you what shape a document has. It does not tell you whether two
implementations agree about it. FLUID already has more than one first-party
reader of the same contract — `FluidSchemaManager` in forge-cli, the FLUX
engine's `seam/`, and the Command Center — and until this corpus existed,
nothing proved they agreed. The corpus is how they are held to one answer, and
how a third party can demonstrate conformance without asking our permission.

**The corpus is data.** Reading it requires only a JSON parser. The runner in
`../conformance/` is a convenience for Python; it is not the definition, and an
implementation in any language is conformant if it reproduces these verdicts.

## Layout

```
tests/
  <version>/            # core tier: every conformant validator must agree
    envelope.json
    expose.json
    ...
  optional/<version>/   # behaviour an implementation may legitimately not have
    metadata.json
  extensions/           # for a tool that knows a shared extension
    <name>.json
  meta_test.py          # proves the gates can fail
```

Each schema version that has a directory here is run by `conformance/run.py`;
versions without one are not part of the corpus. Today these are:

- 0.7.5
- 0.7.6
- 0.7.7, the latest stable version
- 0.8.0, which appears in numbered previews. All of them share this directory, and its
  cases are for the preview that [`source/`](../source/README.md) is written for. The
  cases of an earlier preview are in its release, such as `v0.8.0-preview.1`. The runner
  makes a schema that is not published yet from the source

The 0.7.6 directory carries every 0.7.5 group, ported unchanged apart from the
version strings, plus groups for what 0.7.6 adds. The 0.7.7 directory carries
every 0.7.6 group the same way, plus groups for what 0.7.7 adds. The 0.8.0
directory also starts from the 0.7.6 groups, because 0.8 keeps all of
0.7.6. It has groups for what 0.8 takes from 0.7.7, and
`experimental-parts.json` for what it does not take. When 0.8 changes a rule, the
case about it changes in the same pull request.

The core/optional split follows
[JSON-Schema-Test-Suite](https://github.com/json-schema-org/JSON-Schema-Test-Suite).
The core tier asserts only what every conformant JSON Schema 2020-12 validator
must do. The optional tier asserts behaviour the specification permits but does
not require — today, `format` assertion (see "Format assertion" below).

## File format

```json
{
  "corpusVersion": "0.7.5",
  "schema": "https://open-data-protocol.github.io/fluid/schema/fluid-schema-0.7.5.json",
  "group": "envelope",
  "description": "What this group pins down.",
  "cases": [
    {
      "description": "minimal document carrying exactly the required members",
      "contract": { "fluidVersion": "0.7.5", "...": "..." },
      "valid": true
    },
    {
      "description": "metadata present but owner absent",
      "contract": { "...": "..." },
      "valid": false,
      "errors": [{ "pointer": "/metadata", "keyword": "required", "detail": "owner" }]
    }
  ]
}
```

| Field | Meaning |
|---|---|
| `contract` | A complete FLUID document. Not a fragment. |
| `valid` | Whether a conformant implementation accepts it. |
| `errors` | Required when `valid` is false. Why it must be rejected. From 0.8 on, a case names everything that the JSON Schema complains about. See below. |
| `pointer` | RFC 6901 pointer to the failing instance location. `""` is the root. |
| `keyword` | The JSON Schema keyword that must fail: `required`, `enum`, `pattern`, `type`, `additionalProperties`, `minItems`, … |
| `detail` | For `required`, the missing property. For `additionalProperties`, the offending one. |
| `problems` | Only from 0.8 on and when `valid` is true. The problems of a contract that is not consistent. See below. |
| `advice` | Optional, and only when `valid` is true. The advice that the contract gets. See below. |
| `applied` | Optional, for a valid case from 0.8 on. The contract as it is for an environment. See below. |
| `tool` | Optional. What a tool does with a contract that has something it cannot know. See below. |

### Messages

A person who makes one mistake must read about that mistake only. So from 0.8 on,
`errors` names every place and every keyword that the schema complains about, and
`meta_test.py` fails when one is missing. Two rules with the same keyword at one place
count once. A runner asks for less: each listed error must be among the errors that it
finds, because other validators can report more than one error for a rule.

### Consistency

From 0.8 on, five rules say what a JSON Schema cannot. They apply to a contract that
the schema accepts:

| `rule` | The problem | `pointer` |
|---|---|---|
| `output-id` | Two outputs have the same `exposeId`, in the contract or in the overrides for one environment | The later `exposeId` |
| `build-id` | Two builds have the same `id` | The later `id` |
| `build-output` | A build, or one of its `transformations`, names an output that the contract does not have | The name in `outputs` |
| `unused-extension` | A required extension is not used anywhere in the contract | The name in `requiredExtensions` |
| `open-gap` | An extension stands in for a missing `contract` or `sql`, and none of the extensions there is required | The `extensions` at that place |

A contract with a problem is not consistent, and a tool treats that as an error.
`problems` names all of them. A valid case without `problems` has none, and the
runner checks that too.

The rules are a part of 0.8, like its schema. A tool goes by the `fluidVersion` of the
contract: one that says 0.7.6 is checked without them. The runners go by the folder of
the case.

The rules look at the contract as it is written. A tool that applies the changes for
an environment checks the result once more. The outputs of a stage in a multi-stage
build are not looked at, because a stage can make something that only a later stage
reads. `conformance/consistency.py` and `conformance/consistency.mjs` have the rules as
code.

### Environments

`environments` says what differs in an environment, such as dev or prod: an object
changes member by member, an output is found by its `exposeId`, a `binding` that names
another platform replaces the whole one, another format on the same platform replaces
the whole `location`, and anything else, such as a list, is replaced. The cases in
`0.8.0/environments.json` are for a tool that applies these changes.

```json
"applied": { "prod": { "fluidVersion": "...", "...": "..." } }
```

Each object in `applied` is the whole contract for that environment. It has no member
`environments`, so leave that out before you compare. The order of the members in an
object does not count, and the order in a list does. Each of these contracts is valid
and consistent. `conformance/environments.py` and `conformance/environments.mjs` have
the rule as code.

No case says what a tool does when an environment names an output that the contract does
not have, or has an output without an `exposeId`, because the text of `environments` does
not say it.

### Advice

Advice is about a contract that is valid. It comes from a second schema, which
`scripts/build_advice.py` makes (see [`source/`](../source/README.md)). The versions
up to 0.7.7 have none.

```json
{
  "description": "a column type with a typing error",
  "contract": { "...": "..." },
  "valid": true,
  "advice": [{ "pointer": "/exposes/0/contract/schema/0/type", "id": "unknown-type" }]
}
```

The list is complete: every advice that the contract gets is in it, and an empty
list says that it gets none. A case without `advice` says nothing about it. Each
object has exactly `pointer` and `id`. A failed rule counts only when the rule has a
`description`. Its `title` is the id. The same pointer and id count once.

Three pieces of advice need code, because a schema cannot compare an environment with the
contract. An environment can name another platform for an output. Then nothing of the
`binding` in the contract counts there, also not what protects the data:

| `id` | The `binding` in the contract | The `binding` in the environment |
|---|---|---|
| `lost-encryption` | sets the encryption: it has `encryption`, and its `kms` is not `none` | has no `encryption` |
| `lost-principals` | keeps somebody out: it has `principals`, and at least one of them has an empty list (`[]`), so nothing is granted to that one | has no `principals` |
| `lost-governance` | says who can read what: `governance.lakeFormation` has `grants`, `tags` or a `rowFilter`, and not an empty one | has no `governance` |

The pointer is the `binding` in the environment, such as
`/environments/prod/exposes/0/binding`. A member there is enough, also when it limits
nothing, such as `encryption: { kms: none }`. When the environment names the platform
`local`, the machine where the tool runs, there is none of this advice, because a key or
a principal has no use there. Nor is there any for an output that the contract does not
have.

The texts are in the second schema too, as definitions that have the id as their name. No
rule refers to them. A version without such a definition does not have this advice: in
the first preview, a `binding` always changes member by member, so nothing is lost.
`conformance/environments.py` and `conformance/environments.mjs` have the rule as code.

A tool can group its messages by the id, or translate them, without reading their text.

### Tools

A validator is not the only tool. Others read a contract, write it, or act on it. The
cases in `0.8.0/made-up-names.json` are for them. Each contract has one thing that a
tool cannot know. Most often it is a made-up name, at one of the places that take new
names. It begins with `example` or `com.example.`, and no register will ever have it.
A tool never treats these names in a special way.

```json
"tool": { "unknown": ["/builds/0/engine"], "stops": ["run"] }
```

| Member | A tool that | does this |
|---|---|---|
| `unknown`: places in the contract | reads contracts | It says for each place that it does not know what stands there |
| | writes contracts | It keeps what stands there as it is |
| `stops`: some of `run`, `publish` and `access` | runs a build, publishes the product or gives access | It does not do what is in the list, and says why. It may do the rest |

`run` means to run a build, `publish` to create or announce an output, and `access` to
let somebody read it. A tool needs a name when it cannot do the action right without it.
So an unknown engine stops the build and not the access. An unknown extension stops
nothing, unless the contract requires it. An unknown law stops a deployment when a
violation would block it, because the tool cannot tell whether there is one.

The runners here only check that these cases are in order. To check a tool, read each
contract with it, write it again, and try each action. A place for new names stops
working when nobody uses it ([RFC 9170](https://www.rfc-editor.org/rfc/rfc9170)), and
these cases use every place from the first day.

To test a tool that reads and checks contracts, run `conformance/check_tool.py`.
[Write a tool that reads FLUID](../docs/guide/test-your-tool.md) says how.

### Shared extensions

`extensions/<name>.json` has the cases for the shared extension of that name. A tool
that does not know the extension leaves them out. The file has the same format, with two
differences:

- `group` is the name of the extension. There is no `schema`, because a shared extension
  has no address yet. Its schema is in [`source/extensions/`](../source/README.md).
- The core accepts every contract in this file, and the contract is consistent. So
  `valid` and `errors` are about the schema of the extension alone.

`corpusVersion` is the version that `source/` is written for. The cases run with it.
`meta_test.py` takes out each part of the schema once, and a case must notice.

### Assertions

Three rules make the assertions portable and durable:

1. **Never assert on message text.** Wording is a rendering choice and every
   validator words it differently. Keyword and pointer are interoperable facts.
2. **Expectations are partial.** A case names only the fields it means to pin,
   so a case does not break when an unrelated part of the schema moves.
3. **An invalid case must say why.** A case that only asserts "rejected" passes
   for any reason at all, including reasons its author never intended. The
   runner refuses to load one.

Two further rules make cases meaningful rather than merely present:

4. **Minimality.** An invalid case differs from a valid document in exactly the
   one way under test. Two defects in one document prove neither.
5. **Falsifiability.** For every constraint the schema expresses, some case must
   go red if that constraint were deleted. That is the coverage bar — not
   "there are tests" but "weakening this definition is caught".

## Running it

```bash
# the [format] extra matters: without it jsonschema registers no
# date-time checker, and the optional tier passes vacuously
pip install "jsonschema[format]>=4.22"

python3 conformance/run.py                     # every version with a directory
python3 conformance/run.py --version 0.7.5     # one version
python3 conformance/run.py --group agentpolicy # one group
python3 conformance/run.py --junit report.xml  # for CI
python3 conformance/run.py --list              # print test ids
```

The runner exits 0 when every case behaves as the corpus says, 1 when one does
not, and 2 when it could not judge: a malformed corpus, a run that selects no
case (a `--group` that matches nothing, for example), a source that does not make
a schema, or, without `--version`, no corpus for the version of the source or for one
that `scripts/schema-versions.json` names as `latestStable` or `preview`.
`conformance/mutation_coverage.py` likewise exits 2 instead of giving a
percentage of nothing.

The cases of 0.8.0 also run in JavaScript, with the validator Ajv. Both languages
must give the same verdict, the same declared errors, the same problems and the same
advice:

```bash
npm ci --prefix conformance
python3 scripts/build_schema.py --out /tmp/fluid
python3 scripts/build_advice.py --out /tmp/fluid
node conformance/run.mjs /tmp/fluid
```

Against the reference implementation, which is implementation #1 under test and
never the referee:

```bash
pip install data-product-forge
python3 conformance/check_reference.py
```

It fails when the release does not know a published version. A preview can be published
before a release reads it: then `--without 0.8.0-preview.2` leaves it out, by name.

And to prove the gates can actually fail:

```bash
pip install "pyyaml>=6,<7"
python3 tests/meta_test.py
```

## Known failures

`../conformance/known-failures.txt` lists test ids that are expected to fail:
one per line, `#` comments, kept sorted. Known-failing cases are still
**executed**, so a fix flips them green loudly rather than silently — the
[connectrpc/conformance](https://github.com/connectrpc/conformance) refinement
of protobuf's `failure_list`. A listed test that starts passing is an error,
and so is an entry naming a test that no longer exists.

The file is how a strict gate stays adoptable on the day it lands: a real
shortcoming is recorded in the repository instead of being hidden by weakening
the corpus.

## Questions the corpus has surfaced

Recorded here because a conformance suite's job is to turn disagreements into
written questions rather than silent divergence. One was answered by the
specification, the other by a fix in the reference implementation.

### Format assertion

*Is `format` assertive in FLUID?*

**Answered — it is not.** The specification now states that `format` is an
annotation, and that a validator MUST NOT reject a document solely because a
string fails to match the format named for it, under [Validation
semantics](https://open-data-protocol.github.io/fluid/schema/specification#validation-semantics).

This corpus had already assumed that reading, because it is the Draft 2020-12
default and the weaker of the two; the difference is that the core tier now
runs without format assertion because the specification says so, rather than
because the question was open. The cases that depend on assertion stay in
`optional/` for implementations that opt in. A FLUID document is still **not**
guaranteed to have a well-formed `metadata.owner.email` merely because it
validates — that is now a stated property rather than an accident.

Recorded here rather than deleted: a question this corpus surfaced and the
specification then settled is the outcome the section exists to produce, and
removing the trail would hide that the answer was ever in doubt.

### Draft 7 validator on a 2020-12 schema

*Does the reference implementation validate 2020-12 schemas correctly?*

**Answered — it does now.** It used to validate a 2020-12 schema with a
Draft 7 validator: `fluid_build/schema_manager.py` constructed a
`jsonschema.Draft7Validator` while every published schema declares
`"$schema": "https://json-schema.org/draft/2020-12/schema"`. That was latent
while the schemas used only `$defs` from the 2020-12-only keyword set, and
would have become a silent-acceptance bug the moment a schema used
`prefixItems`, `unevaluatedProperties`, `dependentRequired`, `minContains` or
`maxContains`: Draft 7 ignores unknown keywords, so the implementation would
accept documents the published standard rejects, with no error anywhere.

forge-cli fixed it in 0.15.0 (commit 3e80563, #582): the schema manager now
builds its validator with `jsonschema.validators.validator_for(schema)`, which
honours the dialect each schema declares.

The case that pins it is in `tests/0.7.6/consumes-pinning.json`. 0.7.6 is the
first FLUID schema to use a 2020-12-only assertion keyword with a non-empty value, `dependentRequired`
(`consumes[].upstreamWorkspace` requires `upstreamDigest`), and the case
"upstreamWorkspace is set without the upstreamDigest it requires" is invalid
under 2020-12 while a Draft 7 validator accepts it. `conformance/check_reference.py`
against data-product-forge 0.21.0 agrees with the corpus on it.

Recorded here rather than deleted, for the same reason as the question above.

## Known ambiguities

Behaviours of the published schemas that the corpus has not pinned because the
standard does not say what they should be. They are recorded, not decided: a
change here would alter which documents validate, which is a normative
decision. Both were observed with `jsonschema` 4.26 (Draft 2020-12).

### Airflow task rules apply to every task that has `params`

In 0.7.1 through 0.7.6, each `allOf` rule in `$defs/airflowTask` (fluid_execute,
bash, python) has an `if` of the form `anyOf: [{properties: {type: {const: ...}}},
{properties: {operator: {pattern: ...}}}]`. A `properties` subschema is true
when its member is absent, so a task that omits `operator` (or `type`) matches
every rule's `if`, and its `params` must then satisfy all three `then` clauses.
Observed: `{taskId, type: "bash", params: {bash_command}}` is rejected (it lacks
`contract_path`), while the same task with `operator: "BashOperator"` added, or
without `params`, is accepted. Whether that is intended is not specified. In 0.7.7
and in 0.8.0, each condition also requires the member it tests.

### An inline regex flag in `$defs/column`

From 0.7.2 to 0.7.6, the second `anyOf` branch of `$defs/column/properties/type`
begins with `(?i)`. ECMA-262, the regular-expression dialect JSON Schema names
for `pattern`, has no inline flags, so whether an implementation treats the
pattern as case-insensitive, rejects it, or matches it literally is
implementation-defined. 0.7.1 and 0.7.7 do not use the flag, and 0.8.0 does not have
the pattern.

## Measuring what the corpus is worth

Counting cases measures effort. `conformance/mutation_coverage.py` measures
coverage: it deletes one schema constraint at a time and re-runs the corpus.

```bash
python3 conformance/mutation_coverage.py                      # whole corpus
python3 conformance/mutation_coverage.py --group agentpolicy  # one group
python3 conformance/mutation_coverage.py --min-coverage 40    # gate mode
```

A constraint is **covered** when deleting it turns some case red, **uncovered**
when the corpus does not notice, and **redundant** when no case could ever
notice — because a sibling `enum` already restricts the instance to a set that
satisfies the constraint anyway. `fluidVersion` is the clearest example: it
carries `pattern`, `type: string` and an `enum` of three version strings, so
the pattern and the type are dead weight. Redundant constraints are excluded
from the denominator; counting them would blame the corpus for a gap it cannot
close, and they are findings about the *schema* instead.

Today: **41.0%** for 0.7.5 (432 of 1053 falsifiable constraints, 123
redundant), **45.7%** for 0.7.6 (570 of 1248, 135 redundant), **46.6%** for
0.7.7 (942 of 2020, 157 redundant) and **48.1%** for 0.8.0-preview.1 (619 of 1286,
112 redundant). The gate
applies to the lowest. Most of what remains is `type` constraints, which need a
wrong-typed value for every property in the schema; `--format json` lists the
unpinned enums, required members, closed objects and bounds.

## Adding a version

This is how the versions up to 0.7.7 came here. The schema of 0.8 is written in
[`source/`](../source/README.md) instead of step 1, and step 5 follows when it is
published.

1. Vendor `schema/fluid-schema-<version>.json` byte for byte from a forge-cli
   release and record it in `scripts/schema-versions.json` (`synced`, and
   `preview` if it is one). The schemas are authored in forge-cli and checked
   here by the `drift` job in `.github/workflows/conformance.yml`;
   [CONTRIBUTING.md](../CONTRIBUTING.md) has the re-vendoring steps.
2. Create `tests/<version>/` (and `tests/optional/<version>/`) by porting the
   previous version's groups: change `corpusVersion`, the `schema` URI and
   every `fluidVersion`, and any description that names the version. Run the
   corpus; a ported case that now fails is a narrowing to explain, not a case
   to delete.
3. Add groups for what the version adds, with valid cases and minimal invalid
   ones. `conformance/mutation_coverage.py --version <version>` lists the new
   constraints no case pins yet; the CI floor applies to every version
   separately, so a new version with thin coverage fails the build.
4. Run `scripts/check-compat.py`. It compares the version with the last stable
   one before it. If it reports a narrowing, either the change is a mistake or it
   is deliberate and belongs in `scripts/compat-waivers.txt` **with the evidence
   that settled it** — the waiver file is a decision record, not a mute button.
5. Regenerate `specs/` and `schema-diffs/` (`python3 generate-docs.py`,
   `python3 generate-schema-diffs.py`), bring the tables on the pages up to date
   (`python3 generate-schema-tables.py`) and run `conformance/check_reference.py`
   against the reference implementation.

Re-vendoring an existing version can add constraints too: 0.7.5 was first
published here as a pre-release copy, and replacing it with the stable one
added the pgvector platform, the pgvector_table format, binding.vectorConfig and new location fields that no case pinned,
which took coverage below the CI floor until the cases in
`tests/0.7.5/binding.json` were added.

0.7.6 was re-vendored again from forge-cli v0.27.0, with the `continuous`
trigger, the team roster, the object `description`, contract ids, Kafka
serialization and column `quality` added after the copy first published. Without
new cases its coverage fell to 41.7%, and the 0.7.7 preview, added in the same
change, would have been at 39.7%, under the floor. The cases are in
`tests/0.7.6/trigger-continuous.json` and `tests/0.7.6/bitol-fields.json`, and
for 0.7.7 in `tests/0.7.7/stream-source.json`, `record-mapping.json` and
`nested-columns.json`.

0.7.7 was re-vendored once more from forge-cli v0.32.0, with quoted levels in
the `enum` column type. That replaced one pattern and added no constraint, so
coverage stayed at 41.4%. The case with an unrecognised type already covered the
pattern, but it cannot tell the old grammar from the new, so seven cases in
`tests/0.7.7/contract-schema.json` pin it: three valid and four invalid, of
which six get the other verdict under the previous copy.

0.7.7 was re-vendored again from forge-cli v0.38.0, with alert routes,
Iceberg table maintenance, the `local` Spark runtime and prebuilt PySpark
packages, a Kafka stream's `maxOffsetsPerTrigger` and `deadLetter`,
`orchestration.airflow.poolPerOutputTable`, and Airflow's own rule for a DAG or
task id (so `dagId` is optional and `dagId` and `taskId` take upper case and
are limited to 250 characters). That added constraints and no
case pinned them, so the cases are in the new `tests/0.7.7/alerts.json`,
`iceberg-maintenance.json` and `spark-runtime.json` (179 cases) and in
`orchestration.json` and `stream-source.json` (43 more). 90 of the new cases get
the other verdict under the previous copy of the schema. One existing case,
"orchestration.airflow is present but omits dagId", is now valid and was
renamed. Coverage rose from 41.4% to 46.1%.

0.7.7 was re-vendored again from forge-cli v0.55.0, with data profiles, privacy
rules, conditions, entity lifecycles, a version for the contract, and settings
for Kafka topics and Airflow task runners. Without new cases coverage fell to
40.2%, just above the CI floor. The 148 cases are in the new
`tests/0.7.7/data-profile.json`, `privacy.json`, `conditions.json`,
`contract-facts.json`, `relationships.json` and `engine-settings.json`, and
coverage is 46.7%.

0.7.7 was re-vendored a last time from forge-cli v0.57.0, after its rules were
locked. It accepts again what 0.7.6 accepted: an Airflow id and a version of any
length, and an `enum` whose levels cannot be read. So seven cases became valid. Two new
cases in `engine-settings.json` pin that `binding.properties.topic` has a type only for a
Kafka topic. Four more, in `build-consumes.json` and `orchestration.json`, pin that a
build needs no `pattern`, and an Airflow task with `params` no `operator` beside its `type`. Coverage is 46.6%.
