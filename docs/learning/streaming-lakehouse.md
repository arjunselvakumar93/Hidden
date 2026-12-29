# Streaming lakehouse practice

Hidden separates Kafka metadata events, Fluss live-state tables and Iceberg historical tables. A Fluss primary-key table represents the latest state for a correlation; a repeated key updates the row. Iceberg uses metadata snapshots and data files, supports time travel, and relies on a catalog for atomic commits.

A Flink job should write historical results only through a compatible runtime connector, with checkpoints and an S3-compatible object store. PostgreSQL is the application's read model and source for nonclinical acquisition policy CDC. It does not replace Fluss or Iceberg.

Interview questions:
- Why does Iceberg require catalog commit consistency?
- How do Flink state TTL and an append-only historical sink interact?
- What is the difference between compaction and checkpoint restoration?
- How do Fluss freshness and Iceberg ingestion lag differ?
