# The Reference Implementation — forge-cli

**[`forge-cli`](https://github.com/Agenticstiger/forge-cli)** is the reference implementation of FLUID: it validates FLUID contracts and turns them into deployed infrastructure, generated orchestration and catalog-interop documents.

[![Repo](https://img.shields.io/badge/Agenticstiger%2Fforge--cli-FF6B35?logo=github&logoColor=white&style=for-the-badge)](https://github.com/Agenticstiger/forge-cli)
[![License Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-1E3A8A?style=for-the-badge)](https://github.com/Agenticstiger/forge-cli/blob/main/LICENSE)
[![Docs](https://img.shields.io/badge/docs-forge--docs-A78BFA?style=for-the-badge&logo=readthedocs&logoColor=white)](https://agenticstiger.github.io/forge_docs/)

> **FLUID stands on its own.** A FLUID contract is complete and useful with no compiler at all — you can author, validate and version it with any JSON Schema validator. forge-cli is **one implementation**, not the referee: what makes a document valid FLUID is the published schema and the [conformance corpus](https://github.com/open-data-protocol/fluid/blob/main/tests/README.md), and forge-cli is implementation #1 under test against them ([GOVERNANCE.md](https://github.com/open-data-protocol/fluid/blob/main/GOVERNANCE.md)).

## Install

```bash
pip install data-product-forge
fluid --version
```

- The package is **`data-product-forge`** on PyPI; the command it installs is `fluid`, and the Python import module is `fluid_build`.
- The older distribution name **`fluid-forge`** is frozen at 0.7.9; `pip install fluid-forge` installs that old line, not the current one.
- forge-cli is licensed under Apache 2.0, like this specification.

## Which FLUID versions it supports

The JSON Schemas up to 0.7.7 are authored in forge-cli and published here. The schema of 0.8 is written here (see [CONTRIBUTING.md](https://github.com/open-data-protocol/fluid/blob/main/CONTRIBUTING.md#where-the-schema-is-written)). As of data-product-forge 0.59.0:

- It **bundles** the schemas for 0.7.1 to 0.7.7 and for `0.8.0-preview.1`, and validates a contract against the schema of the `fluidVersion` it declares (`fluid validate --list-versions` lists them).
- **0.7.7 is its default** since forge-cli 0.59.0 — the newest stable version, and the one the contracts it builds declare.
- **It never chooses a preview** on its own. From version `0.58.0` on, it supports `0.8.0-preview.1` when a contract names it: [try it on your computer](/fluid/releases/from-0.7.7-to-0.8.0#try-it-on-your-computer). See [Stable and preview versions](/fluid/schema/versions#stable-and-preview-versions).
- **It refuses** a contract for a version before 0.7, and for a version that it does not know. A newer version needs a newer release of forge-cli.
- Its bundled 0.7.1 is a different document from the published 0.7.1 under the same `$id`; see [Versions](/fluid/schema/versions#_0-7-1-two-documents-share-one-id).

`fluid validate` also applies rules the schema cannot express — for example, a `confluent` binding must use `format: iceberg` and name its environment, cluster, bucket and role. Those are the implementation's own checks: a document can be schema-valid and still be refused by `fluid validate`.

## What it does with a contract

| Area | What forge-cli produces |
|---|---|
| **Validation** | `fluid validate` — the declared version's schema plus provider rules. |
| **Infrastructure** | OpenTofu / Terraform for the binding's platform (`fluid plan`, `fluid apply`), and `fluid verify` to check the deployed result. |
| **Orchestration** | Airflow, Dagster and Prefect workflows (`fluid generate schedule`). |
| **Standards** | `fluid generate standard` writes ODCS 3.1 or 3.2, Bitol's Open Data Product Standard 1.0 and the Open Data Product Specification (ODPS) 4.1. `fluid generate artifacts` can also write Bitol's Open Data Product Standard 1.1 and ODPS 4.2. In `generate standard`, the short name `odps` means Bitol's standard; `odps-v4.1` is the specification. |
| **Governance** | Cloud access grants and governance resources derived from the contract (which ones depend on the platform), and an MCP output-port gateway that enforces `agentPolicy` on exposes that carry an `mcp` block. |

## Composing a contract from several files

FLUID defines one document; how a contract may be split across files is implementation-defined (see [Specification → Composing a document from several files](/fluid/schema/specification#composing-a-document-from-several-files)). forge-cli's mechanism:

```bash
fluid split  contract.fluid.yaml   # write fragments/ and replace blocks with $ref nodes
fluid bundle contract.fluid.yaml   # resolve every $ref back into one document
```

`fluid validate`, `plan` and `apply` resolve `$ref` nodes before anything else. Since 0.18, refs are confined to the root contract's directory tree — URLs, absolute paths and escapes through `..` or symlinks are refused — and `FLUID_REF_ROOT` widens that root for monorepos. See [Composing a contract from fragments](https://agenticstiger.github.io/forge_docs/concepts/contract-refs.html), [`fluid split`](https://agenticstiger.github.io/forge_docs/cli/split.html) and [`fluid bundle`](https://agenticstiger.github.io/forge_docs/cli/bundle.html).

## Checking forge-cli against the corpus

This repository's [`conformance/check_reference.py`](https://github.com/open-data-protocol/fluid/blob/main/conformance/check_reference.py) runs every corpus case through forge-cli and reports any case where its verdict differs from the corpus:

```bash
pip install data-product-forge
python3 conformance/check_reference.py
```

It runs on every pull request, with the newest release. It also fails when that release does not know a version that is published here, a preview too.

## Learn more

- **Repository:** [github.com/Agenticstiger/forge-cli](https://github.com/Agenticstiger/forge-cli)
- **Documentation:** [agenticstiger.github.io/forge_docs](https://agenticstiger.github.io/forge_docs/)

---

## Where to go next

- **[FLUID, ODPS and ODCS](/fluid/concepts/comparisons)** — what each specification is for, and how they are used together.
- **[What FLUID Is (and Is Not)](/fluid/concepts/)** — why FLUID delegates execution to FLUID-aware tools.
