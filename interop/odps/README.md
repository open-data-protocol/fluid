# Publishing a FLUID product as ODPS and ODCS

**Status: draft for review.** This page maps FLUID 0.7.6 to the development draft of the Open Data Product Specification (ODPS) 4.3 and to the Open Data
Contract Standard (ODCS). ODPS 4.3 is not released and can change. FLUID appears in the draft as one contract type next to ODCS and DCS.

| Specification | Version used here |
|---|---|
| FLUID | 0.7.6, the latest stable version |
| ODPS | 4.3 development draft, [commit `c5bb79f`](https://github.com/Open-Data-Product-Initiative/semantics/tree/c5bb79f07658ec7f7a3cb13f3e27dd26df3e6de8/drafts/semantics) of 22 December 2026 |
| ODCS | 3.1.0, as in the examples of the draft; the example is also checked against 3.2.0 |

*ODPS* on this page always means the Open Data Product Specification. The FLUID 0.7.6 schema and release notes use the same letters for Bitol's Open Data Product
Standard, which is a different document.

The documents have different readers. ODPS tells a consumer what a product offers and how to reach it. ODCS describes data in detail; here, the data of one
output. FLUID describes the whole product: its outputs, who may read them, what they are made from and how. A product can use any of them alone.

- [Example](#example)
- [Rules](#rules)
- [Which contract an access profile names](#which-contract-an-access-profile-names)
- [How an access profile finds an output](#how-an-access-profile-finds-an-output)
- [Field mapping](#field-mapping)
- [What is lost](#what-is-lost)
- [Moving from ODPS 4.2](#moving-from-odps-42)

## Example

[`example/`](example/) holds one invented product with two outputs.

| File | What it is |
|---|---|
| [`bike-trips.fluid.yaml`](example/bike-trips.fluid.yaml) | The FLUID contract, the source |
| [`bike-trips.publisher.yaml`](example/bike-trips.publisher.yaml) | What the publisher adds, because the contract does not say it |
| [`bike-trips.odps.yaml`](example/bike-trips.odps.yaml) | Generated: the product as ODPS 4.3 |
| [`trips.odcs.yaml`](example/trips.odcs.yaml) | Generated: the data contract of the output `trips` as ODCS |
| [`bike-trips.origin.yaml`](example/bike-trips.origin.yaml) | Generated: where each value comes from, and what was left out |
| `bike-trips.tgz` | An archive that belongs to the contract, made with the reference implementation (`fluid bundle --format tgz`, version 0.53.0). FLUID does not define an archive format |

[`generate.py`](generate.py) is the mapping below as code, for the parts the example uses. It stops at a part it has no rule for, and it stops unless every value
of the contract is published or listed as left out.

```bash
pip install "jsonschema[format]>=4.22" "pyyaml>=6,<7"
python3 interop/odps/generate.py              # write the generated files
python3 interop/odps/generate.py --check      # they are current, valid and linked
python3 interop/odps/generate.py --self-test  # the rules, tried on changed copies of the example
```

No data was read and no build was run. The check says that the documents fit together, not that a target is met.

[`cases/`](cases/) holds small test cases for tools that read such documents: several builds behind one address, a product without FLUID, and contract
references that lead nowhere. Each has the result a reader must find. [`follow.py`](follow.py) checks them.

### Try it yourself

The mapping is open to any tool. The reference implementation, [Forge](https://github.com/Agenticstiger/forge-cli), has it since version 0.56.0. You need Python 3.11
or later, and no cloud account.

```bash
pip install data-product-forge==0.56.0
git clone https://github.com/open-data-protocol/fluid
cd fluid/interop/odps/example
```

**1. Write the ODPS document from the FLUID contract.** The options are what the publisher adds.

```bash
fluid odps export bike-trips.fluid.yaml --spec odps-4.3-draft --out my.odps.json \
  --visibility organisation --product-status draft --product-type "derived data" \
  --contract-url https://example.org/contracts/bike-trips.fluid.yaml \
  --odcs-url trips=https://example.org/contracts/trips.odcs.yaml \
  --build bike-trips.tgz --build-url https://example.org/builds/bike-trips.tgz
```

`my.odps.json` says, as JSON, the same as [`bike-trips.odps.yaml`](example/bike-trips.odps.yaml). Forge also lists what stays in the FLUID contract only, such as the columns.

**2. Check the build archive against the ODPS document.**

```bash
fluid plan bike-trips.tgz --odps my.odps.json
```

The first line is `odps_contract_verified`, and then comes a plan with four steps. Forge plans here and builds nothing. It also notes that no `provenance.json` lies
beside the archive. That is fine for this example.

**3. Change the contract, and check again.**

```bash
sed 's/City bike trips/City bike trips 2/' bike-trips.fluid.yaml > changed.fluid.yaml
fluid bundle changed.fluid.yaml --format tgz --out changed.tgz
fluid plan changed.tgz --odps my.odps.json
```

Now Forge stops with `odps_contract_checksum_mismatch` and names both checksums.

Check the file that was published, as in step 2. An archive that you build again from the same contract has the same bytes only with the same compression library.
A checksum says that this is the right file. It does not say that a build ran.

ODPS 4.3 is a development draft. So the name of the format ends in `draft`, and the format can change.

## Rules

1. **Every statement has a mark** that says where it comes from.

   | Mark | Meaning |
   |---|---|
   | declared | The contract says it. Where the meanings are close and not equal, the text or the origin file names the difference |
   | inferred | Worked out from a part of the contract that says something else |
   | observed | Measured on the real data or service |
   | supplied | The contract does not say it; the publisher gives it |

   Words the format needs, such as a type, a unit or a reference, carry no mark. Neither do the sentences a tool writes around a value. The mark at `details.<language>` is for the language of the texts, not for what stands below it.

2. **A promise is declared in the contract, or supplied by the publisher as a commitment of their own.** A tool never creates one, and a measurement is not one.
3. **A build schedule is not a service level.** It says when a build is planned.
4. **The scope stays.** A rule on one column of one output names that output and that column wherever it is published.
5. **A value that does not fit is left out and listed**, with the reason. It is not rounded: 99.5 percent does not become 100.
6. **When two documents disagree, show both** with their sources. No document wins by default.

## Which contract an access profile names

A consumer starts with the ODPS document. Each access profile then leads to one contract.

**For a product that is written in FLUID, name the FLUID contract.** It is the source, and it answers what a consumer asks next:

| A consumer asks | The FLUID contract answers | Where |
|---|---|---|
| What data do I get? | Every output, with its columns and quality rules | `exposes[].contract` |
| What may I read? | Who may read which rows and columns, and what is masked | `exposes[].policy` |
| May an AI agent use it? | Which models and purposes are allowed | `exposes[].policy.agentPolicy` |
| Where does it come from, and how is it made? | The inputs, the build and its schedule | `consumes`, `builds` |

Reading it needs no FLUID tool. It is YAML with a public JSON Schema.

**For tools that read only ODCS, publish an ODCS contract too.** Generate it from the FLUID contract, so that the two do not drift apart. An access profile can then name that one instead. The publisher decides.

The [example](example/) shows both ways: `station_use` leads to the FLUID contract, and `trips` to an ODCS contract that was generated from it.

## How an access profile finds an output

An ODPS access profile holds one contract reference. A FLUID contract can have several outputs. This page proposes a convention that joins them by an id:

> A contract profile with `scope: data` whose `id` equals the contract id of a FLUID output describes that output.

The contract id of an output is `exposes[].contract.id`. Without it, the id is `<product id>.<exposeId>`, as the reference implementation derives it.

The convention works for a profile of type ODCS and for a profile of type FLUID, so an output without an ODCS contract can be found as well:

```yaml
contract:
  default:            # the whole product
    scope: product
    type: FLUID
    id: mobility.bike_trips
  station_use:        # one output of it
    scope: data
    type: FLUID
    id: bike-station-use
dataAccess:
  station_use:
    contract:
      $ref: '#/product/contract/station_use'
```

- No schema has to change. ODPS leaves the meaning of `id` to the publisher or the contract specification, and this is such a meaning.
- Look only in the FLUID contract that the same ODPS document names. If it names several, the id must be unique among them.
- An ODCS contract that was written separately matches only when its id is also written into `exposes[].contract.id`.
- For a profile of type ODCS with `scope: data`, the `id` inside the ODCS document must be the same one.
- Names of profiles, display names and the word `default` take no part in the match. Without `scope: data` there is no match.
- If no output or more than one has the id, the link is unknown, and a tool says so.
- Set `contract.id` in FLUID. A derived id changes when the product or the output is renamed, and the link breaks.

## Field mapping

*(same)* means that both sides say the same. *(close)* means that the note names a difference, and a published value should name it too. An empty cell means
that there is no field with that meaning.

### Identity

| FLUID | ODPS 4.3 draft | ODCS 3.1 | Note |
|---|---|---|---|
| `id` | `details.<language>.productID` (same) | | |
| `name` | `details.<language>.name` (same) | | FLUID does not name a language; the publisher does. ODCS 3.2 marks its field for it, `dataProduct`, as deprecated since 3.1 |
| `description`, plain text | `details.<language>.description` (same) | `description.purpose` (close) | ODCS asks for the intended purpose |
| `description.usage`, `description.limitations` | | the same names (same) | |
| `domain` | `dataHolder.<language>.businessDomain` (close) | `domain` (same) | ODPS keeps it with the data holder, which FLUID does not name |
| `tags` | `details.<language>.tags` (same) | `tags` (same) | |
| `fluidVersion` | `contract.<profile>.version` with `type: FLUID` (same) | | The version of the specification, not of the product |
| `metadata.createdAt` | `details.<language>.created` (close) | | FLUID says only "creation time". ODPS means the creation of the product, and takes a date without a time. `contractCreatedTs` in ODCS is about the ODCS contract itself |
| `exposes[].version` | | `version` (close) | FLUID versions the output, ODCS the contract |
| `lifecycle.state` | `details.<language>.status` (close) | `status` (close) | ODCS means the status of the contract. For ODPS, `active`, `deprecated` and `retired` are near `production`, `sunset` and `retired`; the publisher confirms. `preview` has no counterpart |

ODPS requires `visibility`, `status` and `type`. FLUID has no source for `visibility` and `type`; `metadata.productType` sorts products by their place in a data mesh,
which is something else. FLUID 0.7.6 has no version of the product as a whole, so `productVersion` is supplied.

### Contract and build

| FLUID | ODPS 4.3 draft | Note |
|---|---|---|
| The contract document | `contract.default` with `scope: product`, `type: FLUID` | The publisher supplies `url` |
| An archive of the build | `buildURL`, `hashType`, `checksum` in the same profile | The publisher supplies them. The digest is over the bytes of the published file |
| An ODCS contract of one output | `contract.<profile>` with `scope: data`, `type: ODCS` | The publisher supplies `url` and `version`, the version of ODCS the contract is written in. FLUID has no field for them |

The checksum identifies bytes. It does not show who made the archive or that a build ran. The draft hashes the file after HTTP content decoding, so serve a
`.tgz` without a `Content-Encoding` header; otherwise a client may hash the unpacked tar file. An archive can contain transformation code. A publisher who
does not want to show it leaves these fields out.

Several published variants are several contract profiles, each with its own `url` and `buildURL`. A pricing plan points to an access profile, and the access
profile to its contract profile.

### Outputs and access

| FLUID | ODPS 4.3 draft | ODCS 3.1 | Note |
|---|---|---|---|
| one entry of `exposes[]` | one `dataAccess` profile (same) | one `schema[]` object (same) | The publisher chooses which output is `default`. An ODCS contract can hold more than one object |
| `title` | `dataAccess.<profile>.name` (same) | `schema[].businessName` (same) | |
| `description` | `dataAccess.<profile>.description` (same) | `schema[].description` (same) | |
| `binding.format`: `parquet`, `csv`, `json` | `outputPortType: file` and `format` (same) | `servers[]` | |
| `binding.format`: a table or view of a database | `outputPortType: SQL` (close) | `servers[]` | The ODPS list of formats has no database table |
| `binding.format`: `http_api`, `grpc_api` | `outputPortType: API` or `gRPC` (same) | `servers[]` | |
| `binding.format`: `kafka_topic`, `pubsub_topic` | `outputPortType` in the publisher's own words (close) | `servers[]` | The field is free text and names no word for a stream |
| `binding.format`: `iceberg`, `delta_table` | | `servers[]` | See [What is lost](#what-is-lost) |
| `binding.location.baseUrl` | `accessURL` (close) | `servers[]` | Only when consumers can reach it |
| other parts of `binding.location` | | `servers[]` | A path or a table name is not an address for consumers; `accessURL` is supplied |
| `contract.openapiRef` | `specification: OAS` and `specsURL` (same) | | |
| `policy.authn` | `authenticationMethod` (close) | | `oauth2`, `api_key` and `none` have a value in ODPS; `iam`, `oidc`, `jwt` and `custom` have none |
| `mcp` | a further profile with `outputPortType: AI`, `specification: MCP`, `format: MCP` (close) | | The address is supplied. The limits in `policy.agentPolicy` have no ODPS field |

### Schema

ODPS does not list columns. It points to a contract that does.

| FLUID, `exposes[].contract.schema[]` | ODCS 3.1, `schema[].properties[]` | Note |
|---|---|---|
| `name`, `required`, `description`, `businessName`, `tags` | the same names (same) | |
| `type` | `logicalType` (same, for the types both have) and `physicalType` (close) | FLUID has more types than ODCS. `physicalType` keeps the FLUID spelling, not that of the database |
| `sensitivity` | `classification` (close) | Different vocabularies |
| `quality` | `quality` (same) | FLUID takes the ODCS form here |

### Quality

FLUID 0.7.6 names the parts of a quality rule and does not define how they are measured. This page reads a rule the way the reference implementation runs it. From
0.8.0 on, [the schema defines them](https://github.com/open-data-protocol/fluid/blob/main/source/core/quality.json). The reference implementation follows them with its support
for 0.8.0. Until then it differs in some points, above all for `accuracy` and for an output without rows.

- `selector` can be a column or a condition. Only the bare name of a column is mapped here.
- For `completeness`, `uniqueness` and `valid_values`, `threshold` is a share from 0 to 1, and `operator` compares the measured share with it. Without them the rule asks for a
  share of 1. `== 1` asks for the same as `>= 1`, because no share is above 1. For `anomaly_detection` the threshold is a limit on the values or the number of rows.
- For `accuracy`, the reference implementation reads the threshold as a limit on the values. From 0.8.0 on, it is the share of rows that are right by the words of the rule.
- `completeness` measures the rows in which the column has a value, divided by all rows.
- `uniqueness` measures the number of different values, divided by the rows in which the column has a value.
- `freshness` measures the age of the newest value in a timestamp column. Its limit is `window`, not `threshold`.
- What a rule means for an output without rows is open in 0.7.6. The reference implementation fails `completeness` and passes `uniqueness` there. From 0.8.0 on, only
  `schema` and a rule about the number of rows are measured there. The others are not measured. That is not a pass, and it does not stop a run.

| FLUID rule type | ODPS 4.3 draft, `dataQuality` dimension | ODCS 3.1, quality metric | Note |
|---|---|---|---|
| `completeness` | `completeness` (close) | `nullValues`, at most 1 minus the share, in percent (close) | ODPS does not say how the share is measured, so the text does. ODCS counts zero null values in an output without rows |
| `uniqueness` | `uniqueness` (close) | `duplicateValues`, `mustBe: 0` (same) | In ODCS only for a share of 1. Below 1 it counts something else: duplicate rows |
| `valid_values` | `conformity` (close) | `invalidValues` (close) | ODCS needs the values or a pattern. FLUID often holds them in a condition |
| `accuracy` | | a `text` rule (close) | The words of the rule say what is right. `accuracy` in ODPS compares data with its source |
| `freshness` | | `latency` in `slaProperties`, with the column as `element` (close) | Only when the column holds the time the data was produced. The rule measures age at the time of the check, ODCS the delay until data is available |
| `schema`, `anomaly_detection`, `drift_detection` | | a `text` rule (close) | |
| `severity` | | `severity` (same) | `warn` becomes `warning` |

ODPS quality and service-level profiles belong to the product. Use one profile per output and name the output in its text. The only link a machine can follow from such a
profile to an access profile is a pricing plan that refers to both.

### Service levels

FLUID 0.7.6 names these fields and does not define them. The second column is how this page reads them. From 0.8.0 on, the schema says the same.

| FLUID, `exposes[].qos` | Read as | ODPS 4.3 draft, `SLA` dimension | ODCS 3.1, `slaProperties` | Note |
|---|---|---|---|---|
| `availability` | The share of time in which the output can be read | `uptime` (close) | `availability` (same) | FLUID states no measurement period, and ODPS has no field for one |
| `freshnessSLO` | The longest time since the output was last written, when it is read | | | An output that is rewritten often enough from old data meets it. Publish it as ODCS `latency` only when the publisher confirms that the time counts from when the data was produced |
| `latencyP95` | The time in which 95 of 100 requests are answered | `responseTime` (close) | | ODPS has no percentile |
| `errorBudget` | An accepted share of errors. Of what is not stated | | | ODPS `errorRate` counts errors in the data. Publish it there only when the publisher confirms that meaning |
| `completenessTarget` | The share of expected values that are present, over the whole output | `dataQuality` dimension `completeness` (close) | | Not about one column |
| `dataLossSLO` | Free text | | | |

- `updateFrequency` in ODPS and `frequency` in ODCS say how often data is updated. `freshnessSLO` limits the time since the last write. That implies a rhythm but does
  not state one, so it is not published there.
- `timeliness` in ODPS is a quality dimension with a whole percentage or number. It cannot hold a duration.
- `exposes[].lifecycle.retention`, how long data is kept, is `retention` in ODCS. ODPS has no field for it.
- The word *latency* means different things: a delay until data is available in ODCS, the time before a response in ODPS, and response time in FLUID's `latencyP95`.
- `builds[].execution.trigger` maps to nothing here.

### Ownership, policy and meaning

| FLUID | ODPS 4.3 draft | ODCS 3.1 | Note |
|---|---|---|---|
| `metadata.owner.team` | | `team.name` (same) | A team is not the legal data holder, which ODPS asks for in `dataHolder` |
| `metadata.team` | | `team` (close) | The e-mail address of a member has no ODCS field |
| `policy.authz` readers and writers | | `roles[]` (close) | FLUID names people and groups, ODCS names the role that gives access |
| `metadata.classification`, `accessPolicy`, `sovereignty` | | | They stay in the FLUID contract. The licence part of ODPS says where data may be used, not where it is kept |
| `exposes[].semantics` | `semantics.payloads.<profile>` (open) | | The draft takes a semantic document with a media type. FLUID's model has none registered |
| `builds`, `orchestration`, `consumes`, `lineage` | | | They stay in the FLUID contract, which the contract profile links |

Pricing, licence terms, the legal data holder, payment and strategy have no source in FLUID. ODPS is the place for them.

## What is lost

These are findings from the mapping, not requests.

| In FLUID | What happens |
|---|---|
| A quality target such as 99.5 percent | Left out of ODPS, because the schema of the draft allows only whole numbers there. A service-level objective can also be text in the schema, so 99.5 fits; the table in the ODPS text names only integers |
| The time since the last write (`freshnessSLO`) | Left out of ODPS and ODCS |
| An output as an Iceberg or Delta table | No value in the ODPS list of formats |
| The percentile of a response time, the measurement period of an availability | Only in the text |
| Which output a service level or quality target is about | Only in the text |

## Moving from ODPS 4.2

The ODPS draft has its own [migration guide](https://github.com/Open-Data-Product-Initiative/semantics/blob/c5bb79f07658ec7f7a3cb13f3e27dd26df3e6de8/drafts/semantics/migration-4.2-to-4.3.md).
For a product with a FLUID contract:

| ODPS 4.2 | ODPS 4.3 draft |
|---|---|
| `type` allows ODCS and DCS, so a FLUID contract cannot be named | `type: FLUID` |
| `contractVersion` | `version`. The old name is refused, there is no alias |
| `contractURL` | `url`. The old name is refused, there is no alias |
| | `scope`, `buildURL`, `hashType` and `checksum` are new and optional |

A document with a FLUID profile or one of the renamed fields is not valid as the other version, so an exporter needs the ODPS version as an input.
