# Architecture

DICOM files → Orthanc → Kafka study.received → Flink SQL → inference.requested → standalone inference worker → Kafka result events → PostgreSQL event projection → FastAPI → React.

The PostgreSQL projection uses a durable unique key and commits Kafka offsets after the transaction. A failure between publishing a result and acknowledging input can cause duplicate inference execution; deterministic result IDs permit projection deduplication. No image bytes are transmitted in Kafka.

Flink and standalone PostgreSQL CDC SQL are supplied for local runtime validation. The target architecture adds CDC enrichment, Fluss live-state, Iceberg historical tables and operator-managed jobs. The current PostgreSQL projection is a development read model.

Local sample credentials are only for isolated development.

Runtime integration adds an independent PostgreSQL CDC-to-Kafka policy enrichment job, a real S3-backed Iceberg historical sink and independently measured worker/streaming telemetry. The native Windows fallback uses local PostgreSQL read-model persistence and a PostgreSQL-backed Iceberg JDBC metadata catalog; Parquet data and Iceberg metadata files live in SeaweedFS S3. Fluss remains a separate live-state target and its native tablet write failure is documented. Docker and operator-managed Kubernetes remain the target distributed profiles.


## Phase 2 additions

```mermaid
flowchart LR
    D[DICOM privacy gate] --> O[Orthanc]
    O --> S[S3 content addressed archive]
    S --> K[Kafka metadata]
    K --> F[Flink deduplication / CDC / windows]
    F --> W[CPU inference consumer group]
    W --> K
    K --> L[Fluss current state and log]
    K --> I[Iceberg historical events]
    K --> P[PostgreSQL projection]
    P --> A[FastAPI]
    A --> R[React]
```

The optional archive has been verified with 19 real, approved DICOM files. The Fluss current-state and append-only log SQL preserve lifecycle stages and event IDs; runtime readback remains under CI validation. Kafka messages carry references and metadata. Database projection deduplication and acknowledged Kafka delivery support at-least-once processing; a failed worker can reprocess an uncommitted request.
