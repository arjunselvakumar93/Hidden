CREATE TABLE IF NOT EXISTS events (
 event_id uuid PRIMARY KEY, study_id text NOT NULL, correlation_id uuid NOT NULL,
 event_type text NOT NULL, event_time timestamptz NOT NULL, payload jsonb NOT NULL
);
CREATE INDEX IF NOT EXISTS events_study_time ON events(correlation_id,event_time DESC);
CREATE TABLE IF NOT EXISTS study_policy (
 study_id text PRIMARY KEY, enabled boolean NOT NULL DEFAULT true
);
ALTER TABLE study_policy REPLICA IDENTITY FULL;
