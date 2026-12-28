-- Isolated native development profile; credentials are local test values only.
SET 'execution.checkpointing.interval' = '15s';
SET 'table.exec.state.ttl' = '7d';
SET 'parallelism.default' = '1';
CREATE CATALOG hidden_history WITH (
 'type'='iceberg',
 'catalog-impl'='org.apache.iceberg.jdbc.JdbcCatalog',
 'uri'='jdbc:postgresql://127.0.0.1:15432/hidden',
 'jdbc.user'='hidden',
 'jdbc.password'='hidden-local',
 'warehouse'='s3://hidden-history/',
 'io-impl'='org.apache.iceberg.aws.s3.S3FileIO',
 's3.endpoint'='http://127.0.0.1:18333',
 's3.path-style-access'='true',
 's3.access-key-id'='hidden-local',
 's3.secret-access-key'='hidden-local-secret',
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
) PARTITIONED BY (event_date);
CREATE TABLE result_events (
 event_id STRING, correlation_id STRING, study_id STRING, event_type STRING,
 event_time TIMESTAMP_LTZ(3), model_version STRING, score DOUBLE, duration_ms DOUBLE,
 proc_time AS PROCTIME()
) WITH (
 'connector'='kafka', 'topic'='inference.completed;inference.failed',
 'properties.bootstrap.servers'='127.0.0.1:19092',
 'properties.group.id'='hidden-iceberg-native-v1', 'scan.startup.mode'='earliest-offset',
 'format'='json', 'json.timestamp-format.standard'='ISO-8601'
);
INSERT INTO hidden_history.hidden.events
SELECT event_id, correlation_id, study_id, event_type, event_time, model_version, score, duration_ms, CAST(event_time AS DATE)
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY proc_time ASC) AS rn FROM result_events)
WHERE rn=1;
