-- Standalone CDC source for inspection in Flink SQL Client.
CREATE TABLE study_policy (
 study_id STRING, enabled BOOLEAN, PRIMARY KEY (study_id) NOT ENFORCED
) WITH (
 'connector'='postgres-cdc', 'hostname'='postgres', 'port'='5432',
 'username'='hidden', 'password'='hidden-local', 'database-name'='hidden',
 'schema-name'='public', 'table-name'='study_policy', 'slot.name'='hidden_policy',
 'decoding.plugin.name'='pgoutput'
);
SELECT * FROM study_policy;
