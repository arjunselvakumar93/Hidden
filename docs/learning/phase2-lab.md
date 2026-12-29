# Distributed Hidden lab

## Kafka and consumer groups

Create topics with `python -m scripts.create_topics`, then run `python -m benchmarks.kafka_burst --help`. The 100/1,000/10,000-event native runs each delivered their full batch, no duplicate IDs and zero end lag. A correlation ID is a partition key and committed offsets record group progress. Increasing consumer count above three partitions does not add useful parallel consumption.

## Flink and Fluss

Start the core Compose profile and use the SQL client to submit `streaming/pipeline.sql`. Flink deduplicates events, emits requests and persists state at checkpoints. Submit `lakehouse/current-state.sql` and `lakehouse/fluss-log-read.sql` with the Linux `lakehouse` profile. A primary-key query returns latest state; nine log events were actually streamed back into `pipeline.fluss.audit`. The tablet restart experiment returned a terminal record after 14 seconds. A seven-day state TTL limits the replay deduplication window.

## Iceberg

Enable the S3 profile and submit `lakehouse/iceberg-compose.sql`; query `lakehouse/iceberg-verify-compose.sql` in batch mode. The nine-row historical table retained nine distinct correlations after a storage restart. Iceberg stores Parquet files and commit metadata remotely; PostgreSQL holds the JDBC catalog. For a snapshot exercise use the Iceberg metadata snapshots table and query a specific snapshot, then compare counts before and after append. Snapshot expiration or compaction requires retention and recovery policy first.

## Docker, Kubernetes and Helm

Docker packages each service. Compose supplies the local network and persistent volumes. Kubernetes reconciles desired replicas; operators reconcile their domain resources. The kind workflow uses explicit context `kind-hidden-dev`; two API replicas retained the same projection after the original pod was replaced. See `docs/docker.md` and `docs/kubernetes.md` for commands and full deployment prerequisites.

## Continuous integration and release

Review the Verify jobs against the draft PR. Each runtime test uses generated DICOMs. A successful build alone does not establish health; the scripts assert actual HTTP, Kafka and SQL results. The main-only release environment requires the owner to approve GHCR publishing. Inspect the digest artifact after a dispatch. See `docs/ci-cd.md`.

## Prometheus and Grafana

Visit the local Prometheus query UI and query `hidden_flink_taskmanagers`, `hidden_kafka_consumer_lag`, `hidden_iceberg_catalog_tables` and `hidden_projection_events`. The native dashboard observed zero task managers, unavailable Kafka and one Iceberg table. Grafana renders the time series; absent data should remain absent. A running job-manager process does not guarantee available execution slots.

## Medical imaging and MLOps

Only reviewed, de-identified frontal CR/DX copies are accepted. Orthanc stores original prepared bytes, the optional private S3 archive stores a hash-addressed copy and Kafka sends references. The CPU worker loads a checksummed research model, validates pixel format and frontal view, retries temporary fetch errors and emits a result event carrying model version, target and retry count. All clinical predictions remain experimental. The previous native test completed 19 actual radiographs; the CI scaling exercise completed nine synthetic fixtures.

## Fault tolerance

Disconnect or restart one component inside an isolated test environment; compare input IDs, terminal IDs, database counts and recovery time. Acknowledged delivery plus stable event IDs permit idempotent projection at at-least-once delivery. A worker can rerun inference when interrupted between output publication and input commit. End-to-end exactly-once requires additional transactional guarantees.
