# Schema Reference

Everything you need to read, write, and validate a FLUID contract. **The latest stable schema is 0.7.7** (see [Versions](/fluid/schema/versions#stable-and-preview-versions)).

| Page | Use it for |
|---|---|
| [**Anatomy**](/fluid/schema/anatomy) | A guided tour of every top-level block, in authoring order, with a "what / when / why" per block. Start here if you've never written a contract. |
| [**Cheatsheet**](/fluid/schema/cheatsheet) | One row per field — meaning, required flag, and version added. The fast lookup table while you author. |
| [**Minimal Valid Contract**](/fluid/schema/minimal-contract) | The smallest file that validates, plus a glance at every top-level block. |
| [**Specification**](/fluid/schema/specification) | Validation semantics, document structure, and how multi-file composition relates to validity. |
| [**Versions**](/fluid/schema/versions) | Every published schema version and its status, how to choose `fluidVersion`, and known caveats. |
| [**Changelog**](/fluid/schema/changelog) | What changed between consecutive versions, including the breaking changes before 0.7.1 and the few narrowings since. |

## Machine-readable artifacts

- **JSON Schema (0.7.7, stable):** [`/fluid/schema/fluid-schema-0.7.7.json`](/fluid/schema/fluid-schema-0.7.7.json) — point your validator here.
- **Generated HTML reference (0.7.7):** [`/fluid/specs/0.7.7/fluid-spec.html`](/fluid/specs/0.7.7/fluid-spec.html) — every type, enum and validation rule, rendered from the schema.
- **Preview (0.8.0-preview.1):** [`fluid-schema-0.8.0-preview.1.json`](/fluid/schema/fluid-schema-0.8.0-preview.1.json) · [`specs/0.8.0-preview.1/fluid-spec.html`](/fluid/specs/0.8.0-preview.1/fluid-spec.html).

Validate a document against the schema of the `fluidVersion` it declares. For older versions, see [**Versions**](/fluid/schema/versions).
