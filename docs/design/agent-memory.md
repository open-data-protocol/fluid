# The memory of agents: design draft

**Status: draft for discussion.** Nothing on this page is released, and all of it can change. It describes the shared extension `agent-memory-draft1`, which comes with the second preview of [FLUID 0.8](/fluid/design/0.8). Comments are welcome as a [GitHub issue](https://github.com/open-data-protocol/fluid/issues).

An agent can keep facts between two conversations, for example that a customer prefers to be called in the morning. These facts are data. Other agents may use them, they can be wrong, and many are about a person. So the memory of an agent can be a data product with a contract like any other. This extension adds the few rules that a contract cannot state today.

## The problem

A contract for 0.7.6 can already describe the table that holds the memory. It can mark personal data, say who may read it and what for, and say how long it is kept. Five things are missing:

- **Whose data it is.** Nothing says which column names the person that a memory is about. A tool that must delete everything about one person cannot find it.
- **Where a memory comes from.** Somebody can add a false memory on purpose, and the agent acts on it for weeks. Without a source nobody can check it.
- **Until when it is true.** A fact can stop being true, for example when a customer moves. Without a date, the old and the new address stand side by side.
- **Whether anybody has confirmed it.** An agent draws its own conclusions. One that nobody has confirmed should not live as long as one that somebody has.
- **How fast it is erased.** Memories are copied into search indexes, summaries and histories. A contract cannot promise that these copies go too.

## What others do

We found no adopted standard. A [community group at the W3C](https://www.w3.org/community/ai-agent-memory-interop/) and several individual drafts at the IETF work on formats and protocols.

| Practice | Used or proposed by |
|---|---|
| Memories are kept apart, by user, agent or task | [Graphiti](https://github.com/getzep/graphiti), [Mem0](https://github.com/mem0ai/mem0), [LangGraph](https://github.com/langchain-ai/langgraph), [Letta](https://github.com/letta-ai/letta-code), and the memory services of [Amazon](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/specify-long-term-memory-organization.html), [Google](https://docs.cloud.google.com/gemini/platform/scale/memory-bank/api-quickstart) and [Microsoft](https://learn.microsoft.com/en-us/azure/foundry/agents/concepts/what-is-memory) |
| A memory can expire | the same, without Graphiti and Letta |
| A fact has a time from which and until which it is true, and a link to what it came from | Graphiti, the [draft on an architecture for agent memory](https://datatracker.ietf.org/doc/draft-infantado-agent-memory-architecture/), and the [Modeled Information Format](https://github.com/modeled-information-format/MIF) |
| Every memory has a source, unverified ones expire, and users are kept apart | [OWASP, memory and context poisoning](https://genai.owasp.org/agentic-applications-2026/asi06-memory-context-poisoning/) |
| A deletion also reaches the indexes made from a memory | the draft on an architecture for agent memory |
| A memory belongs to a holder, who can share it and make it unreadable | the draft [SAIHM](https://datatracker.ietf.org/doc/draft-saihm-memory-protocol/). The W3C group builds on it, and its author chairs the group |

The draft on an architecture and the Modeled Information Format can say that a memory is not verified. We found no tool that does. We found no fixed field for the person a memory is about. The tools and drafts name the user or the owner of the memory, who can be somebody else.

## Proposal

The memory is an ordinary output with columns, so every rule of the core applies to it. The extension belongs to that output, and says what some of its columns mean. Its schema refuses it in any other place, and for an output without columns. The maintainers of this repository look after it. An excerpt:

<!-- fluid-check: merge-into=minimal@0.8.0-preview.1 -->
```yaml
requiredExtensions: [agent-memory-draft1]
exposes:
  - exposeId: memories
    kind: table
    contract:
      schema:
        - { name: customer_id, type: string, required: true, sensitivity: pii }
        - { name: fact, type: string, required: true, sensitivity: pii }
        - { name: source_turn, type: string, required: true }
        - { name: created_at, type: timestamp, required: true }
        - { name: confirmed, type: boolean, required: true }
        - { name: valid_from, type: timestamp }
        - { name: valid_until, type: timestamp }
    lifecycle: { retention: P1Y, expire: true }
    extensions:
      agent-memory-draft1:
        columns:
          source: source_turn
          subject: customer_id
          recordedAt: created_at
          verified: confirmed
          validFrom: valid_from
          validUntil: valid_until
        keptApartBy: [customer_id]
        unverified: { expiresAfter: P7D }
        erasure: { within: P30D }
```

| Field | What it says |
|---|---|
| `columns.source` | Where the memory comes from, such as a conversation or a document |
| `columns.subject` | The person the memory is about. One value for each memory, and the same value always means the same person |
| `columns.recordedAt` | When the memory was written |
| `columns.verified` | A column that is true when a person or a second source has confirmed the memory |
| `columns.validFrom`, `columns.validUntil` | From when and until when the fact is true |
| `columns.expiresAt` | When this one memory must no longer be used |
| `keptApartBy` | Columns whose values keep memories apart, such as the customer or the team |
| `unverified.expiresAfter` | How long a memory may be used that nobody has confirmed. It counts from `recordedAt` and needs `verified` |
| `erasure.within` | The longest time until the tool has deleted all memories with this person as `subject`, and everything it made from them. It begins when the owner of the product accepts the request. It needs `subject`. For other products and for backups, see rules 8 and 9 |

`columns` names at least one column. Each name in `columns` and `keptApartBy` must be a column of the output. `verified` is a boolean column, and the dates are columns with a date or a timestamp. JSON Schema cannot compare two places in a contract, so a tool checks this, and does not act when a column is missing or has another type. An environment can change these values. The tool checks the contract after it has applied the changes for the environment. An override whose `exposeId` is missing or names no output of the contract is an error, and the tool refuses this environment.

### What a tool does

**When it writes a memory**

1. An agent writes or ends only memories whose values in `keptApartBy` belong to the party it acts for. When the contract names `source`, each memory has a source. An answer of the agent itself is not a source. When it names `subject`, a memory about a person names this person.
2. A new memory is not verified. It becomes verified when a person confirms it, or a different source that the operator of the tool accepts. The tool sets `verified` and `recordedAt` itself, and never takes them from the agent. A new build keeps the first `recordedAt` of each memory, so no time limit starts again.
3. A memory that is not verified never replaces or ends a verified one. Both are given, each with its state, until the newer one is confirmed. When the contract names `validUntil`, a replaced memory is not overwritten. It gets an end.

**When it gives a memory to an agent**

4. With `keptApartBy`, the agent gets only memories that belong to the party it acts for. The extension for [access by agents](/fluid/design/agent-access) says how a tool knows this party, and the operator says which values belong to it. With several columns, the combination counts and not each column alone. A party that is not known gets nothing, and a memory with an empty value goes to nobody. Without `keptApartBy`, this rule does not apply.
5. Anything but true in `verified` means not verified. When a limit counts from `recordedAt`, and this is empty or lies in the future, the memory has expired. A memory that has expired is not given. The earliest end counts: `expiresAt`, the time for unverified memories, or `lifecycle.retention`, which begins at `recordedAt`. A fact that is not true now, because its time is over or has not begun, is given only when the agent asks for that time.
6. The source, the dates and whether the memory is verified go with it. So the agent can weigh it, and a person can check it later. What a tool makes from memories, such as a summary, follows the same rules. It never mixes values of `keptApartBy`. It ends when the first of its memories ends. It is verified only when all of them are.

**When everything about a person must go**

7. All memories with this person as `subject` are deleted, within `erasure.within` when the contract names it. What the tool made from them is deleted too, or made again without them: search indexes, summaries, older versions and histories.
8. The request goes on to every product that reads this output. The tool finds them in the `consumes` of the contracts it knows, and the record names those that did not report the deletion. Each of them has to ask its own readers. The product that the memories come from needs a request of its own.
9. The record says when and how much was deleted, and holds none of the content. It is kept in every case, also with `auditRequired: false`. A protected list says who it was about and when, as long as a backup or a source could bring the memories back. The list is kept outside the backups. After a restore or a new build, everything about that person from before the deletion is deleted again. In a new build, the date of the source counts and not the date of writing. What has no date counts as from before.

The rules hold for a tool that knows this extension. Someone who reads the table directly is not stopped by them. Whether a request to delete must be met is a question of law, and no contract answers it.

### Together with the rest of the contract

- The core stays as it is. `sensitivity` marks personal data, `policy` says who may read and what for, `accessPolicy` who may write, `consumes` which product the memories come from, and `builds` how they are taken out of it.
- All rules apply, and the stricter one wins. A row filter of the core also holds for memories. A column that a reader may not see is left out, even when it is the source, and the tool says so.
- The policy of the input counts too. When it has an `agentPolicy` without `canStore: true`, no memory is made from it.
- Without `recordedAt`, only the platform can keep a retention, so the contract needs `lifecycle.expire: true`. When both are missing, the tool cannot keep the retention and refuses.
- A contract that relies on these rules lists the extension in `requiredExtensions`. Otherwise a tool that does not know it can ignore it.
- The [advice](/fluid/design/0.8#what-a-check-says) of 0.8 will report a memory without `source`, personal data without `subject`, `subject` without `keptApartBy`, and `keptApartBy` without `issuers` in the extension for access by agents.

### In today's tools

A contract describes the output, whatever tool fills it. This is where the tools hold the same thing:

| Here | Graphiti | Mem0 | LangGraph store | Amazon Bedrock AgentCore | Google Memory Bank |
|---|---|---|---|---|---|
| `keptApartBy` | `group_id` | `user_id`, `agent_id`, `run_id` | namespace | namespace | `scope` |
| `source` | `episodes` | `actor_id`, `role`: who said it | – | actor and session, on the event and not on the memory | in the revision |
| `validFrom`, `validUntil` | `valid_at`, `invalid_at` | – | – | – | – |
| `expiresAt` | – | `expiration_date` | `ttl` | record expiry | `expireTime` |
| `verified` | – | – | – | – | – |
| delete everything about a person | one group for each person | `delete_all`. The open-source version keeps the old text in a history | list, then delete | no single call found | purge by scope. The older versions of a deleted memory can be read for up to 48 hours |

A dash means that we found no field for it. A tool can often keep it in a free place, such as the value of an item in LangGraph.

## What we tried

A [JSON Schema for the extension](https://github.com/open-data-protocol/fluid/blob/main/source/extensions/agent-memory-draft1.json), and [71 small cases](https://github.com/open-data-protocol/fluid/blob/main/tests/extensions/agent-memory-draft1.json): 16 valid ones and 55 with a mistake, such as a time limit without the column it counts from, a deletion without a person, or the extension in a wrong place. Python and JavaScript give the expected result for all of them.

We also wrote the nine rules as a small tool on a database. It reads the contract and builds its queries from the names in it. 84 checks came out as expected. Some rules came later and are not in the tool yet: who sets `verified` and `recordedAt`, what an empty date means, and what holds for summaries. We switched off 44 parts of the tool, one at a time, and the checks noticed each one. For example, a false correction expires and the confirmed fact stays. After a deletion, nothing about the person is left in the table, the index, the summaries and the history, also when a backup is restored. No released tool follows the rules yet.

A complete example with this extension and the one for access is valid with the unfinished schema of 0.8.

## What we do not build

- **A format or a protocol for memories.** The groups and drafts named above work on this. A contract points to where the memory is.
- **Names for kinds of memory**, such as episodic or semantic. Every tool has its own, and no rule here depends on them.
- **A score for trust.** Yes or no can be checked. A number means something different in each tool.
- **Consent, or the reason in law for keeping a memory.** A contract names a law. It does not decide what the law asks for.

## Open questions

1. **Checks before writing.** OWASP asks to scan every memory before it is written, for example for hidden instructions. Which checks would two tools call by the same name?
2. **Going back.** OWASP also asks for a way back to an earlier state, for example after an attack. Rule 9 keeps deletions final. Which other changes must survive such a step back?
3. **Several people.** A memory can be about two people, and `subject` names one. How would a tool find the other?
