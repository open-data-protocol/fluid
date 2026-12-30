# Quickstart

A FLUID contract is **one YAML file**. This page shows the smallest file that validates against FLUID **0.7.7** — the latest stable version — explains each required block, and shows how to validate it.

## The smallest valid contract

Every block below is required. Every other top-level block — `description`, `domain`, `tags`, `labels`, `consumes`, `build` / `builds`, `orchestration`, `sovereignty`, `accessPolicy`, `governance`, `retention`, `lineage`, `lifecycle`, `environments`, `docs`, `extensions` — is opt-in and layered on as you need it. (`agentPolicy` is opt-in too, but it lives inside an expose, under `exposes[].policy`.)

```yaml
fluidVersion: "0.7.7"
kind: DataProduct
id:   demo.bronze.hello_world
name: "Hello World"
metadata:
  owner: { team: data-platform }
exposes:
  - exposeId: hello
    kind: table
    contract:
      schema:
        - { name: id, type: STRING, required: true }
    binding:
      platform: local
      format:   parquet
      location: { path: "./hello.parquet" }
```

## What each required block does

| Block | Required | Meaning |
|---|---|---|
| `fluidVersion` | ✅ | The schema version this file declares; it is validated against that version's schema. Use `"0.7.7"`, the latest stable version. |
| `kind` | ✅ | `DataProduct` or `MLPipeline`. |
| `id` | ✅ | Globally unique product id. Convention: `domain.layer.name`. |
| `name` | ✅ | Human-readable display name. |
| `metadata` | ✅ | Only `metadata.owner` is required. The schema requires none of `owner`'s members, but name a `team`: it is how tools route ownership and alerts. |
| `exposes` | ✅ | The ports you publish. Each entry requires `exposeId`, `kind`, `contract`, and `binding`. |

Inside each `exposes[]` entry:

- **`contract`** — the schema columns (or an `openapiRef`) plus optional data-quality rules.
- **`binding`** — where the data physically lives: `platform` + `format` + `location`.

> **0.7.7 note.** 0.7.7 adds nested columns, relationships and validity windows in the semantic model, a column restriction by tag, and Kafka streams. See [What's New in 0.7.7](/fluid/releases/0.7.7). A valid 0.7.6 contract stays valid when it declares `"0.7.7"`, except where 0.7.7 [protects secrets or access, or where a member belongs to an experimental part](/fluid/schema/versions#contracts-that-a-later-version-refuses). A later version can change the [experimental parts](/fluid/releases/0.7.7#experimental-parts).
>

## Validate it

Validate a contract against the published JSON Schema **of the version it declares** — for this file, 0.7.7:

```
https://open-data-protocol.github.io/fluid/schema/fluid-schema-0.7.7.json
```

Use a validator that supports JSON Schema Draft 2020-12, which every FLUID schema declares. A validator in JavaScript can load the schema of 0.7.7. It cannot load the ones from 0.7.2 to 0.7.6; see the [known issue](/fluid/schema/specification#known-interoperability-issue-one-pattern-is-not-an-ecma-262-regular-expression).

Or use the reference implementation, which validates against the declared version and adds its own provider checks:

```bash
pip install data-product-forge
fluid validate contract.fluid.yaml     # ✅ Valid FLUID contract (schema v0.7.7)
```

### Editor autocomplete & inline validation

Add this line as the **first line** of your contract file so the [YAML Language Server](https://github.com/redhat-developer/yaml-language-server) (bundled with the VS Code YAML extension) gives you live completion and validation. Use the URL of the version the file declares; pointing a 0.7.4 file at the 0.7.5 schema would hide 0.7.5-only fields that its own schema rejects.

<!-- fluid-check: merge-into=minimal@0.7.7 -->
```yaml
# yaml-language-server: $schema=https://open-data-protocol.github.io/fluid/schema/fluid-schema-0.7.7.json
fluidVersion: "0.7.7"
kind: DataProduct
# ...
```

## Next steps

- **[FLUID by Example](/fluid/examples/)** — the step-by-step build-up from this minimal file to a production source-aligned acquisition product.
- **[Schema Anatomy](/fluid/schema/anatomy)** — the full tour of every top-level block with deep-dive links.
