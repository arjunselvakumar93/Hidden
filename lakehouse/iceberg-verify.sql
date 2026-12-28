SET 'execution.runtime-mode' = 'batch';
SET 'sql-client.execution.result-mode' = 'tableau';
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
SELECT COUNT(*) AS result_count, COUNT(DISTINCT correlation_id) AS unique_correlations FROM hidden_history.hidden.events;
