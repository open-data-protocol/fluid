# Contributing to FLUID

Thanks for helping build FLUID. Read the first section before opening a pull
request — it is the rule that most often surprises people.

## Where the schema is written

| Version | Written in | To change it |
|---|---|---|
| From 0.8 on (in work) | [`source/`](source/), in this repository | Open a pull request here. [source/README.md](source/README.md) has the steps |
| Up to 0.7.7 | [`forge-cli`](https://github.com/Agenticstiger/forge-cli), the reference implementation | Propose the change there. The rest of this section says why |

To add a known name, such as a platform, to the register of 0.8, see [Registering a name](source/README.md#registering-a-name).

`schema/fluid-schema-*.json` is **vendored**. The JSON Schemas up to 0.7.7 are
authored in [`forge-cli`](https://github.com/Agenticstiger/forge-cli), the
reference implementation. Those from 0.7.2 on are copied here byte for byte. This
repository is the public distribution point: the schemas from 0.5.7 on declare an
`$id` under this site, and the site serves the copy in `schema/`.

Nothing copies them here automatically. They are **checked by** the `drift`
job in [`.github/workflows/conformance.yml`](.github/workflows/conformance.yml),
which runs on every pull request and fails when:

- a synced schema differs, by even one byte, from the copy in the forge-cli
  release **pinned** in [`scripts/schema-versions.json`](scripts/schema-versions.json)
  (`upstream.ref`, and `upstream.commit`, which is what the check fetches);
- that release bundles a schema version that is not published here;
- that release's preview versions, or its latest stable version, differ from
  `scripts/schema-versions.json`.

**So a pull request that edits a file under `schema/` by hand fails the `drift`
job**, not because the change is wrong but because the published schema must be
the one the reference implementation ships. The job fails that pull request's
checks; whether a failing check also blocks the merge is a branch-protection
setting, not something this file promises. Propose a change to one of these
versions in forge-cli.

The comparison is with the pinned release, not with whatever forge-cli
released last, so a new forge-cli release does not turn unrelated pull requests
red. Moving to one is a change to the pin, made in a pull request where a
reviewer sees which upstream commit is being trusted (see below). A separate,
advisory job, `drift-latest`, warns when forge-cli has released after the
pinned release; it cannot fail a run.

Two more files are guarded, by the `generated` job. The versions before 0.7.2
are not synced, so nothing regenerates them; instead `scripts/schema-versions.json`
records a sha256 for each of their schemas and HTML pages (`frozen`), and
`python3 generate-docs.py --check` fails when one changes, or when a file
appears under `schema/` or `specs/` that is neither generated for a synced
version, a support file of a page, nor listed there.

[`scripts/schema-versions.json`](scripts/schema-versions.json) is the record of
which versions are synced, which one is the latest **stable** version, and
which are **previews**: a contract uses a preview only by naming it in
`fluidVersion`, and a preview can still change before it becomes stable.
`python3 generate-docs.py --print-latest-stable` prints the stable version.
Versions before 0.7.2 are not synced. The 0.7.1 published here differs from
the document forge-cli bundles under the same `$id`, and re-vendoring it would
change which documents it accepts — a decision for the maintainers, not a
sync.

### Re-vendoring a schema

When the drift check fails, or forge-cli releases a new schema version
(`python3 scripts/check-schema-drift.py --latest` says whether it has):

1. Choose the release, a tag and never `main`, and find its commit:

   ```bash
   TAG=v0.18.1   # the forge-cli release you are vendoring from
   git ls-remote https://github.com/Agenticstiger/forge-cli "refs/tags/$TAG" "refs/tags/$TAG^{}"
   ```

   Take the commit from the **last** line printed. For an annotated tag that is
   the `^{}` line; the line before it is the tag object, not a commit.
   `python3 scripts/check-schema-drift.py --ref $TAG` shows what the tag would
   change before you edit anything.

2. Record it: set `upstream.ref` and `upstream.commit` in
   [`scripts/schema-versions.json`](scripts/schema-versions.json). For a new
   version, or a version whose status changed (a preview promoted to stable),
   update `synced`, `preview` and `latestStable` in the same file, and for a new
   version follow "Adding a version" in [tests/README.md](tests/README.md).
3. Copy each changed schema from that commit, byte for byte:

   ```bash
   COMMIT=...   # the commit from step 1, which is also upstream.commit
   for v in 0.7.6 0.7.7; do
     curl -fsSL "https://raw.githubusercontent.com/Agenticstiger/forge-cli/$COMMIT/fluid_build/schemas/fluid-schema-$v.json" \
       -o "schema/fluid-schema-$v.json"
   done
   ```

4. Regenerate what is derived from the schemas, with the locked renderer:

   ```bash
   pip install --require-hashes -r scripts/requirements-docs.lock
   python3 generate-docs.py            # specs/<version>/ for every synced version
   python3 generate-schema-diffs.py    # schema-diffs/
   python3 generate-schema-tables.py   # the tables of fields on the pages
   ```

5. Run the gates below. `python3 scripts/check-schema-drift.py` now compares
   with the commit you recorded in step 2, so it passes only if step 3 copied
   exactly what that commit holds. A re-vendored schema can add constraints the
   corpus does not pin yet, which lowers mutation coverage; add the cases in
   the same pull request.
6. Name the release and the commit you vendored from in the pull request.

## Setup

```bash
pip install "jsonschema[format]>=4.22" "pyyaml>=6,<7"

python3 scripts/build_schema.py                     # the source of 0.8 must make one valid schema
python3 scripts/build_advice.py                     # the register and the advice of 0.8 are in order
python3 scripts/check-examples.py                   # the YAML examples on the pages are right
python3 conformance/run.py                          # the corpus must be green
python3 conformance/mutation_coverage.py --min-coverage 40   # and still worth something
python3 tests/meta_test.py                          # the gates must be able to fail
python3 scripts/check-compat.py                     # no release may break its promise
python3 scripts/publish.py --check                  # what is published here has kept its promises
python3 scripts/check-schema-drift.py               # schema/ equals the pinned forge-cli release (needs network)
```

The generated files have their own gates and their own, hash-locked
requirements:

```bash
pip install --require-hashes -r scripts/requirements-docs.lock
python3 generate-docs.py --check                    # specs/ is current; every other file in schema/ and specs/ is a support file or frozen
python3 generate-schema-diffs.py --check            # schema-diffs/ is current
python3 generate-schema-tables.py --check           # the tables of fields on the pages are current
```

The `[format]` extra is not optional. Without it `jsonschema` registers no
`date-time` checker, and the `tests/optional/` cases pass vacuously in one
environment and fail in another.

Optionally, to check the corpus against the reference implementation:

```bash
pip install data-product-forge
python3 conformance/check_reference.py
```

## Adding conformance cases

The corpus is the most valuable thing you can contribute, because it is what
makes conformance a fact rather than a claim. [tests/README.md](tests/README.md)
has the file format and the rules in full; the short version:

- Assert on **JSON Schema keyword + RFC 6901 pointer**, never message text.
  Wording is a rendering choice; keywords and pointers are interoperable facts.
- An invalid case must declare **why** it is invalid. The loader refuses one
  that does not — a case asserting only "rejected" passes for any reason at all.
- Keep cases **minimal**: an invalid document differs from a valid one in
  exactly the one way under test.
- The bar is **falsifiability**, not case count. Run
  `python3 conformance/mutation_coverage.py --group <yours>`; if deleting the
  constraint you meant to pin leaves the corpus green, your case is not doing
  the work you think it is.

## Changing the schema's meaning

Anything that changes which documents validate is normative. Open an issue
before writing code, and expect to be asked for the corpus cases that pin the
new behaviour. Editorial changes — typos, prose, descriptions that do not affect
validation — can go straight to a pull request.

## The compatibility promise

Every FLUID release has claimed that valid contracts keep validating. That
promise is now enforced by `scripts/check-compat.py` on every pull request.

The script reports a change as breaking unless it can show that nothing valid
becomes invalid. A finding whose kind starts with `cannot judge` means exactly
that: it has no proof either way. So a finding is a mistake, a deliberate break,
or a change that is safe for a reason the script cannot see. Settle which with a
concrete document.

The last two go in
[`scripts/compat-waivers.txt`](scripts/compat-waivers.txt) **with the evidence
that settled it**, one line each:

```text
<from>-><to> <pointer> <kind>
```

`<pointer>` is the one the script prints, and `<kind>` is the finding's kind with
hyphens for spaces (`pattern changed` is `pattern-changed`). A line covers that
kind of finding at that place, so a later change of another kind there is still
reported. Lines are sorted, and a waiver that matches no finding is an error.
The waiver file is a decision record, not a mute button: read the existing
entries for the standard being applied.

Rules for a text, such as a `pattern`, a list or a length, are compared as a whole.
The script finds that every text still fits, or it names one that is refused now.
Where it cannot read a rule, it reports the change.
When a closed list of numbers is replaced by a `type` or by bounds, it tries every
number.

## Pull requests

- One concern per pull request.
- Say what you verified and how. "Tests pass" is less useful than the command
  you ran and what it printed.
- New behaviour needs a case that would fail without it.
- Be honest about what you did not do. A known gap that is written down is worth
  more than a claim nobody checked.

## Reporting problems

- **Bugs and spec questions** — open an issue.
- **Security vulnerabilities** — do not open an issue. See
  [SECURITY.md](SECURITY.md).
- **Conduct** — see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Licence and provenance

Contributions are accepted under this repository's
[Apache License 2.0](LICENSE), as its section 5 provides. By opening a pull
request you certify that you wrote the contribution or otherwise have the right
to submit it under that licence — the
[Developer Certificate of Origin](https://developercertificate.org/). Sign each
commit off with `git commit -s`, which records that. The check `sign-off` asks for it
from 1 January 2027 on. For commits you already have, run
`git rebase --signoff origin/main`.

There is no contributor licence agreement. A CLA on a specification would signal
reserved relicensing rights, which is not the intent — see
[GOVERNANCE.md](GOVERNANCE.md).

Every file states its licence, following the
[REUSE specification](https://reuse.software/spec-3.3/): copy the two SPDX
comment lines from the top of an existing script into a new one, and for a file
that cannot or should not carry a comment, check that [`REUSE.toml`](REUSE.toml)
lists its place. `pipx run reuse lint` checks this, as CI does; where libmagic
is not installed, use `pipx run --spec "reuse[charset-normalizer]" reuse lint`.

### Who "The FLUID Authors" are

The [LICENSE](LICENSE) is held by **The FLUID Authors** — everyone whose work
has been merged into this repository, as recorded in its commit history. There
is no list to be added to and no paperwork to file: contribute, and you are one
of them.

This is the ordinary form for a specification with no CLA (compare "The Go
Authors", "The Kubernetes Authors"), and it is the only form consistent with
what [GOVERNANCE.md](GOVERNANCE.md) already promises. Naming a single company
there would assert ownership over work contributed by people who never signed
anything away, and the no-CLA position exists precisely so that cannot happen.

The line previously read `fluid-steward`, the maintainers' shared account. That
was accurate about who pushed the first commit and increasingly inaccurate about
who owns the result.
