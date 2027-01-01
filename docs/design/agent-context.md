# What an agent has to know: design draft

**Status: draft for discussion.** Nothing on this page is released, and all of it can change. It describes the shared extension `agent-context-draft1`, which comes with the second preview of [FLUID 0.8](/fluid/design/0.8). Comments are welcome as a [GitHub issue](https://github.com/open-data-protocol/fluid/issues).

An agent can read a table and still give a wrong answer. It adds up prices in different currencies, or it counts a battery of -1 percent as a real measurement. A person who knows the data does not make these mistakes. This extension gives that knowledge a place in the contract, in fields that a tool can check and in words for the rest. People and reports need the same facts. An agent needs them most, because it does not ask back.

Two sources shaped this page most: the maintainers' own contracts, which already hold such facts in free labels, and a study by Qing Ye. [Where the ideas come from](#where-the-ideas-come-from) says what came from where.

## The problem

- **Manuals forget the simple facts.** [A study by Qing Ye](https://arxiv.org/abs/2609.22259v2) gave agents 332 hard questions from [DABStep](https://huggingface.co/datasets/adyen/DABstep), a public test by Adyen and Hugging Face. Most are about fees for payments. The agents got either the manual of the data or a contract. With the contract, three models were 20 to 41 points better. Two facts close most of this gap, and the manual had neither: an empty list stands for "all", and the fees of all matching rules add up. With the first fact in the manual, the models gained about 9 to 16 points. With the second one they gained another 14 to 28. With both, the gap closed completely for two models, and by 90 percent for the third. So the facts help in a manual too, when they are stated plainly. In a contract they have a version and one place, as Qing Ye writes too, and a tool can check some of them. The study names its own limits: one contract and one fee procedure. In a second test, a contract made from the documentation brought no measurable gain over the documentation itself.
- **Some facts cannot be read off the data.** In another test, the author of the study removed some facts from the descriptions of other data. A model then had to write a contract from the rest. It could look at the data. It found most of the missing meanings of values. In three tries it never found the missing rule: which one wins when several rules fit. It guessed, and every answer that needed the rule was wrong. The study draws the same line for the two facts about fees. The data shows the empty list, but somebody has to decide and say that the fees add up.
- **A fact can be there and still be overlooked.** The study reports this about its own contract: it held both facts about the fees, but not plainly, and one of them far from the rule it belongs to. When two plain notes with the same facts were added to the text of the contract, one model gained 19 points on the questions about matching rules.
- **A gap looks like everything else.** For the second test, LiveSQLBench, a model judged the documentation in two separate sessions. For 132 of 302 questions, both sessions found that it leaves a choice open. Most of these gaps seem to concern one question each. An agent can fill such a gap with a guess, and a single answer does not show it.
- **FLUID has no place for them.** A contract can describe a column in words. It has no field for the unit of a column or a metric, for which way a metric is better, for the meaning of a special value, for which totals make sense, or for which rows count when several fit.
- **So authors use free labels.** In a collection of 3,293 contracts of the maintainers, most of them written by a program, each one says in labels what one row is, how the data is meant and which other names are in use. The names of these labels are a private habit. No other tool knows what they mean.
- **Example questions have no checked answer.** The same contracts hold 9,879 questions. For none of them does the contract say which query answers it.

## What others do

| Practice | Used by |
|---|---|
| Instructions, constraints and questions with an optional answer, as text | [ODCS 3.2, `context`](https://github.com/bitol-io/open-data-contract-standard/blob/v3.2.0/docs/context.md) |
| Other names, example values, and a text that says what one row is | [ODCS 3.2](https://github.com/bitol-io/open-data-contract-standard/blob/v3.2.0/docs/schema.md) |
| Instructions, other names and example questions for each part of a model | [Apache Ossie, `ai_context`](https://github.com/apache/ossie/blob/main/core-spec/spec.md) |
| A field can suggest one total, or say that no total fits by default | Apache Ossie, `default_aggregation` |
| A question stands together with the query that answers it, and with the date of the last check | [Snowflake semantic views](https://docs.snowflake.com/en/user-guide/views-semantic/semantic-view-yaml-spec) |
| Values that stand for "missing", each with a label | [Data Package 2.0](https://datapackage.org/standard/table-schema/) |
| A quantity such as a length or a speed has a unit, and coded values have words | [CF Conventions](https://cfconventions.org/cf-conventions/cf-conventions.html), for climate data |
| An answer that comes from a checked query is marked, or names the query | [Databricks Genie](https://learn.microsoft.com/en-us/azure/databricks/genie-agents/tune-quality), [Snowflake](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-analyst/verified-query-repository) |
| Which rules of a decision table count when several fit: only one can fit, the first one wins, or the results add up | [DMN](https://www.omg.org/spec/DMN/), as its hit policy. A [short explanation](https://docs.camunda.io/docs/components/modeler/dmn/decision-table-hit-policy/) |
| The known limits of a data set, as text | [Croissant RAI](https://docs.mlcommons.org/croissant/docs/croissant-rai-spec.html), `rai:dataLimitations` |
| Questions are checked in three steps: the query is allowed, its answer is right, and an agent finds it with the contract alone | [agentic-data-contracts](https://github.com/flyersworder/agentic-data-contracts) |

ODCS means the Open Data Contract Standard.

## Where the ideas come from

The kinds of facts come from the maintainers' own contracts, where people wrote them into labels and descriptions, and from the study named above. Where another format already has a name for something, this draft takes the same name, so that a tool can read both: `instructions`, `constraints` and `verifiedStatements` as in ODCS 3.2, and `synonyms` as in ODCS and Apache Ossie. The draft goes further than these two. There, a question has at most an answer in words. Here it also has the query that gives the answer, with the day of the last check, and a figure always comes from the query. Units, totals, matching rows and open questions have fields of their own.

The most important ideas from outside come from the study [Two Missing Facts](https://arxiv.org/abs/2609.22259v2) by Qing Ye:

| In the study | In this draft |
|---|---|
| The knowledge makes an agent right, more than the tool that brings it | The knowledge stands in the contract, and any tool can bring it |
| Two facts were missing in the manual. Where they did stand, wording and place together mattered | Each has a short field beside the thing it is about: `values` and `matchingRows` |
| A third fact, tested with other data: which one wins when several rules fit | The same field, with `which: best` |
| Documentation leaves many questions open. The contract of the study marks one of its facts as an interpretation | `openQuestions`: what nobody has settled has a field of its own |
| As future work, a check that a filter accepts the empty list as "all" | The contract says what an empty list means, so tools can build this check |
| An agent gets a short list first and looks up the rest. There was no clear difference in the answers, and with several databases it cost less | Rule 3 below |
| A login that can only read takes the risk of damage away | Rule 4 |
| A log says which definitions an agent looked up | Rule 8 |
| Repeated answers differ more often where a fact is missing | A [sign for the owner](#does-the-contract-say-enough) |

Some more ideas come from the library that the study tests, which Qing Ye wrote too: the three steps that check a contract, questions that stand with their query and the day of the last check, a note about what a tool left out, and a time limit for queries. We took ideas and no code.

## Proposal

The extension belongs to an output. The contract itself can have it too, with words only, for what concerns the whole product. Its [schema](https://github.com/open-data-protocol/fluid/blob/main/source/extensions/agent-context-draft1.json) refuses it in any other place. The maintainers of this repository look after it. An excerpt:

<!-- fluid-check: merge-into=minimal@0.8.0-preview.1 -->
```yaml
exposes:
  - exposeId: trips
    kind: table
    contract:
      schema:
        - { name: trip_id, type: string, required: true }
        - { name: ended_at, type: timestamp }
        - { name: price, type: "decimal(10,2)", required: true }
        - { name: currency, type: string, required: true }
        - { name: battery, type: integer, required: true }
    extensions:
      agent-context-draft1:
        grain: One ride of one bike, also when it was cancelled
        synonyms: [journeys, hires]
        columns:
          ended_at:
            values: [{ value: null, meaning: The bike has not been returned yet }]
          price:
            unitColumn: currency
            aggregations: [sum, avg, median]
            openQuestions: [{ id: price-vat, question: "Does the price include VAT?" }]
          battery:
            unit: "%"
            aggregations: [avg, min]
            values: [{ value: -1, meaning: The sensor did not answer }]
        instructions: Count only rides with a return. A ride without one is still going on.
        verifiedStatements:
          - id: rides-by-month
            question: How many rides were finished in each month?
            sql: >-
              SELECT date_trunc('month', ended_at) AS month, count(*) AS rides
              FROM trips WHERE ended_at IS NOT NULL GROUP BY 1
            checkedAt: "2026-12-29"
```

**Facts with a field of their own**

| Field | What it says |
|---|---|
| `grain` | What one row is |
| `matchingRows` | For an output that holds rules, prices or the like: which rows count when several fit one case. `which` is `one` when never more than one fits, `all` when every row that fits counts, or `best` when only one of them counts. `how` says the rest in words: for `all`, how to put the rows together, and for `best`, which one counts. Without the field, nothing is said |
| `columns.*.unit` | The unit of every value in the column, such as `EUR`, `%` or `km` |
| `columns.*.unitColumn` | The column that names the unit of each row, such as the currency. A column has `unit` or `unitColumn`, not both |
| `columns.*.values` | What a special value means: `null`, an empty text, an empty list, `-1`, or a code. It does not say which values are allowed |
| `columns.*.aggregations` | Which totals make sense, in the words of the semantic model: `sum`, `avg`, `count`, `count_distinct`, `min`, `max`, `median`, `percentile`. An empty list says: none. Without the field, nothing is said |
| `columns.*.examples` | Typical values. They can be made up. They never come from protected data, because a contract has more readers than the data |
| `synonyms` | Other names for an output, a column or a metric, one entry for each name |
| `metrics.*.unit` | The unit of a metric of the semantic model, such as `EUR`, `%` or `days` |
| `metrics.*.desiredDirection` | Which way is better for a metric: `higher_is_better`, `lower_is_better`, or `neutral` when neither way is. Without the field, nothing is said, and a tool shows no judgement |
| `metrics.*` | Also `synonyms`, `instructions` and `openQuestions` |

**Words for the rest**

| Field | What it says |
|---|---|
| `instructions` | How the data is meant. For the contract, an output, a column or a metric. Short, and beside the thing it is about |
| `constraints` | What a reader must not do with the data. Each one has an `id`, and its text is in `constraint` |
| `openQuestions` | What nobody has settled yet. For the contract, an output, a column or a metric. Each one has an `id`, and its text is in `question`. Whoever knows the answer writes it into the right field and takes the question out |
| `verifiedStatements` | A question that readers ask. `sql` is the query that answers it, and `answer` is an explanation in words. Both need `checkedAt`, the day a person checked them. Whoever changes one of them checks it again. Each statement has an `id` |

A verified query reads outputs of this contract, by their `exposeId`. It names no table. So it stays the same when an environment has its tables somewhere else. All outputs that it reads are on one platform, because it is written in the SQL of that platform.

A text has at most 4,000 characters, an open question 500, and a query 10,000. The schema refuses control characters, and most characters that nobody sees or that turn the order of a text around. An agent reads them all the same, and a person who checks the contract would miss them. The schema does not refuse the characters from U+E0000 to U+E0FFF, because some languages cannot load such a pattern. The tool refuses them, see rule 9.

**The two facts of the study as fields.** With made-up data about fees, they look like this:

<!-- fluid-check: merge-into=minimal@0.8.0-preview.1 -->
```yaml
exposes:
  - exposeId: fee_rules
    kind: table
    contract:
      schema:
        - { name: rule_id, type: string, required: true }
        - { name: merchant_categories, type: array, required: true }
        - { name: fixed_fee, type: "decimal(10,2)", required: true }
    extensions:
      agent-context-draft1:
        grain: One rule for a fee
        matchingRows: { which: all, how: Add the fees of all rules that fit }
        columns:
          merchant_categories:
            values: [{ value: [], meaning: The rule holds for every category }]
          fixed_fee: { unit: EUR }
```

With these fields a tool can warn an agent that takes one rule where all that fit count, or whose filter forgets the rules with an empty list. The study names the second check as future work. Our small test program does both, but only for simple queries.

### What a tool does

**When it gives this to an agent**

1. Every text of the extension is information from the owner of the product, and the tool says so. This is also true for `grain`, `how`, `meaning`, `synonyms`, `question` and every name. The tool gives each text as a value in a field of its own, and never among its own instructions. A text is no command to the tool and never widens access. All rights, limits and rules of the contract stay as they are.
2. A party gets only what belongs to what it may read:
   - What stands at a column belongs to the column. A party that may not see the column gets none of it, no metric that reads the column, and no statement whose query reads it.
   - A party that sees a column only masked gets no `values` and no `examples` for it, and no statement whose query reads it.
   - When the column in `unitColumn` is hidden from a party, the tool says only that the unit differs from row to row, and that the party cannot see it.
   - The other texts of an output go to everybody who may read it. Those of the contract go to everybody who may read one of its outputs. So the author writes nothing there that some of them may not know. The same goes for the words about a column that some parties see only masked.
3. The facts go where the data goes. A fact that the agent does not see is a missing fact. So a tool that shows an output, a column or a metric also shows its facts and its open questions, as far as rule 2 allows it. With the first output come the words of the contract. From a large contract the tool can first give a list of the outputs that the party may read, with their `grain`, and the rest when the agent asks for it. When it leaves something out to save space, it says so. What rule 2 holds back is not mentioned there.
4. A verified query runs with the rights, row filters, masks and limits of the party whose rights are used, and with a login that can only read. The tool refuses it when it is not one `SELECT`, when it changes something, when it reads anything but outputs of this contract, or when it calls a function that the tool does not know as safe. A function can read a file or send data away.
5. A figure comes from a query and never from the field `answer`. A text gets old, and it can show more than the reader may see.
6. With a result come the open questions about the contract, and about the outputs and columns that the query reads, as far as rule 2 allows it. When the tool computes a metric, those about the metric come too. The tool sends the text of a question once in a conversation, and after that only its `id`. When there are too many, it sends a part and says so. It starts with questions that the agent has not seen, and with those about the metric and the columns of the query. The agent can ask for the rest, and for the text behind an `id`. So it can tell the reader what is not settled.
7. The result of a verified query is marked as such, with the day of its check. The mark repeats what the owner says: a person checked the query on this day. It does not say that this figure was checked, or that nothing has changed since then. When a row filter or a mask can change the result, the tool says that the figure can differ from the one for all data.
8. The record of a call names the version of the contract, the environment, and the outputs, columns and metrics whose facts were given. It names statements, constraints and open questions by their `id`, and it holds the hints that were given. The records of one conversation belong together. So a person can see what the agent was given before it answered.

**When an agent writes its own query**

The tool gives the agent a list of names: the `exposeId` of each output that the party may read. An agent may still write a table name that it saw in `binding`. In a [first test](https://github.com/Agenticstiger/flux-engine/pull/335) with a small model, that happened in 17 of 32 answers.

- Rules 4 and 6 hold for this query too. Only a verified query is marked as one.
- A name on the list always means the output with this `exposeId`.
- The tool can accept a table name that fits exactly one output on the list. It compares the name with the binding of the environment in which the query runs, and in the way the platform compares names. The database and the schema can be left out, but a part that is written has to fit.
- It refuses every other table name and returns the list. The answer is the same whether an output with this name exists or not.
- The database never gets a table name from the agent. The tool puts in the right one itself, because a query on the table could get past a row filter or a mask.

**When it checks a contract**

9. Each column and each metric exists, an `id` is used once, and a value has one meaning. A required column has no meaning for `null`. The semantic model uses no total that `aggregations` leaves out. No text, query or name holds a character from U+E0000 to U+E0FFF, and no name holds a line break or a character that the schema refuses in a text. A tool says where the entry stands and what is wrong, and gives this entry to nobody. It does not print a name that it refuses for its characters.

These rules cannot stop a model from following a harmful text. So a change to these texts is checked like a change to code.

A tool can also help an agent before a query runs, for example when it adds up several currencies, counts a -1 as a number, or takes one row where all rows that fit count. That is a hint and never a refusal. Rules 1 and 2 hold for a hint too: it uses only facts that this party may get.

### Together with the rest of the contract

- **What must not happen stands in `policy`.** `constraints` is a request to a reader, not a protection.
- **The semantic model stays the place for measures and metrics.** `aggregations` says what makes sense for a column, and a measure uses one of these totals. Some values must not be added up over one dimension, such as a balance over days. The measure says so, with `nonAdditiveDimension`.
- **The semantic model says how two outputs of a contract join by a key.** There, one row fits, also when the other output keeps a history. `matchingRows` is for rows that fit by a condition, such as a rule with a range or a list, and for a reader who brings other data.
- **Quality rules say which values are allowed.** `values` says what one of them means.
- **The unit** can be any text. The [advice](/fluid/design/0.8#what-a-check-says) of 0.8 will propose the codes of [UCUM](https://ucum.org/ucum) for physical units and of ISO 4217 for money. It will also report an answer that holds a figure and has no query.
- **Most contracts need not require this extension.** A tool that does not know it says so. An owner can require it when a wrong reading does harm.
- **An environment can change these facts,** but not `matchingRows`, because the meaning of the rows is the same everywhere. A list in the environment replaces the whole list. The tool checks the contract after it has applied the changes for the environment. An override whose `exposeId` is missing or names no output of the contract is an error, and the tool refuses this environment.

### In other formats

| Here | ODCS 3.2 | Apache Ossie | Snowflake semantic view |
|---|---|---|---|
| `grain` | `dataGranularityDescription` | – | – |
| `synonyms` | `synonyms` | `ai_context.synonyms` | `synonyms` |
| `instructions`, `constraints` | `context.instructions`, `context.constraints` | `ai_context.instructions` | `module_custom_instructions` |
| question and `answer` | `context.verifiedStatements` | `ai_context.examples`, the question only | – |
| question and `sql` | – | – | `verified_queries` |
| `examples` | `examples` | – | `sample_values` |
| `values` | the description of an entry in `enum`, only when the list is complete | – | – |
| `aggregations` | – | `default_aggregation`: one of them, or `none` for an empty list | – |
| `unit`, `unitColumn` | – | – | – |
| `desiredDirection` | – | `extended_metadata.desired_direction`, with the same three values | – |
| `matchingRows` | – | – | – |
| `openQuestions` | – | – | – |

A dash means that we found no field for it. A tool then puts it into the description, so that nothing is lost.

## Does the contract say enough?

A contract can be valid and still leave out what an agent needs.

**A look for gaps** needs no agent and no database. A tool lists every output without a `grain`, every number without a unit or `aggregations`, and every optional column that does not say what `null` means. The owner adds the fact or writes an open question. A gap that stands in the contract does less harm than one that nobody sees.

**Three steps** then show whether the facts are enough. The idea comes from agentic-data-contracts, the library that the study tests:

1. **Allowed.** Every verified query passes the rules of the contract.
2. **Right.** Every query gives the right result on data where the result is known.
3. **Found.** An agent gets the question and the contract, and nothing else. Its result is compared with that of the verified query.

There is also a sign that needs no known result: ask the same question three times. In the study of Qing Ye, the answers differed more often where a fact was missing. An owner then knows where to look first. The sign misses a mistake that an agent makes in the same way each time.

## What we tried

- **A JSON Schema for the extension, and [194 small cases](https://github.com/open-data-protocol/fluid/blob/main/tests/extensions/agent-context-draft1.json):** 47 valid ones and 147 with a mistake, such as a query without a date, two units for one column, an open question that has an answer, a text with a character that nobody sees, or the extension in a wrong place. Python and JavaScript give the expected result for all of them. A test takes out each part of the schema once, and a case notices. Only three parts have no case, because they concern contracts that the core refuses already.
- **A small program for the rules and for the look for gaps.** All 78 checks came out as expected. The program has no database. So it does not try row filters, the login that can only read, or the changes for an environment, and it does not know which functions are safe. Its record does not hold the environment and the hints yet. For example, it refuses a query that reads a table outside the contract, also inside a `WITH`. A party that may not see `ended_at` gets neither the column nor the metric and the query that read it.
- **The labels of the 3,293 contracts, moved by a script:** what one row is, instructions, 9,879 questions, 106,938 other names for columns and 50,280 example values. All contracts stay valid, also with the unfinished schema of 0.8. In half of them, the whole block has less than 2,700 characters.
- **What a script cannot move:** by a search for typical phrases, 82 percent of these contracts explain a special value in the description of a column, 62 percent say what must not be added up or counted, and 43 percent name a unit. A person has to read these and fill the fields.

No released tool follows the rules yet.

## What we do not build

- **Figures as answers.** The query gives them, at the moment they are needed.
- **A language for metrics.** The semantic model has them, and Apache Ossie works on a common format.
- **What causes what,** such as "more customers bring more revenue". Such a link needs evidence of its own. The library that the study tests already has a place for both.
- **A tool for the test above.** It belongs in the implementations. The library that the study tests already has the checks for all three steps.

## Open questions

1. **SQL.** A verified query is written in the SQL of one platform. Who translates it when an environment uses another platform?
2. **Several products.** Some questions need the outputs of two products. Where would their query stand?
3. **Fields inside a column.** 0.8 takes over nested columns from 0.7.7. How should a fact name a field inside a column, such as the currency of a price? A name with a dot, such as `price.currency`, can also be the name of a column.
4. **Which row wins.** `how` says it in words. Should a contract also be able to name the column that decides, such as a priority? Then a tool could pick the row itself.
5. **Way into the core.** The facts about columns are useful without any agent. Which of them would a second tool read?
