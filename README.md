<p align="center">
  <img src="docs/.vuepress/public/logo.png" width="150" alt="FLUID" />
</p>

<h1 align="center">FLUID</h1>

<p align="center"><strong>Federated Layered Universal Build Interchange Definition</strong></p>
<p align="center">The open, declarative standard for Data Products — built for the agentic era.</p>

<p align="center">
  <a href="https://open-data-protocol.github.io/fluid/">📖 Documentation</a> ·
  <a href="https://open-data-protocol.github.io/fluid/schema/anatomy">🧭 Schema Anatomy</a> ·
  <a href="https://open-data-protocol.github.io/fluid/examples/">🚀 Examples</a> ·
  <a href="https://open-data-protocol.github.io/fluid/concepts/comparisons">🔄 FLUID, ODPS and ODCS</a> ·
  <a href="https://open-data-protocol.github.io/fluid/releases/0.7.6">✨ What's New</a>
</p>

---

FLUID is one YAML file that describes a data product end to end — **schema, build, orchestration, agentic governance, sovereignty, and semantics**. Write it once; validate it, compile it, and deploy it anywhere. The reference implementation, [`forge-cli`](https://github.com/Agenticstiger/forge-cli), publishes a contract as ODCS, as Bitol's Open Data Product Standard and as the Open Data Product Specification (ODPS), so that catalogs can read it.

## How the pieces fit

```mermaid
flowchart LR
    F["FLUID v0.7.6<br/>your .fluid.yml<br/>complete on its own"]
    FC["forge-cli<br/>compiler → IaC + DAGs"]
    BIT["ODCS · ODPS · Open Data Product Standard<br/>for catalogs and consumers"]
    F -.->|compile + deploy| FC
    F -.->|publish| BIT
```

FLUID is **standalone** — the contract is complete on its own. Everything else is an optional adapter.

## Minimal valid contract

```yaml
fluidVersion: "0.7.6"
kind: DataProduct
id: demo.bronze.hello_world
name: Hello World
metadata:
  owner:
    team: data-platform
exposes:
  - exposeId: hello
    kind: table
    contract:
      schema:
        - name: id
          type: STRING
          required: true
    binding:
      platform: local
      format: parquet
      location:
        path: ./hello.parquet
```

→ Build it up step by step in **[FLUID by Example](https://open-data-protocol.github.io/fluid/examples/)**.

## JSON Schema

- **Latest stable: 0.7.6** — `https://open-data-protocol.github.io/fluid/schema/fluid-schema-0.7.6.json`
- **Preview: 0.7.7** — `https://open-data-protocol.github.io/fluid/schema/fluid-schema-0.7.7.json`. A contract uses it only by declaring `fluidVersion: "0.7.7"`, and it can still change before it is promoted to stable. See **[Stable and preview versions](https://open-data-protocol.github.io/fluid/schema/versions#stable-and-preview-versions)** and **[What's new in 0.7.7](https://open-data-protocol.github.io/fluid/releases/0.7.7)**.
- A document is validated against the schema of the `fluidVersion` it declares. To use a field, declare the version that added it — see **[Choosing `fluidVersion`](https://open-data-protocol.github.io/fluid/schema/versions#choosing-fluidversion)**.
- Editor support — add this line to a file that declares `fluidVersion: "0.7.6"` (use the URL matching the version the file declares):
  ```yaml
  # yaml-language-server: $schema=https://open-data-protocol.github.io/fluid/schema/fluid-schema-0.7.6.json
  ```
- All versions, diffs, and the generated HTML reference: **[Schema → Versions](https://open-data-protocol.github.io/fluid/schema/versions)**.

0.7.6 adds to 0.7.5. A valid 0.7.5 contract stays valid when it declares `"0.7.6"`, except for a few masking parameters that now have a type ([the exceptions](https://open-data-protocol.github.io/fluid/schema/versions#contracts-that-a-later-version-refuses)). See **[What's New in 0.7.6](https://open-data-protocol.github.io/fluid/releases/0.7.6)**.

## Validate a contract

With a JSON Schema Draft 2020-12 validator, against the schema of the declared version (validators that compile `pattern` as ECMA-262, as JavaScript ones do, should read the [known interoperability issue](https://open-data-protocol.github.io/fluid/schema/specification#known-interoperability-issue-one-pattern-is-not-an-ecma-262-regular-expression) first). Or with the reference implementation, [`data-product-forge`](https://open-data-protocol.github.io/fluid/concepts/forge-cli):

```bash
pip install data-product-forge
fluid validate contract.fluid.yaml
```

## Build the docs locally

```bash
npm install
npm run docs:dev      # http://localhost:8080/fluid/
npm run docs:build    # static site → docs/.vuepress/dist
```

The site is built with [VuePress 2](https://v2.vuepress.vuejs.org/) and deployed to GitHub Pages. Schema files and the generated HTML specs are mirrored into the published site by `scripts/sync-public-assets.mjs`, so `…/fluid/schema/*.json` keeps resolving.

## Contributing & license

PRs welcome — see the **[Contributing Guide](https://open-data-protocol.github.io/fluid/contributing/)**. Licensed under the [Apache License 2.0](LICENSE).
