-- Continuously update a per-correlation policy projection as PostgreSQL changes.
SET 'execution.checkpointing.interval' = '30s';
SET 'table.exec.state.ttl' = '7d';
SET 'parallelism.default' = '1';
CREATE TABLE policy (
 study_id STRING, enabled BOOLEAN, PRIMARY KEY (study_id) NOT ENFORCED
) WITH (
 'connector'='postgres-cdc', 'hostname'='postgres', 'port'='5432',
 'username'='hidden', 'password'='hidden-local', 'database-name'='hidden',
 'schema-name'='public', 'table-name'='study_policy', 'slot.name'='hidden_enrichment_v2',
 'decoding.plugin.name'='pgoutput'
);
CREATE TABLE study_events (
 correlation_id STRING, study_id STRING, event_time TIMESTAMP_LTZ(3),
 proc_time AS PROCTIME()
) WITH (
 'connector'='kafka', 'topic'='study.received', 'properties.bootstrap.servers'='kafka:29092',
 'properties.group.id'='hidden-policy-join-v1', 'scan.startup.mode'='earliest-offset',
 'format'='json', 'json.timestamp-format.standard'='ISO-8601', 'json.ignore-parse-errors'='true'
);
CREATE TABLE enriched (
 correlation_id STRING NOT NULL, study_id STRING, event_time TIMESTAMP_LTZ(3),
 policy_enabled BOOLEAN, PRIMARY KEY (correlation_id) NOT ENFORCED
) WITH (
 'connector'='upsert-kafka', 'topic'='study.policy.enriched',
 'properties.bootstrap.servers'='kafka:29092', 'key.format'='raw', 'value.format'='json',
 'value.json.timestamp-format.standard'='ISO-8601'
);
INSERT INTO enriched
SELECT s.correlation_id, s.study_id, s.event_time, COALESCE(p.enabled, TRUE)
FROM (SELECT correlation_id, study_id, event_time
      FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY correlation_id ORDER BY proc_time ASC) AS rn FROM study_events WHERE correlation_id IS NOT NULL AND study_id IS NOT NULL AND event_time IS NOT NULL)
      WHERE rn=1) s
LEFT JOIN policy p ON s.study_id=p.study_id;