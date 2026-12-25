# The source of the FLUID schema

From 0.8 on, the JSON Schema of a FLUID contract is written here, and one script
puts the files together. The versions up to 0.7.7 were written in the reference
implementation. Their copies are in [`schema/`](../schema/).

**0.8 is in work.** Nothing here is released, and all of it can change. The
[design draft](../docs/design/0.8.md) says what 0.8 is about. Write contracts for
the [latest stable version](../docs/schema/versions.md).

## Where things are

`core/` holds the schema of a contract:

- `core/contract.json` is the contract itself: its members, and which of them it
  must have.
- Every other file holds definitions of one topic under `$defs`. Its `$comment`
  says what the topic is.

A reference is written `#/$defs/<name>`, also when the definition is in another
file. The published schema has the same references, so a definition reads the same
in both places. Each name exists only once.

## Changing it

A change that decides which contracts are valid starts with an
[issue](https://github.com/open-data-protocol/fluid/issues). Then:

1. Change the file, and add cases to `tests/0.8.0/` that fail without the change.
   [tests/README.md](../tests/README.md) has the format.
2. Run the checks:

   ```bash
   pip install "jsonschema[format]>=4.22"

   python3 scripts/build_schema.py               # the files make one valid schema
   python3 conformance/run.py --version 0.8.0    # every case gives the expected result
   python3 scripts/check-compat.py               # what is valid as 0.7.6 is valid as 0.8
   ```

## What the script asks for

Validators in every language must give the same result. So the script stops at:

- **a pattern with an unusual part.** Characters, classes such as `[a-z]`, groups,
  `|`, `^`, `$` and repetition are enough. JSON Schema
  [recommends](https://json-schema.org/draft/2020-12/json-schema-core#section-6.4)
  the same. A group is not repeated, because that can make a pattern very slow.
- **a pattern with `$` and without a reference to `oneLine`.** In some languages,
  `$` also matches before a line break at the end of a text.
- **`patternProperties`.** It has the same difficulty with `$`. `propertyNames` and
  `additionalProperties` say the same.
- **a condition that tests a member but does not require it.** Such a condition
  also holds when the member is not there. A condition does not refer to a
  definition either, so that the script can see what it tests.
- **a keyword that JSON Schema does not have.** Validators ignore it, so a typing
  error would go unnoticed.
- **an example or a default value that breaks its own rule.**

## Using the result

To use the schema with another tool, write it to a file with
`python3 scripts/build_schema.py --out <folder>`. Do not commit that file. The
schema is published with the first release candidate, and a published file never
changes.
