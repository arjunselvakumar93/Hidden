-- Fluss live-state and append-only lifecycle log for the Linux Compose profile.
SET 'execution.checkpointing.interval' = '15s';
SET 'table.exec.state.ttl' = '7d';
SET 'parallelism.default' = '1';
CREATE CATALOG hidden_live WITH (
 'type'='fluss', 'bootstrap.servers'='coordinator-server:9123'
);
CREATE DATABASE IF NOT EXISTS hidden_live.hidden;
CREATE TABLE IF NOT EXISTS hidden_live.hidden.study_current (
 correlation_id STRING NOT NULL,
 study_id STRING NOT NULL,
 event_type STRING,
 event_time TIMESTAMP_LTZ(3),
 model_version STRING,
 score DOUBLE,
 score_target STRING,
 duration_ms DOUBLE,
 retry_count INT,
 error_code STRING,
 archive_key STRING,
 PRIMARY KEY (correlation_id) NOT ENFORCED
) WITH ('bucket.num'='3');
CREATE TABLE IF NOT EXISTS hidden_live.hidden.study_log (
 event_id STRING NOT NULL,
 correlation_id STRING NOT NULL,
 study_id STRING NOT NULL,
 event_type STRING,
 event_time TIMESTAMP_LTZ(3),
 model_version STRING,
 score DOUBLE,
 score_target STRING,
 duration_ms DOUBLE,
 retry_count INT,
 error_code STRING,
 archive_key STRING
) WITH ('bucket.num'='3');
CREATE TABLE lifecycle (
 event_id STRING, correlation_id STRING, study_id STRING, event_type STRING,
 event_time TIMESTAMP_LTZ(3), model_version STRING, score DOUBLE, score_target STRING,
 duration_ms DOUBLE, retry_count INT, error_code STRING, archive_key STRING,
 proc_time AS PROCTIME()
) WITH (
 'connector'='kafka',
 'topic'='study.received;study.validated;inference.requested;inference.completed;inference.failed;study.rejected',
 'properties.bootstrap.servers'='kafka:29092',
 'properties.group.id'='hidden-fluss-lifecycle-v1', 'scan.startup.mode'='earliest-offset',
 'format'='json', 'json.timestamp-format.standard'='ISO-8601', 'json.ignore-parse-errors'='true'
);
CREATE VIEW valid_lifecycle AS
SELECT * FROM lifecycle WHERE event_id IS NOT NULL AND correlation_id IS NOT NULL
 AND study_id IS NOT NULL AND event_time IS NOT NULL AND event_type IN (
 'study.received','study.validated','inference.requested','inference.completed','inference.failed','study.rejected');

BEGIN STATEMENT SET;
INSERT INTO hidden_live.hidden.study_current
SELECT correlation_id, study_id, event_type, event_time, model_version, score, score_target,
 duration_ms, retry_count, error_code, archive_key
FROM (
 SELECT *, ROW_NUMBER() OVER (PARTITION BY correlation_id ORDER BY stage DESC, event_time DESC, event_id DESC) AS rn
 FROM (
  SELECT *, CASE event_type
   WHEN 'inference.completed' THEN 4 WHEN 'inference.failed' THEN 4
   WHEN 'study.rejected' THEN 4 WHEN 'inference.requested' THEN 3
   WHEN 'study.validated' THEN 2 ELSE 1 END AS stage FROM valid_lifecycle
 )
) WHERE rn=1;
INSERT INTO hidden_live.hidden.study_log
SELECT event_id, correlation_id, study_id, event_type, event_time, model_version, score, score_target,
 duration_ms, retry_count, error_code, archive_key
FROM (
 SELECT *, ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY proc_time ASC) AS rn FROM valid_lifecycle
) WHERE rn=1;
END;
