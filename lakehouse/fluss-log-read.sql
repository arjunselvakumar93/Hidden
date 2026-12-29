-- Stream existing and future log rows into a dedicated diagnostic Kafka topic.
SET 'execution.checkpointing.interval' = '15s';
SET 'parallelism.default' = '1';
CREATE CATALOG hidden_live WITH (
 'type'='fluss', 'bootstrap.servers'='coordinator-server:9123'
);
CREATE TABLE fluss_audit (
 event_id STRING, correlation_id STRING, event_type STRING
) WITH (
 'connector'='kafka', 'topic'='pipeline.fluss.audit',
 'properties.bootstrap.servers'='kafka:29092',
 'key.format'='raw', 'key.fields'='event_id', 'value.format'='json'
);
INSERT INTO fluss_audit
SELECT event_id, correlation_id, event_type
FROM hidden_live.hidden.study_log /*+ OPTIONS('scan.startup.mode'='earliest') */;
