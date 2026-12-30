# FLUID 0.8: four ideas on one page

**Status: draft for discussion.** This page explains the [design draft of FLUID 0.8](/fluid/design/0.8), with a contract for its [first preview](/fluid/releases/0.8.0-preview.1). All of it can still change. For real work, write contracts for 0.7.7, the [latest stable version](/fluid/schema/versions).

A contract describes a data product in one file. In FLUID 0.8, everything around it has one of four places:

| Idea | What it is | Example | Who changes it, and when |
|---|---|---|---|
| **Core** | The rules for every contract | Each output has an `exposeId` | The maintainers, with a new version of FLUID |
| **Extension** | A part that only some tools need, with its own rules | What an output costs | Its owner, at any time |
| **Register** | The list of known names | `snowflake` is the data platform Snowflake | Anybody can propose a name, at any time |
| **Advice** | Hints for a contract that is valid | "This name is not in the register" | Anybody can propose a hint, at any time |

## One contract

```yaml
fluidVersion: 0.8.0-preview.1
kind: DataProduct
id: mobility.bike_trips
name: Bike trips
metadata:
  owner: { team: mobility }
exposes:
  - exposeId: trips
    kind: table
    contract:
      schema:
        - { name: trip_id, type: string }
    binding:
      platform: snowflak
      format: snowflake_table
      location: { database: MOBILITY, schema: PUBLIC, table: TRIPS }
    extensions:
      com.example.costs: { costCentre: "4711" }
```

This contract is valid, and there is advice about it: `snowflak` looks like a typing error. This is what happens when it changes:

| The contract | What a check says | What a tool does |
|---|---|---|
| has no `exposeId` | **Not valid.** The core requires it | It does not use the contract |
| says `platform: snowflak` | **Advice.** The name is not in the register | It does not guess. It says which part it cannot act on |
| has the extension `com.example.costs` | Nothing. Everybody can use names that begin with their own domain, written backwards | If it does not know the extension, it says so and keeps it |
| also lists the extension in `requiredExtensions` | Nothing | If it does not know the extension, it stops: no build, no publication and no access |
| has `costCentre` beside `exposeId`, and not in an extension | **Not valid.** The core does not know this field | It does not use the contract |

So a name can be new, but a new field goes into an extension.

## Where something new belongs

1. **It is only a name,** such as a new platform. Use it today. A pull request with a link to public documentation adds it to the register.
2. **Only some tools need it, or its meaning is not settled.** It is an extension. Nobody has to agree first.
3. **Every tool needs it, and its meaning is settled.** It belongs in the core, with the next version of FLUID.
4. **It is a good habit and not a rule.** It is advice.

When in doubt, it is an extension. An extension can move into the core later, but nothing can leave the core.

## Why not one place for everything

That is how it was until 0.7. Each new platform needed a new version of FLUID, and parts that only one tool uses became rules for all. The [design draft](/fluid/design/0.8#the-problem) has examples. With four places the core stays small and changes rarely, and the rest can move at its own pace.
