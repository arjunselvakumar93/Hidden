SET 'execution.checkpointing.interval' = '30s';
SET 'table.exec.state.ttl' = '7d';
SET 'parallelism.default' = '1';
CREATE TABLE received (
 schema_version INT, event_id STRING, correlation_id STRING, trace_id STRING,
 study_id STRING, instance_id STRING, event_type STRING, modality STRING,
 event_time TIMESTAMP_LTZ(3), received_at TIMESTAMP_LTZ(3),
 model_version STRING, score DOUBLE, duration_ms DOUBLE, error_code STRING, archive_key STRING, retry_count INT, score_target STRING,
 proc_time AS PROCTIME(),
 WATERMARK FOR event_time AS event_time - INTERVAL '30' SECOND
) WITH (
 'connector'='kafka', 'topic'='study.received', 'properties.bootstrap.servers'='kafka:29092',
 'properties.group.id'='hidden-flink-v1', 'scan.startup.mode'='earliest-offset',
 'format'='json', 'json.timestamp-format.standard'='ISO-8601', 'json.ignore-parse-errors'='true'
);
CREATE TABLE requested (
 schema_version INT, event_id STRING, correlation_id STRING, trace_id STRING,
 study_id STRING, instance_id STRING, event_type STRING, modality STRING,
 event_time TIMESTAMP_LTZ(3), received_at TIMESTAMP_LTZ(3),
 model_version STRING, score DOUBLE, duration_ms DOUBLE, error_code STRING, archive_key STRING, retry_count INT, score_target STRING
) WITH (
 'connector'='kafka', 'topic'='inference.requested', 'properties.bootstrap.servers'='kafka:29092',
 'key.format'='raw', 'key.fields'='correlation_id', 'value.format'='json',
 'value.json.timestamp-format.standard'='ISO-8601', 'sink.delivery-guarantee'='at-least-once'
);
CREATE TABLE validated (
 schema_version INT, event_id STRING, correlation_id STRING, trace_id STRING,
 study_id STRING, instance_id STRING, event_type STRING, modality STRING,
 event_time TIMESTAMP_LTZ(3), received_at TIMESTAMP_LTZ(3),
 model_version STRING, score DOUBLE, duration_ms DOUBLE, error_code STRING, archive_key STRING, retry_count INT, score_target STRING
) WITH (
 'connector'='kafka', 'topic'='study.validated', 'properties.bootstrap.servers'='kafka:29092',
 'key.format'='raw', 'key.fields'='correlation_id', 'value.format'='json',
 'value.json.timestamp-format.standard'='ISO-8601', 'sink.delivery-guarantee'='at-least-once'
);

CREATE VIEW deduplicated_received AS
SELECT * FROM (
 SELECT *, ROW_NUMBER() OVER (PARTITION BY correlation_id ORDER BY proc_time ASC) AS rn
 FROM received
 WHERE schema_version=1 AND event_type='study.received' AND modality IN ('CR','DX')
   AND event_id IS NOT NULL AND correlation_id IS NOT NULL AND trace_id IS NOT NULL
   AND study_id IS NOT NULL AND instance_id IS NOT NULL
   AND event_time IS NOT NULL AND received_at IS NOT NULL
) WHERE rn=1;

BEGIN STATEMENT SET;
INSERT INTO validated
SELECT schema_version, CONCAT(SUBSTRING(MD5(CONCAT(correlation_id, 'study.validated')),1,8), '-', SUBSTRING(MD5(CONCAT(correlation_id, 'study.validated')),9,4), '-', SUBSTRING(MD5(CONCAT(correlation_id, 'study.validated')),13,4), '-', SUBSTRING(MD5(CONCAT(correlation_id, 'study.validated')),17,4), '-', SUBSTRING(MD5(CONCAT(correlation_id, 'study.validated')),21,12)), correlation_id, trace_id, study_id, instance_id,
 'study.validated', modality, CURRENT_TIMESTAMP, received_at, model_version, score, duration_ms, error_code, archive_key, retry_count, score_target
FROM deduplicated_received;

INSERT INTO requested
SELECT schema_version, CONCAT(SUBSTRING(MD5(CONCAT(correlation_id, 'inference.requested')),1,8), '-', SUBSTRING(MD5(CONCAT(correlation_id, 'inference.requested')),9,4), '-', SUBSTRING(MD5(CONCAT(correlation_id, 'inference.requested')),13,4), '-', SUBSTRING(MD5(CONCAT(correlation_id, 'inference.requested')),17,4), '-', SUBSTRING(MD5(CONCAT(correlation_id, 'inference.requested')),21,12)), correlation_id, trace_id, study_id, instance_id,
 'inference.requested', modality, CURRENT_TIMESTAMP, received_at, model_version, score, duration_ms, error_code, archive_key, retry_count, score_target
FROM deduplicated_received;

END;
