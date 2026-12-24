# Consumer cases

Small test cases for tools that read an ODPS product and follow it to its contracts. Each folder holds the documents and the result a reader
must find, in the way of the [JSON Schema Test Suite](https://github.com/json-schema-org/JSON-Schema-Test-Suite). The products are invented. ODPS means the Open Data Product Specification; version 4.3 is
a development draft and can change.

| Case | What it shows | What a reader must find |
|---|---|---|
| [`several-builds`](several-builds/) | Three pricing plans, two builds, one shared address | Daily and Research lead to the daily build, Hourly to the hourly one. The address does not tell them apart |
| [`without-fluid`](without-fluid/) | A product described by ODPS and ODCS only, with statements about the same things | One pair differs, one agrees, one is in ODCS only, one is not compared |
| [`references`](references/) | What can happen to a contract reference | `found`, `missing`, `not checked` and `none` |

## How to read `expected.yaml`

| Key | Meaning |
|---|---|
| `files` | The file in the folder that stands for each `url` and `buildURL`. Nothing is downloaded. It is input, not part of the result |
| `plans` | Pricing plan name, then the name of its access profile |
| `access` | One entry for each access profile |
| `statements` | What the ODPS product and the ODCS contract say about the same things |

A key that does not apply is left out.

### `access`

| Key | Meaning |
|---|---|
| `link` | `found`; `missing`: the reference has no target; `not checked`: the access profile or the contract profile is in another document; `none`: there is no contract |
| `reference` | Where the reading stopped: the reference without a target, or the one that leads out of the document |
| `address` | The `accessURL` |
| `contract`, `type` | Name and type of the contract profile |
| `document` | The contract file |
| `output` | The `exposeId`. Only for type FLUID with `scope: data`, found by the [convention on ids](../README.md#how-an-access-profile-finds-an-output) |
| `build`, `checksum` | The file at `buildURL`, and `matches`, `differs` or `none` for its digest |

### `statements`

A pricing plan joins the two documents: its access profile leads to an ODCS contract, and the same plan refers to an SLA or a data quality profile. A case
compares one ODCS contract with one table, one SLA profile and one data quality profile.

| ODPS | ODCS | Result |
|---|---|---|
| SLA `uptime` | `availability` | `agree` or `differ` when the units are the same, else `not compared`. No document wins |
| SLA `updateFrequency` | `frequency` | the same |
| Data quality `completeness` | `nullValues` on a column | `not compared`: an ODPS entry has no field that names an output or a column |
| Data quality `uniqueness` | `duplicateValues` on a column | the same |
| | `retention` | `only in ODCS`: ODPS has no field for it |

- A statement without a counterpart in the other document is `only in ODPS` or `only in ODCS`.
- `h`, `hour` and `hours` are one unit, and so are `d`, `day`, `days` and `y`, `yr`, `years`. Nothing is converted: `24 h` and `1 d` are not compared.
- `measure` is the name in ODPS, or the name in ODCS when ODPS has none.
- `odps` and `odcs` hold one side each. `at` is a JSON Pointer into that document. `says` is the value, as YAML reads it, and the unit. A quality rule
  has its limit before them: `mustBeLessOrEqualTo 1 percent`.
- The order is: the SLA entries, the other ODCS service levels, the data quality entries, the other ODCS rules.

The cases use no other measures.

## Using the cases with another tool

Give the tool `product.odps.yaml`, and let it take each address from `files` instead of the network. Write what it finds in the form above, and
compare that with `expected.yaml` without the `files` key. A tool does not need to read FLUID to use `without-fluid` or `references`.
[`../follow.py`](../follow.py) is one such reader. It covers what the cases use, and stops at anything it has no rule for:

```bash
pip install "jsonschema[format]>=4.22" "pyyaml>=6,<7"
python3 interop/odps/follow.py              # follow each case and compare
python3 interop/odps/follow.py --self-test  # the checks, tried on changed copies of the cases
```
