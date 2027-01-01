# The source of the FLUID schema

From 0.8 on, the JSON Schema of a FLUID contract is written here, and one script
puts the files together. The versions up to 0.7.7 were written in the reference
implementation. Their copies are in [`schema/`](../schema/).

**0.8.0 is not stable yet.** It appears in numbered [previews](#publishing-a-preview).
A published preview never changes, and the source goes on with the next one. The
[design draft](../docs/design/0.8.md) says what 0.8 is about. For real work, write
contracts for the [latest stable version](../docs/schema/versions.md).

## Where things are

`core/` holds the schema of a contract:

- `core/contract.json` is the contract itself: its members, and which of them it
  must have.
- Every other file holds definitions of one topic under `$defs`. Its `$comment`
  says what the topic is.

Two more files are about **advice**. A contract that gets advice is still valid.

- `register.json` is the register: the names that are known, such as platforms and
  formats, and what each name is.
- `advice.json` says where in a contract such a name stands. It also has some more
  rules, for example about the address of a secret. Under `code` it has the texts of
  the advice that a schema cannot give.
  [tests/README.md](../tests/README.md#advice) says when a tool gives it.

`scripts/build_advice.py` makes one JSON Schema from these two files and `core/`.
A tool checks a contract against the core first, and then against the advice. It
shows the `description` of a rule that fails. It does not show the message of the
validator, because that message can repeat a secret. The `title` of the rule is the id
of the advice, such as `unknown-name`. A tool can use it to group or translate messages.

`extensions/` holds the **shared extensions**, one file for each. An extension is an
optional part of a contract, with a schema of its own.
[Adding a shared extension](#adding-a-shared-extension) says what such a file needs.

A reference is written `#/$defs/<name>`, also when the definition is in another
file. The published schema has the same references, so a definition reads the same
in both places. Each name exists only once.

## What it holds today

All of 0.7.6, and the parts of 0.7.7 that are not experimental.
[`scripts/experimental-parts.json`](../scripts/experimental-parts.json) lists the
experimental ones, with the reason for each.

## Changing it

A change that decides which contracts are valid starts with an
[issue](https://github.com/open-data-protocol/fluid/issues). Then:

1. Change the file, and add cases to `tests/0.8.0/` that fail without the change.
   [tests/README.md](../tests/README.md) has the format.
2. Run the checks:

   ```bash
   pip install "jsonschema[format]>=4.22"

   python3 scripts/build_schema.py               # the files make one valid schema
   python3 scripts/build_advice.py               # the register and the advice are in order
   python3 conformance/run.py                    # every case gives the expected result
   python3 scripts/check-compat.py               # what 0.7.6 accepts is valid as 0.8, and 0.7.7 without experimental parts
   ```

## Registering a name

A name that is not in the register is valid. An entry makes it known, so that a
contract with this name gets no advice and a tool can tell what it is. To add one,
open a pull request that changes `register.json`.

An entry is one line under `names`, in the order of the alphabet. Capital and small
letters count as the same. This example is not a real product:

```json
"example-db": { "kinds": ["platform"], "title": "Example DB", "link": "https://example.com/docs/" },
```

An entry needs:

- **a name** that the core accepts: it begins with a letter or a digit and goes on
  with letters, digits, `.`, `_` and `-`;
- **kinds**: one or more of the keys under `kinds` in the file, in the order of the
  alphabet;
- **a title**: what the thing is, in a few words;
- **a link** to public documentation, which begins with `https://`.

A plain word that stands for no product, such as `none` or `other`, is under
`words`. It has no link.

The register and the advice each have a number, `edition`. A published edition does not
change, so the first change to one of them after a publication raises its number. Until
0.8.0 is stable, a new edition appears together with a preview.

The rules, which [GOVERNANCE.md](../GOVERNANCE.md#the-register-of-names) explains:

- The maintainers answer a pull request within 14 days.
- They refuse an entry only when the documentation is missing, or when the thing
  is already registered under another name.
- A name is never removed, and it is never given to something else. So a name that two
  things have today is not registered for one of them: `palantir-foundry` is in the
  register, and `foundry` is not.
- One thing has one name. Types of a column are the exception: `int` and `integer`
  are both listed.
- A name that begins with `example` or `com.example.`, in small or capital letters, is
  never registered. Such names are for examples and for
  [tests of tools](../tests/README.md#tools).

Then run the checks:

```bash
python3 scripts/build_advice.py    # the register and the advice are in order
python3 conformance/run.py         # every case gives the expected result
```

## Adding a shared extension

A shared extension has a plain name and is kept here, for every tool to use. A private
one has a name that begins with a domain name, such as `com.example.costs`. It needs
nothing from this repository. The [design draft](../docs/design/0.8.md#extensions) has
the rules for both.

1. **Describe it** on a page under `docs/design/`: the problem, what others do, each
   field, and what a tool does with it.
2. **Write its schema** as `extensions/<name>.json`. It is one JSON Schema for a whole
   contract that the core accepts, and it also refuses the extension in every place
   where it does not belong. `agent-context-draft1.json` shows how. The file has
   - a `title` with the name and the edition, such as `example-draft1, edition 1`,
   - a `$comment` that begins with `Owner:` and says who looks after the extension.
3. **Add cases** as `tests/extensions/<name>.json`.
   [tests/README.md](../tests/README.md#shared-extensions) has the format.
4. **Register the name** with the kind `extension`, as above. The link is the page.

An extension can be in this repository before any version publishes it. Then its entry in
the register also has `notBefore`, with the first version that gets it, such as
`"notBefore": "0.8.0-preview.2"`. No published version before that has its schema, or its
name in the register and in the advice. Its cases still run.

Under one name, an extension only adds. A change raises the edition, and a contract that
was valid stays valid. A change that breaks something takes a new name. So a draft has
its number in the name.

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
- **a default value for a member that is required.** It says what counts when the
  member is missing, and a contract without this member is not valid.

The same list holds for a shared extension. Its schema can use `oneLine` too, as an
exact copy of the definition in the core.

A rule in `advice.json` follows the same list. It needs a `description` with the text
for people and a `title` with the id, in small letters and hyphens. One id has one
text. The description stands beside the keyword that fails, and not
inside `anyOf`, `not` or `if`: some validators report the parts of a choice, and
others do not. For the same reason, only the keywords that Python and JavaScript
report in the same way are used.

## Using the result

To use the schema with another tool, write it to a file with
`python3 scripts/build_schema.py --out <folder>`. This also writes the shared
extensions. `scripts/build_advice.py` has the same option for the register and the
advice. Do not commit these files.

## Publishing a preview

Before 0.8.0 is stable, it appears in numbered previews. A published file never
changes, and every version has its own files:

| File | Address, below `https://open-data-protocol.github.io/fluid/` |
|---|---|
| The schema | `schema/fluid-schema-0.8.0-preview.1.json` |
| The register | `schema/0.8.0-preview.1/register.json` |
| The advice | `schema/0.8.0-preview.1/advice.json` |
| A shared extension | `schema/0.8.0-preview.1/extensions/<name>.json` |

In this repository, all of them are in the folder `schema/0.8.0-preview.1/`, the schema
too: `schema/0.8.0-preview.1/fluid-schema-0.8.0-preview.1.json`. Its address has no such
folder, so `scripts/sync-public-assets.mjs` moves it when the site is built.

There are two places because of forge-cli, the reference implementation. For a version
that they do not know, its releases up to 0.56 download
`schema/fluid-schema-<version>.json` from `main`, and then they run the contract by the
rules of the versions that they know. So from 0.8 on, nothing may be there.

One pull request publishes a preview:

1. Write the files, and record their SHA-256 in `scripts/published.json`:

   ```bash
   python3 scripts/publish.py
   ```

2. Make the reference page and the comparison with the last stable version:

   ```bash
   pip install --require-hashes -r scripts/requirements-docs.lock
   python3 generate-docs.py
   python3 generate-schema-diffs.py
   ```

3. Write the release notes under `docs/releases/`: what is new, what a contract has to
   change, and the SHA-256 of each file. The first command prints them. Add the version
   to the [versions page](../docs/schema/versions.md), the
   [list of releases](../docs/releases/README.md), the
   [changelog](../docs/schema/changelog.md) and the menu in `docs/.vuepress/config.ts`.

4. Look for the number of the preview before it, with `git grep`. Some pages name the
   newest preview.

5. From the second preview on, no release of forge-cli knows the preview on the day when it
   comes out, so the required check `corpus` fails. Write `--without 0.8.0-preview.2` behind
   `conformance/check_reference.py` in `.github/workflows/conformance.yml`, and also behind
   `publish.py --newest-preview` there. That second one keeps the check of a tag on the
   preview before it, because the new one has no tag yet. Take both out again when a release
   reads the preview, because the check fails then until the first one is gone.

After the merge, a maintainer makes a release on GitHub with the tag
`v0.8.0-preview.1`. Immutable releases are on in the settings of the repository, so
nobody can move the tag afterwards. Whoever builds a tool copies the files from this tag and
compares them with `scripts/published.json`.

The next pull request gives the source and the cases the next number:

```bash
python3 scripts/publish.py --next
```

From then on, the cases here are for the next preview. The cases of a published preview
are in its release. So CI also checks out the tag of the newest published preview, and
runs the cases of that release against forge-cli. It needs the tag, so make the release
right after the merge. `python3 scripts/publish.py --newest-preview` says which preview
it is.

It also removes `notBefore` where it names the new version. Then the register and the
advice get a new edition. A person who sets a version by hand, such as 0.8.0, does both
by hand.

Three checks on every pull request keep the promises:

- `python3 generate-docs.py --check-files` compares each published file with its SHA-256,
  and refuses a schema at a wrong place.
- `python3 scripts/check-site.py <folder of the site>` checks that each published file is
  at its address. It also runs before the site goes online.
- `python3 scripts/publish.py --check` compares the record with the one on `main`. It
  also says when a name has gone from the register, when a shared extension is missing or
  refuses more than before, and when the register, the advice or an extension has changed
  without a new edition.
