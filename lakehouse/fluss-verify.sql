SET 'execution.runtime-mode' = 'batch';
SET 'sql-client.execution.result-mode' = 'tableau';
CREATE CATALOG hidden_live WITH ('type'='fluss', 'bootstrap.servers'='127.0.0.1:19123');
-- Replace the placeholder with a valid correlation UUID from Hidden before running.
SELECT event_type, score FROM hidden_live.hidden.study_state WHERE correlation_id='replace-with-correlation-id';