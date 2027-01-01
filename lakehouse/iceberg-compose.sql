-- Isolated Compose development profile; credentials are local test values only.
SET 'execution.runtime-mode' = 'streaming';
SET 'execution.checkpointing.interval' = '15s';
SET 'execution.checkpointing.timeout' = '90s';
SET 'execution.checkpointing.mode' = 'EXACTLY_ONCE';
SET 'state.checkpoints.dir' = 'file:///opt/flink/checkpoints';
SET 'table.exec.state.ttl' = '7d';
SET 'parallelism.default' = '1';
CREATE CATALOG hidden_history WITH (
 'type'='iceberg',
 'catalog-impl'='org.apache.iceberg.jdbc.JdbcCatalog',
 'uri'='jdbc:postgresql://postgres:5432/hidden',
 'jdbc.user'='hidden',
 'jdbc.password'='hidden-local',
 'warehouse'='s3://hidden-history/',
 'io-impl'='org.apache.iceberg.aws.s3.S3FileIO',
 's3.endpoint'='http://object-store:8333',
 's3.path-style-access'='true',
 's3.access-key-id'='hidden-dev',
 's3.secret-access-key'='hidden-local-test',
 'client.region'='us-east-1'
);
CREATE DATABASE IF NOT EXISTS hidden_history.hidden;
CREATE TABLE IF NOT EXISTS hidden_history.hidden.events (
 event_id STRING NOT NULL,
 correlation_id STRING NOT NULL,
 study_id STRING NOT NULL,
 event_type STRING,
 event_time TIMESTAMP_LTZ(3),
 model_version STRING,
 score DOUBLE,
 duration_ms DOUBLE,
 event_date DATE
) PARTITIONED BY (event_date) WITH ('format-version'='2');
CREATE TABLE result_events (
 event_id STRING, correlation_id STRING, study_id STRING, event_type STRING,
 event_time TIMESTAMP_LTZ(3), model_version STRING, score DOUBLE, duration_ms DOUBLE,
 proc_time AS PROCTIME()
) WITH (
 'connector'='kafka', 'topic'='inference.completed;inference.failed',
 'properties.bootstrap.servers'='kafka:29092',
 'properties.group.id'='hidden-iceberg-compose-v1', 'scan.startup.mode'='earliest-offset',
 'format'='json', 'json.timestamp-format.standard'='ISO-8601'
);
INSERT INTO hidden_history.hidden.events
SELECT event_id, correlation_id, study_id, event_type, event_time, model_version, score, duration_ms, CAST(event_time AS DATE)
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY proc_time ASC) AS rn FROM result_events)
WHERE rn=1;
