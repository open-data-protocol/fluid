# Access by agents: design draft

**Status: draft for discussion.** Nothing on this page is released, and all of it can change. It describes the shared extension `agent-access-draft1`, which comes with the second preview of [FLUID 0.8](/fluid/design/0.8). Comments are welcome as a [GitHub issue](https://github.com/open-data-protocol/fluid/issues).

An agent is a program that uses a language model and decides by itself which data it reads. Since 0.7.1 a contract can say which models may read an output and what for, under `policy.agentPolicy`. This extension says how a tool finds out who is asking.

## The problem

- **The rules rest on what the caller says.** `allowedModels` and `allowedUseCases` name models and uses. The contract does not say how a tool learns them. In the Model Context Protocol (MCP) a client can describe itself, and [the protocol says](https://modelcontextprotocol.io/specification/2026-07-28/basic) that this is not verified. A caller that gives another name can get in.
- **A model cannot be proven.** We found no standard way to prove which model sent a request. A rule about models is only as good as the party that vouches for the caller.
- **The contract does not say how an agent reaches an output.** The block `mcp` holds the number of sample rows and a data class. It has no address and no version of the protocol.
- **"Audit required" does not say what is recorded.** Two tools can both meet it and record different things.

## What others do

| Practice | Used by |
|---|---|
| An agent is a workload with its own identity, described with existing standards such as OAuth 2.0 and without a new protocol | [AI Identity Management System](https://datatracker.ietf.org/doc/draft-ietf-wimse-aims/), draft of an IETF working group |
| A token can name the agent, the party it acts for and the server it was made for | [RFC 9068](https://www.rfc-editor.org/rfc/rfc9068), [RFC 8693](https://www.rfc-editor.org/rfc/rfc8693) |
| A server can demand that an agent acts for another party. It then takes only tokens that name both | [Actor Profile for Delegation](https://datatracker.ietf.org/doc/draft-ietf-oauth-actor-profile/), draft of the OAuth working group at the IETF |
| A server takes only tokens that were made for it | [MCP](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization), [RFC 8707](https://www.rfc-editor.org/rfc/rfc8707) |
| A card, which can be signed, describes an agent that offers a service | [A2A 1.0](https://a2a-protocol.org/latest/specification/) |
| Access for agents is one kind of output, with MCP as its protocol | [ODPS 4.2](https://opendataproducts.org/v4.2/) |
| A query has a time limit, and a query that takes longer can be ended in the database | The library that is tested in [Two Missing Facts](https://arxiv.org/abs/2609.22259v2), a study by Qing Ye |
| The contract holds instructions for agents, as text | [ODCS 3.2](https://github.com/bitol-io/open-data-contract-standard/blob/v3.2.0/docs/context.md) |

ODPS means the Open Data Product Specification, and ODCS the Open Data Contract Standard.

## Proposal

The extension belongs to an output. Its schema refuses it in any other place: an entry at the top of the contract would look like a rule for every output and protect none. The maintainers of this repository look after the extension. An excerpt:

<!-- fluid-check: merge-into=minimal@0.8.0-preview.1 -->
```yaml
requiredExtensions: [agent-access-draft1]
exposes:
  - exposeId: trips
    policy:
      authz:
        readers: ["group:analysts@example.org"]
      agentPolicy:
        allowedUseCases: [analysis, search]
    extensions:
      agent-access-draft1:
        issuers: [https://login.example.org]
        onBehalfOf: required
        endpoints:
          - protocol: mcp
            version: "2026-07-28"
            url: https://mcp.example.org/trips
        limits:
          rowsPerCall: 1000
          callsPerDay: 5000
          secondsPerCall: 30
```

| Field | What it says |
|---|---|
| `issuers` | Who may vouch for a caller: the `https` address of an authorization server, written exactly as in its tokens, or a [SPIFFE](https://github.com/spiffe/spiffe/blob/main/standards/SPIFFE-ID.md) trust domain such as `spiffe://example.org`. Without this field, a tool has only the word of the caller |
| `onBehalfOf` | `required`: an agent gets access only when it acts for a person or a system, not for itself or for another agent. This needs an authorization server among the issuers, because a SPIFFE identity names only the agent. `optional` is the same as leaving the field out |
| `endpoints` | How an agent reaches the output: the protocol, the address and, where it matters, the version of the protocol. The protocol is an open name, such as `mcp` or `a2a`. The address begins with `https://` and must not hold a secret. The schema therefore refuses a user name, a query and a fragment. It cannot see a secret in the path |
| `limits` | `rowsPerCall`, `secondsPerCall`, and `callsPerDay` for each agent, per day in UTC. The last one needs issuers, because an agent can only be counted when it is known |

### What a tool does that gives access

When an output names issuers, a tool follows six rules before it gives an agent access. When one of them is not met, it refuses.

1. **Is the proof right.** Every call must bring a token or a certificate. What the caller only says about itself does not count. The proof must be valid, not expired and from an issuer in the list. Its signature shows this, or the issuer confirms it. The address of the issuer must be the same, character by character. With SPIFFE, the list names the trust domain. A token must also be made for this server. The tool asks only an issuer that its operator allows, because an address in a contract can also lead into an internal network.
2. **Which agent is asking.** In OAuth, the outermost `act` in the token names the agent, or `client_id` when there is no `act`. A certificate names the agent itself. When a call has both, the token decides.
3. **Whom it acts for.** In OAuth, `sub` names the party whose rights are used: a person, a system or an agent. The tool must know whether it is an agent. For that, the issuer keeps the names of agents apart from the others or marks them in the token ([RFC 9700, section 4.15](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.15)). To compare `sub` with `client_id` is not enough, because an issuer can have two names for one agent. With `onBehalfOf: required`, `sub` must name a person or a system. A [draft of the OAuth working group](https://datatracker.ietf.org/doc/draft-ietf-oauth-actor-profile/) goes further and also demands `act`. With a certificate and no token, the agent acts for itself.
4. **May this party read.** A valid proof is not enough. The party whose rights are used must be allowed to read the output like any other reader, for example by `policy.authz`. Rules about rows and columns apply to the same party. Two parties can have the same name, for example at two issuers. So the operator of the tool says which party each name in the contract means, and nobody else matches. The agent gets no more than the token allows. The operator also says which scope a token needs. When the agent uses the rights of another party, a rule that names the agent can take access away, but never adds any.
5. **Which model, and what for.** Both come from the token, or from a list that the operator of the tool keeps for each agent. When neither says what a rule needs, or when the two contradict each other, the tool refuses. No standard has a name for the model or the use in a token, so the operator and the issuer agree on one. The result is the promise of a known party, not a proof.
6. **What is recorded.** The agent, the party it acts for, what was read, the decision, the time and an id. These are parts of what the [IETF draft on identity for agents](https://datatracker.ietf.org/doc/html/draft-ietf-wimse-aims-01#section-11) asks for. Refused calls are recorded too. The record holds no token and no data. `auditRequired: false` turns recording off.

The rules hold only for access through such a tool. An agent that uses the login of a person somewhere else, such as in a database, looks like that person.

### Together with the rest of the contract

- `agentPolicy` stays in the core and does not change.
- A contract that relies on these rules lists the extension in `requiredExtensions`. Otherwise a tool that does not know the extension can ignore it.
- `authn: none` or `authn: api_key` together with `issuers` is a contradiction, and the tool refuses access.
- The [advice](/fluid/design/0.8#what-a-check-says) of 0.8 will report this contradiction, the extension without the entry in `requiredExtensions`, and rules for models or uses without issuers. Advice never makes a contract invalid.
- The stricter rule wins. `rowsPerCall` applies to every call, and samples must also respect `mcp.sampling.maxRows`. `secondsPerCall` is the longest time that all queries of one call run together. When this time is over, the tool ends the query in the database, and does not only stop waiting for it. `maxTokensPerRequest` and `maxTokensPerDay` stay in force. A data service cannot count the tokens of a model it does not know, so the tool says how it estimates them.
- An environment can have its own issuers and endpoints. Such a list replaces the whole list of the contract. The tool checks the contract after it has applied the changes for the environment. An override whose `exposeId` is missing or names no output of the contract is an error, and the tool refuses this environment.
- An MCP server also publishes its authorization servers itself ([RFC 9728](https://www.rfc-editor.org/rfc/rfc9728)). When they differ from the contract, the contract decides.

### In an ODPS product

| Here | ODPS 4.3, release candidate |
|---|---|
| an endpoint with `protocol: mcp` | a `dataAccess` profile with `outputPortType: AI`, `specification: MCP`, `format: MCP`, and the address as `accessURL` |
| an authorization server in `issuers` | `authenticationMethod: OAuth` |
| the version of the protocol, the issuers themselves, `onBehalfOf`, `limits` and the rules of `agentPolicy` | no field. They stay in the FLUID contract, which the contract profile of the ODPS file links to |

## What we tried

A [JSON Schema for the extension](https://github.com/open-data-protocol/fluid/blob/main/source/extensions/agent-access-draft1.json), and [62 small cases](https://github.com/open-data-protocol/fluid/blob/main/tests/extensions/agent-access-draft1.json): 14 valid ones and 48 with a mistake, such as a missing issuer, a typing error, a password in an address or the extension in a wrong place. Python and JavaScript give the expected result for all of them. The example above is valid too, as part of a whole contract.

We also wrote the six rules as a small program and gave it 48 calls, such as an agent alone, a token for another server and two parties with the same name. Each call got the expected answer. The time limit came later and is not in the program yet. No released tool follows the rules yet.

Of the 3,710 contract files we looked at, 3,100 have an `agentPolicy`. All of these have rules for uses, and 308 have rules for models. Most of them come from one collection, and a program wrote most of those.

## What we do not build

- **A proof of the model.** A contract can ask for it when a standard exists.
- **An identity, a token or a registry for agents.** OAuth 2.0, SPIFFE and the work of the IETF cover this.
- **Instructions for agents.** The draft on [what an agent has to know](/fluid/design/agent-context) has a place for them.
- **A process for approval.** The authorization server asks the person, and the token carries the result.
- **A list of the tools a server offers.** An MCP server tells the agent itself.

## Open questions

1. **Names in a token.** Which names should a token use for the model and the use, until a standard has them? Two tools can differ today. The same holds for the mark that tells an agent from a person. [A draft](https://datatracker.ietf.org/doc/draft-mora-oauth-entity-profiles/) has words for it, such as `user` and `ai_agent`.
2. **Purposes.** `purposeLimitation` is free text, and `allowedUseCases` is a closed list of 12 words. An [IETF draft](https://datatracker.ietf.org/doc/draft-ietf-aipref-vocab/) has three categories for the use of content by AI: training, use as input, and search. Should a contract use these words, or point to terms such as those of the [W3C Data Privacy Vocabulary](https://w3id.org/dpv)?
3. **Protocols.** Which protocol besides MCP does a second tool need for access to data?
