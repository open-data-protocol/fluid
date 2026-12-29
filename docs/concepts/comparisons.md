---
title: FLUID, ODPS and ODCS
description: Four open specifications for data products and data contracts. What each one is for, who maintains it, and how they are used together.
---

# FLUID, ODPS and ODCS

This page covers four open specifications that describe data products or data contracts. They are written for different readers, and a product can use one of them or several. Two of them share the short name ODPS. Below you find what each one is for, who maintains it, and how they fit together.

## The four specifications

| Specification | Short name | Maintained by | Version on this page | What it is for |
|---|---|---|---|---|
| [Open Data Product Specification](https://opendataproducts.org/v4.2/) | ODPS | [Open Data Product Initiative](https://github.com/Open-Data-Product-Initiative), a Linux Foundation project | 4.2, October 2026 | Tells consumers what a product offers: purpose, access, quality, service levels, licence and price |
| [Open Data Contract Standard](https://bitol-io.github.io/open-data-contract-standard/latest/) | ODCS | [Bitol](https://bitol.io/), a project of [LF AI & Data](https://lfaidata.foundation/projects/bitol/) | 3.2.0, September 2026 | Describes data in detail, as an agreement between its producer and its consumers: schema, quality, service levels, roles |
| [Open Data Product Standard](https://bitol-io.github.io/open-data-product-standard/latest/) | also ODPS | Bitol | 1.1.0, September 2026 | Describes a product by its input and output ports, and can link each port to a data contract |
| [FLUID](/fluid/schema/anatomy) | | [open-data-protocol](https://github.com/open-data-protocol) | 0.7.6, the latest stable version | Declares how a product and its outputs are built and run, together with their schema and policies |

All four are published under the Apache License 2.0.

**Which ODPS?** On this site, *ODPS* means the Open Data Product Specification, and Bitol's Open Data Product Standard is written out in full. The text of the FLUID schema and some release notes still use the short name for Bitol's standard.

## Which document answers which question

The names in the table are the parts of each document that hold the answer. A dash means that the specification does not ask the question, or leaves it to another document.

| Question | ODPS 4.2 | ODCS 3.2 | Open Data Product Standard 1.1 | FLUID 0.7.6 |
|---|---|---|---|---|
| What is the product? | `details` | – | `name`, `description`, `domain` | `name`, `description`, `domain` |
| Which outputs does it have, and how are they reached? | `dataAccess` | `servers` | `outputPorts` | `exposes`, each with a `binding` |
| Which columns does the data have? | – (a linked contract) | `schema` | – (a linked contract) | `exposes[].contract.schema` |
| Which quality is expected? | `dataQuality` | `quality`, on tables and columns | – (a linked contract) | `exposes[].contract.dq` |
| Which service levels are promised? | `SLA` | `slaProperties` | – (a linked contract) | `exposes[].qos` |
| What does it cost, and on which terms? | `pricingPlans`, `license`, `paymentGateways` | `price` | – | – |
| Which purpose or business goal does it serve? | `productStrategy` | `description.purpose` | `description.purpose` | – |
| Who is responsible for it? | `dataHolder` | `team`, `support` | `team`, `support` | `metadata.owner`, `metadata.team` |
| Who may use it, and for what? | `license` | `roles`, `description` | `description` | `exposes[].policy`, `accessPolicy` |
| What does it depend on? | – | `transformSourceObjects`, on columns | `inputPorts`, `outputPorts[].inputContracts` | `consumes`, `lineage` |
| How is it built, and when does that run? | – | `transformLogic`, on columns | – | `builds`, `orchestration` |
| What do its terms and measures mean? | – | `semanticType`, `synonyms`, `relationships`, `authoritativeDefinitions`, `context` | `synonyms`, `authoritativeDefinitions`, `context` | `exposes[].semantics` |
| Where may the data be kept? | – | – | – | `sovereignty` |

The Open Data Product Initiative describes catalogs, relationships between products and shared terms in specifications of their own: ODPC, ODPG and ODPV. The next version of ODPS, 4.3, is a development draft. It proposes a part for the meaning of data and an optional link from a contract to a build.

## Using them together

- **FLUID as the source.** A team keeps the build, the schema and the policies in one FLUID contract and publishes the parts that consumers need in the other formats. The ODPS document is where consumers start. In the ODPS 4.3 draft, it can then lead to the FLUID contract, and tools that read only ODCS get an ODCS contract that is generated from it. The reference implementation writes ODCS 3.1 or 3.2, Bitol's Open Data Product Standard 1.0 or 1.1, and ODPS 4.1 or 4.2. See [Reference Implementation](/fluid/concepts/forge-cli).
- **ODPS with ODCS.** Each way of access in an ODPS document can link to the ODCS contract of the data behind it. This works without a FLUID contract.
- **Bitol's two standards.** An output port of the Open Data Product Standard can name its ODCS contract by id.
- **From one format to another.** A [mapping with an example](https://github.com/open-data-protocol/fluid/tree/main/interop/odps) shows which statements carry over, and which are lost.

## What one FLUID contract holds

- **Access that tools can enforce:** who may read which rows and columns, what is masked, and what AI agents may do.
- **The build:** the inputs, the engine, the schedule and the place of the data.
- **Where the data may be kept.**
- **The source for the other formats:** the reference implementation writes ODCS, ODPS and Bitol's Open Data Product Standard from it.

ODPS tells consumers what a product offers, with its terms and its price. In the 4.3 draft, it can lead to the FLUID contract.

## Sources

The table follows the published JSON Schemas of the versions named above, as of 24 December 2026:

- [ODPS 4.2](https://opendataproducts.org/v4.2/schema/odps.json) and the [4.3 development draft](https://github.com/Open-Data-Product-Initiative/semantics/tree/main/drafts/semantics)
- [ODCS 3.2.0](https://github.com/bitol-io/open-data-contract-standard/blob/v3.2.0/schema/odcs-json-schema-v3.2.0.json)
- [Open Data Product Standard 1.1.0](https://github.com/bitol-io/open-data-product-standard/blob/v1.1.0/schema/odps-json-schema-v1.1.0.json)
- [FLUID 0.7.6](https://open-data-protocol.github.io/fluid/schema/fluid-schema-0.7.6.json)

If something here is wrong or out of date, please [open an issue](https://github.com/open-data-protocol/fluid/issues).
