# Write a tool that reads FLUID

This page is for people who write a tool that reads FLUID contracts, in any language. A tool reads and checks FLUID when it gives the right answer for every test case.

## What you need

The cases and the schemas are files in [the repository](https://github.com/open-data-protocol/fluid), in `tests/` and `schema/`. The cases of a preview are in its release. Get the release of the newest preview, because it also has the stable versions:

```bash
git clone --depth 1 --branch v0.8.0-preview.1 https://github.com/open-data-protocol/fluid
cd fluid
```

Run all commands of this page in this folder. To run our test program you need Python 3.9 or newer, also when your tool is written in another language. First install two packages. A virtual environment keeps them apart from your other tools:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install "jsonschema[format]>=4.22" pyyaml
```

On Windows, the second line is `.venv\Scripts\activate`.

## What your tool has to do

1. Read the file, as YAML or as JSON. A file that is not an object is not a contract.
2. Look at `fluidVersion`. Refuse a version that you do not know, and say so. Do not download its schema and go on: a new version can also change what a tool must do, and a check against the schema does not show that.
3. Check the contract against the JSON Schema of that version (Draft 2020-12). In that draft `format` is only a note, so do not refuse a contract because of it.
4. From 0.8 on, check the [five rules of consistency](https://github.com/open-data-protocol/fluid/blob/main/tests/README.md#consistency), which a schema cannot state.
5. From 0.8 on, check the contract against the advice of that version. It is a second JSON Schema, `advice.json`, in the folder of the version. A contract that it refuses is still right, so answer `0`. Show the place and the `description` of each failed rule that has one. Do not leave this step out: some mistakes with secrets only get advice, such as a password where the address of a secret belongs. From the second preview on, [three pieces of advice](https://github.com/open-data-protocol/fluid/blob/main/tests/README.md#advice) need code, because a schema cannot compare an environment with the contract. Their texts are in the same file.
6. Look at `requiredExtensions`. A contract can require an extension that your tool does not know. It can still be right, so check it as usual and answer `0`. But your tool must not build, publish or give access with it.

Never show a value that your tool refuses, because somebody may have written a password there. Many validators and parsers repeat the value in their messages. Name the place and the rule instead.

## Start with the smallest tool

[`conformance/example_tool.py`](https://github.com/open-data-protocol/fluid/blob/main/conformance/example_tool.py) does all six steps:

```bash
python3 conformance/example_tool.py interop/odps/example/bike-trips.fluid.yaml
```

It answers `right`.

## Test your tool

`check_tool.py` gives your tool one contract for each test case. Your tool answers with its exit code: `0` when it accepts the contract, `1` when it refuses it. Put your command after `--`. The path of the contract becomes the last argument, or it takes the place of `{}`.

Here the example tool is the tool under test. For 0.7.6:

```bash
python3 conformance/check_tool.py --version 0.7.6 -- python3 conformance/example_tool.py
```

For the newest preview:

```bash
python3 conformance/check_tool.py --version 0.8.0-preview.1 -- python3 conformance/example_tool.py
```

When every answer is right, it ends like this, here for 0.7.6:

```text
0.7.6, 662 cases
  right contracts accepted:   128 of 128
  wrong contracts refused:    534 of 534
  no answer:                  0
  optional cases:             0 of 2 (they do not count)
  left out:                   1 (contracts of another published version)
Your tool gives the right answer for every case of 0.7.6.
```

Your tool reads only JSON? Add `--json` before the `--`.

The optional cases ask for more than the specification requires, so they do not count. A few cases are left out, because their contract names another published version, such as `0.7.2`. Your tool may know that version and rightly accept the contract.

| Exit code of `check_tool.py` | Meaning |
|---|---|
| `0` | Every answer is right |
| `1` | An answer is wrong or missing |
| `2` | Nothing could be judged, for example because your tool did not start |

Any other exit code of your tool is no answer, and so is a signal or a run that takes too long. Many languages, Python too, end a crash with `1`. Catch a crash in your tool and end with another code.

Your tool may have rules of its own, for example about what a platform can do. Then a contract can be right by FLUID and still be refused by your tool. Give your tool an option that checks only the rules of FLUID, and test it with that option.

## Or test it from your own test suite

The cases are data: JSON files in `tests/`, one folder for each version. All previews of 0.8.0 use `tests/0.8.0`, each in its own release. In Python, with your own `my_tool_accepts`:

```python
import json
from pathlib import Path

def test_my_tool():
    version, folder = "0.8.0-preview.1", "tests/0.8.0"
    other = {path.stem.removeprefix("fluid-schema-") for path in Path("schema").glob("**/fluid-schema-*.json")} - {version}
    for path in Path(folder).glob("*.json"):
        for case in json.loads(path.read_text(encoding="utf-8"))["cases"]:
            if str(case["contract"].get("fluidVersion")) in other:
                continue  # your tool may know that published version
            right = case["valid"] and not case.get("problems")
            assert my_tool_accepts(case["contract"]) == right, f"{path.name}: {case['description']}"
```

## Traps when you read YAML

| Written | What some YAML readers make of it | What to do |
|---|---|---|
| `createdAt: 2026-01-15T09:00:00Z` | a date, and the schema wants text | Switch off the date type |
| `jurisdiction: NO` (Norway) | `false` | Tell the user to write it in quotes: `"NO"` |
| `fluidVersion: 0.8` | the number `0.8` | Refuse it, and do not turn it into text |
| the same key twice | only the last value, the first one is lost | Refuse the file |
| ten aliases (`*name`) of ten aliases, and so on | billions of values from a few lines | Count the values and the characters with each alias written out, before you build anything, and stop above a limit |

The example tool switches off the date type, refuses a version that is a number, and has a limit for aliases. It does not find a word such as `NO` or the same key twice. When strangers can give your tool a file, also limit the time. `check_tool.py` puts every text in quotes, so these traps do not change its result. Your users write YAML by hand, so test for them too. In 0.8, a contract has [a rule for such words](/fluid/design/0.8#words-that-yaml-readers-change).

## When an answer is wrong

Run one file of cases with `--group`, and keep the contracts of the wrong answers with `--keep`. Its folder has to be new or empty:

```bash
python3 conformance/check_tool.py --version 0.7.6 --group envelope --keep /tmp/wrong -- python3 conformance/example_tool.py
```

The case can be wrong too. If you think so, [open an issue](https://github.com/open-data-protocol/fluid/issues).

## Tell us when everything is right

[Open an issue](https://github.com/open-data-protocol/fluid/issues) with the summary, and say which tool it is.
