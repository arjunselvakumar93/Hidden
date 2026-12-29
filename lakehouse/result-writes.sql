-- Requires both catalogs and result-source.sql loaded in this session.
-- State is the most recently delivered result per correlation; history is append-only.
BEGIN STATEMENT SET;
INSERT INTO hidden_live.hidden.study_state
SELECT correlation_id, study_id, event_type, event_time, model_version, score FROM unique_results;
INSERT INTO hidden_history.hidden.events
SELECT event_id, correlation_id, study_id, event_type, event_time, model_version, score, duration_ms,
 CAST(event_time AS DATE) FROM unique_results;
END;
