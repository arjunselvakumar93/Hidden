SET 'execution.checkpointing.interval' = '15s';
SET 'table.exec.state.ttl' = '7d';
SET 'parallelism.default' = '1';
CREATE CATALOG hidden_live WITH (
 'type'='fluss', 'bootstrap.servers'='coordinator-server:9123'
);
CREATE DATABASE IF NOT EXISTS hidden_live.hidden;
CREATE TABLE IF NOT EXISTS hidden_live.hidden.study_state (
 correlation_id STRING NOT NULL,
 study_id STRING NOT NULL,
 event_type STRING,
 event_time TIMESTAMP_LTZ(3),
 model_version STRING,
 score DOUBLE,
 PRIMARY KEY (correlation_id) NOT ENFORCED
) WITH ('bucket.num'='3');
CREATE TABLE result_events (
 event_id STRING, correlation_id STRING, study_id STRING, event_type STRING,
 event_time TIMESTAMP_LTZ(3), model_version STRING, score DOUBLE,
 proc_time AS PROCTIME()
) WITH (
 'connector'='kafka', 'topic'='inference.completed;inference.failed',
 'properties.bootstrap.servers'='kafka:29092',
 'properties.group.id'='hidden-fluss-compose-v1', 'scan.startup.mode'='earliest-offset',
 'format'='json', 'json.timestamp-format.standard'='ISO-8601'
);
INSERT INTO hidden_live.hidden.study_state
SELECT correlation_id, study_id, event_type, event_time, model_version, score
FROM (SELECT *, ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY proc_time ASC) AS rn FROM result_events)
WHERE rn=1;
