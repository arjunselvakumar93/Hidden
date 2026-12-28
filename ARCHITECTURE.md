# Architecture

DICOM files → Orthanc → Kafka study.received → Flink SQL → inference.requested → standalone inference worker → Kafka result events → PostgreSQL event projection → FastAPI → React.

The PostgreSQL projection uses a durable unique key and commits Kafka offsets after the transaction. A failure between publishing a result and acknowledging input can cause duplicate inference execution; deterministic result IDs permit projection deduplication. No image bytes are transmitted in Kafka.

Flink and standalone PostgreSQL CDC SQL are supplied for local runtime validation. The target architecture adds CDC enrichment, Fluss live-state, Iceberg historical tables and operator-managed jobs. The current PostgreSQL projection is a development read model.

Local sample credentials are only for isolated development.
