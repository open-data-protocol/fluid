# Governance

## Current model: steward-maintainer

FLUID is pre-1.0. The specification is stewarded by its originating maintainers
in the [open-data-protocol](https://github.com/open-data-protocol) organization.
Decisions on spec changes are made by the maintainers, in the open, through
issues and pull requests on this repository.

This is an honest description of a small project, not a claim of formal
multi-vendor governance. There is no steering committee and no vote, because
there is not yet a constituency to hold one.

## Where things are decided

Where a thing is written matters for anyone proposing a change:

| Artefact | Authored in | Why |
|---|---|---|
| The JSON Schemas up to 0.7.7 | [`forge-cli`](https://github.com/Agenticstiger/forge-cli) | They began there, beside the engine that enforces them. A check compares the copies of 0.7.2 to 0.7.7 here with a release, byte for byte. |
| The JSON Schema from 0.8 on | **here**, in [`source/`](source/) | A change to the standard is proposed and decided in one open place. The reference implementation copies a release, like any other tool. |
| The conformance corpus | **here** | Conformance must be checkable by someone who has neither the engine nor an account with us. |

The last row is the load-bearing one. A standard whose only definition is
"whatever the reference implementation accepts" is a vendor format with a
specification-shaped document attached. The corpus in [`tests/`](tests/) is what
makes "FLUID-conformant" mean something independent, and forge-cli is
implementation #1 under test — never the referee.

## The register of names

From 0.8 on (in work), a contract can use a name that this project has not heard of,
such as a new platform. [`source/register.json`](source/register.json) lists the
names that are known. A name that is missing there is valid too.

- Anyone can ask for an entry with a pull request.
  [source/README.md](source/README.md#registering-a-name) says what it needs.
- The maintainers decide, and answer within 14 days.
- They refuse an entry only when the thing has no public documentation, or is
  already registered under another name. They give the reason in the pull request.
- A name stays in the register and keeps its meaning.

All maintainers work for the same company today, as the next section says. The rules
above leave little to decide, so that this matters less.

## Vendor neutrality

FLUID already lives in a vendor-neutral organization. The maintainers are
employed by a company that also ships a commercial control plane built on FLUID,
and that is a real conflict of interest, so the mitigations are structural
rather than promissory:

- The schemas are **Apache 2.0** and the corpus is data. Anyone can implement
  FLUID and demonstrate conformance without permission, tooling, or a
  relationship with us.
- **No CLA.** Contributions are accepted under the repository licence via the
  [DCO](https://developercertificate.org/). There is no mechanism by which
  contributed work could be relicensed out from under contributors.
- Compatibility is **enforced by CI**, not asserted in prose, so a change that
  would strand existing contracts is visible to everyone at review time rather
  than discovered later by users.
- Anything the specification does not decide is written down as an open question
  rather than settled silently by implementation behaviour. See "Known
  ambiguities" in [tests/README.md](tests/README.md).

As FLUID gains external implementers, the intent is to move toward a formal
governance model with representation from parties who do not share an employer.
Concrete triggers: a second independent implementation demonstrating
conformance, or sustained contribution from outside the current maintainers.

## Versioning and compatibility

Pre-1.0, minor versions may add. They may not narrow: a contract valid under one
version must stay valid under its successor. A version is compared with the last
stable version before it. A preview or a release candidate can still change, so
no later version has to accept what only it accepted. `scripts/check-compat.py`
enforces this on every pull request, and deliberate exceptions are recorded in
[`scripts/compat-waivers.txt`](scripts/compat-waivers.txt) with the evidence that
justified them.

Three stable transitions broke this rule in narrow places: 0.7.1 to 0.7.2, 0.7.4
to 0.7.5 and 0.7.5 to 0.7.6. The gate found them after the fact, the last two when
it became stricter. The release notes that claimed otherwise have been corrected,
and [the versions page](docs/schema/versions.md#contracts-that-a-later-version-refuses)
lists what is refused.

### Version status

Each vendored schema version other than a release candidate is stable, preview
or earlier, as recorded in
[`scripts/schema-versions.json`](scripts/schema-versions.json):

- **Stable.** The latest stable version is the one the reference implementation
  treats as current. It is recorded separately from the highest version number.
- **Preview.** A preview can change before it becomes stable. A contract uses it
  only by naming it in `fluidVersion`. When a release of the reference implementation
  changes a preview, the copy here is re-vendored to match.
- **Release candidate.** Published for comments before a stable version, under a
  name such as `0.8.0-rc.1`. It has its own address, and a contract uses it only
  by naming it in `fluidVersion`.
- **Earlier.** Versions below the latest stable remain vendored. The
  compatibility rule above covers them from 0.7.1 on.

`scripts/check-schema-drift.py` fails when this record disagrees with the
reference implementation release it pins (`upstream.ref` and `upstream.commit` in
the same file), so promoting a preview is a change to that file made in the same
pull request as the re-vendor.

## Trademarks

"FLUID" as a name for this specification is reserved by the maintainers. The
format is free to implement, describe, and build products on; the mark exists so
that "FLUID-conformant" keeps meaning what the corpus says it means. If you ship
an implementation, say so plainly — you do not need permission to state that
your tool implements FLUID.

## Contact

Open an issue for anything about the specification. See
[SECURITY.md](SECURITY.md) for vulnerabilities and
[CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for conduct concerns.
