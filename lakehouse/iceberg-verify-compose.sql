SET 'execution.runtime-mode' = 'batch';
SET 'sql-client.execution.result-mode' = 'tableau';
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
SELECT COUNT(*) AS result_count, COUNT(DISTINCT correlation_id) AS unique_correlations FROM hidden_history.hidden.events;
