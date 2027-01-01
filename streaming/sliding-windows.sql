-- Independent sliding event-time metrics job, using metadata-only Kafka messages.
SET 'execution.checkpointing.interval' = '30s';
SET 'table.exec.source.idle-timeout' = '60s';
CREATE TABLE events (
 event_id STRING, event_type STRING, event_time TIMESTAMP_LTZ(3),
 received_at TIMESTAMP_LTZ(3), duration_ms DOUBLE,
 -- Null/invalid timestamps use a non-advancing sentinel; they are excluded below.
 safe_event_time AS COALESCE(event_time, TO_TIMESTAMP_LTZ(0, 3)),
 WATERMARK FOR safe_event_time AS safe_event_time - INTERVAL '30' SECOND
) WITH (
 'connector'='kafka',
 'topic'='study.received;study.validated;inference.requested;inference.completed;inference.failed',
 'properties.bootstrap.servers'='kafka:29092',
 'properties.group.id'='hidden-sliding-v1', 'scan.startup.mode'='earliest-offset',
 'format'='json', 'json.timestamp-format.standard'='ISO-8601', 'json.ignore-parse-errors'='true'
);
CREATE TABLE metrics (
 window_start TIMESTAMP(3), window_end TIMESTAMP(3),
 event_type STRING, events BIGINT, mean_inference_ms DOUBLE
) WITH (
 'connector'='kafka', 'topic'='pipeline.metrics.sliding',
 'properties.bootstrap.servers'='kafka:29092',
 'format'='json', 'sink.delivery-guarantee'='at-least-once'
);
INSERT INTO metrics
SELECT window_start, window_end, event_type, COUNT(*), AVG(duration_ms)
FROM TABLE(HOP(TABLE events, DESCRIPTOR(safe_event_time), INTERVAL '30' SECOND, INTERVAL '1' MINUTE))
WHERE event_time IS NOT NULL
GROUP BY window_start, window_end, event_type;
