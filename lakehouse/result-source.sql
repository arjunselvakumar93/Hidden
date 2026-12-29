-- Run in the same SQL client session as fluss.sql and iceberg.sql, then result-writes.sql.
SET 'execution.checkpointing.interval' = '30s';
SET 'table.exec.state.ttl' = '7d';
CREATE TABLE result_events (
 event_id STRING, correlation_id STRING, study_id STRING, event_type STRING,
 event_time TIMESTAMP_LTZ(3), model_version STRING, score DOUBLE, duration_ms DOUBLE,
 proc_time AS PROCTIME()
) WITH (
 'connector'='kafka', 'topic'='inference.completed;inference.failed',
 'properties.bootstrap.servers'='kafka:29092',
 'properties.group.id'='hidden-lakehouse-v1', 'scan.startup.mode'='earliest-offset',
 'format'='json', 'json.timestamp-format.standard'='ISO-8601'
);
CREATE VIEW unique_results AS
SELECT event_id, correlation_id, study_id, event_type, event_time, model_version, score, duration_ms
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY proc_time ASC) AS rn FROM result_events)
WHERE rn=1;
