-- Requires a running compatible Fluss 0.8 cluster and its Flink connector.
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
