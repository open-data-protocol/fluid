# Schema Changes: 0.7.7 → 0.8.0-preview.1

**Total changes:** 889
- ✅ Added: 527
- ❌ Removed: 159
- 📝 Modified: 203

---

## ✅ Added Properties

### `$comment`
```json
"An extension can stand in for the contract of an output of the kind other, and for the sql of an emb..."
```

### `$defs.acquisitionCatalog.properties.documentation.description`
```json
"Who writes the documentation in the catalog. auto: a tool makes it from the contract. manual: people..."
```

### `$defs.acquisitionCatalog.properties.register.description`
```json
"The catalogs that are to list the output."
```

### `$defs.acquisitionCatalog.properties.register.items.$ref`
```json
"#/$defs/openName"
```

### `$defs.acquisitionCatalog.properties.register.items.description`
```json
"A catalog that lists the output."
```

### `$defs.acquisitionCatalog.properties.register.items.examples`
```json
[...6 items...]
```

### `$defs.acquisitionConcurrency.properties.lock.description`
```json
"A lock that is to let only one run work at a time."
```

### `$defs.acquisitionConcurrency.properties.lock.properties.onContended.description`
```json
"What a run does when another one holds the lock. abort: it stops. queue: it waits, at most as long a..."
```

### `$defs.acquisitionConcurrency.properties.lock.properties.scope.description`
```json
"What the lock holds for. product: only one run at a time, over all builds of the product. build: onl..."
```

### `$defs.acquisitionConcurrency.properties.lock.properties.timeout.description`
```json
"The longest time that a run waits for the lock, such as PT1H. Then it stops. This is for `onContende..."
```

### `$defs.acquisitionCost.properties.budget.description`
```json
"How much the build may use."
```

### `$defs.acquisitionCost.properties.budget.properties.monthly.description`
```json
"The limits for one month."
```

### `$defs.acquisitionCost.properties.budget.properties.monthly.properties.computeMinutes.description`
```json
"The computing time, in minutes."
```

### `$defs.acquisitionCost.properties.budget.properties.monthly.properties.rows.description`
```json
"The number of rows."
```

### `$defs.acquisitionCost.properties.budget.properties.onExceed.description`
```json
"What is to happen when a limit is exceeded. warn: there is a warning. abort: the run stops."
```

### `$defs.acquisitionCost.properties.chargeback.description`
```json
"Who pays for the build."
```

### `$defs.acquisitionCost.properties.chargeback.properties.costCenter.description`
```json
"The cost center, such as ENG-1407."
```

### `$defs.acquisitionCost.properties.chargeback.properties.project.description`
```json
"The name of the project that pays."
```

### `$defs.acquisitionCost.properties.chargeback.properties.team.description`
```json
"The name of the team that pays."
```

### `$defs.acquisitionDelivery.properties.dlq.description`
```json
"The dead-letter queue: the place for records that cannot be stored."
```

### `$defs.acquisitionDelivery.properties.dlq.properties.alertOn.description`
```json
"The reasons for which somebody gets a message. pii_classification_failed: the search for personal da..."
```

### `$defs.acquisitionDelivery.properties.dlq.properties.enabled.description`
```json
"Whether such records are kept in the dead-letter queue. When it is switched off, a record that fails..."
```

### `$defs.acquisitionDelivery.properties.dlq.properties.maxRecordsBeforeAbort.description`
```json
"How many records a run can put there, at most. With one more, the run stops."
```

### `$defs.acquisitionDelivery.properties.dlq.properties.sink.description`
```json
"Where and in which form these records are kept."
```

### `$defs.acquisitionDelivery.properties.dlq.properties.sink.properties.format.$ref`
```json
"#/$defs/openName"
```

### `$defs.acquisitionDelivery.properties.dlq.properties.sink.properties.format.description`
```json
"The format of the records that could not be delivered."
```

### `$defs.acquisitionDelivery.properties.dlq.properties.sink.properties.format.examples`
```json
["parquet", "json", "ndjson"]
```

### `$defs.acquisitionDelivery.properties.dlq.properties.sink.properties.location.description`
```json
"The folder or the address where these records are kept."
```

### `$defs.acquisitionDelivery.properties.guarantee.description`
```json
"What happens to a record when something fails on the way. at_most_once: it can get lost, but it neve..."
```

### `$defs.acquisitionDeployment.properties.auth.description`
```json
"How the tool signs in to the server of the engine."
```

### `$defs.acquisitionDeployment.properties.auth.properties.secretRef.description`
```json
"A reference to the secret, such as env://AIRBYTE_TOKEN. It is never the secret itself."
```

### `$defs.acquisitionDeployment.properties.auth.properties.secretRef.type`
```json
"string"
```

### `$defs.acquisitionDeployment.properties.managed.description`
```json
"How the tool sets up the engine, for the mode managed."
```

### `$defs.acquisitionDeployment.properties.managed.properties.chart.description`
```json
"The Helm chart that the engine is installed with."
```

### `$defs.acquisitionDeployment.properties.managed.properties.chart.properties.name.description`
```json
"The name of the chart."
```

### `$defs.acquisitionDeployment.properties.managed.properties.chart.properties.repo.description`
```json
"The address of the repository of the chart."
```

### `$defs.acquisitionDeployment.properties.managed.properties.chart.properties.version.description`
```json
"The version of the chart."
```

### `$defs.acquisitionDeployment.properties.managed.properties.network.description`
```json
"What the engine is allowed to reach over the network."
```

### `$defs.acquisitionDeployment.properties.managed.properties.network.properties.egressAllowList.description`
```json
"The addresses that the engine is allowed to reach. All others are to be blocked."
```

### `$defs.acquisitionDeployment.properties.managed.properties.profile.description`
```json
"The size of the engine. The specification does not define the sizes, so they depend on the tool."
```

### `$defs.acquisitionDeployment.properties.managed.properties.secrets.description`
```json
"The secrets that the engine needs."
```

### `$defs.acquisitionDeployment.properties.managed.properties.secrets.items.properties.name.description`
```json
"The name under which the engine finds the secret."
```

### `$defs.acquisitionDeployment.properties.managed.properties.secrets.items.properties.ref.description`
```json
"A reference to the secret, such as vault://kv/airbyte#token. It is never the secret itself."
```

### `$defs.acquisitionDeployment.properties.managed.properties.target.$ref`
```json
"#/$defs/openName"
```

### `$defs.acquisitionDeployment.properties.managed.properties.target.description`
```json
"What the engine is deployed with."
```

### `$defs.acquisitionDeployment.properties.managed.properties.target.examples`
```json
[...4 items...]
```

### `$defs.acquisitionDeployment.properties.managed.properties.values_overlay.description`
```json
"Values that replace the default values of the chart."
```

### `$defs.acquisitionDeployment.properties.mode.description`
```json
"Who runs the engine. embedded: it runs together with the tool that runs the build. bring-your-own: i..."
```

### `$defs.acquisitionImageSignature.properties.publicKey.description`
```json
"The public key for the check, or a reference to it, such as k8s://acme/cosign-pub."
```

### `$defs.acquisitionImageSignature.properties.slsaProvenance.description`
```json
"Whether the image needs a proof of how it was built, in the SLSA format. required: an image without ..."
```

### `$defs.acquisitionImageSignature.properties.verifier.description`
```json
"The tool that checks the signature."
```

### `$defs.acquisitionPattern.properties.airbyte.description`
```json
"Settings for Airbyte, when it is the engine."
```

### `$defs.acquisitionPattern.properties.airbyte.properties.connector_image.description`
```json
"The image of the source connector, such as airbyte/source-postgres."
```

### `$defs.acquisitionPattern.properties.airbyte.properties.deployment.description`
```json
"Where the engine runs."
```

### `$defs.acquisitionPattern.properties.airbyte.properties.image_signature.description`
```json
"How the image of the connector is checked before it runs."
```

### `$defs.acquisitionPattern.properties.airbyte.properties.normalization.description`
```json
"Whether Airbyte also turns the raw records into tables with columns."
```

### `$defs.acquisitionPattern.properties.airbyte.properties.version.description`
```json
"The version of the connector image, such as 3.4.10."
```

### `$defs.acquisitionPattern.properties.catalog.description`
```json
"The catalogs that list the output."
```

### `$defs.acquisitionPattern.properties.concurrency.description`
```json
"What happens when two runs would run at the same time."
```

### `$defs.acquisitionPattern.properties.cost.description`
```json
"A budget for the build, and who pays for it."
```

### `$defs.acquisitionPattern.properties.debezium.description`
```json
"Settings for Debezium, when it is the engine."
```

### `$defs.acquisitionPattern.properties.debezium.properties.connector_class.description`
```json
"The Java class of the connector, such as io.debezium.connector.postgresql.PostgresConnector."
```

### `$defs.acquisitionPattern.properties.debezium.properties.deployment.description`
```json
"Where the engine runs."
```

### `$defs.acquisitionPattern.properties.debezium.properties.snapshot_mode.description`
```json
"When Debezium first reads the tables as they are, before it follows the changes. initial: on the fir..."
```

### `$defs.acquisitionPattern.properties.delivery.description`
```json
"What is promised about the delivery of the records, and what happens to records that cannot be store..."
```

### `$defs.acquisitionPattern.properties.dlt.description`
```json
"Settings for dlt, when it is the engine."
```

### `$defs.acquisitionPattern.properties.dlt.properties.pipeline_name.description`
```json
"The name of the dlt pipeline. dlt keeps its state under this name."
```

### `$defs.acquisitionPattern.properties.dlt.properties.source_module.description`
```json
"The Python file with the source, relative to the folder of the contract."
```

### `$defs.acquisitionPattern.properties.duckdb.description`
```json
"Settings for DuckDB, when it is the engine."
```

### `$defs.acquisitionPattern.properties.duckdb.properties.extensions.description`
```json
"The DuckDB extensions that the build needs, such as httpfs."
```

### `$defs.acquisitionPattern.properties.kafka-connect.description`
```json
"Settings for Kafka Connect, when it is the engine."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.connector_class.description`
```json
"The Java class of the source connector, such as io.confluent.connect.jdbc.JdbcSourceConnector."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.connector_name.description`
```json
"The name of the source connector in Kafka Connect."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.deployment.description`
```json
"Where the engine runs."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.image_signature.description`
```json
"How the image of the connector is checked before it runs."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.schema_registry.properties.auth.description`
```json
"How the connector signs in to the schema registry."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.schema_registry.properties.auth.properties.secretRef.description`
```json
"A reference to the secret for the schema registry, such as env://REGISTRY_CREDENTIALS. It is never t..."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.schema_registry.properties.auth.properties.secretRef.type`
```json
"string"
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.sink_connector_config.description`
```json
"The configuration of the sink connector, written by hand. Each member has the name of a setting of t..."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.sink_connector_name.description`
```json
"The name of the sink connector in Kafka Connect. It writes the records from Kafka into the table."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.streamingSink.properties.autoCreate.description`
```json
"Whether the sink creates a table that does not exist yet."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.streamingSink.properties.commitIntervalMs.description`
```json
"How long to wait between two commits to the table, in milliseconds. A record can be read only after ..."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.streamingSink.properties.controlTopic.description`
```json
"The Kafka topic that the tasks of the sink use to agree on a commit."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.streamingSink.properties.dynamicEnabled.description`
```json
"Whether the value of `routeField` is the name of the table. In the Apache Iceberg sink, a record for..."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.streamingSink.properties.evolveSchema.description`
```json
"Whether the sink changes the table when the records have new fields."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.streamingSink.properties.routeField.description`
```json
"The field of the record that says into which table the record goes."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.streamingSink.properties.upsertMode.description`
```json
"Whether a record is to replace the row with the same key. Not every sink can do this. The Apache Ice..."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.tasks_max.description`
```json
"How many tasks the source connector can run at the same time, at most."
```

### `$defs.acquisitionPattern.properties.lineage.description`
```json
"Whether the build reports where the data comes from and where it goes."
```

### `$defs.acquisitionPattern.properties.lineage.properties.emit.description`
```json
"Whether the build reports its lineage."
```

### `$defs.acquisitionPattern.properties.meltano.description`
```json
"Settings for Meltano, when it is the engine."
```

### `$defs.acquisitionPattern.properties.meltano.properties.deployment.description`
```json
"Where the engine runs."
```

### `$defs.acquisitionPattern.properties.meltano.properties.project_dir.description`
```json
"The folder of the Meltano project."
```

### `$defs.acquisitionPattern.properties.meltano.properties.tap.description`
```json
"The name of the tap, such as tap-postgres. A tap is the program that reads the source."
```

### `$defs.acquisitionPattern.properties.quality.description`
```json
"Checks on the records before they are stored, and signs that something is wrong."
```

### `$defs.acquisitionPattern.properties.schemaEvolution.description`
```json
"What happens when the schema of the source changes. When `policy` and a member such as `onTypeChange..."
```

### `$defs.acquisitionPattern.properties.sink.description`
```json
"The form in which the data is stored. The `binding` of the output says where."
```

### `$defs.acquisitionPattern.properties.source.description`
```json
"Where the data comes from, and how it is read."
```

### `$defs.acquisitionQuality.properties.anomalies.description`
```json
"Signs that something is wrong with a run, compared with earlier runs. A tool reports a sign that it ..."
```

### `$defs.acquisitionQuality.properties.anomalies.items.properties.algorithm.description`
```json
"How the usual value is found, to compare with. ewma: an average in which newer runs count more. iqr:..."
```

### `$defs.acquisitionQuality.properties.anomalies.items.properties.sensitivity.description`
```json
"How easily a difference counts as unusual. The specification does not define a scale, so its meaning..."
```

### `$defs.acquisitionQuality.properties.anomalies.items.properties.severity.description`
```json
"How serious the sign is. When a tool finds a sign with the severity error, the run stops. With `onEr..."
```

### `$defs.acquisitionQuality.properties.anomalies.items.properties.signal.description`
```json
"What is watched. record_count_drop: far fewer records than usual. record_count_surge: far more recor..."
```

### `$defs.acquisitionQuality.properties.gates.description`
```json
"Checks on a record or on a run, made before the data is stored. A tool reports a check that it canno..."
```

### `$defs.acquisitionQuality.properties.gates.items.properties.algorithm.description`
```json
"For row_count_anomaly. How the usual value is found, to compare with. ewma: an average in which newe..."
```

### `$defs.acquisitionQuality.properties.gates.items.properties.column.description`
```json
"The one column that the rule checks, such as for range or regex."
```

### `$defs.acquisitionQuality.properties.gates.items.properties.columns.description`
```json
"The columns that the rule checks, such as for not_null."
```

### `$defs.acquisitionQuality.properties.gates.items.properties.max.description`
```json
"For range: the highest value that is allowed."
```

### `$defs.acquisitionQuality.properties.gates.items.properties.min.description`
```json
"For range: the lowest value that is allowed."
```

### `$defs.acquisitionQuality.properties.gates.items.properties.pattern.description`
```json
"For regex: the regular expression that the text has to match, such as '^[A-Z]{2}$'."
```

### `$defs.acquisitionQuality.properties.gates.items.properties.rule.description`
```json
"What is checked. not_null: the columns have a value. unique: no value comes twice. regex: the text m..."
```

### `$defs.acquisitionQuality.properties.gates.items.properties.sensitivity.description`
```json
"For row_count_anomaly. How easily a difference counts as unusual. The specification does not define ..."
```

### `$defs.acquisitionQuality.properties.gates.items.properties.severity.description`
```json
"How serious a failure is. With error, `onError` says what happens. With warn and info, the failure i..."
```

### `$defs.acquisitionQuality.properties.onError.description`
```json
"What happens when a record does not pass a check with the severity error. route_to_dlq: the record g..."
```

### `$defs.acquisitionSchemaEvolution.properties.onAddedColumn.description`
```json
"What happens when the source has a new column. include: it is added here too. warn: there is a warni..."
```

### `$defs.acquisitionSchemaEvolution.properties.onRemovedColumn.description`
```json
"What happens when a column of the source is gone. drop: it is removed here too. warn: there is a war..."
```

### `$defs.acquisitionSchemaEvolution.properties.onTypeChange.description`
```json
"What happens when the type of a column has changed. cast: the values are converted. warn: there is a..."
```

### `$defs.acquisitionSchemaEvolution.properties.policy.description`
```json
"Which changes of the source are accepted. strict: none, and the run stops. discover_and_freeze: the ..."
```

### `$defs.acquisitionSchemaEvolution.properties.sourceFingerprint.description`
```json
"Whether a fingerprint of the schema of the source is kept. When it differs from the last one, the so..."
```

### `$defs.acquisitionSink.properties.catalog.$ref`
```json
"#/$defs/openName"
```

### `$defs.acquisitionSink.properties.catalog.description`
```json
"The catalog that holds the table."
```

### `$defs.acquisitionSink.properties.catalog.examples`
```json
[...8 items...]
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.audience.not.type`
```json
"string"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.credentialEnv.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.credentialEnv.not.$ref`
```json
"#/$defs/likeASecret"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.oauth2ServerUri.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.oauth2ServerUri.not.type`
```json
"string"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.resource.not.type`
```json
"string"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.scope.not.type`
```json
"string"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.tokenEnv.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.tokenEnv.not.$ref`
```json
"#/$defs/likeASecret"
```

### `$defs.acquisitionSink.properties.format.$ref`
```json
"#/$defs/openName"
```

### `$defs.acquisitionSink.properties.format.description`
```json
"The form in which the data lands."
```

### `$defs.acquisitionSink.properties.format.examples`
```json
[...9 items...]
```

### `$defs.acquisitionSink.properties.partitionBy.description`
```json
"What the stored data is divided by: columns such as record_date, or functions of a column such as da..."
```

### `$defs.acquisitionSource.properties.connection.properties.database.description`
```json
"The name of the database."
```

### `$defs.acquisitionSource.properties.connection.properties.host.description`
```json
"The name or the address of the server."
```

### `$defs.acquisitionSource.properties.connection.properties.instance_url.description`
```json
"The web address of your own instance of a service, such as https://example.my.salesforce.com."
```

### `$defs.acquisitionSource.properties.connection.properties.port.description`
```json
"The port of the server, such as 5432."
```

### `$defs.acquisitionSource.properties.connection.properties.secretRef.pattern`
```json
"^[a-z][a-z0-9_+.-]*://[^\n\r]"
```

### `$defs.acquisitionSource.properties.connection.properties.secretRef.type`
```json
"string"
```

### `$defs.acquisitionSource.properties.connection.properties.uri.description`
```json
"The address of the source as one text, such as a path or a web address. Do not put a secret into it."
```

### `$defs.acquisitionSource.properties.mode.description`
```json
"What a run reads, and what it does with the rows that are there already. full_refresh: it reads ever..."
```

### `$defs.acquisitionSource.properties.reader.description`
```json
"How the files of the source are read."
```

### `$defs.acquisitionSource.properties.reader.properties.format.$ref`
```json
"#/$defs/openName"
```

### `$defs.acquisitionSource.properties.reader.properties.format.description`
```json
"The format of the files that are read."
```

### `$defs.acquisitionSource.properties.reader.properties.format.examples`
```json
[...6 items...]
```

### `$defs.acquisitionSource.properties.reader.properties.options.description`
```json
"Options for reading the files, such as the separator of a CSV file. Which ones there are depends on ..."
```

### `$defs.acquisitionSource.properties.watermark.description`
```json
"How the build knows how far it has read, and how late a row may come."
```

### `$defs.acquisitionSource.properties.watermark.properties.allowedLateness.description`
```json
"How much older than the newest row a row may be and still be on time, such as PT5M."
```

### `$defs.acquisitionSource.properties.watermark.properties.strategy.description`
```json
"What marks how far the build has read. high_water_mark: the highest value so far in the `cursor_fiel..."
```

### `$defs.agentPolicy.properties.allowedModels.items.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.airflowOrchestration.description`
```json
"Settings for Airflow: the DAG, its tasks and what they have in common. A DAG is a workflow in Airflo..."
```

### `$defs.airflowOrchestration.properties.dagConfig.description`
```json
"Settings of the DAG as a whole."
```

### `$defs.airflowOrchestration.properties.dagConfig.properties.catchup.description`
```json
"Whether Airflow also starts the runs that were missed since `startDate`."
```

### `$defs.airflowOrchestration.properties.dagConfig.properties.dagRunTimeout.description`
```json
"The longest time that a run of the DAG may take, such as PT2H."
```

### `$defs.airflowOrchestration.properties.dagConfig.properties.defaultArgs.description`
```json
"Default arguments for the tasks, by their names in Airflow, such as `depends_on_past`. A setting of ..."
```

### `$defs.airflowOrchestration.properties.dagConfig.properties.description.description`
```json
"What the DAG does, in words."
```

### `$defs.airflowOrchestration.properties.dagConfig.properties.endDate.description`
```json
"The last time that the schedule makes a run for, such as 2026-12-31. In Airflow 2, that run can star..."
```

### `$defs.airflowOrchestration.properties.dagConfig.properties.maxActiveRuns.description`
```json
"How many runs of the DAG can be active at the same time, at most."
```

### `$defs.airflowOrchestration.properties.dagConfig.properties.onFailureCallback.description`
```json
"The name of the function that Airflow calls when a run of the DAG fails."
```

### `$defs.airflowOrchestration.properties.dagConfig.properties.onSuccessCallback.description`
```json
"The name of the function that Airflow calls when a run of the DAG succeeds."
```

### `$defs.airflowOrchestration.properties.dagConfig.properties.schedule.description`
```json
"The times when the DAG runs, as a cron expression or a named preset such as '@daily'. '0 5 * * *' is..."
```

### `$defs.airflowOrchestration.properties.dagConfig.properties.slaCallback.description`
```json
"The name of the function that Airflow calls when a task misses its SLA. Airflow 3 has no SLAs any mo..."
```

### `$defs.airflowOrchestration.properties.dagConfig.properties.startDate.description`
```json
"The earliest time that the schedule makes a run for, such as 2026-01-15. In Airflow 2, the first run..."
```

### `$defs.airflowOrchestration.properties.dagId.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.airflowOrchestration.properties.sensors.description`
```json
"Tasks that wait until something is there or has happened, such as a file."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.errorHandling.properties.onError.description`
```json
"What else is done after an error, such as sending a message."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.errorHandling.properties.onError.items.properties.action.description`
```json
"What is done. notify: somebody gets a message. create_incident: an incident is opened. log: the erro..."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.errorHandling.properties.onError.items.properties.channel.description`
```json
"Where the message goes, such as a Slack channel."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.errorHandling.properties.onError.items.properties.severity.description`
```json
"How serious the error is."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.errorHandling.properties.onError.items.properties.when.description`
```json
"When it is done. always: after each error. maxAttemptsExceeded: when the last attempt has failed too..."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.errorHandling.properties.strategy.description`
```json
"How the wait between two attempts changes. fixed: it stays the same. linear_backoff: it grows by the..."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.executionTimeout.description`
```json
"The longest time that one attempt of a task may take, such as PT1H."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.pool.description`
```json
"The Airflow pool of the tasks. A pool limits how many tasks run at the same time."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.priority.description`
```json
"The priority weight of the tasks, for when not all of them can run at once. A higher weight goes fir..."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.queue.description`
```json
"The queue that the tasks wait in. It matters when workers take their tasks from queues, as with the ..."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.retries.description`
```json
"How many more attempts a task gets after its first run failed. The first run does not count: 3 is th..."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.retryDelay.description`
```json
"How long to wait before the next attempt, such as PT5M."
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.triggerRule.description`
```json
"When a task runs, seen from the tasks that it depends on. all_success: all of them succeeded. all_fa..."
```

### `$defs.airflowOrchestration.properties.taskGroups.description`
```json
"Groups of tasks. Airflow shows the tasks of a group together."
```

### `$defs.airflowOrchestration.properties.taskGroups.items.properties.description.description`
```json
"What the group is for, in words."
```

### `$defs.airflowOrchestration.properties.taskGroups.items.properties.groupId.description`
```json
"The id of the group."
```

### `$defs.airflowOrchestration.properties.taskGroups.items.properties.tasks.description`
```json
"The tasks of the group."
```

### `$defs.airflowOrchestration.properties.tasks.description`
```json
"The tasks of the DAG."
```

### `$defs.airflowSensor.description`
```json
"A task that waits until something is there or has happened."
```

### `$defs.airflowSensor.properties.dependencies.description`
```json
"The ids of the tasks that come before the sensor."
```

### `$defs.airflowSensor.properties.mode.description`
```json
"What the sensor does between two checks. poke: it keeps its place on the worker. reschedule: it free..."
```

### `$defs.airflowSensor.properties.params.description`
```json
"The settings of the sensor, such as the path of the file. Its `sensorType` says which ones there are..."
```

### `$defs.airflowSensor.properties.pokInterval.description`
```json
"How long to wait between two checks, in seconds. Airflow calls this poke_interval. The spelling here..."
```

### `$defs.airflowSensor.properties.sensorType.description`
```json
"What the sensor waits for. FileSensor: a file. ExternalTaskSensor: a task, a group of tasks or a run..."
```

### `$defs.airflowSensor.properties.taskId.description`
```json
"The id of the sensor. Tasks that wait for it name it in `dependencies`."
```

### `$defs.airflowSensor.properties.timeout.description`
```json
"How long the sensor waits in all before it gives up, in seconds."
```

### `$defs.airflowTask.description`
```json
"One task of the DAG."
```

### `$defs.airflowTask.properties.accessControl.properties.approvalRequired.description`
```json
"Whether somebody has to approve the task before it runs. A tool that cannot wait for the approval st..."
```

### `$defs.airflowTask.properties.accessControl.properties.approvers.description`
```json
"Who can approve the task."
```

### `$defs.airflowTask.properties.accessControl.properties.requiredRoles.description`
```json
"The roles that a person needs for this task. A tool that cannot check them says so."
```

### `$defs.airflowTask.properties.action.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.airflowTask.properties.costEstimate.properties.budget.properties.alertOnExceed.description`
```json
"Whether somebody is to get a message when the budget is exceeded."
```

### `$defs.airflowTask.properties.costEstimate.properties.budget.properties.monthly.description`
```json
"The budget for one month."
```

### `$defs.airflowTask.properties.costEstimate.properties.budget.properties.stopOnExceed.description`
```json
"Whether the task is to be stopped when the budget is exceeded."
```

### `$defs.airflowTask.properties.costEstimate.properties.compute.description`
```json
"The estimated cost of computing."
```

### `$defs.airflowTask.properties.costEstimate.properties.compute.properties.currency.description`
```json
"The currency of the price, such as EUR."
```

### `$defs.airflowTask.properties.costEstimate.properties.compute.properties.pricePerUnit.description`
```json
"The price of one unit."
```

### `$defs.airflowTask.properties.costEstimate.properties.compute.properties.units.description`
```json
"The number of units, such as hours or credits."
```

### `$defs.airflowTask.properties.costEstimate.properties.storage.description`
```json
"The estimated cost of storage."
```

### `$defs.airflowTask.properties.costEstimate.properties.storage.properties.pricePerUnit.description`
```json
"The price of one unit."
```

### `$defs.airflowTask.properties.costEstimate.properties.storage.properties.units.description`
```json
"The number of units, such as gigabytes."
```

### `$defs.airflowTask.properties.costEstimate.properties.total.description`
```json
"The total estimated cost."
```

### `$defs.airflowTask.properties.dependencies.description`
```json
"The ids of the tasks that this one depends on. They come before it."
```

### `$defs.airflowTask.properties.doc.description`
```json
"A note about the task, as plain text."
```

### `$defs.airflowTask.properties.docMd.description`
```json
"A note about the task, in Markdown."
```

### `$defs.airflowTask.properties.params.description`
```json
"The settings of the task. Its `type` says which ones there are."
```

### `$defs.airflowTask.properties.taskId.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.airflowTask.properties.uiColor.description`
```json
"The background color of the task in Airflow, such as '#e8f7e4'."
```

### `$defs.airflowTask.properties.uiFgcolor.description`
```json
"The color of the text of the task in Airflow, such as '#000000'."
```

### `$defs.airflowTask.properties.xcom.properties.pull.description`
```json
"The values that the task takes from other tasks."
```

### `$defs.airflowTask.properties.xcom.properties.pull.items.properties.dag_id.description`
```json
"The id of the DAG of that task, when it is another DAG."
```

### `$defs.airflowTask.properties.xcom.properties.pull.items.properties.key.description`
```json
"The name of the value to take."
```

### `$defs.airflowTask.properties.xcom.properties.pull.items.properties.map_indexes.description`
```json
"Which copies of the task to take the value from, by their numbers, counted from 0. This is for a tas..."
```

### `$defs.airflowTask.properties.xcom.properties.pull.items.properties.task_id.description`
```json
"The id of the task that passed the value on."
```

### `$defs.airflowTask.properties.xcom.properties.push.description`
```json
"The values that the task passes on to other tasks."
```

### `$defs.airflowTask.properties.xcom.properties.push.items.properties.key.description`
```json
"The name of the value. Another task uses it to find the value."
```

### `$defs.airflowTask.properties.xcom.properties.push.items.properties.serializer.description`
```json
"How the value is turned into bytes to store it. json: as JSON. pickle and cloudpickle: in the format..."
```

### `$defs.airflowTask.properties.xcom.properties.push.items.properties.value.description`
```json
"The value itself."
```

### `$defs.availabilityPct.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.binding.description`
```json
"Where the output is: the platform, the format and the address."
```

### `$defs.binding.properties.extensions`
```json
{
  $ref: "#/$defs/extensions"
  description: "Extensions that belong to this binding."
}
```

### `$defs.binding.properties.format.$ref`
```json
"#/$defs/openName"
```

### `$defs.binding.properties.format.examples`
```json
[...22 items...]
```

### `$defs.binding.properties.icebergConfig.properties.writeVersion.minimum`
```json
1
```

### `$defs.binding.properties.location.description`
```json
"The address of the output on its platform, such as the database, the schema and the table."
```

### `$defs.binding.properties.platform.$ref`
```json
"#/$defs/openName"
```

### `$defs.binding.properties.platform.examples`
```json
[...14 items...]
```

### `$defs.binding.properties.serialization.properties.key.$ref`
```json
"#/$defs/openName"
```

### `$defs.binding.properties.serialization.properties.key.examples`
```json
[...6 items...]
```

### `$defs.binding.properties.serialization.properties.value.$ref`
```json
"#/$defs/openName"
```

### `$defs.binding.properties.serialization.properties.value.examples`
```json
[...6 items...]
```

### `$defs.bindingLocation.properties.branch`
```json
{
  $ref: "#/$defs/oneLine"
  pattern: "[^ \t\n\r]"
  description: "The branch of the data, where a platform or a table format has branches, such as Palantir Foundry an..."
  examples: ["main", "feature/new-prices"]
}
```

### `$defs.bindingLocation.properties.workspace`
```json
{
  $ref: "#/$defs/oneLine"
  pattern: "[^ \t\n\r]"
  description: "The workspace that the output is in, by its name or its id, where a platform has workspaces. In Micr..."
  examples: ["mobility", "11111111-2222-4333-8444-555555555555"]
}
```

### `$defs.build.$comment`
```json
"A build without a pattern counts as hybrid-reference, as in 0.7.7."
```

### `$defs.build.if`
```json
{
  not: {
    required: ["pattern"]
  }
}
```

### `$defs.build.properties.dependencies.items.properties.buildId.description`
```json
"The id of the build that this one depends on."
```

### `$defs.build.properties.dependencies.items.properties.condition.description`
```json
"When this build may run. success: the other build ended without a failure. completion: the other bui..."
```

### `$defs.build.properties.engine.$ref`
```json
"#/$defs/openName"
```

### `$defs.build.properties.engine.examples`
```json
[...14 items...]
```

### `$defs.build.properties.extensions`
```json
{
  $ref: "#/$defs/extensions"
  description: "Extensions that belong to this build."
}
```

### `$defs.build.properties.labels.description`
```json
"Labels of the build, as pairs of a name and a value."
```

### `$defs.build.properties.repository.description`
```json
"Where the code of the build is: a folder, seen from the folder of the contract, or the address of a ..."
```

### `$defs.build.properties.tags.description`
```json
"Tags of the build, for finding and grouping."
```

### `$defs.build.then`
```json
{
  properties: {
    properties: {
      $ref: "#/$defs/hybridReferencePattern"
    }
  }
}
```

### `$defs.buildExecution.properties.notifications.description`
```json
"Who gets a message about a run, and when."
```

### `$defs.buildExecution.properties.orchestration.description`
```json
"The orchestrator that runs this build, and its settings."
```

### `$defs.buildExecution.properties.orchestration.properties.airflow.description`
```json
"Settings for Airflow, when it is the orchestrator."
```

### `$defs.buildExecution.properties.orchestration.properties.dagster.description`
```json
"Settings for Dagster, when it is the orchestrator."
```

### `$defs.buildExecution.properties.orchestration.properties.engine.$ref`
```json
"#/$defs/openName"
```

### `$defs.buildExecution.properties.orchestration.properties.engine.description`
```json
"The orchestrator that runs the build."
```

### `$defs.buildExecution.properties.orchestration.properties.engine.examples`
```json
[...6 items...]
```

### `$defs.buildExecution.properties.orchestration.properties.generateOnChange.description`
```json
"Whether the workflow is generated again when the contract changes."
```

### `$defs.buildExecution.properties.orchestration.properties.mode.description`
```json
"Who writes the workflow for the orchestrator. generated: a tool writes it from the contract. manual:..."
```

### `$defs.buildExecution.properties.orchestration.properties.prefect.description`
```json
"Settings for Prefect, when it is the orchestrator."
```

### `$defs.buildExecution.properties.retries.description`
```json
"How many attempts there are when a run fails, and how long to wait between them."
```

### `$defs.buildExecution.properties.runtime.description`
```json
"Where the build runs, and what it needs there."
```

### `$defs.buildExecution.properties.trigger.description`
```json
"What starts the build, such as a schedule or new data."
```

### `$defs.column.description`
```json
"A column of the output, or a field of a struct inside of a column."
```

### `$defs.column.properties.description.description`
```json
"What the column holds, in words."
```

### `$defs.column.properties.element.description`
```json
"The type of the elements of an array."
```

### `$defs.column.properties.extensions`
```json
{
  $ref: "#/$defs/extensions"
  description: "Extensions that belong to this column."
}
```

### `$defs.column.properties.key.description`
```json
"The type of the keys of a map."
```

### `$defs.column.properties.name.description`
```json
"The name of the column, as a query uses it."
```

### `$defs.column.properties.quality.items.properties.description.description`
```json
"What the rule says, in words."
```

### `$defs.column.properties.quality.items.properties.id.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.column.properties.required.description`
```json
"Whether there must be a value here, so that it is never null."
```

### `$defs.column.properties.type.$ref`
```json
"#/$defs/columnType"
```

### `$defs.column.properties.validationRules.items.properties.constraint.description`
```json
"What is allowed, written as the type of the rule needs it. range: '>= 0 AND <= 100'. regex: a regula..."
```

### `$defs.column.properties.validationRules.items.properties.message.description`
```json
"What a person reads when a value breaks the rule."
```

### `$defs.column.properties.validationRules.items.properties.type.description`
```json
"What the rule is about. range: a lower limit, an upper limit or both. regex: a pattern that the text..."
```

### `$defs.column.properties.value.description`
```json
"The type of the values of a map."
```

### `$defs.columnType`
```json
{
  type: "string"
  pattern: "[^ \t\n\r]"
  not: {
    type: "string"
    pattern: "[\\x00-\\x08\\x0e-\\x1b\\x7f]"
  }
  description: "The type of the column, as the platform writes it. Any text that is not blank and has no control cha..."
  examples: [...11 items...]
}
```

### `$defs.consumeRef.description`
```json
"An input of the data product: an output of another data product that it reads."
```

### `$defs.consumeRef.properties.extensions`
```json
{
  $ref: "#/$defs/extensions"
  description: "Extensions that belong to this input."
}
```

### `$defs.consumeRef.properties.qosExpectations.description`
```json
"The service levels that this product needs from the input. What the publisher promises is written in..."
```

### `$defs.consumeRef.properties.qosExpectations.properties.freshnessMax.description`
```json
"The longest time that this product accepts since the input was last written, such as P1D. The publis..."
```

### `$defs.consumeRef.properties.requiredPolicies.description`
```json
"The policies that the input must have, as a list of names. The schema does not say which names there..."
```

### `$defs.consumeRef.properties.upstreamDigest.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.consumeRef.properties.versionConstraint.description`
```json
"The versions of the upstream contract that this product accepts, such as ^2.0.0."
```

### `$defs.consumerRef.description`
```json
"Something that is built on the data product, such as a dashboard or an application."
```

### `$defs.consumerRef.properties.description.description`
```json
"What the consumer is and what it is used for, in words."
```

### `$defs.consumerRef.properties.extensions`
```json
{
  $ref: "#/$defs/extensions"
  description: "Extensions that belong to this consumer."
}
```

### `$defs.consumerRef.properties.owner.description`
```json
"Who is responsible for this consumer."
```

### `$defs.defaultSLIs.properties.completeness.properties.enabled.description`
```json
"Whether this measurement is made. The default is true."
```

### `$defs.defaultSLIs.properties.completeness.properties.severity.description`
```json
"How serious a broken limit is."
```

### `$defs.defaultSLIs.properties.freshness.properties.enabled.description`
```json
"Whether this measurement is made. The default is true."
```

### `$defs.defaultSLIs.properties.freshness.properties.severity.description`
```json
"How serious a broken limit is."
```

### `$defs.defaultSLIs.properties.latency.properties.enabled.description`
```json
"Whether this measurement is made. The default is true."
```

### `$defs.defaultSLIs.properties.latency.properties.severity.description`
```json
"How serious a broken limit is."
```

### `$defs.docs.description`
```json
"Links to documentation, for people who use the data and for people who look after it."
```

### `$defs.docs.properties.changeLog.description`
```json
"The address of the page that lists the changes."
```

### `$defs.docs.properties.dictionary.description`
```json
"The address of the data dictionary, the page that explains the columns."
```

### `$defs.docs.properties.homepage.description`
```json
"The address of the main page of the documentation."
```

### `$defs.docs.properties.runbook.description`
```json
"The address of the page that says what to do when something goes wrong."
```

### `$defs.dqRule.description`
```json
"One quality rule: what is measured, which value is good enough, and how serious a failure is. An out..."
```

### `$defs.dqRule.properties.description.description`
```json
"What the rule says, in words. For accuracy, these words say when a row is right. When a tool cannot ..."
```

### `$defs.dqRule.properties.id.description`
```json
"Name of the rule. Use a name once in an output, so that a message can point to the rule."
```

### `$defs.dqRule.properties.operator.description`
```json
"How the measured value is compared with threshold. The measured value stands on the left: >= with 0...."
```

### `$defs.dqRule.properties.selector.description`
```json
"What the rule looks at: the name of a column, several names with commas between them, or * for the w..."
```

### `$defs.dqRule.properties.severity.description`
```json
"How serious a failure is. With error and critical, the run counts as failed. With warn and info, the..."
```

### `$defs.dqRule.properties.window.description`
```json
"For freshness: the highest age of the newest value, such as PT6H. Without it, the rule has no limit ..."
```

### `$defs.dqSpec.description`
```json
"What the publisher promises about the quality of the data in this output, and how it is watched."
```

### `$defs.dqSpec.properties.monitoring.description`
```json
"Watching the data between two builds, for example by the platform."
```

### `$defs.dqSpec.properties.monitoring.properties.enabled.description`
```json
"Whether the data is watched. The default is true."
```

### `$defs.dqSpec.properties.monitoring.properties.owner.description`
```json
"The team that looks after the quality of this output."
```

### `$defs.dqSpec.properties.monitoring.properties.window.description`
```json
"The period of the data that one check covers, such as P1D for one day."
```

### `$defs.dqSpec.properties.rules.description`
```json
"The quality rules. Each one is measured by itself. A tool reports a rule that it cannot check as not..."
```

### `$defs.embeddedLogicPattern.properties.labels.description`
```json
"Labels of the logic, as pairs of a name and a value."
```

### `$defs.embeddedLogicPattern.properties.language.$ref`
```json
"#/$defs/openName"
```

### `$defs.embeddedLogicPattern.properties.language.description`
```json
"The language that the logic is written in."
```

### `$defs.embeddedLogicPattern.properties.language.examples`
```json
[...6 items...]
```

### `$defs.embeddedLogicPattern.properties.parameters.description`
```json
"Settings for the engine, such as those of a Flink job. Which ones there are depends on the engine."
```

### `$defs.embeddedLogicPattern.properties.sql.description`
```json
"The logic itself, as text. Most often it is a SQL statement. `language` says which language it is."
```

### `$defs.embeddedLogicPattern.properties.tags.description`
```json
"Tags of the logic, for finding and grouping."
```

### `$defs.environmentConfig.description`
```json
"What differs in one environment, such as dev or prod."
```

### `$defs.environmentConfig.properties.exposes.items.properties.binding.description`
```json
"Where the output is in this environment, such as in another database."
```

### `$defs.environmentConfig.properties.exposes.items.properties.exposeId.description`
```json
"The output that differs in this environment, by its `exposeId`."
```

### `$defs.environmentConfig.properties.exposes.items.properties.extensions`
```json
{
  $ref: "#/$defs/extensions"
  description: "Extensions that belong to the output in this environment."
}
```

### `$defs.environmentConfig.properties.exposes.items.properties.qos.description`
```json
"The service levels of the output in this environment."
```

### `$defs.environmentConfig.properties.extensions`
```json
{
  $ref: "#/$defs/extensions"
  description: "Extensions that belong to the contract in this environment."
}
```

### `$defs.environmentConfig.properties.metadata.properties.owner.description`
```json
"Who is responsible for the data product in this environment."
```

### `$defs.environmentConfig.properties.metadata.properties.owner.properties.email.description`
```json
"The email address of the owner."
```

### `$defs.environmentConfig.properties.metadata.properties.owner.properties.slack.description`
```json
"The Slack channel where the owner can be reached, such as '#bike-data'."
```

### `$defs.environmentConfig.properties.metadata.properties.owner.properties.team.description`
```json
"The name of the team that is responsible."
```

### `$defs.expose.$comment`
```json
"An output of the kind other can have an extension in place of its contract."
```

### `$defs.expose.description`
```json
"An output of the data product: what it is, what the publisher promises about it, and where it is."
```

### `$defs.expose.else`
```json
{
  required: ["contract"]
}
```

### `$defs.expose.if`
```json
{
  required: ["kind", "extensions"]
  properties: {
    kind: {
      const: "other"
    }
  }
}
```

### `$defs.expose.properties.binding.description`
```json
"Where the output is: the platform, the format and the address."
```

### `$defs.expose.properties.contract.description`
```json
"What a consumer can rely on: the columns or the API, and the promises about quality and change. An o..."
```

### `$defs.expose.properties.crawler.properties.schemaChangePolicy.properties.deleteBehavior.description`
```json
"What the crawler does when the data of a table is gone. LOG: it only writes that to the log. DELETE_..."
```

### `$defs.expose.properties.crawler.properties.schemaChangePolicy.properties.updateBehavior.description`
```json
"What the crawler does when the schema has changed. UPDATE_IN_DATABASE: it changes the table in the c..."
```

### `$defs.expose.properties.docs.description`
```json
"Links to the documentation of this output."
```

### `$defs.expose.properties.extensions`
```json
{
  $ref: "#/$defs/extensions"
  description: "Extensions that belong to this output."
}
```

### `$defs.expose.properties.iceberg.properties.compaction.properties.enabled.description`
```json
"Whether small files are put together into bigger ones."
```

### `$defs.expose.properties.kind.description`
```json
"What the output is. table: rows that are stored. view: a query that is read like a table. api: a ser..."
```

### `$defs.expose.properties.lifecycle.description`
```json
"The state of this output, how long its data is kept, and what consumers need to know about its end."
```

### `$defs.expose.properties.observability.description`
```json
"What is measured while this output is in use, and who gets a message when something is wrong."
```

### `$defs.expose.properties.policy.description`
```json
"Who may use this output and how, and how its data is protected."
```

### `$defs.expose.properties.qos.description`
```json
"The service levels that the publisher promises for this output, such as its availability."
```

### `$defs.expose.properties.title.description`
```json
"The name of the output, for people. Consumers and builds refer to its exposeId."
```

### `$defs.expose.properties.version.description`
```json
"The version of this output. The contract as a whole has a version of its own."
```

### `$defs.exposeContract.description`
```json
"What a consumer can rely on: the columns or the API, and the promises about quality and change. It h..."
```

### `$defs.exposeContract.properties.guarantees.description`
```json
"What the publisher promises about changes of this output."
```

### `$defs.exposeContract.properties.guarantees.properties.evolution.description`
```json
"Which changes a consumer has to expect, and which not. additive_columns, additive_fields and additiv..."
```

### `$defs.exposeContract.properties.schemaSignature.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.exposeLifecycle.properties.deprecationPolicy.description`
```json
"What consumers need to know when the output is going to end."
```

### `$defs.exposeLifecycle.properties.deprecationPolicy.properties.contact.description`
```json
"Who answers questions about the end of the output, such as an email address or the name of a team."
```

### `$defs.exposeLifecycle.properties.deprecationPolicy.properties.noticePeriod.description`
```json
"How long before the end of the output its consumers are told, such as P90D."
```

### `$defs.exposeMcp.properties.classification.description`
```json
"What an agent is told about how sensitive the data is."
```

### `$defs.exposeMcp.properties.sampling.description`
```json
"Limits for the sample rows that an agent can read."
```

### `$defs.exposePolicy.description`
```json
"Who may use the output and how, and how its data is protected."
```

### `$defs.exposePolicy.properties.authn.description`
```json
"How a user or a program has to prove who it is. This member states it and does not set it up. oidc: ..."
```

### `$defs.exposePolicy.properties.authz.description`
```json
"Who may read and write the output, and which columns and rows."
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.items.dependentSchemas`
```json
{
  tag: {
    not: {
      required: ["columns"]
    }
  }
}
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.items.properties.tag.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.exposePolicy.properties.authz.properties.readers.description`
```json
"Who may read the output, such as group:analysts. A name here gets this access, within the limits of ..."
```

### `$defs.exposePolicy.properties.authz.properties.rowFilters.items.properties.description.description`
```json
"What the filter is for, in words."
```

### `$defs.exposePolicy.properties.authz.properties.rowFilters.items.properties.name.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.exposePolicy.properties.authz.properties.writers.description`
```json
"Who may write the output, such as the service account of a pipeline. A name here gets this access. A..."
```

### `$defs.exposePolicy.properties.classification.description`
```json
"How sensitive the data of the output is, from Public, the least sensitive, to Restricted, the most s..."
```

### `$defs.exposePolicy.properties.privacy.description`
```json
"How columns are treated before they are stored, which only some builds can do (see `masking`), and a..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.column.description`
```json
"The name of the column to treat."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.keyEnv.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.saltEnv.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.exposePolicy.properties.privacy.properties.rowLevelPolicy.description`
```json
"A condition on the rows of the whole output. It names no principal and is meant for every reader. Wh..."
```

### `$defs.exposeQoS.description`
```json
"Service levels that the publisher promises for this output. They are targets and not measurements."
```

### `$defs.exposeQoS.properties.availability.description`
```json
"The share of the time in which the output can be read, such as 99.9%. The contract does not say over..."
```

### `$defs.exposeQoS.properties.freshnessSLO.description`
```json
"The longest time since the output was last written, whenever somebody reads it. An output that is wr..."
```

### `$defs.exposeQoS.properties.latencyP95.description`
```json
"95 of 100 requests are answered within this time, such as PT2S, or PT0.2S for 200 milliseconds."
```

### `$defs.extensionName`
```json
{
  $ref: "#/$defs/openName"
  maxLength: 128
  description: "The name of an extension. A shared extension has a plain name and is kept with this specification. T..."
  examples: ["com.example.costs"]
}
```

### `$defs.extensions`
```json
{
  type: "object"
  minProperties: 1
  propertyNames: {
    $ref: "#/$defs/extensionName"
  }
  additionalProperties: {
    type: "object"
  }
  description: "Extensions: optional parts that are defined outside of this schema. Each member has the name of an e..."
  ... (1 more)
}
```

### `$defs.hybridReferencePattern.properties.labels.description`
```json
"Labels of the model, as pairs of a name and a value."
```

### `$defs.hybridReferencePattern.properties.materializations.additionalProperties.$ref`
```json
"#/$defs/openName"
```

### `$defs.hybridReferencePattern.properties.materializations.additionalProperties.description`
```json
"How the result of the model is kept."
```

### `$defs.hybridReferencePattern.properties.materializations.additionalProperties.examples`
```json
[...4 items...]
```

### `$defs.hybridReferencePattern.properties.materializations.description`
```json
"How the results are kept. Each member has the name of a model, or of a group of models such as stagi..."
```

### `$defs.hybridReferencePattern.properties.model.description`
```json
"The model that makes the output, by its name or its path, such as a dbt model or a script."
```

### `$defs.hybridReferencePattern.properties.tags.description`
```json
"Tags of the model, for finding and grouping."
```

### `$defs.hybridReferencePattern.properties.vars.description`
```json
"Values for variables that the build uses, such as the variables of dbt. Each member has the name of ..."
```

### `$defs.identifier.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.isoDuration.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.isoDuration.minLength`
```json
2
```

### `$defs.lifecycle.description`
```json
"The state of the data product, how long its data is kept, and what consumers need to know about its ..."
```

### `$defs.lifecycle.properties.deprecationPolicy.description`
```json
"What consumers need to know when the data product is going to end."
```

### `$defs.lifecycle.properties.deprecationPolicy.properties.contact.description`
```json
"Who answers questions about the end of the data product, such as an email address or the name of a t..."
```

### `$defs.lifecycle.properties.deprecationPolicy.properties.noticePeriod.description`
```json
"How long before the end of the data product its consumers are told, such as P90D."
```

### `$defs.lifecycle.properties.retention.description`
```json
"How long the data of the product is kept, such as P7Y. This is a statement and deletes nothing. The ..."
```

### `$defs.likeASecret`
```json
{
  $ref: "#/$defs/oneLine"
  pattern: "(^|_)([0-9][A-Za-z0-9]{19,}|[A-Za-z][0-9][A-Za-z0-9]{18,}|[A-Za-z]{2}[0-9][A-Za-z0-9]{17,}|[A-Za-z]{..."
  description: "A text with a part of 20 or more letters and digits, at least one of them a digit, between underscor..."
}
```

### `$defs.lineage.description`
```json
"Where the data comes from and where it goes."
```

### `$defs.lineage.properties.upstream.items.properties.fieldMappings.items.properties.sourceField.description`
```json
"The name of the field in the input."
```

### `$defs.lineage.properties.upstream.items.properties.fieldMappings.items.properties.targetField.description`
```json
"The name of the field in this data product."
```

### `$defs.lineage.properties.upstream.items.properties.fieldMappings.items.properties.transformation.description`
```json
"How the target field is made from the source field."
```

### `$defs.lineage.properties.upstream.items.properties.fieldMappings.items.properties.transformation.properties.type.description`
```json
"The kind of transformation. direct_mapping: the value is taken as it is. aggregation: several values..."
```

### `$defs.machineLearning.description`
```json
"How the data product is used for machine learning."
```

### `$defs.machineLearning.properties.enabled.description`
```json
"Whether the data product is used for machine learning."
```

### `$defs.machineLearning.properties.framework.$ref`
```json
"#/$defs/openName"
```

### `$defs.machineLearning.properties.framework.description`
```json
"The framework that manages the models."
```

### `$defs.machineLearning.properties.framework.examples`
```json
[...5 items...]
```

### `$defs.machineLearning.properties.models.description`
```json
"The models, with their features and how they are tested."
```

### `$defs.machineLearning.properties.models.items.properties.algorithm.description`
```json
"The algorithm of the model, such as random forest."
```

### `$defs.machineLearning.properties.models.items.properties.name.description`
```json
"The name of the model."
```

### `$defs.machineLearning.properties.models.items.properties.type.description`
```json
"What the model does. classification: it puts things into classes. regression: it predicts a number. ..."
```

### `$defs.machineLearning.properties.models.items.properties.validation.description`
```json
"How the model is tested: the metrics, and the values that they have to reach."
```

### `$defs.machineLearning.properties.models.items.properties.version.description`
```json
"The version of the model, such as 2.1.0."
```

### `$defs.multiStagePattern.properties.labels.description`
```json
"Labels of the stages as a whole, as pairs of a name and a value."
```

### `$defs.multiStagePattern.properties.orchestration.description`
```json
"How the stages run."
```

### `$defs.multiStagePattern.properties.orchestration.properties.parallelism.description`
```json
"How many stages can run at the same time, at most."
```

### `$defs.multiStagePattern.properties.orchestration.properties.retryPolicy.description`
```json
"How many attempts a stage that fails gets, and how long to wait between them."
```

### `$defs.multiStagePattern.properties.stages.description`
```json
"The stages of the build."
```

### `$defs.multiStagePattern.properties.stages.items.properties.dependsOn.description`
```json
"The names of the stages that this one needs. It runs after them."
```

### `$defs.multiStagePattern.properties.stages.items.properties.labels.description`
```json
"Labels of the stage, as pairs of a name and a value."
```

### `$defs.multiStagePattern.properties.stages.items.properties.name.description`
```json
"The name of the stage. Another stage refers to it in dependsOn."
```

### `$defs.multiStagePattern.properties.stages.items.properties.outputs.description`
```json
"What the stage makes: an output of the product, by its exposeId, or a result for a later stage."
```

### `$defs.multiStagePattern.properties.stages.items.properties.pattern.description`
```json
"How the stage is built. hybrid-reference: by a model that is kept elsewhere, such as in a dbt projec..."
```

### `$defs.multiStagePattern.properties.stages.items.properties.properties.description`
```json
"The settings of the stage, such as its SQL."
```

### `$defs.multiStagePattern.properties.stages.items.properties.tags.description`
```json
"Tags of the stage, for finding and grouping."
```

### `$defs.multiStagePattern.properties.tags.description`
```json
"Tags of the stages as a whole, for finding and grouping."
```

### `$defs.nestedType.description`
```json
"A type inside of a column: the element of an array, or the key or the value of a map. It has no name..."
```

### `$defs.nestedType.properties.element.description`
```json
"The type of the elements of an array."
```

### `$defs.nestedType.properties.fields.description`
```json
"The columns inside of a struct, in their order."
```

### `$defs.nestedType.properties.key.description`
```json
"The type of the keys of a map."
```

### `$defs.nestedType.properties.required.description`
```json
"Whether each element, key or value must have a value, so that it is never null."
```

### `$defs.nestedType.properties.type.description`
```json
"The type of the element, the key or the value."
```

### `$defs.nestedType.properties.value.description`
```json
"The type of the values of a map."
```

### `$defs.notification.description`
```json
"A message about a run: how it is sent, to whom and when."
```

### `$defs.notification.properties.condition.description`
```json
"When the message is sent. success: the run ended without a failure. failure: the run failed. always:..."
```

### `$defs.notification.properties.target.description`
```json
"Where the message goes, such as an email address or a Slack channel. The `type` says what is needed ..."
```

### `$defs.notification.properties.type.$ref`
```json
"#/$defs/openName"
```

### `$defs.notification.properties.type.description`
```json
"The channel that the message goes to."
```

### `$defs.notification.properties.type.examples`
```json
[...4 items...]
```

### `$defs.observability.description`
```json
"What is measured while the output is in use, and who gets a message when a service level or a qualit..."
```

### `$defs.observability.properties.alert.properties.channels.description`
```json
"Where these messages go."
```

### `$defs.observability.properties.alert.properties.channels.items.properties.kind.$ref`
```json
"#/$defs/openName"
```

### `$defs.observability.properties.alert.properties.channels.items.properties.kind.description`
```json
"The channel that the message goes to."
```

### `$defs.observability.properties.alert.properties.channels.items.properties.kind.examples`
```json
["log", "file", "webhook"]
```

### `$defs.observability.properties.metrics.description`
```json
"The measurements that the publisher makes."
```

### `$defs.observability.properties.metrics.items.properties.name.description`
```json
"Name of the measurement."
```

### `$defs.observability.properties.metrics.items.properties.source.description`
```json
"Where the value comes from, such as a statistic of the platform or a query."
```

### `$defs.observability.properties.onBreach.description`
```json
"Who gets a message when a service level or a quality rule is broken."
```

### `$defs.observability.properties.onBreach.items.properties.channel.description`
```json
"The place inside the service that gets the message, such as '#data-alerts'."
```

### `$defs.observability.properties.onBreach.items.properties.severity.description`
```json
"How serious the message says it is."
```

### `$defs.observability.properties.onBreach.items.properties.target.description`
```json
"Who gets the message, such as an email address or the name of an on-call service."
```

### `$defs.observability.properties.onBreach.items.properties.type.$ref`
```json
"#/$defs/openName"
```

### `$defs.observability.properties.onBreach.items.properties.type.description`
```json
"The channel that the message goes to."
```

### `$defs.observability.properties.onBreach.items.properties.type.examples`
```json
[...5 items...]
```

### `$defs.observability.properties.onBreach.items.properties.url.description`
```json
"The address that a webhook is sent to. An address that holds a secret does not belong in a contract."
```

### `$defs.oneLine`
```json
{
  type: "string"
  not: {
    type: "string"
    pattern: "[\n\r]"
  }
  description: "A text without a line break. In some languages the end of a pattern, '$', also matches before a line..."
}
```

### `$defs.openName`
```json
{
  $ref: "#/$defs/oneLine"
  pattern: "^[A-Za-z0-9][A-Za-z0-9._-]*$"
  description: "The name of something that this specification does not define, such as a platform or a format. It be..."
}
```

### `$defs.orchestration.description`
```json
"The orchestrator that runs the data product, and its settings."
```

### `$defs.orchestration.properties.airflow.description`
```json
"Settings for Airflow, when it is the orchestrator."
```

### `$defs.orchestration.properties.dagster.description`
```json
"Settings for Dagster, when it is the orchestrator."
```

### `$defs.orchestration.properties.engine.$ref`
```json
"#/$defs/openName"
```

### `$defs.orchestration.properties.engine.description`
```json
"The orchestrator that runs the product."
```

### `$defs.orchestration.properties.engine.examples`
```json
[...6 items...]
```

### `$defs.orchestration.properties.generateOnChange.description`
```json
"Whether the workflow is generated again when the contract changes."
```

### `$defs.orchestration.properties.mode.description`
```json
"Who writes the workflow for the orchestrator. generated: a tool writes it from the contract. manual:..."
```

### `$defs.orchestration.properties.prefect.description`
```json
"Settings for Prefect, when it is the orchestrator."
```

### `$defs.packaging.properties.containers.propertyNames`
```json
{
  $ref: "#/$defs/openName"
  examples: [...6 items...]
}
```

### `$defs.retention.properties.dlq.description`
```json
"How long the records in the dead-letter queue are kept. These are records that were not loaded, for ..."
```

### `$defs.retention.properties.lineage.description`
```json
"How long the lineage events are kept. They say which run read and wrote which data. The default is P..."
```

### `$defs.retention.properties.runLogs.description`
```json
"How long the logs of the runs are kept. The default is P90D."
```

### `$defs.retention.properties.runState.description`
```json
"How long the records of past runs are kept, such as when a run started and how it ended. The default..."
```

### `$defs.retryPolicy.description`
```json
"What happens after a failure: how many attempts there are, and how long to wait between them."
```

### `$defs.retryPolicy.properties.backoffStrategy.description`
```json
"How the wait between two attempts changes. fixed: it stays the same. linear: it grows by the same am..."
```

### `$defs.retryPolicy.properties.initialDelay.description`
```json
"How long to wait before the second attempt, such as PT60S."
```

### `$defs.retryPolicy.properties.maxAttempts.description`
```json
"The number of attempts, at most. The first run counts too: 3 is the first run and up to two more."
```

### `$defs.retryPolicy.properties.maxDelay.description`
```json
"The longest wait between two attempts, such as PT10M."
```

### `$defs.runtime.description`
```json
"Where the build runs, and what it needs there."
```

### `$defs.runtime.properties.environment.description`
```json
"Environment variables for the build, as pairs of a name and a value."
```

### `$defs.runtime.properties.executor.description`
```json
"The Airflow executor, which says where Airflow runs the tasks. LocalExecutor: on the machine of the ..."
```

### `$defs.runtime.properties.platform.$ref`
```json
"#/$defs/openName"
```

### `$defs.runtime.properties.platform.description`
```json
"The platform that the build runs on."
```

### `$defs.runtime.properties.platform.examples`
```json
[...14 items...]
```

### `$defs.runtime.properties.resources.description`
```json
"What the build needs from the platform, such as processor cores and memory."
```

### `$defs.runtime.properties.resources.properties.cpu.description`
```json
"The number of processor cores, such as '2'."
```

### `$defs.runtime.properties.resources.properties.disk.description`
```json
"The disk space, such as '20Gi'."
```

### `$defs.runtime.properties.resources.properties.memory.description`
```json
"The memory, such as '8Gi'."
```

### `$defs.runtime.properties.timeout.description`
```json
"The longest time that a run may take, such as PT30M."
```

### `$defs.schemaEvolution.description`
```json
"How the schema of the data may change, and how a change is announced and approved."
```

### `$defs.schemaEvolution.properties.changePolicy.description`
```json
"How a change of the schema is announced and approved."
```

### `$defs.semanticModel.properties.dimensions.items.properties.description.description`
```json
"What the dimension stands for, in words."
```

### `$defs.semanticModel.properties.entities.items.properties.description.description`
```json
"What the entity stands for, in words."
```

### `$defs.semanticModel.properties.measures.items.properties.description.description`
```json
"What the measure means, in words."
```

### `$defs.semanticModel.properties.measures.items.properties.nonAdditiveDimension.properties.name.description`
```json
"The name of that dimension, as in `dimensions`, such as snapshot_date. It is a dimension of the type..."
```

### `$defs.semver.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.sovereignty.properties.regulatoryFramework.items.$ref`
```json
"#/$defs/openName"
```

### `$defs.sovereignty.properties.regulatoryFramework.items.description`
```json
"A law or a set of rules about data."
```

### `$defs.sovereignty.properties.regulatoryFramework.items.examples`
```json
[...10 items...]
```

### `$defs.sovereignty.properties.transferMechanisms.items.$ref`
```json
"#/$defs/openName"
```

### `$defs.sovereignty.properties.transferMechanisms.items.description`
```json
"A legal basis for sending data to another country."
```

### `$defs.sovereignty.properties.transferMechanisms.items.examples`
```json
[...6 items...]
```

### `$defs.tags.items.$ref`
```json
"#/$defs/oneLine"
```

### `$defs.teamMember.properties.email.description`
```json
"The email address of the member."
```

### `$defs.transformation.description`
```json
"One step of the older list `transformations`."
```

### `$defs.transformation.properties.name.description`
```json
"The name of the step."
```

### `$defs.trigger.description`
```json
"What starts the build. `type` says which kind of start it is, and the other members hold its setting..."
```

### `$defs.trigger.properties.condition.description`
```json
"A condition for the start of the build, as text. How it is written depends on the tool."
```

### `$defs.trigger.properties.datasetsOperator.description`
```json
"How many of the `datasets` must be updated before the build starts. all: each of them. any: at least..."
```

### `$defs.trigger.properties.event.description`
```json
"The event that starts the build. Which events there are depends on the platform."
```

### `$defs.trigger.properties.schedule.description`
```json
"The times when the build runs, as a cron expression or a named preset such as '@daily'. '0 5 * * *' ..."
```

### `$defs.trigger.properties.timezone.description`
```json
"The time zone of the schedule, such as Europe/Zurich."
```

### `if`
```json
{
  anyOf: [{"required": ["exposes"], "properties": {"exposes": {"type": "array", "contains": {"required": ["kind", "extensions"], "properties": {"kind": {"const": "other"}}, "not": {"required": ["contract"]}}}}}, {"required": ["build"], "properties": {"build": {"type": "object", "required": ["pattern", "properties", "extensions"], "properties": {"pattern": {"const": "embedded-logic"}, "properties": {"not": {"required": ["sql"]}}}}}}, {"required": ["builds"], "properties": {"builds": {"type": "array", "contains": {"type": "object", "required": ["pattern", "properties", "extensions"], "properties": {"pattern": {"const": "embedded-logic"}, "properties": {"not": {"required": ["sql"]}}}}}}}]
}
```

### `properties.consumes.description`
```json
"The inputs of the data product that come from other data products. Each one names a product and one ..."
```

### `properties.docs.description`
```json
"Links to the documentation of the data product."
```

### `properties.exposes.description`
```json
"The outputs of the data product: what others can use, such as a table, an API or a stream. There is ..."
```

### `properties.fluidVersion.$ref`
```json
"#/$defs/oneLine"
```

### `properties.lifecycle.description`
```json
"The state of the data product, how long its data is kept, and what consumers need to know about its ..."
```

### `properties.metadata.description`
```json
"Facts about the data product as a whole, such as who owns it, which layer it belongs to and how sens..."
```

### `properties.metadata.properties.createdAt.description`
```json
"When the data product was created, such as 2024-03-15T09:00:00Z. The contract can be newer."
```

### `properties.metadata.properties.owner.description`
```json
"Who is responsible for the data product. The schema requires none of the members. Name at least the ..."
```

### `properties.metadata.properties.owner.properties.email.description`
```json
"The email address of the owner."
```

### `properties.metadata.properties.owner.properties.slack.description`
```json
"The Slack channel where the owner can be reached, such as '#bike-data'."
```

### `properties.metadata.properties.owner.properties.team.description`
```json
"The name of the team that is responsible."
```

### `properties.metadata.properties.provenance.properties.generated_by.properties.command.description`
```json
"The command that was run, such as 'fluid forge'."
```

### `properties.metadata.properties.provenance.properties.generated_by.properties.tool.description`
```json
"The name of the tool, such as fluid-cli."
```

### `properties.metadata.properties.provenance.properties.generated_by.properties.version.description`
```json
"The version of the tool."
```

### `properties.name.description`
```json
"The name of the data product, for people. A reference to the product uses its id."
```

### `properties.requiredExtensions`
```json
{
  type: "array"
  minItems: 1
  uniqueItems: true
  items: {
    $ref: "#/$defs/extensionName"
  }
  description: "The extensions that must not be ignored. A tool that does not know one of them must not act on this ..."
  ... (1 more)
}
```

### `then`
```json
{
  required: ["requiredExtensions"]
}
```

## ❌ Removed Properties

### `$defs.acquisitionCatalog.properties.register.items.enum`
```json
[...6 items...]
```

### `$defs.acquisitionCatalog.properties.register.items.type`
```json
"string"
```

### `$defs.acquisitionDelivery.properties.dlq.properties.sink.properties.format.enum`
```json
["parquet", "json", "ndjson"]
```

### `$defs.acquisitionDelivery.properties.dlq.properties.sink.properties.format.type`
```json
"string"
```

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

### `$defs.acquisitionDeployment.properties.managed.properties.target.enum`
```json
[...4 items...]
```

### `$defs.acquisitionDeployment.properties.managed.properties.target.type`
```json
"string"
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.schema_registry.properties.auth.properties.secretRef.$ref`
```json
"#/$defs/secretRef"
```

### `$defs.acquisitionSink.properties.catalog.enum`
```json
[...8 items...]
```

### `$defs.acquisitionSink.properties.catalog.type`
```json
"string"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.credentialEnv.not.pattern`
```json
"(?:^|_)(?=[A-Za-z]*[0-9])[A-Za-z0-9]{20,}(?:_|$)"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.credentialEnv.type`
```json
"string"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.oauth2ServerUri.type`
```json
"string"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.tokenEnv.not.pattern`
```json
"(?:^|_)(?=[A-Za-z]*[0-9])[A-Za-z0-9]{20,}(?:_|$)"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.tokenEnv.type`
```json
"string"
```

### `$defs.acquisitionSink.properties.changes`
```json
{
  type: "string"
  enum: ["append", "apply"]
  description: "NEW in v0.7.7: what a change-data-capture build's Iceberg sink does with each change event. append: ..."
}
```

### `$defs.acquisitionSink.properties.format.enum`
```json
[...9 items...]
```

### `$defs.acquisitionSink.properties.format.type`
```json
"string"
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

### `$defs.acquisitionSource.properties.reader.properties.format.enum`
```json
[...6 items...]
```

### `$defs.acquisitionSource.properties.reader.properties.format.type`
```json
"string"
```

### `$defs.agentPolicy.properties.allowedModels.items.type`
```json
"string"
```

### `$defs.airflowOrchestration.properties.dagId.minLength`
```json
1
```

### `$defs.airflowOrchestration.properties.dagId.type`
```json
"string"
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

### `$defs.airflowTask.properties.action.type`
```json
"string"
```

### `$defs.airflowTask.properties.taskId.minLength`
```json
1
```

### `$defs.airflowTask.properties.taskId.type`
```json
"string"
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

### `$defs.availabilityPct.type`
```json
"string"
```

### `$defs.binding.properties.format.enum`
```json
[...22 items...]
```

### `$defs.binding.properties.format.type`
```json
"string"
```

### `$defs.binding.properties.icebergConfig.properties.writeVersion.enum`
```json
[1, 2]
```

### `$defs.binding.properties.platform.enum`
```json
[...12 items...]
```

### `$defs.binding.properties.platform.type`
```json
"string"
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

### `$defs.binding.properties.serialization.properties.key.enum`
```json
[...6 items...]
```

### `$defs.binding.properties.serialization.properties.key.type`
```json
"string"
```

### `$defs.binding.properties.serialization.properties.value.enum`
```json
[...6 items...]
```

### `$defs.binding.properties.serialization.properties.value.type`
```json
"string"
```

### `$defs.build.properties.engine.anyOf`
```json
[{"enum": ["dbt", "sql", "python", "spark", "glue", "custom", "duckdb", "airbyte", "meltano", "dlt", "kafka-connect", "debezium", "flink", "lakeflow"]}, {"pattern": "^dbt-[a-z0-9]+([_-][a-z0-9]+)*$"}]
```

### `$defs.build.properties.engine.type`
```json
"string"
```

### `$defs.buildExecution.properties.orchestration.properties.engine.enum`
```json
[...6 items...]
```

### `$defs.buildExecution.properties.orchestration.properties.engine.type`
```json
"string"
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

### `$defs.column.properties.quality.items.properties.id.type`
```json
"string"
```

### `$defs.column.properties.sharedAttribute`
```json
{
  type: "string"
  pattern: "^[A-Za-z][A-Za-z0-9_.]*$"
  description: "NEW in v0.7.7: The attribute this column carries with every other column of the contract that names ..."
}
```

### `$defs.column.properties.type.anyOf`
```json
[{"type": "string", "enum": ["string", "text", "varchar", "varchar2", "nvarchar", "char", "nchar", "character", "clob", "int", "integer", "int2", "int4", "int8", "int16", "int32", "int64", "tinyint", "smallint", "mediumint", "bigint", "long", "longint", "serial", "bigserial", "float", "float4", "float8", "float32", "float64", "double", "real", "decimal", "dec", "numeric", "number", "bignumeric", "money", "boolean", "bool", "bit", "date", "time", "datetime", "datetime2", "smalldatetime", "timestamp", "timestamptz", "timestamp_tz", "timestamp_ntz", "timestamp_ltz", "timestampntz", "interval", "year", "variant", "object", "array", "struct", "map", "record", "row", "json", "jsonb", "super", "binary", "varbinary", "bytes", "blob", "bytea", "raw", "geography", "geometry", "geom", "point", "uuid", "uniqueidentifier", "guid", "enum", "hll"]}, {"type": "string", "pattern": "^\\s*(?:[eE][nN][uU][mM]\\s*\\(\\s*(?:(?:'(?:[^'\\x00-\\x1f\\x7f-\\x9f]|'')*'|\"(?:[^\"\\x00-\\x1f\\x7f-\\x9f]|\"\")*\"|[0-9A-Za-z\u0130\u0131\u212a\u017f_\\-]+(?:\\s+[0-9A-Za-z\u0130\u0131\u212a\u017f_\\-]+)*)\\s*(?:,\\s*(?:'(?:[^'\\x00-\\x1f\\x7f-\\x9f]|'')*'|\"(?:[^\"\\x00-\\x1f\\x7f-\\x9f]|\"\")*\"|[0-9A-Za-z\u0130\u0131\u212a\u017f_\\-]+(?:\\s+[0-9A-Za-z\u0130\u0131\u212a\u017f_\\-]+)*)\\s*)*)?\\)|([sS\u017f][tT][rR][iI\u0130\u0131][nN][gG]|[tT][eE][xX][tT]|[vV][aA][rR][cC][hH][aA][rR]|[vV][aA][rR][cC][hH][aA][rR]2|[nN][vV][aA][rR][cC][hH][aA][rR]|[cC][hH][aA][rR]|[nN][cC][hH][aA][rR]|[cC][hH][aA][rR][aA][cC][tT][eE][rR]|[cC][lL][oO][bB]|[iI\u0130\u0131][nN][tT]|[iI\u0130\u0131][nN][tT][eE][gG][eE][rR]|[iI\u0130\u0131][nN][tT]2|[iI\u0130\u0131][nN][tT]4|[iI\u0130\u0131][nN][tT]8|[iI\u0130\u0131][nN][tT]16|[iI\u0130\u0131][nN][tT]32|[iI\u0130\u0131][nN][tT]64|[tT][iI\u0130\u0131][nN][yY][iI\u0130\u0131][nN][tT]|[sS\u017f][mM][aA][lL][lL][iI\u0130\u0131][nN][tT]|[mM][eE][dD][iI\u0130\u0131][uU][mM][iI\u0130\u0131][nN][tT]|[bB][iI\u0130\u0131][gG][iI\u0130\u0131][nN][tT]|[lL][oO][nN][gG]|[lL][oO][nN][gG][iI\u0130\u0131][nN][tT]|[sS\u017f][eE][rR][iI\u0130\u0131][aA][lL]|[bB][iI\u0130\u0131][gG][sS\u017f][eE][rR][iI\u0130\u0131][aA][lL]|[fF][lL][oO][aA][tT]|[fF][lL][oO][aA][tT]4|[fF][lL][oO][aA][tT]8|[fF][lL][oO][aA][tT]32|[fF][lL][oO][aA][tT]64|[dD][oO][uU][bB][lL][eE]|[rR][eE][aA][lL]|[dD][oO][uU][bB][lL][eE]\\s+[pP][rR][eE][cC][iI\u0130\u0131][sS\u017f][iI\u0130\u0131][oO][nN]|[dD][eE][cC][iI\u0130\u0131][mM][aA][lL]|[dD][eE][cC]|[nN][uU][mM][eE][rR][iI\u0130\u0131][cC]|[nN][uU][mM][bB][eE][rR]|[bB][iI\u0130\u0131][gG][nN][uU][mM][eE][rR][iI\u0130\u0131][cC]|[mM][oO][nN][eE][yY]|[bB][oO][oO][lL][eE][aA][nN]|[bB][oO][oO][lL]|[bB][iI\u0130\u0131][tT]|[dD][aA][tT][eE]|[tT][iI\u0130\u0131][mM][eE]|[dD][aA][tT][eE][tT][iI\u0130\u0131][mM][eE]|[dD][aA][tT][eE][tT][iI\u0130\u0131][mM][eE]2|[sS\u017f][mM][aA][lL][lL][dD][aA][tT][eE][tT][iI\u0130\u0131][mM][eE]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP][tT][zZ]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP]_[tT][zZ]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP]_[nN][tT][zZ]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP]_[lL][tT][zZ]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP][nN][tT][zZ]|[tT][iI\u0130\u0131][mM][eE][sS\u017f][tT][aA][mM][pP]\\s+[wW][iI\u0130\u0131][tT][hH]([oO][uU][tT])?\\s+[tT][iI\u0130\u0131][mM][eE]\\s+[zZ][oO][nN][eE]|[iI\u0130\u0131][nN][tT][eE][rR][vV][aA][lL]|[yY][eE][aA][rR]|[vV][aA][rR][iI\u0130\u0131][aA][nN][tT]|[oO][bB][jJ][eE][cC][tT]|[aA][rR][rR][aA][yY]|[sS\u017f][tT][rR][uU][cC][tT]|[mM][aA][pP]|[rR][eE][cC][oO][rR][dD]|[rR][oO][wW]|[jJ][sS\u017f][oO][nN]|[jJ][sS\u017f][oO][nN][bB]|[sS\u017f][uU][pP][eE][rR]|[bB][iI\u0130\u0131][nN][aA][rR][yY]|[vV][aA][rR][bB][iI\u0130\u0131][nN][aA][rR][yY]|[bB][yY][tT][eE][sS\u017f]|[bB][lL][oO][bB]|[bB][yY][tT][eE][aA]|[rR][aA][wW]|[gG][eE][oO][gG][rR][aA][pP][hH][yY]|[gG][eE][oO][mM][eE][tT][rR][yY]|[gG][eE][oO][mM]|[pP][oO][iI\u0130\u0131][nN][tT]|[uU][uU][iI\u0130\u0131][dD]|[uU][nN][iI\u0130\u0131][qQ][uU][eE][iI\u0130\u0131][dD][eE][nN][tT][iI\u0130\u0131][fF][iI\u0130\u0131][eE][rR]|[gG][uU][iI\u0130\u0131][dD]|[eE][nN][uU][mM]|[hH][lL][lL])(\\s*\\([0-9A-Za-z\u0130\u0131\u212a\u017f_,\\s'\"\\-]*\\))?)\\s*$"}]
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

### `$defs.consumeRef.properties.upstreamDigest.type`
```json
"string"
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

### `$defs.embeddedLogicPattern.properties.language.enum`
```json
[...6 items...]
```

### `$defs.embeddedLogicPattern.properties.language.type`
```json
"string"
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

### `$defs.exposeContract.properties.schemaSignature.type`
```json
"string"
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.items.oneOf`
```json
[{"required": ["columns"]}, {"required": ["tag"]}]
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.items.properties.tag.type`
```json
"string"
```

### `$defs.exposePolicy.properties.authz.properties.rowFilters.items.properties.name.type`
```json
"string"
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

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.keyEnv.type`
```json
"string"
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

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.saltEnv.type`
```json
"string"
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

### `$defs.hybridReferencePattern.properties.materializations.additionalProperties.enum`
```json
[...4 items...]
```

### `$defs.hybridReferencePattern.properties.materializations.additionalProperties.type`
```json
"string"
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

### `$defs.identifier.type`
```json
"string"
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

### `$defs.isoDuration.type`
```json
"string"
```

### `$defs.machineLearning.properties.framework.enum`
```json
[...5 items...]
```

### `$defs.machineLearning.properties.framework.type`
```json
"string"
```

### `$defs.multiStagePattern.properties.stages.items.properties.pattern.default`
```json
"hybrid-reference"
```

### `$defs.notification.properties.type.enum`
```json
[...4 items...]
```

### `$defs.notification.properties.type.type`
```json
"string"
```

### `$defs.observability.properties.alert.properties.channels.items.properties.kind.enum`
```json
["log", "file", "webhook"]
```

### `$defs.observability.properties.alert.properties.channels.items.properties.kind.type`
```json
"string"
```

### `$defs.observability.properties.onBreach.items.properties.type.enum`
```json
[...5 items...]
```

### `$defs.observability.properties.onBreach.items.properties.type.type`
```json
"string"
```

### `$defs.orchestration.properties.engine.enum`
```json
[...6 items...]
```

### `$defs.orchestration.properties.engine.type`
```json
"string"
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

### `$defs.runtime.properties.platform.enum`
```json
[...12 items...]
```

### `$defs.runtime.properties.platform.type`
```json
"string"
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

### `$defs.semanticRelationship.properties.minChildren`
```json
{
  type: "integer"
  minimum: 0
  default: 0
  description: "NEW in v0.7.7: The least number of rows of the declaring expose (the many side) that each row of the..."
}
```

### `$defs.semver.type`
```json
"string"
```

### `$defs.sovereignty.properties.regulatoryFramework.items.enum`
```json
[...10 items...]
```

### `$defs.sovereignty.properties.regulatoryFramework.items.type`
```json
"string"
```

### `$defs.sovereignty.properties.transferMechanisms.items.enum`
```json
[...6 items...]
```

### `$defs.sovereignty.properties.transferMechanisms.items.type`
```json
"string"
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

### `$defs.tags.items.type`
```json
"string"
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

### `properties.fluidVersion.enum`
```json
[...5 items...]
```

### `properties.fluidVersion.type`
```json
"string"
```

### `properties.privacy`
```json
{
  $ref: "#/$defs/privacyPolicy"
  description: "NEW in v0.7.7: The owner's rules for any release of this product's records: the privacy unit, the mo..."
}
```

## 📝 Modified Properties

### `$defs.accessPolicy.properties.grants.items.properties.resources.description`

**Before:**
```json
"Resources this grant applies to. JSONPath expressions referencing exposes[] items. If omitted, appli..."
```

**After:**
```json
"The exposes that this grant is about, as JSONPath expressions over `exposes[]`. Without this member,..."
```

### `$defs.accessPolicy.properties.grants.items.properties.resources.examples`

**Before:**
```json
["$.exposes[?(@.exposeId=='customer_table')]", "$.exposes[?(@.kind=='table')]"]
```

**After:**
```json
[["$.exposes[?(@.exposeId=='customer_table')]"], ["$.exposes[?(@.exposeId=='customer_table')]", "$.exposes[?(@.exposeId=='order_table')]"]]
```

### `$defs.acquisitionPattern.description`

**Before:**
```json
"NEW in v0.7.3: Source-aligned acquisition pattern. The build ingests data from an external system (n..."
```

**After:**
```json
"Source-aligned acquisition: the build takes data in from an external system and does not transform i..."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.iceberg_sink_enabled.description`

**Before:**
```json
"Opt-in: derive the Iceberg sink connector config. Defaults OFF when a hand-written sink_connector_co..."
```

**After:**
```json
"Whether the configuration of the Iceberg sink connector is derived from the contract. When a hand-wr..."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.schema_registry.description`

**Before:**
```json
"Confluent-compatible Schema Registry config. When ``url`` is set, the runner injects ``key.converter..."
```

**After:**
```json
"Settings of a Confluent-compatible schema registry. When `url` is set, the connector uses the Avro c..."
```

### `$defs.acquisitionPattern.properties.kafka-connect.properties.streamingSink.description`

**Before:**
```json
"Optional Iceberg streaming-sink tuning (RFC \u00a76.2). All keys optional."
```

**After:**
```json
"Tuning of the Iceberg streaming sink. All members are optional."
```

### `$defs.acquisitionPattern.properties.preLand.description`

**Before:**
```json
"Hooks of an acquisition build on the duckdb engine; any other build that names one is refused. dlp_s..."
```

**After:**
```json
"Extra steps of an acquisition build, for an engine that can run them, such as duckdb. A tool refuses..."
```

### `$defs.acquisitionSink.properties.catalogAuth.description`

**Before:**
```json
"NEW in v0.7.6: How the Iceberg sink config forge-cli DERIVES (kafka-connect with sink.format iceberg..."
```

**After:**
```json
"How the Iceberg sink of a kafka-connect or debezium build signs in to an Iceberg REST catalog (rest,..."
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.audience.not.pattern`

**Before:**
```json
"\\$\\{|[\\x00-\\x1f\\x7f]|^\\s*env:"
```

**After:**
```json
"\\$\\{|[\\x00-\\x1f\\x7f]|^[ \t\n\r]*env:"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.credentialEnv.description`

**Before:**
```json
"type oauth2: the NAME of the environment variable holding client_id:client_secret (Iceberg splits it..."
```

**After:**
```json
"For `type` oauth2: the name of the environment variable that holds client_id:client_secret. Iceberg ..."
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.credentialEnv.pattern`

**Before:**
```json
"^[A-Za-z_][A-Za-z0-9_]*(?![\\s\\S])"
```

**After:**
```json
"^[A-Za-z_][A-Za-z0-9_]*$"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.oauth2ServerUri.description`

**Before:**
```json
"type oauth2: absolute URL starting with a lowercase http:// or https:// of the identity provider's t..."
```

**After:**
```json
"For `type` oauth2: the token endpoint of the identity provider, such as <keycloak>/realms/<realm>/pr..."
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.oauth2ServerUri.not.pattern`

**Before:**
```json
"\\$\\{|[\\x00-\\x1f\\x7f]|^\\s*env:"
```

**After:**
```json
"\\$\\{|[\\x00-\\x1f\\x7f]|^[ \t\n\r]*env:"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.oauth2ServerUri.pattern`

**Before:**
```json
"^https?://[^\\s/?#@]+(?:[/?#]\\S*)?$"
```

**After:**
```json
"^https?://[^ \t\n\r/?#@]+([/?#][^ \t\n\r]*)?$"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.resource.not.pattern`

**Before:**
```json
"\\$\\{|[\\x00-\\x1f\\x7f]|^\\s*env:"
```

**After:**
```json
"\\$\\{|[\\x00-\\x1f\\x7f]|^[ \t\n\r]*env:"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.scope.description`

**Before:**
```json
"type oauth2: the OAuth2 scope to request (Iceberg's default, catalog, is not one most identity provi..."
```

**After:**
```json
"For `type` oauth2: the OAuth2 scope to request. Iceberg's default scope, catalog, is not one that mo..."
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.scope.not.pattern`

**Before:**
```json
"\\$\\{|[\\x00-\\x1f\\x7f]|^\\s*env:"
```

**After:**
```json
"\\$\\{|[\\x00-\\x1f\\x7f]|^[ \t\n\r]*env:"
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.tokenEnv.description`

**Before:**
```json
"type bearer: the NAME of the environment variable holding the bearer token. Emitted as token=env:<NA..."
```

**After:**
```json
"For `type` bearer: the name of the environment variable that holds the bearer token. Give the name, ..."
```

### `$defs.acquisitionSink.properties.catalogAuth.properties.tokenEnv.pattern`

**Before:**
```json
"^[A-Za-z_][A-Za-z0-9_]*(?![\\s\\S])"
```

**After:**
```json
"^[A-Za-z_][A-Za-z0-9_]*$"
```

### `$defs.acquisitionSource.properties.connection.description`

**Before:**
```json
"Connection details. Use ${VAR} placeholders for env values; use secretRef for credentials. Inline se..."
```

**After:**
```json
"How to connect to the source. Use ${VAR} placeholders for values from the environment, and `secretRe..."
```

### `$defs.acquisitionSource.properties.connection.properties.schema.description`

**Before:**
```json
"NEW in v0.7.3: Default schema/namespace within the source database to read from. Maps to engine-spec..."
```

**After:**
```json
"The default schema or namespace in the source database to read from. To read several schemas, use `s..."
```

### `$defs.acquisitionSource.properties.connection.properties.schemas.description`

**Before:**
```json
"NEW in v0.7.3: Multi-schema variant of ``schema``. When both are set, ``schemas`` wins and ``schema`..."
```

**After:**
```json
"The schemas to read, when there is more than one. Every schema in the list is read, also by an engin..."
```

### `$defs.acquisitionSource.properties.connection.properties.secretRef.description`

**Before:**
```json
"Reference to the connection's secret in the configured store, e.g. vault://kv/orgs/acme/pg#password ..."
```

**After:**
```json
"Names the place where the secret of the connection is, such as vault://kv/orgs/acme/pg#password or e..."
```

### `$defs.acquisitionSource.properties.connection.properties.user.description`

**Before:**
```json
"NEW in v0.7.3: Username/principal for SQL- or REST-style sources. Required by most database drivers ..."
```

**After:**
```json
"The username or principal for SQL-style or REST-style sources. Most database drivers, such as those ..."
```

### `$defs.agentPolicy.description`

**Before:**
```json
"NEW in v0.7.1: AI/LLM usage governance. Controls which AI models can consume data and defines usage ..."
```

**After:**
```json
"Governance of AI and LLM use. It controls which AI models can consume data and the limits of that us..."
```

### `$defs.agentPolicy.properties.allowedModels.items.pattern`

**Before:**
```json
"^[a-z0-9][a-z0-9-_.]*[a-z0-9]$|^[a-z0-9]$"
```

**After:**
```json
"^[a-z0-9][a-z0-9_.-]*[a-z0-9]$|^[a-z0-9]$"
```

### `$defs.airflowOrchestration.properties.dagId.description`

**Before:**
```json
"The Airflow DAG id, exactly as Airflow spells it. The ASCII part of Airflow's rule: letters (either ..."
```

**After:**
```json
"The id of the Airflow DAG: letters, digits, underscore, dot and dash. Airflow itself takes at most 2..."
```

### `$defs.airflowOrchestration.properties.dagId.pattern`

**Before:**
```json
"^[A-Za-z0-9_.-]+(?![\\s\\S])"
```

**After:**
```json
"^[A-Za-z0-9_.-]+$"
```

### `$defs.airflowOrchestration.properties.taskDefaults.properties.errorHandling.description`

**Before:**
```json
"NEW in v0.7.0: Enhanced error categorization and handling"
```

**After:**
```json
"How errors of a task are categorized and handled."
```

### `$defs.airflowSensor.properties.sensorType.enum`

**Before:**
```json
[...7 items...]
```

**After:**
```json
[...8 items...]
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

### `$defs.airflowTask.properties.action.description`

**Before:**
```json
"NEW in v0.7.0: Provider action when type=provider_action. Format: service.operation (e.g., s3.ensure..."
```

**After:**
```json
"The action of the provider when `type` is provider_action. The format is service.operation (e.g., s3..."
```

### `$defs.airflowTask.properties.buildStepRef.description`

**Before:**
```json
"NEW in v0.7.0: Reference to transformation step in builds[].transformations[]. Links orchestration t..."
```

**After:**
```json
"Reference to a transformation step in builds[].transformations[]. It links the task to that step."
```

### `$defs.airflowTask.properties.costEstimate.properties.alertThreshold.description`

**Before:**
```json
"NEW in v0.7.0: Alert if actual > threshold * estimate (e.g., 1.5 = 150%)"
```

**After:**
```json
"Alert when the actual cost is more than this number times the estimate (e.g., 1.5 = 150%)."
```

### `$defs.airflowTask.properties.costEstimate.properties.budget.description`

**Before:**
```json
"NEW in v0.7.0: Budget enforcement"
```

**After:**
```json
"The budget and what happens when it is exceeded."
```

### `$defs.airflowTask.properties.costEstimate.properties.trackActual.description`

**Before:**
```json
"NEW in v0.7.0: Track actual costs vs estimate"
```

**After:**
```json
"Whether the actual cost is tracked against the estimate."
```

### `$defs.airflowTask.properties.dataProductDependencies.description`

**Before:**
```json
"NEW in v0.7.0: Tasks can declare dependencies on other data products with version constraints and fr..."
```

**After:**
```json
"Other data products that the task depends on, with version constraints and freshness requirements."
```

### `$defs.airflowTask.properties.operator.description`

**Before:**
```json
"DEPRECATED in v0.7.0: Use 'type' instead. Maintained for backward compatibility with v0.6.1 contract..."
```

**After:**
```json
"Deprecated: use `type`. It still works, and each value stands for one type, such as FluidExecuteOper..."
```

### `$defs.airflowTask.properties.produces.description`

**Before:**
```json
"NEW in v0.7.0: Declares what exposes[] this task produces. Enables automatic dataset registration an..."
```

**After:**
```json
"The exposes[] that this task produces. It allows datasets to be registered and lineage to be tracked..."
```

### `$defs.airflowTask.properties.provider.description`

**Before:**
```json
"NEW in v0.7.0: Provider name when type=provider_action. Examples: aws, gcp, azure, snowflake, databr..."
```

**After:**
```json
"The provider when `type` is provider_action. Examples: aws, gcp, azure, snowflake, databricks."
```

### `$defs.airflowTask.properties.taskId.description`

**Before:**
```json
"The Airflow task id, exactly as Airflow spells it. The ASCII part of Airflow's rule: letters (either..."
```

**After:**
```json
"The id of the Airflow task: letters, digits, underscore, dot and dash. Airflow itself takes at most ..."
```

### `$defs.airflowTask.properties.taskId.pattern`

**Before:**
```json
"^[A-Za-z0-9_.-]+(?![\\s\\S])"
```

**After:**
```json
"^[A-Za-z0-9_.-]+$"
```

### `$defs.airflowTask.properties.type.description`

**Before:**
```json
"NEW in v0.7.0: Simplified task type taxonomy. Replaces 'operator' field (backward compatible). Types..."
```

**After:**
```json
"The type of the task, one of the values listed here. It replaces the `operator` field, which still w..."
```

### `$defs.availabilityPct.pattern`

**Before:**
```json
"^(100(\\.0+)?|\\d{2}(\\.\\d+)?|\\d{1}\\d(\\.\\d+)?)%$"
```

**After:**
```json
"^(100(\\.0+)?|[0-9]{2}(\\.[0-9]+)?)%$"
```

### `$defs.binding.allOf`

**Before:**
```json
[{"if": {"properties": {"platform": {"const": "gcp"}}, "required": ["platform"]}, "then": {"properties": {"encryption": {"properties": {"kms": {"not": {"pattern": "^(alias/|arn:)"}}}}, "principals": {"additionalProperties": {"anyOf": [{"type": "string", "pattern": "^(user|group|serviceAccount|domain):.+$"}, {"type": "array", "items": {"type": "string", "pattern": "^(user|group|serviceAccount|domain):.+$"}}]}}}}}, {"if": {"properties": {"platform": {"const": "aws"}}, "required": ["platform"]}, "then": {"properties": {"encryption": {"properties": {"kms": {"not": {"pattern": "^projects/"}}}}, "principals": {"additionalProperties": {"anyOf": [{"type": "string", "pattern": "^arn:aws[a-z0-9-]*:iam::"}, {"type": "array", "items": {"type": "string", "pattern": "^arn:aws[a-z0-9-]*:iam::"}}]}}}}}, {"description": "binding.properties.topic is the Kafka topic block on a Kafka topic binding only. On every other binding the member holds any value.", "if": {"required": ["platform", "format"], "properties": {"platform": {"const": "kafka"}, "format": {"const": "kafka_topic"}}}, "then": {"properties": {"properties": {"properties": {"topic": {"type": "object", "description": "NEW in v0.7.7: The Kafka topic this expose is, on a Kafka binding (platform: kafka, format: kafka_topic). `fluid apply --provider kafka` creates the topic through OpenTofu with these settings, the name being binding.location.topic (else the exposeId). partitions has no default: a topic created with one partition by omission is a production surprise. `lifecycle.retention` becomes the topic's retention.ms only with `lifecycle.expire: true`, the rule that decides when forge deletes data elsewhere. config holds any other topic setting as strings; the settings this block types (partitions, replication.factor, cleanup.policy, retention.ms) are refused there.", "required": ["partitions"], "additionalProperties": false, "properties": {"partitions": {"type": "integer", "minimum": 1, "description": "Number of partitions. Raising it updates the topic in place; lowering it replaces the topic, which the data-loss gate stops unless --allow-data-loss."}, "replicationFactor": {"type": "integer", "anyOf": [{"const": -1}, {"minimum": 1}], "description": "Replicas per partition, or -1 for the broker's default (Kafka 2.4 and later). Unset is -1."}, "cleanupPolicy": {"type": "string", "enum": ["delete", "compact", "compact,delete"], "description": "cleanup.policy: delete for facts, compact for a change stream keyed by its entity. Unset leaves the broker's default."}, "key": {"type": "array", "minItems": 1, "uniqueItems": true, "items": {"type": "string", "minLength": 1}, "description": "The record key's columns, names from contract.schema. Checked against the schema; a key subject is not registered in this release."}, "config": {"type": "object", "additionalProperties": {"type": "string"}, "description": "Further topic settings, name to string value (min.insync.replicas, segment.ms). Not partitions, replication.factor, cleanup.policy or retention.ms."}}}}}}}}]
```

**After:**
```json
[{"if": {"properties": {"platform": {"const": "gcp"}}, "required": ["platform"]}, "then": {"properties": {"encryption": {"properties": {"kms": {"not": {"pattern": "^(alias/|arn:)"}}}}, "principals": {"additionalProperties": {"anyOf": [{"$ref": "#/$defs/oneLine", "pattern": "^(user|group|serviceAccount|domain):[^\n\r]"}, {"type": "array", "items": {"$ref": "#/$defs/oneLine", "pattern": "^(user|group|serviceAccount|domain):[^\n\r]"}}]}}}}}, {"if": {"properties": {"platform": {"const": "aws"}}, "required": ["platform"]}, "then": {"properties": {"encryption": {"properties": {"kms": {"not": {"pattern": "^projects/"}}}}, "principals": {"additionalProperties": {"anyOf": [{"type": "string", "pattern": "^arn:aws[a-z0-9-]*:iam::"}, {"type": "array", "items": {"type": "string", "pattern": "^arn:aws[a-z0-9-]*:iam::"}}]}}}}}]
```

### `$defs.binding.properties.encryption.description`

**Before:**
```json
"NEW in v0.7.6: Encryption at rest for an AWS S3 binding or a GCP BigQuery binding. Absent: nothing i..."
```

**After:**
```json
"Encryption at rest for an AWS S3 binding or a GCP BigQuery binding. When the block is absent, the cl..."
```

### `$defs.binding.properties.encryption.properties.kms.anyOf`

**Before:**
```json
[...4 items...]
```

**After:**
```json
[...4 items...]
```

### `$defs.binding.properties.encryption.properties.kms.description`

**Before:**
```json
"NEW in v0.7.6: The KMS key the bucket's objects are encrypted with (SSE-KMS with an S3 Bucket Key). ..."
```

**After:**
```json
"The KMS key that the stored data is encrypted with. 'product' is the default, 'none' keeps the defau..."
```

### `$defs.binding.properties.format.description`

**Before:**
```json
"Binding format. NEW in v0.7.5: 'pgvector_table' — a pgvector embeddings table target for the vector ..."
```

**After:**
```json
"The form in which the platform holds or serves the output."
```

### `$defs.binding.properties.packaging.description`

**Before:**
```json
"NEW in v0.7.6: Per-exposure packaging override — key-wise precedence over the contract-wide top-leve..."
```

**After:**
```json
"Packaging for this output only. It wins key by key over the top-level `packaging` block of the contr..."
```

### `$defs.binding.properties.platform.description`

**Before:**
```json
"Target platform. NEW in v0.7.5: 'pgvector' for the vector/embeddings output port (pgvector-on-Postgr..."
```

**After:**
```json
"The platform that stores or serves the output. A service of a cloud provider goes under the name of ..."
```

### `$defs.binding.properties.principals.description`

**Before:**
```json
"NEW in v0.7.6: Maps the contract's LOGICAL principals (accessPolicy.grants[].principal and exposes[]..."
```

**After:**
```json
"Maps the logical principals of the contract to their identities on the platform of this binding, so ..."
```

### `$defs.binding.properties.serialization.description`

**Before:**
```json
"NEW in v0.7.6: How message VALUES (and keys) are serialized on the wire. A Kafka binding today decla..."
```

**After:**
```json
"How message values and keys are serialized on the wire. A consumer needs this to read a Kafka topic,..."
```

### `$defs.binding.properties.vectorConfig.description`

**Before:**
```json
"NEW in v0.7.5: vector / embeddings output-port configuration (platform 'pgvector', format 'pgvector_..."
```

**After:**
```json
"Vector and embeddings settings of the output, for platform 'pgvector' and format 'pgvector_table'. I..."
```

### `$defs.binding.properties.vectorConfig.properties.dimensions.description`

**Before:**
```json
"Embedding vector width (e.g. 1536 for OpenAI text-embedding-3-small, 1024 for Cohere embed-english-l..."
```

**After:**
```json
"The width of the embedding vectors, such as 768 or 1536. In pgvector it is the size of the column ty..."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.bucketPolicy.description`

**Before:**
```json
"NEW in v0.7.6: Which grants[] principals get a statement in the aws_s3_bucket_policy emitted beside ..."
```

**After:**
```json
"Which principals of grants[] also get a statement in the S3 bucket policy (s3:ListBucket and s3:GetB..."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.grants.description`

**Before:**
```json
"Principal-based LF grants on this exposure's database/table. Each entry maps a principal to a permis..."
```

**After:**
```json
"AWS Lake Formation grants on the database or table of this expose. Each entry gives a principal a se..."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.grants.items.properties.columns.description`

**Before:**
```json
"Optional column-level restriction. When set, the grant is emitted against aws_lakeformation_permissi..."
```

**After:**
```json
"Limits the grant to these columns: the principal can read only them."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.grants.items.properties.excludedColumns.description`

**Before:**
```json
"Opposite of columns: every column EXCEPT these is granted. Maps to table_with_columns.excluded_colum..."
```

**After:**
```json
"The opposite of `columns`: the grant covers every column except these. Do not set both `columns` and..."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.grants.items.properties.permissions.description`

**Before:**
```json
"LF permissions granted. Valid values per the hashicorp/aws aws_lakeformation_permissions resource."
```

**After:**
```json
"The Lake Formation permissions that are granted."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.grants.items.properties.permissionsWithGrantOption.description`

**Before:**
```json
"Subset of permissions the principal can re-grant. Maps to aws_lakeformation_permissions.permissions_..."
```

**After:**
```json
"The permissions that the principal can also grant to others. A subset of `permissions`."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.maskedViews.description`

**Before:**
```json
"Where the protected Glue Data Catalog views of the expose's masked columns come from (NEW in v0.7.6)..."
```

**After:**
```json
"The protected views of the masked columns of this expose in the AWS Glue Data Catalog. Lake Formatio..."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.registerLocation.description`

**Before:**
```json
"Whether the binding's S3 location is registered with Lake Formation, which it has to be before Lake ..."
```

**After:**
```json
"Whether the S3 location of the binding is registered with AWS Lake Formation. Only then can Lake For..."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.rowFilter.description`

**Before:**
```json
"Row-level (and optionally column-level) filter applied to all reads of this table via LF. Emitted as..."
```

**After:**
```json
"A filter on the rows, and optionally the columns, that applies to all reads of this table through La..."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.rowFilter.properties.rowExpression.description`

**Before:**
```json
"PartiQL-flavoured row predicate. ``ALL`` lets every row through (use when only column filtering is i..."
```

**After:**
```json
"A row predicate in the style of PartiQL. `ALL` lets every row through, for a filter on columns only."
```

### `$defs.bindingGovernance.properties.lakeFormation.properties.tags.description`

**Before:**
```json
"LF-tag (TBAC) associations applied to this table, as tag key to value. Emitted as aws_lakeformation_..."
```

**After:**
```json
"LF-tags (tag-based access control) on this table, as tag key to value. A key with an empty value is ..."
```

### `$defs.bindingLocation.properties.catalog.description`

**Before:**
```json
"NEW in v0.7.5: The Iceberg catalog that owns this table: glue, rest, lakekeeper, polaris, unity, nes..."
```

**After:**
```json
"The Iceberg catalog that owns this table. On an Iceberg expose, it is one of glue, rest, lakekeeper,..."
```

### `$defs.bindingLocation.properties.confluent_role_arn.description`

**Before:**
```json
"NEW in v0.7.5: ARN of the pre-created AWS IAM role Confluent Tableflow assumes (byob_aws). Its trust..."
```

**After:**
```json
"The ARN of the AWS IAM role that Confluent Tableflow assumes to write to your own bucket. Create the..."
```

### `$defs.bindingLocation.properties.environment_id.description`

**Before:**
```json
"NEW in v0.7.5: Confluent Cloud environment id (env-xxxxx) for the Tableflow emitter."
```

**After:**
```json
"The id of the Confluent Cloud environment (env-xxxxx), used for Confluent Tableflow."
```

### `$defs.bindingLocation.properties.external_schema.description`

**Before:**
```json
"NEW in v0.7.5: Redshift external (Spectrum) schema name created over a Glue database via the redshif..."
```

**After:**
```json
"The name of the Amazon Redshift external (Spectrum) schema that is created over an AWS Glue database..."
```

### `$defs.bindingLocation.properties.glue_database.description`

**Before:**
```json
"NEW in v0.7.5: Glue Data Catalog database that backs the Redshift external schema."
```

**After:**
```json
"The AWS Glue Data Catalog database behind the Amazon Redshift external schema."
```

### `$defs.bindingLocation.properties.host.description`

**Before:**
```json
"NEW in v0.7.6: Host or endpoint; for a Kafka binding, the bootstrap servers. The ODCS server mapper ..."
```

**After:**
```json
"The host or endpoint. For a Kafka binding, the bootstrap servers. It is usually set per environment ..."
```

### `$defs.bindingLocation.properties.iam_role_arn.description`

**Before:**
```json
"NEW in v0.7.5: ARN of the IAM role attached to the Redshift Serverless namespace / used by the redsh..."
```

**After:**
```json
"The ARN of the IAM role that is attached to the Amazon Redshift Serverless namespace and is used to ..."
```

### `$defs.bindingLocation.properties.kafka_cluster_id.description`

**Before:**
```json
"NEW in v0.7.5: Confluent Cloud Kafka cluster id (lkc-xxxxx) the Tableflow topic belongs to."
```

**After:**
```json
"The id of the Confluent Cloud Kafka cluster (lkc-xxxxx) that the Tableflow topic belongs to."
```

### `$defs.bindingLocation.properties.namespace.description`

**Before:**
```json
"NEW in v0.7.5: Amazon Redshift Serverless namespace name \u2014 maps to aws_redshiftserverless_namespace."
```

**After:**
```json
"The name of the Amazon Redshift Serverless namespace."
```

### `$defs.bindingLocation.properties.partitionBy.description`

**Before:**
```json
"NEW in v0.7.5: Iceberg partition columns, a FLUID abstraction over the Iceberg PARTITIONED BY / Part..."
```

**After:**
```json
"The columns that an Iceberg table is partitioned by (`iceberg.tables.default-partition-by`).

On a B..."
```

### `$defs.bindingLocation.properties.stream.description`

**Before:**
```json
"NEW in v0.7.5: AWS Kinesis Data Stream name — maps to aws_kinesis_stream in the streaming IaC emitte..."
```

**After:**
```json
"The name of the Amazon Kinesis data stream."
```

### `$defs.bindingLocation.properties.uri.description`

**Before:**
```json
"NEW in v0.7.5: REST Iceberg catalog endpoint URL — the canonical Iceberg REST 'uri' property (maps t..."
```

**After:**
```json
"The URL of the Iceberg REST catalog, the Iceberg `uri` property (`iceberg.catalog.uri`)."
```

### `$defs.bindingLocation.properties.warehouse.description`

**Before:**
```json
"NEW in v0.7.5: Iceberg warehouse — the canonical Iceberg REST 'warehouse' property (maps to iceberg...."
```

**After:**
```json
"The Iceberg REST `warehouse` property (`iceberg.catalog.warehouse`). For an object store catalog it ..."
```

### `$defs.bindingLocation.properties.workgroup.description`

**Before:**
```json
"NEW in v0.7.5: Amazon Redshift Serverless workgroup name \u2014 maps to aws_redshiftserverless_workgroup."
```

**After:**
```json
"The name of the Amazon Redshift Serverless workgroup."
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

### `$defs.build.properties.capabilities.description`

**Before:**
```json
"Capabilities the build asks for (acquisition pattern). Validation enforces capabilities ⊆ runner.dec..."
```

**After:**
```json
"The capabilities that the build asks for, for the acquisition pattern. The engine of the build must ..."
```

### `$defs.build.properties.engine.description`

**Before:**
```json
"Build/ingestion engine. Transformation engines: dbt, sql, python, spark, glue, custom. Adapter-quali..."
```

**After:**
```json
"The engine that runs the build. An adapter of dbt is written dbt-<adapter>, such as dbt-glue or dbt-..."
```

### `$defs.build.properties.pattern.description`

**Before:**
```json
"Build pattern: hybrid-reference (dbt-style), embedded-logic (raw SQL/code), multi-stage (complex pip..."
```

**After:**
```json
"Build pattern: hybrid-reference (dbt-style), embedded-logic (raw SQL/code), multi-stage (complex pip..."
```

### `$defs.column.properties.fields.description`

**Before:**
```json
"Typed child columns of a struct/row/record."
```

**After:**
```json
"The columns inside of a struct, in their order. Each is a column like any other."
```

### `$defs.column.properties.quality.description`

**Before:**
```json
"NEW in v0.7.6: Column-level data quality rules, in ODCS's own shape — the array that is written stra..."
```

**After:**
```json
"Data quality rules of the column, in the shape of ODCS v3.1.0 (`schema[].properties[].quality[]`). A..."
```

### `$defs.column.properties.quality.items.properties.id.description`

**Before:**
```json
"Stable rule identifier, unique within this column's rules. The pattern is ODCS `$defs.StableId`. Rul..."
```

**After:**
```json
"A stable identifier of the rule, unique among the rules of this column. The pattern is ODCS `$defs.S..."
```

### `$defs.column.properties.type.description`

**Before:**
```json
"Column data type. Accepts a canonical FLUID/SQL type name (case-insensitive) or a parameterized form..."
```

**After:**
```json
"The type of the values."
```

### `$defs.consumeRef.properties.contractId.description`

**Before:**
```json
"NEW in v0.7.6: The upstream contract's OWN id, for an upstream that has one of its own — a product n..."
```

**After:**
```json
"The upstream contract's own id, for an upstream that has one, such as a product not built with FLUID..."
```

### `$defs.consumeRef.properties.contractVersion.description`

**Before:**
```json
"NEW in v0.7.6: The exact upstream contract version this product was built and tested against, within..."
```

**After:**
```json
"The exact version of the upstream contract that this product was built and tested against. It is the..."
```

### `$defs.consumeRef.properties.upstreamDigest.description`

**Before:**
```json
"Cross-mesh only. The contract digest this product was composed against, as sha256:<64 hex>. `fluid a..."
```

**After:**
```json
"Only for an input from another mesh, and required when upstreamWorkspace is set. The digest of the c..."
```

### `$defs.consumeRef.properties.upstreamDigest.pattern`

**Before:**
```json
"^sha256:[0-9a-f]{64}$"
```

**After:**
```json
"^(sha256:[0-9a-f]{64}|sha384:[0-9a-f]{96}|sha512:[0-9a-f]{128})$"
```

### `$defs.consumerRef.properties.exposeIds.description`

**Before:**
```json
"Which output ports this consumer reads. Absent = all exposes. When the consumer states an audience o..."
```

**After:**
```json
"Which output ports this consumer reads. Absent = all exposes."
```

### `$defs.consumerRef.properties.type.enum`

**Before:**
```json
[...5 items...]
```

**After:**
```json
[...7 items...]
```

### `$defs.defaultSLIs.description`

**Before:**
```json
"Default SLI trio that CLI can auto-generate based on expose kind."
```

**After:**
```json
"Three usual measurements that a tool can add by itself: freshness, completeness and latency. Their l..."
```

### `$defs.defaultSLIs.properties.completeness.description`

**Before:**
```json
"Default completeness SLI configuration."
```

**After:**
```json
"The measurement of the share of values that are present."
```

### `$defs.defaultSLIs.properties.completeness.properties.threshold.description`

**Before:**
```json
"Completeness threshold (auto-set by kind: table=0.95, stream=0.99)"
```

**After:**
```json
"The lowest share, from 0 to 1. Usual limits are 0.95 for a table and 0.99 for a stream."
```

### `$defs.defaultSLIs.properties.enabled.description`

**Before:**
```json
"Enable auto-generation of default SLIs."
```

**After:**
```json
"Whether a tool adds them. The default is true."
```

### `$defs.defaultSLIs.properties.freshness.description`

**Before:**
```json
"Default freshness SLI configuration."
```

**After:**
```json
"The measurement of the age of the data."
```

### `$defs.defaultSLIs.properties.freshness.properties.threshold.description`

**Before:**
```json
"Freshness threshold (auto-set by kind: table=PT6H, stream=PT1M, api=PT1S)"
```

**After:**
```json
"The highest age. Usual limits are PT6H for a table, PT1M for a stream and PT1S for an API."
```

### `$defs.defaultSLIs.properties.latency.description`

**Before:**
```json
"Default latency SLI configuration."
```

**After:**
```json
"The measurement of the time until a request is answered."
```

### `$defs.defaultSLIs.properties.latency.properties.percentile.description`

**Before:**
```json
"Latency percentile to measure."
```

**After:**
```json
"Which share of the requests has to be within the limit, in percent. The default is 95."
```

### `$defs.defaultSLIs.properties.latency.properties.threshold.description`

**Before:**
```json
"P95 latency threshold (auto-set by kind: api=PT200MS, table=PT5S, stream=PT100MS)"
```

**After:**
```json
"The longest time, such as PT5S for a table or PT0.2S for an API."
```

### `$defs.descriptionObject.description`

**Before:**
```json
"NEW in v0.7.6: The structured form of the root `description`. The three field names are Bitol's — OD..."
```

**After:**
```json
"The structured form of the root `description`, with `purpose`, `usage` and `limitations`. The three ..."
```

### `$defs.dqRule.properties.threshold.description`

**Before:**
```json
"The bound the rule measures against. For a condition: the share of covered rows that satisfy check, ..."
```

**After:**
```json
"The number that the measured value is compared with. For completeness, uniqueness, valid_values and ..."
```

### `$defs.dqRule.properties.type.description`

**Before:**
```json
"The kind of rule. NEW in v0.7.7: condition, a FLUID SQL/1 predicate (check) that each covered row, o..."
```

**After:**
```json
"What is measured. completeness: the share of rows in which the column has a value. uniqueness: the n..."
```

### `$defs.dqRule.properties.type.enum`

**Before:**
```json
[...9 items...]
```

**After:**
```json
[...8 items...]
```

### `$defs.expose.properties.kind.enum`

**Before:**
```json
[...13 items...]
```

**After:**
```json
[...12 items...]
```

### `$defs.expose.properties.mcp.description`

**Before:**
```json
"NEW in v0.7.4: Declares this expose as agent-consumable over MCP, with per-expose overrides for the ..."
```

**After:**
```json
"Declares that AI agents can consume this expose over the Model Context Protocol (MCP), with settings..."
```

### `$defs.expose.properties.semantics.description`

**Before:**
```json
"NEW in v0.7.2: Semantic model definition mapping physical columns to business concepts. Defines enti..."
```

**After:**
```json
"Semantic model that maps physical columns to business concepts. It defines entities, measures, dimen..."
```

### `$defs.exposeContract.properties.id.description`

**Before:**
```json
"NEW in v0.7.6: An explicit, stable contract id, used verbatim as the ODCS `id` and as the ODPS outpu..."
```

**After:**
```json
"An explicit, stable contract id, used as it is as the ODCS `id` and as the ODPS output port `contrac..."
```

### `$defs.exposeContract.properties.schemaPolicy.description`

**Before:**
```json
"NEW in v0.7.3: Schema evolution policy. strict = fail on any schema change; discover_and_freeze = ca..."
```

**After:**
```json
"Schema evolution policy. strict = fail on any schema change; discover_and_freeze = capture from sour..."
```

### `$defs.exposeContract.properties.schemaSignature.description`

**Before:**
```json
"Hash of canonical schema/OpenAPI. Used by contract-tests gates."
```

**After:**
```json
"A hash of the schema or the OpenAPI document in canonical form: the algorithm, a colon and the hash ..."
```

### `$defs.exposeContract.properties.schemaSignature.pattern`

**Before:**
```json
"^sha256:[0-9a-fA-F]{64}$"
```

**After:**
```json
"^(sha256:[0-9a-fA-F]{64}|sha384:[0-9a-fA-F]{96}|sha512:[0-9a-fA-F]{128})$"
```

### `$defs.exposeLifecycle.description`

**Before:**
```json
"NEW in v0.7.6: An expose's lifecycle. The same fields as the contract-root lifecycle, plus `expire`,..."
```

**After:**
```json
"The lifecycle of an expose: the same fields as the lifecycle at the root of the contract, plus `expi..."
```

### `$defs.exposeLifecycle.properties.expire.description`

**Before:**
```json
"NEW in v0.7.6: Delete stored data once it is older than `retention`. Default false, so a contract th..."
```

**After:**
```json
"Delete stored data once it is older than `retention`. The default is false, so a retention period al..."
```

### `$defs.exposeLifecycle.properties.retention.description`

**Before:**
```json
"How long this expose's data is kept (ISO-8601 duration, e.g. P30D, P7Y). A declaration unless `expir..."
```

**After:**
```json
"How long the data of this expose is kept (ISO-8601 duration, e.g. P30D, P7Y). It is only a declarati..."
```

### `$defs.exposeMcp.description`

**Before:**
```json
"NEW in v0.7.4: Per-expose overrides for the MCP output-port server — sampling caps + classification...."
```

**After:**
```json
"Settings of this expose for agents that read it over MCP: sampling limits and classification. A bloc..."
```

### `$defs.exposePolicy.properties.agentPolicy.description`

**Before:**
```json
"NEW in v0.7.1: AI/LLM usage governance - controls which AI models can consume this data and for what..."
```

**After:**
```json
"Governance of AI and LLM use: which AI models can consume this data and for what purposes."
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.description`

**Before:**
```json
"Column-level access control. A column named in any restriction is restricted; a restriction names it..."
```

**After:**
```json
"Column-level access control. A column that any restriction names is restricted. 'deny': the principa..."
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.items.properties.access.description`

**Before:**
```json
"deny: the principal may not read the columns. allow: only the principals an allow names may read the..."
```

**After:**
```json
"deny: the principal may not read the columns. allow: only the principals that an allow names may rea..."
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.items.properties.columns.description`

**Before:**
```json
"Columns of this expose's schema. A restriction names its columns here or selects them with tag, neve..."
```

**After:**
```json
"Columns of this expose's schema. A restriction names its columns here or selects them with tag, neve..."
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.items.properties.mask.description`

**Before:**
```json
"The masking rule an access: mask restriction applies, required with it and refused without it. last_..."
```

**After:**
```json
"The masking rule of a restriction with `access: mask`. It is required with that access and refused w..."
```

### `$defs.exposePolicy.properties.authz.properties.columnRestrictions.items.properties.tag.description`

**Before:**
```json
"Selects the columns instead of listing them: every column of this expose's schema whose tags hold th..."
```

**After:**
```json
"Selects the columns instead of listing them: every column of this expose's schema whose tags hold th..."
```

### `$defs.exposePolicy.properties.authz.properties.rowFilters.description`

**Before:**
```json
"Row-level access control (NEW in v0.7.6). Each filter lets its principal read only the rows its wher..."
```

**After:**
```json
"Row-level access control. Each filter lets its principal read only the rows that its `where` predica..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.description`

**Before:**
```json
"Columns to treat before they land. The DuckDB acquisition runner rewrites each named column inside t..."
```

**After:**
```json
"Columns to treat before they land. This is for an acquisition build with an engine that can do it, s..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.description`

**Before:**
```json
"Strategy parameters. The runner accepts exactly these keys and refuses any other, including a litera..."
```

**After:**
```json
"Parameters of the strategy. The listed keys name secrets by environment variable and set what `mask`..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.keepFirst.description`

**Before:**
```json
"NEW in v0.7.6: mask only. Leading characters left as they are."
```

**After:**
```json
"For mask only. The number of leading characters that stay as they are."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.keepLast.description`

**Before:**
```json
"NEW in v0.7.6: mask only. Trailing characters left as they are, so +46701234567 lands as ********456..."
```

**After:**
```json
"For mask only. The number of trailing characters that stay as they are, so +46701234567 lands as ***..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.keyEnv.description`

**Before:**
```json
"NEW in v0.7.6: tokenize and encrypt. The environment variable holding the key. From 0.7.7 the name m..."
```

**After:**
```json
"For tokenize and encrypt. The environment variable that holds the key. Begin its name with FLUID_PII..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.keyEnv.pattern`

**Before:**
```json
"^FLUID_PII_[A-Z0-9_]{1,118}$"
```

**After:**
```json
"^[A-Z_][A-Z0-9_]{0,127}$"
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.saltEnv.description`

**Before:**
```json
"NEW in v0.7.6: hash only. The environment variable holding the salt, at least 16 bytes. From 0.7.7 t..."
```

**After:**
```json
"For hash only. The environment variable that holds the salt, at least 16 bytes. Begin its name with ..."
```

### `$defs.exposePolicy.properties.privacy.properties.masking.items.properties.params.properties.saltEnv.pattern`

**Before:**
```json
"^FLUID_PII_[A-Z0-9_]{1,118}$"
```

**After:**
```json
"^[A-Z_][A-Z0-9_]{0,127}$"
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
[...8 items...]
```

**After:**
```json
[...5 items...]
```

### `$defs.exposeQoS.properties.completenessTarget.description`

**Before:**
```json
"Target completeness ratio (0.0 to 1.0)."
```

**After:**
```json
"The share of the expected values that are present, over the whole output, from 0 to 1. A quality rul..."
```

### `$defs.exposeQoS.properties.dataLossSLO.description`

**Before:**
```json
"e.g., '0 rows'"
```

**After:**
```json
"How much data may be lost after a failure, in words, such as '0 rows' or 'RPO <= 24 hours'."
```

### `$defs.exposeQoS.properties.errorBudget.description`

**Before:**
```json
"Acceptable error rate (0.0 to 1.0)."
```

**After:**
```json
"The share that may go wrong before the service level counts as broken, from 0 to 1. The contract doe..."
```

### `$defs.governance.properties.lakeFormation.description`

**Before:**
```json
"AWS Lake Formation account-wide settings: data-lake admins and LF-tag (TBAC) definitions. Applies to..."
```

**After:**
```json
"Settings of AWS Lake Formation for a whole account: data lake admins and definitions of LF-tags (tag..."
```

### `$defs.governance.properties.lakeFormation.properties.admins.description`

**Before:**
```json
"IAM principal ARNs (roles or users) granted Lake Formation admin privileges. Emitted as aws_lakeform..."
```

**After:**
```json
"IAM principal ARNs (roles or users) that are Lake Formation admins. The list is authoritative, not a..."
```

### `$defs.governance.properties.lakeFormation.properties.tagDefinitions.description`

**Before:**
```json
"LF-TBAC tag-key definitions. Each entry is a tag key mapped to its allowed string values. Emitted as..."
```

**After:**
```json
"Definitions of LF-tag keys for tag-based access control, each key with its list of allowed values. T..."
```

### `$defs.hybridReferencePattern.properties.select.description`

**Before:**
```json
"dbt node selector(s) forwarded to `dbt --select`. Accepts a single selector string or an array of se..."
```

**After:**
```json
"One dbt node selector, or a list of them, as in `dbt --select`. A value that starts with '-' is not ..."
```

### `$defs.hybridReferencePattern.properties.target.description`

**Before:**
```json
"dbt profile target to run against. Forwarded to dbt as `--target <name>` by the build runner (allowl..."
```

**After:**
```json
"The dbt profile target to run against, as in `dbt --target`. When the profile does not have it, the ..."
```

### `$defs.isoDuration.description`

**Before:**
```json
"ISO-8601 duration (e.g., P1D, PT15M, P2Y6M)."
```

**After:**
```json
"A length of time as in ISO 8601, such as P1D, PT15M or P2Y6M. Seconds can have a fraction: PT0.2S is..."
```

### `$defs.isoDuration.pattern`

**Before:**
```json
"^P(?!$)(\\d+Y)?(\\d+M)?(\\d+W)?(\\d+D)?(T(\\d+H)?(\\d+M)?(\\d+S)?)?$"
```

**After:**
```json
"^P([0-9]+Y)?([0-9]+M)?([0-9]+W)?([0-9]+D)?(T([0-9]+H)?([0-9]+M)?([0-9]+(\\.[0-9]+)?S)?)?$"
```

### `$defs.multiStagePattern.description`

**Before:**
```json
"NEW in v0.5.5: Multi-stage orchestration pattern."
```

**After:**
```json
"Several stages in one build. Each stage has a pattern of its own and can depend on other stages."
```

### `$defs.nestedType.properties.type.$ref`

**Before:**
```json
"#/$defs/column/properties/type"
```

**After:**
```json
"#/$defs/columnType"
```

### `$defs.observability.properties.alert.description`

**Before:**
```json
"Alert dispatcher config consumed by the acquisition Alerter (DLQ overflow, schema-fingerprint change..."
```

**After:**
```json
"Messages about a build of the acquisition pattern: rows that were set aside because they could not b..."
```

### `$defs.observability.properties.alert.properties.channels.items.properties.path.description`

**Before:**
```json
"For kind=file: NDJSON sink path (env-vars expanded)."
```

**After:**
```json
"For the kind file: the file that gets one JSON object per line. It can name environment variables, s..."
```

### `$defs.observability.properties.alert.properties.channels.items.properties.url.description`

**Before:**
```json
"For kind=webhook: Slack-compatible incoming webhook URL. Validated against the SSRF guard at constru..."
```

**After:**
```json
"For the kind webhook: the address that gets the message. The message has the format of an incoming w..."
```

### `$defs.observability.properties.metrics.items.properties.sli.description`

**Before:**
```json
"Human/machine-readable SLI check description"
```

**After:**
```json
"What the value says about the service level, in words or in the language of a tool."
```

### `$defs.packaging.description`

**Before:**
```json
"NEW in v0.7.6: Declarative packaging mode — per-container ownership for the OpenTofu IaC emit (RFC-p..."
```

**After:**
```json
"Who owns the containers that hold the data, such as buckets, databases and datasets. 'isolated': thi..."
```

### `$defs.packaging.properties.containers.additionalProperties`

**Before:**
```json
false
```

**After:**
```json
{
  $ref: "#/$defs/packagingContainerMode"
}
```

### `$defs.packaging.properties.containers.description`

**Before:**
```json
"NEW in v0.7.6: Per-container-kind ownership overrides — each key wins over `mode` for that kind, yie..."
```

**After:**
```json
"Who owns each kind of container. An entry wins over mode for its kind. The kinds below are in use to..."
```

### `$defs.packaging.properties.containers.properties.bucket.description`

**Before:**
```json
"NEW in v0.7.6: Ownership of the object-store bucket (aws_s3_bucket / google_storage_bucket)."
```

**After:**
```json
"Who owns the object store bucket."
```

### `$defs.packaging.properties.containers.properties.cluster.description`

**Before:**
```json
"NEW in v0.7.6: Ownership of the Confluent environment/cluster. v1 accepts 'shared' only — dedicated-..."
```

**After:**
```json
"Who owns the Confluent environment and cluster. Use 'shared': a product does not create a cluster of..."
```

### `$defs.packaging.properties.containers.properties.database.description`

**Before:**
```json
"NEW in v0.7.6: Ownership of the database container — covers Snowflake `database` AND AWS `glue_datab..."
```

**After:**
```json
"Who owns the database: a Snowflake database or an AWS Glue database."
```

### `$defs.packaging.properties.containers.properties.dataset.description`

**Before:**
```json
"NEW in v0.7.6: Ownership of the BigQuery dataset (google_bigquery_dataset)."
```

**After:**
```json
"Who owns the BigQuery dataset."
```

### `$defs.packaging.properties.containers.properties.schema.description`

**Before:**
```json
"NEW in v0.7.6: Ownership of the Snowflake schema (snowflake_schema)."
```

**After:**
```json
"Who owns the Snowflake schema."
```

### `$defs.packaging.properties.containers.properties.warehouse.description`

**Before:**
```json
"NEW in v0.7.6: Ownership of the Snowflake warehouse (snowflake_warehouse) — isolated gives per-produ..."
```

**After:**
```json
"Who owns the Snowflake warehouse. With 'isolated', the cost of the warehouse can be attributed to th..."
```

### `$defs.packaging.properties.mode.description`

**Before:**
```json
"NEW in v0.7.6: Blanket ownership mode for every container kind. Default when the block is present: '..."
```

**After:**
```json
"The ownership of every kind of container. When the block is present without this member, it is 'isol..."
```

### `$defs.packaging.properties.pool.description`

**Before:**
```json
"NEW in v0.7.6: Pool id of the platform-owned tenant pool this product writes into. REQUIRED (enforce..."
```

**After:**
```json
"The id of the pool that the platform owns and this product writes into. It is required when any cont..."
```

### `$defs.packaging.properties.poolManifest.description`

**Before:**
```json
"NEW in v0.7.6: Optional path to the platform team's pool manifest file; snapshotted into the bundle ..."
```

**After:**
```json
"Optional path to the file in which the platform team describes the pool."
```

### `$defs.packagingContainerMode.description`

**Before:**
```json
"NEW in v0.7.6: Per-container ownership — 'isolated' (this product creates and owns it) or 'shared' (..."
```

**After:**
```json
"Who owns one kind of container: 'isolated' (this product creates and owns it) or 'shared' (it alread..."
```

### `$defs.retention.description`

**Before:**
```json
"NEW in v0.7.3: Retention durations (ISO-8601). Defaults: runState=P30D, runLogs=P90D, lineage=P365D,..."
```

**After:**
```json
"Retention durations (ISO-8601). Defaults: runState=P30D, runLogs=P90D, lineage=P365D, dlq=P180D."
```

### `$defs.semanticModel.description`

**Before:**
```json
"NEW in v0.7.2: Semantic model definition for an exposed interface. Maps physical columns to business..."
```

**After:**
```json
"Semantic model of an exposed interface. It maps physical columns to business concepts (entities, mea..."
```

### `$defs.semanticModel.properties.dimensions.items.properties.typeParams.properties.validityParams.description`

**Before:**
```json
"NEW in v0.7.7: Marks this time dimension as one bound of the validity window of a type II slowly cha..."
```

**After:**
```json
"Marks this time dimension as one bound of the validity window of a type II slowly changing dimension..."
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

### `$defs.semanticModel.properties.relationships.description`

**Before:**
```json
"NEW in v0.7.7: Named joins from this expose to an expose of the same contract, declared on the many ..."
```

**After:**
```json
"Named joins from this expose to an expose of the same contract, declared on the many side. Entities ..."
```

### `$defs.semanticRelationship.description`

**Before:**
```json
"NEW in v0.7.7: One foreign key, from the expose that declares it (the many side) to an expose of the..."
```

**After:**
```json
"One foreign key, from the expose that declares it (the many side) to an expose of the same contract ..."
```

### `$defs.semanticRelationship.properties.sharedColumns.description`

**Before:**
```json
"NEW in v0.7.7: Columns copied through this relationship (RFC-data-rules.md section 5): each is in bo..."
```

**After:**
```json
"Columns copied through this relationship. Each is in the schemas of both exposes under one name and ..."
```

### `$defs.semver.pattern`

**Before:**
```json
"^(0|[1-9]\\d*)\\.(0|[1-9]\\d*)\\.(0|[1-9]\\d*)(?:-[0-9A-Za-z.-]+)?(?:\\+[0-9A-Za-z.-]+)?$"
```

**After:**
```json
"^(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)\\.(0|[1-9][0-9]*)(-[0-9A-Za-z.-]+)?(\\+[0-9A-Za-z.-]+)?$"
```

### `$defs.sovereignty.description`

**Before:**
```json
"NEW in v0.7.1: Data sovereignty and jurisdiction requirements. Declares WHERE data must reside and e..."
```

**After:**
```json
"Where the data must stay, and which laws apply to it. A tool can check this before it deploys anythi..."
```

### `$defs.sovereignty.properties.jurisdiction.description`

**Before:**
```json
"Required legal jurisdiction for data storage and processing. Used to validate binding.location match..."
```

**After:**
```json
"The legal jurisdiction in which the data must be stored and processed: a country as a two-letter cod..."
```

### `$defs.sovereignty.properties.jurisdiction.enum`

**Before:**
```json
[...11 items...]
```

**After:**
```json
[...253 items...]
```

### `$defs.teamMember.description`

**Before:**
```json
"NEW in v0.7.6: One member of `metadata.team.members`. The field names and the username-only required..."
```

**After:**
```json
"One member of `metadata.team.members`. The field names, and the rule that only `username` is require..."
```

### `$defs.transformation.properties.outputs.description`

**Before:**
```json
"List of exposeIds materialized by this step. VALIDATION: Tools must validate that every output exist..."
```

**After:**
```json
"The outputs that this step makes, by `exposeId`. Each one must exist in `exposes`."
```

### `$defs.trigger.properties.datasets.description`

**Before:**
```json
"NEW in v0.7.0: Can reference data products directly via exposeRef for strong typing and auto-URI gen..."
```

**After:**
```json
"The datasets that trigger the build. An entry is a raw dataset URI, or a reference to an expose of a..."
```

### `$defs.trigger.properties.datasets.items.oneOf`

**Before:**
```json
[{"type": "string", "description": "Raw dataset URI (legacy, e.g., 'dataset://gcp/project/dataset/table')"}, {"type": "object", "description": "NEW in v0.7.0: Data product reference with strong typing", "required": ["productId", "exposeId"], "properties": {"productId": {"$ref": "#/$defs/identifier", "description": "Data product ID to depend on"}, "exposeId": {"$ref": "#/$defs/identifier", "description": "Expose ID within the data product"}, "versionConstraint": {"$ref": "#/$defs/semverRange", "description": "Optional version constraint (e.g., '^2.0.0')"}}}]
```

**After:**
```json
[{"type": "string", "description": "Raw dataset URI (legacy, e.g., 'dataset://gcp/project/dataset/table')"}, {"type": "object", "description": "A strongly typed reference to a data product.", "required": ["productId", "exposeId"], "properties": {"productId": {"$ref": "#/$defs/identifier", "description": "Data product ID to depend on"}, "exposeId": {"$ref": "#/$defs/identifier", "description": "Expose ID within the data product"}, "versionConstraint": {"$ref": "#/$defs/semverRange", "description": "Optional version constraint (e.g., '^2.0.0')"}}}]
```

### `$defs.trigger.properties.type.description`

**Before:**
```json
"NEW in v0.7.6: continuous, for a build that runs as a long-lived job on its own platform, such as an..."
```

**After:**
```json
"continuous is for a build that runs as a long-lived job on its own platform, such as an `engine: fli..."
```

### `$id`

**Before:**
```json
"https://open-data-protocol.github.io/fluid/schema/fluid-schema-0.7.7.json"
```

**After:**
```json
"https://open-data-protocol.github.io/fluid/schema/fluid-schema-0.8.0-preview.1.json"
```

### `description`

**Before:**
```json
"Adds recursive struct fields, array elements and map key/value types, the lakeflow build engine (Dat..."
```

**After:**
```json
"A FLUID contract describes a data product: its outputs, the rules for using them, and how they are b..."
```

### `examples`

**Before:**
```json
[{"fluidVersion": "0.7.7", "kind": "DataProduct", "id": "gold.customer.analytics_360_v1", "name": "Customer 360 Analytics", "description": "Unified customer profiles with ML-driven insights", "domain": "Customer Experience", "tags": ["customer-data", "analytics", "gold-layer"], "labels": {"team": "customer-analytics", "criticality": "high", "cost-center": "engineering"}, "metadata": {"layer": "Gold", "owner": {"team": "customer-analytics", "email": "customer-analytics@company.com"}, "businessContext": {"domain": "Customer Experience", "subdomain": "Customer Intelligence"}}, "exposes": [{"exposeId": "customer_profiles", "title": "Unified Customer Profiles", "version": "2.1.0", "kind": "table", "tags": ["pii", "customer-facing", "real-time"], "labels": {"sensitivity": "high", "retention": "7-years", "region": "us-central1"}, "contract": {"schema": [{"name": "customer_id", "type": "STRING", "required": true, "description": "Unique customer identifier", "sensitivity": "cleartext", "tags": ["identifier", "primary-key"], "labels": {"business-name": "Customer ID", "data-category": "identifier"}}]}, "binding": {"platform": "gcp", "format": "bigquery_table", "location": {"project": "company-data", "dataset": "gold_customer", "table": "profiles_v1"}}}]}]
```

**After:**
```json
[{"fluidVersion": "0.8.0-preview.1", "kind": "DataProduct", "id": "mobility.bike_trips", "name": "City bike trips", "description": "Trips of a city bike scheme.", "domain": "mobility", "metadata": {"owner": {"team": "bike-data"}}, "exposes": [{"exposeId": "trips", "kind": "table", "title": "Trips", "contract": {"schema": [{"name": "trip_id", "type": "string", "required": true}, {"name": "started_at", "type": "timestamp", "required": true}]}, "binding": {"platform": "postgres", "format": "postgres_table", "location": {"database": "mobility", "schema": "public", "table": "trips"}}}]}]
```

### `properties.builds.description`

**Before:**
```json
"NEW in v0.5.5: Multiple build configurations for multi-modal data products (e.g., batch + streaming,..."
```

**After:**
```json
"Several builds for one data product, for example batch and streaming, or SQL and machine learning."
```

### `properties.consumers.description`

**Before:**
```json
"NEW in v0.7.6: Declared downstream consumers of this data product: the business artifacts built on i..."
```

**After:**
```json
"The declared consumers of this data product: what is built on it, such as dashboards, notebooks, ana..."
```

### `properties.description.description`

**Before:**
```json
"NEW in v0.7.6: Either a plain string — unchanged meaning, it becomes `purpose` on export — or the st..."
```

**After:**
```json
"What the data product is. A plain string is its purpose. The object form has `purpose`, `usage` and ..."
```

### `properties.description.oneOf`

**Before:**
```json
[{"type": "string", "description": "Prose description. Exported as `description.purpose`."}, {"$ref": "#/$defs/descriptionObject"}]
```

**After:**
```json
[{"type": "string", "description": "A plain text. It is the purpose of the data product, like `purpose` in the object form."}, {"$ref": "#/$defs/descriptionObject"}]
```

### `properties.environments.description`

**Before:**
```json
"Optional environment-specific overrides (dev, staging, prod)."
```

**After:**
```json
"What differs in an environment, such as dev or prod. An object changes member by member. An output i..."
```

### `properties.extensions.description`

**Before:**
```json
"Vendor / plugin-namespaced configuration. Each plugin claims a single sub-key (e.g. customScaffold, ..."
```

**After:**
```json
"Extensions that belong to the contract as a whole. New extensions follow the rules of the definition..."
```

### `properties.fluidVersion.description`

**Before:**
```json
"Contract schema version. Accepts '0.7.3' (source-aligned data products + acquisition pattern + inges..."
```

**After:**
```json
"The version of FLUID the contract is written for. This is a preview, so a contract names it in full...."
```

### `properties.fluidVersion.examples`

**Before:**
```json
["0.7.4", "0.7.3"]
```

**After:**
```json
["0.8.0-preview.1"]
```

### `properties.fluidVersion.pattern`

**Before:**
```json
"^\\d+\\.\\d+(\\.\\d+)?$"
```

**After:**
```json
"^0\\.(7\\.[3-6]|8\\.0-preview\\.1)$"
```

### `properties.metadata.properties.classification.description`

**Before:**
```json
"NEW in v0.7.3: Data classification label propagated to catalog + access policy enforcement."
```

**After:**
```json
"The classification label of the product, for catalogs and access policies."
```

### `properties.metadata.properties.experimental.description`

**Before:**
```json
"NEW in v0.7.3: Feature gates the contract opts into (e.g., 'acquisition' while Bronze acquisition is..."
```

**After:**
```json
"Names of the experimental features that the contract opts into, such as 'acquisition'."
```

### `properties.metadata.properties.layer.description`

**Before:**
```json
"Data layer label (e.g., Bronze/Silver/Gold). Free-form. When set together with `productType`, the tw..."
```

**After:**
```json
"The data layer, such as Bronze, Silver or Gold. Any text is valid. When `productType` is set too, bo..."
```

### `properties.metadata.properties.productType.description`

**Before:**
```json
"NEW in v0.7.3: Data Mesh data-product type. SDP = Source-Aligned Data Product (raw ingestion from ex..."
```

**After:**
```json
"Data Mesh data product type. SDP = Source-Aligned Data Product (raw ingestion from external systems;..."
```

### `properties.metadata.properties.provenance.description`

**Before:**
```json
"Generation envelope injected by `fluid forge` / `fluid init` — records how, when and by which tool/c..."
```

**After:**
```json
"A record of how the contract was generated: when, and by which tool, version and command. A tool wri..."
```

### `properties.metadata.properties.team.description`

**Before:**
```json
"NEW in v0.7.6: The team behind this product, as a roster rather than a single contact. `metadata.own..."
```

**After:**
```json
"The team behind this product: its name, and its members with their roles. `metadata.owner` holds one..."
```

### `properties.packaging.description`

**Before:**
```json
"NEW in v0.7.6: Contract-wide packaging default — declarative container ownership (isolated = this pr..."
```

**After:**
```json
"Packaging default for the whole contract: who owns the containers. isolated: this product creates an..."
```

### `properties.retention.description`

**Before:**
```json
"NEW in v0.7.3: Retention durations for run state, run logs, lineage events, and DLQ records. Honored..."
```

**After:**
```json
"How long run state, run logs, lineage events and dead-letter queue (DLQ) records are kept before the..."
```

### `properties.sovereignty.description`

**Before:**
```json
"NEW in v0.7.1: Jurisdiction and data residency requirements for compliance enforcement."
```

**After:**
```json
"Where the data must stay, and which laws apply to it."
```

### `properties.version.description`

**Before:**
```json
"NEW in v0.7.7: The version of the contract as a whole, a semantic version. Each expose keeps its own..."
```

**After:**
```json
"The version of the contract as a whole, a semantic version. Each expose keeps its own version. Optio..."
```

### `title`

**Before:**
```json
"FLUID 0.7.7: recursive streaming types"
```

**After:**
```json
"FLUID 0.8.0-preview.1"
```
