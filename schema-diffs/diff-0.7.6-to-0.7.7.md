# Schema Changes: 0.7.6 → 0.7.7

**Total changes:** 149
- ✅ Added: 102
- ❌ Removed: 7
- 📝 Modified: 40

---

## ✅ Added Properties

### `$defs.acquisitionDeployment.properties.auth.properties.secretRef.$ref`
```json
"#/$defs/secretRef"
```

### `$defs.acquisitionDeployment.properties.auth.properties.token`
```json
{
  type: "string"
  writeOnly: true
  description: "Write-only: a contract may not hold this value. Name the secret with secretRef instead."
}
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.schema_registry.properties.auth.properties.secretRef.$ref`
```json
"#/$defs/secretRef"
```

### `$defs.acquisitionSink.properties.changes`
```json
{
  type: "string"
  enum: ["append", "apply"]
  description: "NEW in v0.7.7: what a change-data-capture build's Iceberg sink does with each change event. append: ..."
}
```

### `$defs.acquisitionSource.properties.connection.properties.password`
```json
{
  type: "string"
  writeOnly: true
  description: "Write-only: a contract may not hold this value. Name the secret with secretRef instead."
}
```

### `$defs.acquisitionSource.properties.connection.properties.secretRef.$ref`
```json
"#/$defs/secretRef"
```

### `$defs.airflowOrchestration.properties.dagId.description`
```json
"The Airflow DAG id, exactly as Airflow spells it. The ASCII part of Airflow's rule: letters (either ..."
```

### `$defs.airflowOrchestration.properties.dagId.minLength`
```json
1
```

### `$defs.airflowOrchestration.properties.poolPerOutputTable`
```json
{
  type: "boolean"
  default: false
  description: "NEW in v0.7.7: When true, the generated DAG puts each task that writes an output table in a one-slot..."
}
```

### `$defs.airflowOrchestration.properties.taskRunner`
```json
{
  type: "object"
  description: "NEW in v0.7.7: Where this build's scheduled `fluid apply` task runs when `fluid generate schedule` (..."
  additionalProperties: false
  properties: {
    kind: {
      type: "string"
      enum: ["bash", "container", "kubernetes"]
      default: "bash"
    }
    image: {
      type: "string"
      maxLength: 255
      pattern: "^(?:[a-z0-9]+(?:[._-][a-z0-9]+)*(?::[0-9]{1,5})?/)?[a-z0-9]+(?:[._-][a-z0-9]+)*(?:/[a-z0-9]+(?:[._-]..."
      description: "The image, by digest: name@sha256:<64 lowercase hex>. The operator's allowlist matches the registry ..."
    }
    release: {
      type: "string"
      maxLength: 512
      pattern: "^/[A-Za-z0-9_][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_][A-Za-z0-9_.-]*)*/?(?![\\s\\S])"
      description: "NEW in v0.7.7: The sealed release folder inside the image, an absolute path whose segments hold only..."
    }
  }
  if: {
    anyOf: [{"required": ["image"]}, {"required": ["release"]}]
  }
  ... (1 more)
}
```

### `$defs.airflowTask.properties.taskId.description`
```json
"The Airflow task id, exactly as Airflow spells it. The ASCII part of Airflow's rule: letters (either..."
```

### `$defs.airflowTask.properties.taskId.minLength`
```json
1
```

### `$defs.alertRoute`
```json
{
  type: "object"
  additionalProperties: false
  required: ["name", "kind"]
  description: "NEW in v0.7.7: One alert route. A route carries no secret: connection names the scheduler connection..."
  properties: {
    name: {
      type: "string"
      pattern: "^[A-Za-z_][A-Za-z0-9_-]{0,63}$"
    }
    kind: {
      type: "string"
      pattern: "^[a-z][a-z0-9_-]{0,63}$"
      description: "email (SmtpNotifier), slack (SlackWebhookNotifier), webhook (HttpNotifier, see format), pagerduty (P..."
    }
    events: {
      type: "array"
      minItems: 1
      uniqueItems: true
      items: {
        enum: [...4 items...]
      }
      default: ["failure"]
      ... (1 more)
    }
    connection: {
      type: "string"
      pattern: "^[A-Za-z0-9_][A-Za-z0-9_.-]{0,249}$"
      description: "The Airflow connection id that holds the address, URL or key: the scheduler's secrets backend serves..."
    }
    to: {
      type: "array"
      minItems: 1
      maxItems: 50
      items: {
        type: "string"
        pattern: "^[A-Za-z0-9._+-]{1,64}@[A-Za-z0-9-]{1,63}(\\.[A-Za-z0-9-]{1,63})+$"
      }
      description: "email only: the addresses to send to."
    }
    ... (4 more)
  }
}
```

### `$defs.alerts`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: The alert routes of the product's DAGs. The Airflow DAG renderers put each route's no..."
  properties: {
    sla: {
      type: "string"
      pattern: "^P(?=\\d|T\\d)(\\d{1,7}W)?(\\d{1,7}D)?(T(?=\\d)(\\d{1,7}H)?(\\d{1,7}M)?(\\d{1,7}S)?)?$"
      description: "How long a run may take before its sla_miss routes alert, as an ISO-8601 duration in weeks, days, ho..."
    }
    defaults: {
      type: "boolean"
      default: true
      description: "Whether the product takes the default routes of the organisation's installed packs (the fluid_build...."
    }
    routes: {
      type: "array"
      maxItems: 20
      items: {
        $ref: "#/$defs/alertRoute"
      }
    }
  }
}
```

### `$defs.binding.properties.properties.properties`
```json
{
  registry: {
    $ref: "#/$defs/schemaRegistry"
    description: "NEW in v0.7.7: The registry a produced topic's subject is registered in, on a Kafka binding (platfor..."
  }
}
```

### `$defs.column.properties.element`
```json
{
  $ref: "#/$defs/nestedType"
}
```

### `$defs.column.properties.fields`
```json
{
  type: "array"
  minItems: 1
  items: {
    $ref: "#/$defs/column"
  }
  description: "Typed child columns of a struct/row/record."
}
```

### `$defs.column.properties.identifierFormat`
```json
{
  type: "array"
  minItems: 1
  description: "NEW in v0.7.7: The identifier formats of this string column (RFC-data-rules.md section 3), a list of..."
  items: {
    type: "object"
    additionalProperties: false
    required: ["mask"]
    properties: {
      prefixes: {
        type: "array"
        minItems: 1
        uniqueItems: true
        items: {
          type: "string"
          pattern: "^[ -~]*$"
        }
        description: "Literal prefixes, printable ASCII. One empty prefix when left out."
      }
      mask: {
        type: "string"
        minLength: 1
        maxLength: 64
        description: "COBOL PICTURE style: 9 is a digit, A an upper-case ASCII letter, X an upper-case ASCII letter or a d..."
      }
    }
  }
  examples: [[{"prefixes": ["MSC", "TWR"], "mask": "99999"}, {"prefixes": ["LEGACY-"], "mask": "A9-99AA"}]]
}
```

### `$defs.column.properties.key`
```json
{
  $ref: "#/$defs/nestedType"
}
```

### `$defs.column.properties.placeholders`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: Placeholder values of this string column: stand-ins for a real value that is not know..."
  properties: {
    values: {
      type: "array"
      minItems: 1
      uniqueItems: true
      items: {
        type: "string"
        minLength: 1
      }
      description: "Whole values that are placeholders."
    }
    prefixes: {
      type: "array"
      minItems: 1
      uniqueItems: true
      items: {
        type: "string"
        minLength: 1
      }
      description: "A value that starts with one of these is a placeholder."
    }
    mustBe: {
      $ref: "#/$defs/violationBound"
      description: "Exactly this many placeholder rows."
    }
    mustBeLessThan: {
      $ref: "#/$defs/violationBound"
      description: "Fewer placeholder rows than this."
    }
    mustBeLessOrEqualTo: {
      $ref: "#/$defs/violationBound"
      description: "At most this many placeholder rows."
    }
    ... (4 more)
  }
  examples: [{"values": ["XXXXX"], "prefixes": ["TBD_"], "mustBeLessOrEqualTo": 1, "unit": "percent"}]
}
```

### `$defs.column.properties.protobuf`
```json
{
  type: "object"
  additionalProperties: false
  required: ["field"]
  properties: {
    field: {
      type: "integer"
      minimum: 1
      maximum: 536870911
      not: {
        minimum: 19000
        maximum: 19999
      }
      description: "The column's field number in the .proto forge generates when the topic's value is Protobuf (binding...."
    }
  }
  description: "NEW in v0.7.7: How this column is written when the topic's value is Protobuf (binding.serialization...."
}
```

### `$defs.column.properties.sharedAttribute`
```json
{
  type: "string"
  pattern: "^[A-Za-z][A-Za-z0-9_.]*$"
  description: "NEW in v0.7.7: The attribute this column carries with every other column of the contract that names ..."
}
```

### `$defs.column.properties.value`
```json
{
  $ref: "#/$defs/nestedType"
}
```

### `$defs.columnValue`
```json
{
  type: "object"
  additionalProperties: false
  required: ["column", "value"]
  description: "NEW in v0.7.7: A column of the expose and a literal of its type."
  properties: {
    column: {
      type: "string"
      minLength: 1
    }
    value: {
      type: ["string", "number", "boolean"]
    }
  }
}
```

### `$defs.consumerRef.properties.audience`
```json
{
  type: "string"
  enum: ["internal", "external"]
  description: "NEW in v0.7.7: Who the consumer is relative to the organisation that owns the data. An external cons..."
}
```

### `$defs.consumerRef.properties.clearance`
```json
{
  type: "string"
  enum: [...4 items...]
  description: "NEW in v0.7.7: The highest classification the consumer is cleared to read (lower case, as metadata.c..."
}
```

### `$defs.dqGroup`
```json
{
  type: "object"
  additionalProperties: false
  required: ["by", "summaries"]
  description: "NEW in v0.7.7: The groups a condition reads (RFC-data-rules.md section 1.7). The member rows of a gr..."
  properties: {
    by: {
      type: "array"
      minItems: 1
      maxItems: 6
      uniqueItems: true
      items: {
        type: "string"
        minLength: 1
      }
      ... (1 more)
    }
    orderBy: {
      type: "array"
      minItems: 0
      maxItems: 6
      uniqueItems: true
      items: {
        type: "string"
        minLength: 1
      }
      ... (1 more)
    }
    summaries: {
      type: "object"
      minProperties: 1
      maxProperties: 8
      propertyNames: {
        pattern: "^[A-Za-z][A-Za-z0-9_]{0,62}$"
      }
      additionalProperties: {
        $ref: "#/$defs/dqSummary"
      }
      ... (1 more)
    }
  }
}
```

### `$defs.dqRule.allOf`
```json
[{"if": {"required": ["type"], "properties": {"type": {"const": "condition"}}}, "then": {"required": ["check"], "properties": {"id": {"pattern": "^[A-Za-z][A-Za-z0-9_]*$", "maxLength": 128, "description": "A condition id is a letter, then at most 127 letters, digits and underscores: reports, dbt tests and ODCS rules are keyed by it."}, "threshold": {"minimum": 0, "maximum": 1}, "operator": {"enum": [">=", ">", "<=", "<", "=="]}}, "allOf": [{"not": {"required": ["selector"]}, "description": "A condition names its columns in check, when and group, so selector is not allowed on it."}, {"not": {"required": ["window"]}, "description": "A condition has no time window, so window is not allowed on it."}]}, "else": {"allOf": [{"not": {"required": ["check"]}, "description": "check is a field of type condition only."}, {"not": {"required": ["when"]}, "description": "when is a field of type condition only."}, {"not": {"required": ["group"]}, "description": "group is a field of type condition only."}]}}]
```

### `$defs.dqRule.examples`
```json
[{"id": "bookings_do_not_overlap", "type": "condition", "severity": "error", "group": {"by": ["room_id"], "orderBy": ["booked_from", "booked_to"], "summaries": {"earlier_end": {"function": "max", "column": "booked_to", "rows": "before"}}}, "check": "earlier_end IS NULL OR booked_from >= earlier_end"}, {"id": "at_most_one_current_approved_version", "type": "condition", "severity": "error", "group": {"by": ["doc_key"], "summaries": {"approved_current": {"function": "count", "filter": "status = 'APPROVED' AND is_current"}}}, "when": "status = 'APPROVED' AND is_current", "check": "approved_current <= 1"}, {"id": "refund_within_booking", "type": "condition", "severity": "warn", "check": "refunded_minutes <= booked_minutes AND (refund_class <> 'NONE' OR refunded_minutes = 0)", "threshold": 0.995}]
```

### `$defs.dqRule.properties.check`
```json
{
  $ref: "#/$defs/fluidSqlText"
  description: "NEW in v0.7.7: Only on type condition, and required there. A FLUID SQL/1 predicate over the row (and..."
}
```

### `$defs.dqRule.properties.group`
```json
{
  $ref: "#/$defs/dqGroup"
}
```

### `$defs.dqRule.properties.threshold.description`
```json
"The bound the rule measures against. For a condition: the share of covered rows that satisfy check, ..."
```

### `$defs.dqRule.properties.type.description`
```json
"The kind of rule. NEW in v0.7.7: condition, a FLUID SQL/1 predicate (check) that each covered row, o..."
```

### `$defs.dqRule.properties.when`
```json
{
  $ref: "#/$defs/fluidSqlText"
  description: "NEW in v0.7.7: Only on type condition. A FLUID SQL/1 predicate over the row (no summary name): the r..."
}
```

### `$defs.dqSummary`
```json
{
  type: "object"
  additionalProperties: false
  required: ["function"]
  description: "NEW in v0.7.7: One value over the rows of a group: SQL's aggregate, with SQL's null rules, over the ..."
  properties: {
    function: {
      type: "string"
      enum: [...4 items...]
    }
    column: {
      type: "string"
      minLength: 1
      description: "NEW in v0.7.7: The column summarized: none for count, a number of bounded scale for sum, a number, s..."
    }
    filter: {
      $ref: "#/$defs/fluidSqlText"
      description: "NEW in v0.7.7: A FLUID SQL/1 predicate over the group row (no summary name): only rows for which it ..."
    }
    rows: {
      type: "string"
      enum: ["all", "before"]
      default: "all"
      description: "NEW in v0.7.7: all reads the whole group, the row itself included. before reads the rows that sort e..."
    }
  }
}
```

### `$defs.embeddedLogicPattern.allOf`
```json
[{"if": {"required": ["package"]}, "then": {"required": ["parameters"], "properties": {"language": {"const": "pyspark"}, "parameters": {"required": ["spark"], "properties": {"spark": {"properties": {"mode": {"const": "batch"}}}}}}, "not": {"anyOf": [{"required": ["sql"]}, {"required": ["mapping"]}, {"required": ["stream"]}]}, "description": "a package runs PySpark in a batch Spark build (parameters.spark), in place of sql, mapping and stream"}}]
```

### `$defs.embeddedLogicPattern.dependentRequired`
```json
{
  mapping: ["stream"]
}
```

### `$defs.embeddedLogicPattern.if`
```json
{
  not: {
    anyOf: [{"required": ["stream", "parameters"], "properties": {"parameters": {"required": ["flink"], "properties": {"flink": {"required": ["management"]}}}}}, {"required": ["stream", "mapping", "parameters"], "properties": {"parameters": {"required": ["spark"]}}}, {"required": ["package", "parameters"], "properties": {"parameters": {"required": ["spark"]}}}]
  }
}
```

### `$defs.embeddedLogicPattern.properties.mapping`
```json
{
  $ref: "#/$defs/recordMapping"
  description: "NEW in v0.7.7: How the stream's records become the output's rows. Requires stream, and replaces sql."
}
```

### `$defs.embeddedLogicPattern.properties.package`
```json
{
  $ref: "#/$defs/sparkPackage"
  description: "NEW in v0.7.7: A prebuilt PySpark package a batch Spark build runs by its sha256 digest, in place of..."
}
```

### `$defs.embeddedLogicPattern.properties.parameters.properties`
```json
{
  spark: {
    $ref: "#/$defs/sparkParameters"
    description: "NEW in v0.7.7: Where and how a Spark build runs."
  }
}
```

### `$defs.embeddedLogicPattern.properties.stream`
```json
{
  $ref: "#/$defs/streamSource"
  description: "NEW in v0.7.7: The stream the build reads. On a managed Flink build (parameters.flink.management) sq..."
}
```

### `$defs.embeddedLogicPattern.then`
```json
{
  required: ["sql"]
}
```

### `$defs.expose.allOf`
```json
[{"if": {"properties": {"kind": {"const": "data_profile"}}, "required": ["kind"]}, "then": {"required": ["profile", "version"]}, "else": {"required": ["contract"]}}]
```

### `$defs.expose.properties.iceberg.properties.maintenance`
```json
{
  $ref: "#/$defs/icebergMaintenance"
  description: "NEW in v0.7.7: The table's maintenance: compaction, manifests, snapshot expiry, orphan files and a p..."
}
```

### `$defs.expose.properties.producer`
```json
{
  type: "object"
  description: "Says that records are written into this expose by something outside forge-cli, such as a source syst..."
  required: ["kind"]
  additionalProperties: false
  properties: {
    kind: {
      type: "string"
      enum: ["external"]
      description: "external: a producer outside forge-cli writes the records."
    }
    system: {
      type: "string"
      minLength: 1
      description: "The producing system, for readers and catalog exports (for example a connector or application name)."
    }
    description: {
      type: "string"
      description: "How the records are produced, in a sentence."
    }
  }
}
```

### `$defs.expose.properties.profile`
```json
{
  $ref: "#/$defs/exposeProfile"
  description: "NEW in v0.7.7: what a kind data_profile expose publishes about another expose of this contract: aggr..."
}
```

### `$defs.exposeContract.properties.invariants`
```json
{
  type: "array"
  description: "NEW in v0.7.7: Rules about valid data (RFC-data-rules.md): checks, derived columns, summaries over c..."
  items: {
    $ref: "#/$defs/invariant"
  }
}
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.items.oneOf`
```json
[{"required": ["columns"]}, {"required": ["tag"]}]
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.items.properties.tag`
```json
{
  type: "string"
  pattern: "^[a-z0-9][a-z0-9-]*[a-z0-9]$|^[a-z0-9]$"
  description: "Selects the columns instead of listing them: every column of this expose's schema whose tags hold th..."
}
```

### `$defs.exposePolicy.properties.privacy.allOf`
```json
[{"if": {"required": ["perturbation"]}, "then": {"required": ["sensitiveSums"], "properties": {"sensitiveSums": {"const": "perturb"}}}}, {"if": {"required": ["sensitiveSums"], "properties": {"sensitiveSums": {"const": "perturb"}}}, "then": {"required": ["perturbation"]}}]
```

### `$defs.exposePolicy.properties.privacy.properties.contributorKey`
```json
{
  type: "array"
  minItems: 1
  maxItems: 8
  uniqueItems: true
  description: "Columns of this expose that name the party a record belongs to. A scale rule draws one factor per co..."
  ... (1 more)
}
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.family`
```json
{
  type: "string"
  pattern: "^[A-Za-z][A-Za-z0-9_]{0,62}$"
  description: "scale, shift and permute only. A name that gives the columns carrying it one parameter, where no rul..."
}
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.maxDays`
```json
{
  type: "integer"
  minimum: 60
  maximum: 3650
  default: 60
  description: "shift only. The most days a date moves. The band may widen and never narrow: this is at least 60, an..."
}
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.maxPercent`
```json
{
  type: "number"
  minimum: 15
  exclusiveMaximum: 100
  default: 15
  description: "scale only. The most a value moves, in percent. The band may widen and never narrow: this is at leas..."
}
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.minDays`
```json
{
  type: "integer"
  minimum: 3
  maximum: 3649
  default: 3
  description: "shift only. The fewest days a date moves. The band may widen and never narrow: this is at least 3, m..."
}
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.minPercent`
```json
{
  type: "number"
  minimum: 5
  maximum: 99
  default: 5
  description: "scale only. The least a value moves, in percent. The band may widen and never narrow: this is at lea..."
}
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.secretEnv`
```json
{
  type: "string"
  pattern: "^FLUID_DISTORTION_[A-Z0-9_]{1,100}$"
  default: "FLUID_DISTORTION_SECRET"
  description: "scale, shift and permute only. The environment variable holding the secret, at least 32 bytes. The n..."
}
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.secretKeyring`
```json
{
  type: "string"
  pattern: "^distortion\\.[A-Za-z0-9_.:-]{1,117}$"
  description: "scale, shift and permute only. The name of an entry of the fluid-cli OS keyring service that holds t..."
}
```

### `$defs.exposePolicy.properties.privacy.properties.perturbation`
```json
{
  type: "object"
  additionalProperties: false
  description: "Only with sensitiveSums: perturb. The grouping of a cell perturbation, its noise and the secret that..."
  required: ["groupBy"]
  properties: {
    groupBy: {
      type: "array"
      minItems: 1
      maxItems: 8
      uniqueItems: true
      items: {
        type: "string"
        minLength: 1
      }
      ... (1 more)
    }
    basePercent: {
      type: "number"
      minimum: 10
      maximum: 100
      default: 10
      description: "The share of the largest contributor every cell moves by at most, in percent. It may widen and never..."
    }
    secretEnv: {
      type: "string"
      pattern: "^FLUID_DISTORTION_[A-Z0-9_]{1,100}$"
      default: "FLUID_DISTORTION_SECRET"
      description: "The environment variable holding the secret, at least 32 bytes. The name must start with FLUID_DISTO..."
    }
    secretKeyring: {
      type: "string"
      pattern: "^distortion\\.[A-Za-z0-9_.:-]{1,117}$"
      description: "The name of an entry of the fluid-cli OS keyring service that holds the secret. The name must start ..."
    }
  }
  ... (1 more)
}
```

### `$defs.exposePolicy.properties.privacy.properties.sensitiveSums`
```json
{
  type: "string"
  enum: ["suppress", "perturb"]
  default: "suppress"
  description: "How a sum of a sensitive number column (one declared confidential or restricted, or in a table class..."
}
```

### `$defs.exposeProfile`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: the declaration of a data profile output port. It names the profiled expose, the colu..."
  required: [...5 items...]
  properties: {
    source: {
      $ref: "#/$defs/identifier"
      description: "The exposeId of the profiled expose, in this contract. It has a contract.schema and is not itself a ..."
    }
    entity: {
      type: "string"
      minLength: 1
      description: "The source column that identifies the person or thing a row is about: the privacy unit. Never publis..."
    }
    window: {
      $ref: "#/$defs/exposeProfileWindow"
    }
    columns: {
      type: "array"
      minItems: 1
      items: {
        $ref: "#/$defs/exposeProfileColumn"
      }
      description: "The profiled columns of the source, each once."
    }
    families: {
      type: "array"
      minItems: 1
      uniqueItems: true
      items: {
        type: "string"
        enum: [...6 items...]
      }
      description: "What a state carries. histogram and distinct: every column; moments and quantiles: every range colum..."
    }
    ... (6 more)
  }
}
```

### `$defs.exposeProfileColumn`
```json
{
  type: "object"
  additionalProperties: false
  required: ["name", "domain"]
  description: "A profiled column. range: a numeric column bucketed on edges; a value outside the first and last edg..."
  properties: {
    name: {
      type: "string"
      minLength: 1
    }
    domain: {
      type: "string"
      enum: ["range", "category"]
    }
    edges: {
      type: "array"
      minItems: 2
      items: {
        type: "string"
        pattern: "^-?(0|[1-9][0-9]*)(\\.[0-9]+)?$"
      }
      description: "Strictly increasing bucket edges, as decimal strings, each a multiple of resolution. Buckets are hal..."
    }
    resolution: {
      type: "string"
      pattern: "^(0|[1-9][0-9]*)(\\.[0-9]+)?$"
      description: "The step, above 0, values are rounded to for sums, as a decimal string. Required with the moments fa..."
    }
  }
  ... (1 more)
}
```

### `$defs.exposeProfileDisclosure`
```json
{
  type: "object"
  additionalProperties: false
  required: ["minCellSize"]
  description: "What a state may not reveal. Every count from 1 to minCellSize - 1 is suppressed, with everything co..."
  properties: {
    minCellSize: {
      type: "integer"
      minimum: 5
      description: "The smallest count, of distinct entities when entity is set and of rows otherwise, that a state publ..."
    }
    maxDominance: {
      type: "number"
      exclusiveMinimum: 0
      exclusiveMaximum: 1
      default: 0.8
      description: "The largest share of a sum that its two largest contributions may make up."
    }
    differencing: {
      type: "string"
      const: "accepted"
      description: "Accepts that states which count the same rows again can be subtracted, for a snapshot window or a re..."
    }
    noise: {
      type: "object"
      additionalProperties: false
      required: ["mechanism", "epsilon", "budget"]
      description: "Calibrated noise added before suppression, with the edges as clipping bounds."
      properties: {
        mechanism: {
          type: "string"
          enum: ["laplace", "gaussian"]
        }
        epsilon: {
          type: "string"
          pattern: "^(0|[1-9][0-9]*)(\\.[0-9]+)?$"
          description: "The privacy loss each state spends, above 0, as a decimal string."
        }
        delta: {
          type: "string"
          pattern: "^0\\.[0-9]*[1-9]$"
          description: "Required with gaussian, refused with laplace."
        }
        budget: {
          type: "object"
          additionalProperties: false
          required: ["epsilon", "period"]
          properties: {
            epsilon: {
              type: "string"
              pattern: "^(0|[1-9][0-9]*)(\\.[0-9]+)?$"
              description: "The privacy loss all states of one period may spend together, at least the per-state epsilon."
            }
            period: {
              $ref: "#/$defs/isoDuration"
            }
          }
        }
        maxRowsPerEntity: {
          type: "integer"
          minimum: 1
          description: "Bounds each entity's contribution. Required when entity is set."
        }
      }
      ... (1 more)
    }
  }
}
```

### `$defs.exposeProfileWindow`
```json
{
  type: "object"
  additionalProperties: false
  required: ["mode"]
  description: "Which rows a state covers. tumbling: consecutive windows of length on column, each published once wh..."
  properties: {
    mode: {
      type: "string"
      enum: ["tumbling", "snapshot"]
    }
    column: {
      type: "string"
      minLength: 1
      description: "The source's time column the windows cut."
    }
    length: {
      $ref: "#/$defs/isoDuration"
      description: "The window length. A qos.freshnessSLO on the profile must be longer."
    }
  }
  ... (1 more)
}
```

### `$defs.fluidSqlText`
```json
{
  type: "string"
  minLength: 1
  description: "NEW in v0.7.7: A FLUID SQL/1 text (RFC-data-rules.md section 2): a closed SQL expression subset, wit..."
}
```

### `$defs.icebergMaintenance`
```json
{
  type: "object"
  additionalProperties: false
  not: {
    required: ["build", "runtime"]
  }
  description: "NEW in v0.7.7: What keeps the Iceberg table healthy, run on a schedule. backend spark (the default) ..."
  properties: {
    backend: {
      type: "string"
      enum: ["spark", "glue"]
      default: "spark"
      description: "spark: forge's Spark runner, on the writer build's runtime. glue: the Glue Data Catalog's table opti..."
    }
    schedule: {
      type: "string"
      minLength: 1
      description: "backend spark, required: the cron (or Airflow preset) the table's maintenance DAG runs on."
    }
    timezone: {
      type: "string"
      minLength: 1
      default: "UTC"
      description: "backend spark: the IANA zone the schedule is read in."
    }
    build: {
      type: "string"
      minLength: 1
      description: "backend spark: the id of the engine: spark build whose output this expose is, when more than one is;..."
    }
    runtime: {
      $ref: "#/$defs/sparkRuntime"
    }
    ... (7 more)
  }
}
```

### `$defs.icebergMaintenanceAction`
```json
{
  type: "object"
  additionalProperties: false
  required: ["name", "kind"]
  description: "NEW in v0.7.7: One maintenance action of a package's kind, such as a GDPR erasure. When fluid plan c..."
  properties: {
    name: {
      type: "string"
      pattern: "^[A-Za-z_][A-Za-z0-9_-]{0,63}$"
      description: "The action's name, unique on the table; its commits are stamped with it."
    }
    kind: {
      type: "string"
      pattern: "^[a-z][a-z0-9_-]{0,63}$"
      description: "The kind's name under the fluid_build.maintenance_actions entry points."
    }
    options: {
      type: "object"
      description: "JSON values the kind reads. No secret: a kind reads its own."
    }
  }
}
```

### `$defs.icebergMaintenanceCompaction`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: Rewrite small files into larger ones (Iceberg's rewrite_data_files with partial progr..."
  properties: {
    enabled: {
      type: "boolean"
      default: true
      description: "false declares the block and runs nothing."
    }
    strategy: {
      type: "string"
      enum: ["binpack", "sort", "z-order"]
      default: "binpack"
      description: "sort orders by the table's sort order; z-order is backend glue's."
    }
    targetFileSizeMb: {
      type: "integer"
      minimum: 1
      maximum: 1048576
      description: "backend spark: the size files are rewritten to; default iceberg.compaction.targetFileSizeMb, else th..."
    }
    minInputFiles: {
      type: "integer"
      minimum: 1
      maximum: 1000000
      description: "The fewest files a group must hold to be rewritten."
    }
    deleteFileThreshold: {
      type: "integer"
      minimum: 1
      maximum: 1000000
      description: "The delete files that make a data file worth rewriting."
    }
    ... (2 more)
  }
}
```

### `$defs.invariant`
```json
{
  type: "object"
  description: "NEW in v0.7.7: A rule about valid data (RFC-data-rules.md section 1). Exactly one form: check, a pre..."
  additionalProperties: false
  required: ["id"]
  properties: {
    id: {
      type: "string"
      pattern: "^[A-Za-z][A-Za-z0-9_]*$"
      description: "Unique within the contract, across every expose and kind, and against dq.rules[].id and contract.qua..."
    }
    description: {
      type: "string"
    }
    check: {
      $ref: "#/$defs/fluidSqlText"
      description: "A FLUID SQL/1 predicate over the row."
    }
    derive: {
      type: "string"
      minLength: 1
      description: "The column this invariant determines, with exactly one of expr and aggregate. Several derives of one..."
    }
    expr: {
      $ref: "#/$defs/fluidSqlText"
      description: "With derive: the column's value, a FLUID SQL/1 expression of the column's type whose static scale fi..."
    }
    ... (11 more)
  }
  ... (2 more)
}
```

### `$defs.invariantAggregate`
```json
{
  type: "object"
  description: "NEW in v0.7.7: A summary over child rows (RFC-data-rules.md section 1.2): SQL's aggregate, with SQL'..."
  additionalProperties: false
  required: ["function", "from", "via"]
  properties: {
    function: {
      type: "string"
      enum: [...4 items...]
    }
    column: {
      type: "string"
      minLength: 1
      description: "The child column summarized: none for count, a number of bounded scale for sum, any orderable type f..."
    }
    from: {
      $ref: "#/$defs/identifier"
      description: "The child expose, an exposeId of this contract."
    }
    via: {
      type: "string"
      minLength: 1
      description: "A relationship the child declares (its semantics.relationships[].name) whose to is this expose."
    }
    filter: {
      $ref: "#/$defs/fluidSqlText"
      description: "A FLUID SQL/1 predicate over the child row: only children for which it is TRUE count, as in SUM(x) F..."
    }
    ... (1 more)
  }
}
```

### `$defs.invariantDependency`
```json
{
  type: "object"
  description: "NEW in v0.7.7: A functional dependency (RFC-data-rules.md section 1.2): equal values in from mean eq..."
  additionalProperties: false
  required: ["from", "to"]
  properties: {
    from: {
      type: "array"
      minItems: 1
      uniqueItems: true
      items: {
        type: "string"
        minLength: 1
      }
    }
    to: {
      type: "array"
      minItems: 1
      uniqueItems: true
      items: {
        type: "string"
        minLength: 1
      }
    }
    bothWays: {
      type: "boolean"
      default: false
    }
  }
}
```

### `$defs.nestedType`
```json
{
  type: "object"
  additionalProperties: false
  required: ["type"]
  properties: {
    type: {
      $ref: "#/$defs/column/properties/type"
    }
    required: {
      type: "boolean"
    }
    fields: {
      type: "array"
      minItems: 1
      items: {
        $ref: "#/$defs/column"
      }
    }
    element: {
      $ref: "#/$defs/nestedType"
    }
    key: {
      $ref: "#/$defs/nestedType"
    }
    ... (1 more)
  }
}
```

### `$defs.packaging.properties.containers.properties.athenaWorkgroup`
```json
{
  $ref: "#/$defs/packagingContainerMode"
  description: "NEW in v0.7.7: Ownership of the Athena workgroup (aws_athena_workgroup) the product's queries and db..."
}
```

### `$defs.packaging.properties.containers.properties.emrApplication`
```json
{
  $ref: "#/$defs/packagingContainerMode"
  description: "NEW in v0.7.7: Ownership of the EMR Serverless application (aws_emrserverless_application) a Spark b..."
}
```

### `$defs.packaging.properties.containers.properties.kmsKey`
```json
{
  $ref: "#/$defs/packagingContainerMode"
  description: "NEW in v0.7.7: Ownership of the KMS key (aws_kms_key) that encrypts the product's data, checkpoints ..."
}
```

### `$defs.packaging.properties.containers.properties.lfTagVocabulary`
```json
{
  $ref: "#/$defs/packagingContainerMode"
  description: "NEW in v0.7.7: Ownership of the Lake Formation tag vocabulary (aws_lakeformation_lf_tag). Shared: th..."
}
```

### `$defs.packaging.properties.containers.properties.mwaaEnvironment`
```json
{
  const: "shared"
  description: "NEW in v0.7.7: The MWAA environment (aws_mwaa_environment) is the platform team's, so shared is the ..."
}
```

### `$defs.packaging.properties.containers.properties.schemaRegistry`
```json
{
  $ref: "#/$defs/packagingContainerMode"
  description: "NEW in v0.7.7: Ownership of the Glue schema registry (aws_glue_registry) that holds produced subject..."
}
```

### `$defs.privacyColumn`
```json
{
  type: "object"
  additionalProperties: false
  required: ["expose", "column"]
  properties: {
    expose: {
      $ref: "#/$defs/identifier"
      description: "The exposeId of the expose that holds the column."
    }
    column: {
      type: "string"
      minLength: 1
      description: "A column the expose's contract.schema declares."
    }
  }
}
```

### `$defs.privacyPolicy`
```json
{
  type: "object"
  additionalProperties: false
  minProperties: 1
  description: "NEW in v0.7.7: The owner's privacy rules for releases of this product's records. Each member tighten..."
  properties: {
    unit: {
      type: "object"
      additionalProperties: false
      required: ["expose"]
      description: "NEW in v0.7.7: The privacy unit, the entity whose presence a release hides. One row of `expose` is o..."
      properties: {
        expose: {
          $ref: "#/$defs/identifier"
          description: "The exposeId of the expose whose one row is one entity."
        }
        key: {
          type: "string"
          minLength: 1
          description: "A column of `expose` that identifies the entity, when one entity spans several rows."
        }
      }
    }
    maxRho: {
      type: "number"
      exclusiveMinimum: 0
      maximum: 1
      description: "NEW in v0.7.7: The most total privacy loss, zero-concentrated (rho), that one release may state. Abo..."
    }
    formalDpRequired: {
      type: "boolean"
      default: true
      description: "NEW in v0.7.7: Whether every release must hold a formal differential privacy guarantee. True (the de..."
    }
    minimumCell: {
      type: "integer"
      minimum: 10
      default: 10
      description: "NEW in v0.7.7: The fewest records a cell of an output-checked release may hold and still be publishe..."
    }
    sensitiveColumns: {
      type: "array"
      minItems: 1
      items: {
        $ref: "#/$defs/privacyColumn"
      }
      description: "NEW in v0.7.7: Columns that leave only under the formal guarantee: an output-checked release publish..."
    }
  }
}
```

### `$defs.recordExplode`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: One output row per element of an array. A record whose array is null or empty produce..."
  required: ["path", "as"]
  properties: {
    path: {
      type: "string"
      pattern: "^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*|\['[^'\\\u0000-\u001f\u007f]{1,256}'\])*(?![\s\S]..."
      description: "The array: a stream column or a nested field, such as items or order.lines."
    }
    as: {
      type: "string"
      pattern: "^[A-Za-z_][A-Za-z0-9_]*(?![\\s\\S])"
      description: "The element's name in mapping paths: item.sku for a field of a struct element, item for a scalar ele..."
    }
  }
}
```

### `$defs.recordMapping`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: How the stream's records become the output's rows. An output column the mapping does ..."
  properties: {
    explode: {
      $ref: "#/$defs/recordExplode"
    }
    columns: {
      type: "array"
      minItems: 1
      items: {
        $ref: "#/$defs/recordMappingColumn"
      }
      description: "Output columns, or nested fields of them, that are read from another path, renamed or converted."
    }
  }
}
```

### `$defs.recordMappingColumn`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: Where one output column, or one nested field of one, is read from."
  required: ["name", "from"]
  properties: {
    name: {
      type: "string"
      pattern: "^[A-Za-z_][A-Za-z0-9_]*(?:\\.[A-Za-z_][A-Za-z0-9_]*)*(?![\\s\\S])"
      description: "The output column, or a field of a struct output column as a dotted path (customer.id). Mapping a ne..."
    }
    from: {
      type: "string"
      pattern: "^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*|\['[^'\\\u0000-\u001f\u007f]{1,256}'\])*(?![\s\S]..."
      description: "The source: a stream column (value, key or metadata), a nested field (customer.address.country), a m..."
    }
    cast: {
      $ref: "#/$defs/column/properties/type"
      description: "Convert the source to this type: binary to string (UTF-8), or a widening (int to long, float to doub..."
    }
    description: {
      type: "string"
    }
    maskAtIngest: {
      enum: ["hash"]
      description: "NEW in v0.7.7: Mask the value before it lands. hash = HMAC-SHA256 keyed by parameters.spark.maskKeyS..."
    }
  }
}
```

### `$defs.runtime.properties.resources.properties.computeClass`
```json
{
  type: "string"
  pattern: "^[A-Za-z][A-Za-z0-9_-]{0,62}$"
  not: {
    pattern: "\\n"
  }
  description: "Snowflake builds: the compute class the build runs in, a name defined in fluid.compute.yaml at the w..."
}
```

### `$defs.schemaRegistry`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: The schema registry that holds a topic's record schema, one definition for every engi..."
  required: ["kind"]
  properties: {
    kind: {
      enum: ["glue", "confluent"]
      description: "glue: AWS Glue Schema Registry. confluent: Confluent Schema Registry REST API."
    }
    url: {
      type: "string"
      format: "uri"
      pattern: "^https?://[^/?#@\\s]+(?:/[^?#\\s]*)?(?![\\s\\S])"
      description: "kind confluent only, and required there: the registry's REST endpoint, http or https, with no creden..."
    }
    registryName: {
      type: "string"
      pattern: "^[A-Za-z0-9_$#.-]{1,255}(?![\\s\\S])"
      description: "kind glue only: the Glue registry's name. Absent: default-registry, the registry Glue uses when none..."
    }
    subject: {
      type: "string"
      pattern: "^[^\\u0000-\\u001f\\u007f]{1,255}(?![\\s\\S])"
      description: "The subject (confluent) or schema name (glue) that holds the record value's schema. Absent: <topic>-..."
    }
    version: {
      oneOf: [{"const": "latest"}, {"type": "integer", "minimum": 1}]
      default: "latest"
      description: "The schema version to verify against or read with: latest, or a version number from 1."
    }
    ... (3 more)
  }
  ... (1 more)
}
```

### `$defs.secretRef`
```json
{
  type: "string"
  description: "NEW in v0.7.7: A reference to a secret held in a store, never the secret itself: a contract names a ..."
  anyOf: [...7 items...]
}
```

### `$defs.semanticModel.properties.dimensions.items.properties.typeParams.properties.validityParams`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: Marks this time dimension as one bound of the validity window of a type II slowly cha..."
  properties: {
    isStart: {
      type: "boolean"
      description: "This dimension holds the time each version starts to apply."
    }
    isEnd: {
      type: "boolean"
      description: "This dimension holds the time each version stops applying."
    }
    openEnd: {
      type: ["string", "null"]
      description: "The end an open version holds: null, or a literal of the end column's type. Only on the isEnd dimens..."
    }
    chain: {
      enum: ["nextStart", "dayBefore", "none"]
      description: "How a closed version's end meets the same entity's next start. Only on the isEnd dimension."
    }
  }
}
```

### `$defs.semanticModel.properties.entities.items.properties.lifecycle`
```json
{
  type: "object"
  additionalProperties: false
  minProperties: 1
  description: "NEW in v0.7.7: How the versions of this natural entity begin and end. Only on the natural entity of ..."
  properties: {
    activation: {
      type: "string"
      minLength: 1
      description: "A column of the expose, of the window's type, that holds the same value on every version of an entit..."
    }
    endMarker: {
      $ref: "#/$defs/columnValue"
      description: "The entity ends with a final version that holds value in column; that version's start is the entity'..."
    }
    currentFlag: {
      $ref: "#/$defs/columnValue"
      description: "The column holds value on exactly one version of each entity: its last one (a current-row indicator)..."
    }
    transitions: {
      type: "array"
      minItems: 1
      description: "NEW in v0.7.7: The moves a tracked categorical column may make from one version of an entity to the ..."
      items: {
        type: "object"
        additionalProperties: false
        required: ["column", "from", "to"]
        properties: {
          column: {
            type: "string"
            minLength: 1
            description: "A column of the expose that declares an enum."
          }
          from: {
            type: "string"
            description: "A value of the column's enum: the level it holds on a version."
          }
          to: {
            type: "string"
            description: "A value of the column's enum: the level it may hold on the next version."
          }
        }
      }
    }
  }
}
```

### `$defs.semanticModel.properties.relationships`
```json
{
  type: "array"
  description: "NEW in v0.7.7: Named joins from this expose to an expose of the same contract, declared on the many ..."
  items: {
    $ref: "#/$defs/semanticRelationship"
  }
}
```

### `$defs.semanticRelationship`
```json
{
  type: "object"
  description: "NEW in v0.7.7: One foreign key, from the expose that declares it (the many side) to an expose of the..."
  additionalProperties: false
  required: [...5 items...]
  properties: {
    name: {
      type: "string"
      description: "Relationship name, unique within the expose (e.g., 'orders_to_customers')."
    }
    to: {
      $ref: "#/$defs/identifier"
      description: "exposeId of the target expose, in the same contract. It may be the declaring expose itself, for a se..."
    }
    fromColumns: {
      type: "array"
      minItems: 1
      items: {
        type: "string"
      }
      description: "Foreign-key columns of the declaring expose, in key order."
    }
    toColumns: {
      type: "array"
      minItems: 1
      items: {
        type: "string"
      }
      description: "Key columns of the target expose, in the order of fromColumns."
    }
    cardinality: {
      type: "string"
      enum: ["many_to_one", "one_to_one"]
      description: "many_to_one: many rows of the declaring expose can match one target row (an ordinary foreign key). o..."
    }
    ... (4 more)
  }
  ... (1 more)
}
```

### `$defs.sparkPackage`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: A prebuilt PySpark package a Spark build runs in place of sql or a mapping, at builds..."
  required: ["uri", "sha256", "entryPoint"]
  properties: {
    uri: {
      type: "string"
      pattern: "^(?:s3://[a-z0-9][a-z0-9.-]{1,61}[a-z0-9]/|file:///)(?:(?!\.{1,2}/)[A-Za-z0-9._=+-]+/)*[A-Za-z0-9._=..."
      maxLength: 1024
      description: "The package as its team published it, a .whl or a .zip: s3://<bucket>/<key> for the AWS runtimes, fi..."
    }
    sha256: {
      type: "string"
      pattern: "^[0-9a-f]{64}(?![\\s\\S])"
      description: "The package's sha256, as sha256sum prints it: 64 lowercase hex characters. The run refuses any other..."
    }
    entryPoint: {
      type: "string"
      pattern: "^[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*:[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_..."
      maxLength: 512
      description: "The function the runner calls, as an entry-point object reference, <module>:<attribute>[.<attribute>..."
    }
    arguments: {
      type: "object"
      maxProperties: 64
      propertyNames: {
        pattern: "^[A-Za-z_][A-Za-z0-9_.-]{0,127}(?![\\s\\S])"
      }
      additionalProperties: {
        type: "string"
        maxLength: 4096
      }
      description: "Strings the function reads as context.arguments, name to value (source: commerce.orders_raw)."
    }
    deadLetter: {
      $ref: "#/$defs/sparkPackageDeadLetter"
    }
  }
}
```

### `$defs.sparkPackageDeadLetter`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: What forge's Spark runner does with a row of a package's output that fails the contra..."
  properties: {
    enabled: {
      type: "boolean"
      default: true
      description: "false: no dead letters; a row that fails the checks fails the run (an overlay can switch it off per ..."
    }
    table: {
      type: "string"
      pattern: "^[A-Za-z_][A-Za-z0-9_]{0,254}(?![\\s\\S])"
      description: "The table's name in the output's database. Absent: <output table>__dead_letter."
    }
    maxRecordsBeforeAbort: {
      type: "integer"
      minimum: 0
      default: 10000
      description: "The run fails, after its dead letters have landed and before the output is written, once more rows t..."
    }
  }
}
```

### `$defs.sparkParameters`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: Where and how a Spark build runs, at builds[].properties.parameters.spark of an embed..."
  required: ["runtime"]
  properties: {
    runtime: {
      enum: [...5 items...]
      description: "Where the job runs: EMR Serverless, EMR on EC2, EMR on EKS, an AWS Glue Spark job, or local, a spark..."
    }
    mode: {
      enum: ["streaming", "batch"]
      description: "streaming: a long-running Structured Streaming job. batch: a job that runs to completion. Absent: st..."
    }
    applicationId: {
      type: "string"
      pattern: "^[0-9a-z]{1,64}(?![\\s\\S])"
      description: "emr-serverless only (runtime local ignores it): an existing EMR Serverless application. Absent: the ..."
    }
    clusterId: {
      type: "string"
      pattern: "^j-[0-9A-Za-z]{1,254}(?![\\s\\S])"
      description: "emr-ec2 only (runtime local ignores it): a running EMR cluster (j-...). Absent: a transient cluster ..."
    }
    virtualClusterId: {
      type: "string"
      pattern: "^[0-9a-z]{1,64}(?![\\s\\S])"
      description: "emr-eks only, and required there (runtime local ignores it): the EMR on EKS virtual cluster."
    }
    ... (6 more)
  }
  ... (1 more)
}
```

### `$defs.sparkRuntime`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: The runtime that maintains an Iceberg table no forge build writes (exposes[].iceberg...."
  required: ["runtime"]
  properties: {
    runtime: {
      enum: [...4 items...]
      description: "The runtime the maintenance runs on: an existing EMR Serverless application (applicationId), a runni..."
    }
    applicationId: {
      $ref: "#/$defs/sparkParameters/properties/applicationId"
      description: "With runtime emr-serverless, required: the EMR Serverless application the team's own runner uses. fo..."
    }
    clusterId: {
      $ref: "#/$defs/sparkParameters/properties/clusterId"
      description: "With runtime emr-ec2, required: the running EMR cluster (j-...) the maintenance steps go to. forge s..."
    }
    virtualClusterId: {
      $ref: "#/$defs/sparkParameters/properties/virtualClusterId"
      description: "With runtime emr-eks, required: the EMR on EKS virtual cluster."
    }
    releaseLabel: {
      $ref: "#/$defs/sparkParameters/properties/releaseLabel"
    }
    ... (2 more)
  }
  ... (1 more)
}
```

### `$defs.streamKey`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: The record key, read as columns next to the value's. A record without a key reads its..."
  required: ["format", "schema"]
  properties: {
    format: {
      enum: ["raw", "json", "avro-confluent"]
      description: "raw: the key's bytes as one column, of type string (UTF-8) or binary. json and avro-confluent: a key..."
    }
    schema: {
      type: "array"
      minItems: 1
      items: {
        $ref: "#/$defs/column"
      }
      description: "The key's fields, as columns: exactly one for raw."
    }
    prefix: {
      type: "string"
      pattern: "^[A-Za-z_][A-Za-z0-9_]*(?![\\s\\S])"
      description: "Put in front of every key column's name, so a key field can share its name with a value field (a Deb..."
    }
  }
}
```

### `$defs.streamMetadataColumn`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: One piece of Kafka record metadata, read as a column. Its type is fixed by what it re..."
  required: ["name", "from"]
  properties: {
    name: {
      type: "string"
      minLength: 1
      description: "The column's name, unique among the stream's value, key and metadata columns."
    }
    from: {
      enum: [...7 items...]
      description: "The metadata the column reads."
    }
    description: {
      type: "string"
    }
  }
}
```

### `$defs.streamSource`
```json
{
  type: "object"
  additionalProperties: false
  description: "NEW in v0.7.7: The Kafka records a streaming build reads, described apart from the engine that reads..."
  required: [...4 items...]
  properties: {
    kind: {
      const: "kafka"
      description: "The streaming system. Only kafka in 0.7.7."
    }
    topic: {
      type: "string"
      pattern: "^(?!\\.\\.?(?![\\s\\S]))[A-Za-z0-9._-]{1,249}(?![\\s\\S])"
      description: "One Kafka topic, by name: Kafka's legal characters (not . or ..), no pattern and no list."
    }
    format: {
      enum: ["json", "avro-confluent"]
      description: "How record values are encoded. json: one JSON object per record; a field the schema does not declare..."
    }
    schema: {
      type: "array"
      minItems: 1
      items: {
        $ref: "#/$defs/column"
      }
      description: "The record value's fields, as columns. Nested data uses fields (struct), element (array) and key/val..."
    }
    key: {
      $ref: "#/$defs/streamKey"
    }
    ... (8 more)
  }
}
```

### `$defs.violationBound`
```json
{
  type: "number"
  minimum: 0
  description: "NEW in v0.7.7: A number of rows, or a percentage (unit), read as an exact decimal from its text: at ..."
}
```

### `properties.alerts`
```json
{
  $ref: "#/$defs/alerts"
  description: "NEW in v0.7.7: Who hears about the failures, retries, successes and missed SLAs of the DAGs forge ge..."
}
```

### `properties.privacy`
```json
{
  $ref: "#/$defs/privacyPolicy"
  description: "NEW in v0.7.7: The owner's rules for any release of this product's records: the privacy unit, the mo..."
}
```

### `properties.version`
```json
{
  $ref: "#/$defs/semver"
  description: "NEW in v0.7.7: The version of the contract as a whole, a semantic version. Each expose keeps its own..."
}
```

## ❌ Removed Properties

### `$defs.acquisitionDeployment.properties.auth.properties.secretRef.type`
```json
"string"
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.schema_registry.properties.auth.properties.secretRef.type`
```json
"string"
```

### `$defs.acquisitionSource.properties.connection.properties.secretRef.pattern`
```json
"^[a-z][a-z0-9_+.-]*://.+"
```

### `$defs.acquisitionSource.properties.connection.properties.secretRef.type`
```json
"string"
```

### `$defs.airflowOrchestration.required`
```json
["dagId"]
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.registerLocation.default`
```json
false
```

### `$defs.embeddedLogicPattern.required`
```json
["sql"]
```

## 📝 Modified Properties

### `$defs.accessPolicy.properties.grants.items.properties.resources.description`

**Before:**
```json
"Resources this grant applies to. JSONPath expressions referencing exposes[] items. If omitted, appli..."
```

**After:**
```json
"Resources this grant applies to. JSONPath expressions referencing exposes[] items. If omitted, appli..."
```

### `$defs.acquisitionPattern.properties.preLand.description`

**Before:**
```json
"Pre-land hook chain - runs on each batch before destination write."
```

**After:**
```json
"Hooks of an acquisition build on the duckdb engine; any other build that names one is refused. dlp_s..."
```

### `$defs.acquisitionSource.properties.connection.properties.secretRef.description`

**Before:**
```json
"Reference to a secret in the configured backend (vault://, aws://, gcp://, azure://, env://)."
```

**After:**
```json
"Reference to the connection's secret in the configured store, e.g. vault://kv/orgs/acme/pg#password ..."
```

### `$defs.acquisitionSource.properties.connection.properties.user.description`

**Before:**
```json
"NEW in v0.7.3: Username/principal for SQL- or REST-style sources. Required by most database drivers ..."
```

**After:**
```json
"NEW in v0.7.3: Username/principal for SQL- or REST-style sources. Required by most database drivers ..."
```

### `$defs.airflowOrchestration.properties.dagId.pattern`

**Before:**
```json
"^[a-z0-9_][a-z0-9_.-]*[a-z0-9_]$|^[a-z0-9_]$"
```

**After:**
```json
"^[A-Za-z0-9_.-]+(?![\\s\\S])"
```

### `$defs.airflowTask.allOf`

**Before:**
```json
[...5 items...]
```

**After:**
```json
[...5 items...]
```

### `$defs.airflowTask.properties.taskId.pattern`

**Before:**
```json
"^[a-z0-9_][a-z0-9_.-]*[a-z0-9_]$|^[a-z0-9_]$"
```

**After:**
```json
"^[A-Za-z0-9_.-]+(?![\\s\\S])"
```

### `$defs.binding.allOf`

**Before:**
```json
[{"if": {"properties": {"platform": {"const": "gcp"}}, "required": ["platform"]}, "then": {"properties": {"encryption": {"properties": {"kms": {"not": {"pattern": "^(alias/|arn:)"}}}}, "principals": {"additionalProperties": {"anyOf": [{"type": "string", "pattern": "^(user|group|serviceAccount|domain):.+$"}, {"type": "array", "items": {"type": "string", "pattern": "^(user|group|serviceAccount|domain):.+$"}}]}}}}}, {"if": {"properties": {"platform": {"const": "aws"}}, "required": ["platform"]}, "then": {"properties": {"encryption": {"properties": {"kms": {"not": {"pattern": "^projects/"}}}}, "principals": {"additionalProperties": {"anyOf": [{"type": "string", "pattern": "^arn:aws[a-z0-9-]*:iam::"}, {"type": "array", "items": {"type": "string", "pattern": "^arn:aws[a-z0-9-]*:iam::"}}]}}}}}]
```

**After:**
```json
[{"if": {"properties": {"platform": {"const": "gcp"}}, "required": ["platform"]}, "then": {"properties": {"encryption": {"properties": {"kms": {"not": {"pattern": "^(alias/|arn:)"}}}}, "principals": {"additionalProperties": {"anyOf": [{"type": "string", "pattern": "^(user|group|serviceAccount|domain):.+$"}, {"type": "array", "items": {"type": "string", "pattern": "^(user|group|serviceAccount|domain):.+$"}}]}}}}}, {"if": {"properties": {"platform": {"const": "aws"}}, "required": ["platform"]}, "then": {"properties": {"encryption": {"properties": {"kms": {"not": {"pattern": "^projects/"}}}}, "principals": {"additionalProperties": {"anyOf": [{"type": "string", "pattern": "^arn:aws[a-z0-9-]*:iam::"}, {"type": "array", "items": {"type": "string", "pattern": "^arn:aws[a-z0-9-]*:iam::"}}]}}}}}, {"description": "binding.properties.topic is the Kafka topic block on a Kafka topic binding only. On every other binding the member holds any value.", "if": {"required": ["platform", "format"], "properties": {"platform": {"const": "kafka"}, "format": {"const": "kafka_topic"}}}, "then": {"properties": {"properties": {"properties": {"topic": {"type": "object", "description": "NEW in v0.7.7: The Kafka topic this expose is, on a Kafka binding (platform: kafka, format: kafka_topic). `fluid apply --provider kafka` creates the topic through OpenTofu with these settings, the name being binding.location.topic (else the exposeId). partitions has no default: a topic created with one partition by omission is a production surprise. `lifecycle.retention` becomes the topic's retention.ms only with `lifecycle.expire: true`, the rule that decides when forge deletes data elsewhere. config holds any other topic setting as strings; the settings this block types (partitions, replication.factor, cleanup.policy, retention.ms) are refused there.", "required": ["partitions"], "additionalProperties": false, "properties": {"partitions": {"type": "integer", "minimum": 1, "description": "Number of partitions. Raising it updates the topic in place; lowering it replaces the topic, which the data-loss gate stops unless --allow-data-loss."}, "replicationFactor": {"type": "integer", "anyOf": [{"const": -1}, {"minimum": 1}], "description": "Replicas per partition, or -1 for the broker's default (Kafka 2.4 and later). Unset is -1."}, "cleanupPolicy": {"type": "string", "enum": ["delete", "compact", "compact,delete"], "description": "cleanup.policy: delete for facts, compact for a change stream keyed by its entity. Unset leaves the broker's default."}, "key": {"type": "array", "minItems": 1, "uniqueItems": true, "items": {"type": "string", "minLength": 1}, "description": "The record key's columns, names from contract.schema. Checked against the schema; a key subject is not registered in this release."}, "config": {"type": "object", "additionalProperties": {"type": "string"}, "description": "Further topic settings, name to string value (min.insync.replicas, segment.ms). Not partitions, replication.factor, cleanup.policy or retention.ms."}}}}}}}}]
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.bucketPolicy.description`

**Before:**
```json
"NEW in v0.7.6: Which grants[] principals get a statement in the aws_s3_bucket_policy emitted beside ..."
```

**After:**
```json
"NEW in v0.7.6: Which grants[] principals get a statement in the aws_s3_bucket_policy emitted beside ..."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.registerLocation.description`

**Before:**
```json
"When true, emit aws_lakeformation_resource that registers the binding's S3 path with Lake Formation...."
```

**After:**
```json
"Whether the binding's S3 location is registered with Lake Formation, which it has to be before Lake ..."
```

### `$defs.bindingLocation.properties.partitionBy.description`

**Before:**
```json
"NEW in v0.7.5: Iceberg partition columns — a FLUID abstraction over the Iceberg PARTITIONED BY / Par..."
```

**After:**
```json
"NEW in v0.7.5: Iceberg partition columns, a FLUID abstraction over the Iceberg PARTITIONED BY / Part..."
```

### `$defs.build.allOf`

**Before:**
```json
[...4 items...]
```

**After:**
```json
[...4 items...]
```

### `$defs.build.properties.engine.anyOf`

**Before:**
```json
[{"enum": ["dbt", "sql", "python", "spark", "glue", "custom", "duckdb", "airbyte", "meltano", "dlt", "kafka-connect", "debezium", "flink"]}, {"pattern": "^dbt-[a-z0-9]+([_-][a-z0-9]+)*$"}]
```

**After:**
```json
[{"enum": ["dbt", "sql", "python", "spark", "glue", "custom", "duckdb", "airbyte", "meltano", "dlt", "kafka-connect", "debezium", "flink", "lakeflow"]}, {"pattern": "^dbt-[a-z0-9]+([_-][a-z0-9]+)*$"}]
```

### `$defs.build.properties.engine.description`

**Before:**
```json
"Build/ingestion engine. Transformation engines: dbt, sql, python, spark, glue, custom. Adapter-quali..."
```

**After:**
```json
"Build/ingestion engine. Transformation engines: dbt, sql, python, spark, glue, custom. Adapter-quali..."
```

### `$defs.column.properties.type.anyOf`

**Before:**
```json
[{"type": "string", "enum": ["string", "text", "varchar", "varchar2", "nvarchar", "char", "nchar", "character", "clob", "int", "integer", "int2", "int4", "int8", "int16", "int32", "int64", "tinyint", "smallint", "mediumint", "bigint", "long", "longint", "serial", "bigserial", "float", "float4", "float8", "float32", "float64", "double", "real", "decimal", "dec", "numeric", "number", "bignumeric", "money", "boolean", "bool", "bit", "date", "time", "datetime", "datetime2", "smalldatetime", "timestamp", "timestamptz", "timestamp_tz", "timestamp_ntz", "timestamp_ltz", "timestampntz", "interval", "year", "variant", "object", "array", "struct", "map", "record", "row", "json", "jsonb", "super", "binary", "varbinary", "bytes", "blob", "bytea", "raw", "geography", "geometry", "geom", "point", "uuid", "uniqueidentifier", "guid", "enum", "hll"]}, {"type": "string", "pattern": "(?i)^\\s*(string|text|varchar|varchar2|nvarchar|char|nchar|character|clob|int|integer|int2|int4|int8|int16|int32|int64|tinyint|smallint|mediumint|bigint|long|longint|serial|bigserial|float|float4|float8|float32|float64|double|real|double\\s+precision|decimal|dec|numeric|number|bignumeric|money|boolean|bool|bit|date|time|datetime|datetime2|smalldatetime|timestamp|timestamptz|timestamp_tz|timestamp_ntz|timestamp_ltz|timestampntz|timestamp\\s+with(out)?\\s+time\\s+zone|interval|year|variant|object|array|struct|map|record|row|json|jsonb|super|binary|varbinary|bytes|blob|bytea|raw|geography|geometry|geom|point|uuid|uniqueidentifier|guid|enum|hll)\\s*(\\(\\s*[0-9A-Za-z_,\\s'\\\"-]*\\s*\\))?\\s*$"}]
```

**After:**
```json
[{"type": "string", "enum": ["string", "text", "varchar", "varchar2", "nvarchar", "char", "nchar", "character", "clob", "int", "integer", "int2", "int4", "int8", "int16", "int32", "int64", "tinyint", "smallint", "mediumint", "bigint", "long", "longint", "serial", "bigserial", "float", "float4", "float8", "float32", "float64", "double", "real", "decimal", "dec", "numeric", "number", "bignumeric", "money", "boolean", "bool", "bit", "date", "time", "datetime", "datetime2", "smalldatetime", "timestamp", "timestamptz", "timestamp_tz", "timestamp_ntz", "timestamp_ltz", "timestampntz", "interval", "year", "variant", "object", "array", "struct", "map", "record", "row", "json", "jsonb", "super", "binary", "varbinary", "bytes", "blob", "bytea", "raw", "geography", "geometry", "geom", "point", "uuid", "uniqueidentifier", "guid", "enum", "hll"]}, {"type": "string", "pattern": "^\\s*(?:[eE][nN][uU][mM]\\s*\\(\\s*(?:(?:'(?:[^'\\x00-\\x1f\\x7f-\\x9f]|'')*'|\"(?:[^\"\\x00-\\x1f\\x7f-\\x9f]|\"\")*\"|[0-9A-Za-z\u0130\u0131\u212a\u017f_\\-]+(?:\\s+[0-9A-Za-z\u0130\u0131\u212a\u017f_\\-]+)*)\\s*(?:,\\s*(?:'(?:[^'\\x00-\\x1f\\x7f-\\x9f]|'')*'|\"(?:[^\"\\x00-\\x1f\\x7f-\\x9f]|\"\")*\"|[0-9A-Za-z\u0130\u0131\u212a\u017f_\\-]+(?:\\s+[0-9A-Za-z\u0130\u0131\u212a\u017f_\\-]+)*)\\s*)*)?\\)|([sS\u017f][tT][rR][iI\u0130\u0131][nN][gG]|[tT][eE][xX][tT]|[vV][aA][rR][cC][hH][aA][rR]|[vV][aA][rR][cC][hH][aA][rR]2|[nN][vV][aA][rR][cC][hH][aA][rR]|[cC][hH][aA][rR]|[nN][cC][hH][aA][rR]|[cC][hH][aA][rR][aA][cC][tT][eE][rR]|[cC][lL][oO][bB]|[iI\u0130\u0131][nN][tT]|[iI\u0130\u0131][nN][tT][eE][gG][eE][rR]|[iI\u0130\u0131][nN][tT]2|[iI\u0130\u0131][nN][tT]4|[iI\u0130\u0131][nN][tT]8|[iI\u0130\u0131][nN][tT]16|[iI\u0130\u0131][nN][tT]32|[iI\u0130\u0131][nN][tT]64|[tT][iI\u0130\u0131][nN][yY][iI\u0130\u0131][nN][tT]|[sS\u017f][mM][aA][lL][lL][iI\u0130\u0131][nN][tT]|[mM][eE][dD][iI\u0130\u0131][uU][mM][iI\u0130\u0131][nN][tT]|[bB][iI\u0130\u0131][gG][iI\u0130\u0131][nN][tT]|[lL][oO][nN][gG]|[lL][oO][nN][gG][iI\u0130\u0131][nN][tT]|[sS\u017f][eE][rR][iI\u0130\u0131][aA][lL]|[bB][iI\u0130\u0131][gG][sS\u017f][eE][rR][iI\u0130\u0131][aA][lL]|[fF][lL][oO][aA][tT]|[fF][lL][oO][aA][tT]4|[fF][lL][oO][aA][tT]8|[fF][lL][oO][aA][tT]32|[fF][lL][oO][aA][tT]64|[dD][oO][uU][bB][lL][eE]|[rR][eE][aA][lL]|[dD][oO][uU][bB][lL][eE]\\s+[pP][rR][eE][cC][iI\u0130\u0131][sS\u017f][iI\u0130\u0131][oO][nN]|[dD][eE][cC][iI\u0130\u0131][mM][aA][lL]|[dD][eE][cC]|[nN][uU][mM][eE][rR][iI\u0130\u0131][cC]|[nN][uU][mM][bB][eE][rR]|[bB][iI\u0130\u0131][gG][nN][uU][mM][eE][rR][iI\u0130\u0131][cC]|[mM][oO][nN][eE][yY]|[bB][oO][oO][lL][eE][aA][nN]|[bB][oO][oO][lL]|[bB][iI\u0130\u0131][tT]|[dD][aA][tT][eE]|[tT][iI\u0130\u0131][mM][eE]|[dD][aA][tT][eE][tT][iI\u0130\u0131][mM][eE]|[dD][aA][tT][eE][tT][iI\u0130\u0131][mM][eE]2|[sS\u017f][mM][aA][lL][lL][dD][aA][tT][eE][tT][iI\u0130\u0131][mM][eE]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP][tT][zZ]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP]_[tT][zZ]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP]_[nN][tT][zZ]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP]_[lL][tT][zZ]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP][nN][tT][zZ]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP]\\s+[wW][iI\u0130\u0131][tT][hH]([oO][uU][tT])?\\s+[tT][iI\u0130\u0131][mM][eE]\\s+[zZ][oO][nN][eE]|[iI\u0130\u0131][nN][tT][eE][rR][vV][aA][lL]|[yY][eE][aA][rR]|[vV][aA][rR][iI\u0130\u0131][aA][nN][tT]|[oO][bB][jJ][eE][cC][tT]|[aA][rR][rR][aA][yY]|[sS\u017f][tT][rR][uU][cC][tT]|[mM][aA][pP]|[rR][eE][cC][oO][rR][dD]|[rR][oO][wW]|[jJ][sS\u017f][oO][nN]|[jJ][sS\u017f][oO][nN][bB]|[sS\u017f][uU][pP][eE][rR]|[bB][iI\u0130\u0131][nN][aA][rR][yY]|[vV][aA][rR][bB][iI\u0130\u0131][nN][aA][rR][yY]|[bB][yY][tT][eE][sS\u017f]|[bB][lL][oO][bB]|[bB][yY][tT][eE][aA]|[rR][aA][wW]|[gG][eE][oO][gG][rR][aA][pP][hH][yY]|[gG][eE][oO][mM][eE][tT][rR][yY]|[gG][eE][oO][mM]|[pP][oO][iI\u0130\u0131][nN][tT]|[uU][uU][iI\u0130\u0131][dD]|[uU][nN][iI\u0130\u0131][qQ][uU][eE][iI\u0130\u0131][dD][eE][nN][tT][iI\u0130\u0131][fF][iI\u0130\u0131][eE][rR]|[gG][uU][iI\u0130\u0131][dD]|[eE][nN][uU][mM]|[hH][lL][lL])(\\s*\\([0-9A-Za-z\u0130\u0131\u212a\u017f_,\\s'\"\\-]*\\))?)\\s*$"}]
```

### `$defs.column.properties.type.description`

**Before:**
```json
"Column data type. Accepts a canonical FLUID/SQL type name (case-insensitive) or a parameterized form..."
```

**After:**
```json
"Column data type. Accepts a canonical FLUID/SQL type name (case-insensitive) or a parameterized form..."
```

### `$defs.consumerRef.properties.exposeIds.description`

**Before:**
```json
"Which output ports this consumer reads. Absent = all exposes."
```

**After:**
```json
"Which output ports this consumer reads. Absent = all exposes. When the consumer states an audience o..."
```

### `$defs.dqRule.properties.type.enum`

**Before:**
```json
[...8 items...]
```

**After:**
```json
[...9 items...]
```

### `$defs.expose.properties.kind.enum`

**Before:**
```json
[...12 items...]
```

**After:**
```json
[...13 items...]
```

### `$defs.expose.required`

**Before:**
```json
[...4 items...]
```

**After:**
```json
["exposeId", "kind", "binding"]
```

### `$defs.exposeLifecycle.properties.expire.description`

**Before:**
```json
"NEW in v0.7.6: Delete stored data once it is older than `retention`. Default false, so a contract th..."
```

**After:**
```json
"NEW in v0.7.6: Delete stored data once it is older than `retention`. Default false, so a contract th..."
```

### `$defs.exposeLifecycle.properties.retention.description`

**Before:**
```json
"How long this expose's data is kept (ISO-8601 duration, e.g. P30D, P7Y). A declaration unless `expir..."
```

**After:**
```json
"How long this expose's data is kept (ISO-8601 duration, e.g. P30D, P7Y). A declaration unless `expir..."
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.description`

**Before:**
```json
"Column-level access control. A column named in any restriction is restricted. 'deny': the principal ..."
```

**After:**
```json
"Column-level access control. A column named in any restriction is restricted; a restriction names it..."
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.items.properties.columns.description`

**Before:**
```json
"Columns of this expose's schema."
```

**After:**
```json
"Columns of this expose's schema. A restriction names its columns here or selects them with tag, neve..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.description`

**Before:**
```json
"Columns to treat before they land. The DuckDB acquisition runner rewrites each named column inside t..."
```

**After:**
```json
"Columns to treat before they land. The DuckDB acquisition runner rewrites each named column inside t..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.keyEnv.description`

**Before:**
```json
"NEW in v0.7.6: tokenize and encrypt. The environment variable holding the key. tokenize defaults to ..."
```

**After:**
```json
"NEW in v0.7.6: tokenize and encrypt. The environment variable holding the key. From 0.7.7 the name m..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.keyEnv.pattern`

**Before:**
```json
"^[A-Z_][A-Z0-9_]{0,127}$"
```

**After:**
```json
"^FLUID_PII_[A-Z0-9_]{1,118}$"
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.saltEnv.description`

**Before:**
```json
"NEW in v0.7.6: hash only. The environment variable holding the salt, at least 16 bytes. Unset or emp..."
```

**After:**
```json
"NEW in v0.7.6: hash only. The environment variable holding the salt, at least 16 bytes. From 0.7.7 t..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.saltEnv.pattern`

**Before:**
```json
"^[A-Z_][A-Z0-9_]{0,127}$"
```

**After:**
```json
"^FLUID_PII_[A-Z0-9_]{1,118}$"
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.strategy.description`

**Before:**
```json
"hash: lowercase hex SHA-256 of salt || value, deterministic so joins work (64 hex characters). mask:..."
```

**After:**
```json
"hash: lowercase hex SHA-256 of salt || value, deterministic so joins work (64 hex characters). mask:..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.strategy.enum`

**Before:**
```json
[...5 items...]
```

**After:**
```json
[...8 items...]
```

### `$defs.packaging.properties.containers.description`

**Before:**
```json
"NEW in v0.7.6: Per-container-kind ownership overrides — each key wins over `mode` for that kind, yie..."
```

**After:**
```json
"NEW in v0.7.6: Per-container-kind ownership overrides — each key wins over `mode` for that kind, yie..."
```

### `$defs.semanticModel.properties.entities.items.properties.type.description`

**Before:**
```json
"Entity key type: primary (unique, complete), foreign (references another table), unique (unique, pos..."
```

**After:**
```json
"Entity key type: primary (unique, complete), foreign (references another table), unique (unique, pos..."
```

### `$id`

**Before:**
```json
"https://open-data-protocol.github.io/fluid/schema/fluid-schema-0.7.6.json"
```

**After:**
```json
"https://open-data-protocol.github.io/fluid/schema/fluid-schema-0.7.7.json"
```

### `description`

**Before:**
```json
"FLUID contract schema 0.7.6 — opened as the preview when 0.7.5 was promoted to stable, and stable it..."
```

**After:**
```json
"Adds recursive struct fields, array elements and map key/value types, the lakeflow build engine (Dat..."
```

### `examples`

**Before:**
```json
[{"fluidVersion": "0.5.7", "kind": "DataProduct", "id": "gold.customer.analytics_360_v1", "name": "Customer 360 Analytics", "description": "Unified customer profiles with ML-driven insights", "domain": "Customer Experience", "tags": ["customer-data", "analytics", "gold-layer"], "labels": {"team": "customer-analytics", "criticality": "high", "cost-center": "engineering"}, "metadata": {"layer": "Gold", "owner": {"team": "customer-analytics", "email": "customer-analytics@company.com"}, "businessContext": {"domain": "Customer Experience", "subdomain": "Customer Intelligence"}}, "exposes": [{"exposeId": "customer_profiles", "title": "Unified Customer Profiles", "version": "2.1.0", "kind": "table", "tags": ["pii", "customer-facing", "real-time"], "labels": {"sensitivity": "high", "retention": "7-years", "region": "us-central1"}, "contract": {"schema": [{"name": "customer_id", "type": "STRING", "required": true, "description": "Unique customer identifier", "sensitivity": "cleartext", "tags": ["identifier", "primary-key"], "labels": {"business-name": "Customer ID", "data-category": "identifier"}}]}, "binding": {"platform": "gcp", "format": "bigquery_table", "location": {"project": "company-data", "dataset": "gold_customer", "table": "profiles_v1"}}}]}]
```

**After:**
```json
[{"fluidVersion": "0.7.7", "kind": "DataProduct", "id": "gold.customer.analytics_360_v1", "name": "Customer 360 Analytics", "description": "Unified customer profiles with ML-driven insights", "domain": "Customer Experience", "tags": ["customer-data", "analytics", "gold-layer"], "labels": {"team": "customer-analytics", "criticality": "high", "cost-center": "engineering"}, "metadata": {"layer": "Gold", "owner": {"team": "customer-analytics", "email": "customer-analytics@company.com"}, "businessContext": {"domain": "Customer Experience", "subdomain": "Customer Intelligence"}}, "exposes": [{"exposeId": "customer_profiles", "title": "Unified Customer Profiles", "version": "2.1.0", "kind": "table", "tags": ["pii", "customer-facing", "real-time"], "labels": {"sensitivity": "high", "retention": "7-years", "region": "us-central1"}, "contract": {"schema": [{"name": "customer_id", "type": "STRING", "required": true, "description": "Unique customer identifier", "sensitivity": "cleartext", "tags": ["identifier", "primary-key"], "labels": {"business-name": "Customer ID", "data-category": "identifier"}}]}, "binding": {"platform": "gcp", "format": "bigquery_table", "location": {"project": "company-data", "dataset": "gold_customer", "table": "profiles_v1"}}}]}]
```

### `properties.consumers.description`

**Before:**
```json
"NEW in v0.7.6: Declared downstream consumers of this data product — the business artifacts built on ..."
```

**After:**
```json
"NEW in v0.7.6: Declared downstream consumers of this data product: the business artifacts built on i..."
```

### `properties.fluidVersion.description`

**Before:**
```json
"Contract schema version. Accepts '0.7.3' (source-aligned data products + acquisition pattern + inges..."
```

**After:**
```json
"Contract schema version. Accepts '0.7.3' (source-aligned data products + acquisition pattern + inges..."
```

### `properties.fluidVersion.enum`

**Before:**
```json
[...4 items...]
```

**After:**
```json
[...5 items...]
```

### `title`

**Before:**
```json
"FLUID 0.7.6 \u2014 Declarative Packaging Modes"
```

**After:**
```json
"FLUID 0.7.7: recursive streaming types"
```
