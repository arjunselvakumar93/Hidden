# Streaming foundations

Kafka partitions allow parallel consumers while preserving order within each partition. Hidden keys each imaging instance by its correlation ID. A consumer group assigns partitions to workers; offsets track progress.

Flink keeps keyed state to detect repeat events. Checkpoints coordinate state and source offsets for recovery. Event time represents time recorded in the payload, while processing time is the worker clock. Watermarks estimate event-time progress. Late events require an explicit policy. Bounded dedup retention trades state size against the ability to detect long-delayed repeats.

PostgreSQL CDC reads logical WAL changes after an initial snapshot. A replication slot retains changes while the reader is offline. Monitor slot growth. The standalone policy CDC SQL is experimental and needs a temporal enrichment job.

At-least-once delivery permits repeats after failures. Stable event IDs and an idempotent database insert tolerate repeated delivery. Exactly-once state does not guarantee exactly-once external side effects.

Fluss offers fresh streaming tables and upsert-oriented storage. Iceberg stores table snapshots and metadata over object files for historical analytics. Both require compatible connectors and verified catalog configuration.

## Interview questions

- Why must Kafka hold references to Orthanc rather than DICOM binaries?
- What happens to Kafka offsets if a worker crashes after publishing an inference result?
- How does a seven-day state TTL affect a dataset replayed months later?
- Why monitor replication slot WAL retention?
