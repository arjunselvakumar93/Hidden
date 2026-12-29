-- Requires an Iceberg 1.8.1 Flink runtime and a REST catalog configured
-- with S3-compatible storage, credentials supplied through runtime configuration.
CREATE CATALOG hidden_history WITH (
 'type'='iceberg',
 'catalog-type'='rest',
 'uri'='http://iceberg-rest:8181',
 'warehouse'='s3://hidden-history/'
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
