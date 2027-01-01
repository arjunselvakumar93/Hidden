# Architecture

DICOM files → Orthanc → Kafka study.received → Flink SQL → inference.requested → standalone inference worker → Kafka result events → PostgreSQL event projection → FastAPI → React.

The PostgreSQL projection uses a durable unique key and commits Kafka offsets after the transaction. A failure between publishing a result and acknowledging input can cause duplicate inference execution; deterministic result IDs permit projection deduplication. No image bytes are transmitted in Kafka.

Flink validates and deduplicates received events using bounded state, then emits stable event identities. Independent SQL jobs implement PostgreSQL CDC policy enrichment and event-time tumbling and sliding aggregates. Inference workers share the request consumer group, load the checksummed CPU model, retry temporary fetch errors and publish experimental scores with model version, target and retry metadata. The PostgreSQL projection is a development read model that retries transient database failures without acknowledging the Kafka input.

Local sample credentials are only for isolated development.

Runtime integration includes a PostgreSQL CDC-to-Kafka policy enrichment job, an S3-backed Iceberg historical sink and worker/streaming telemetry. PostgreSQL hosts the development Iceberg JDBC catalog; Parquet data and Iceberg metadata files live in SeaweedFS S3. Actual Linux and kind Fluss primary-key SQL/API queries and Iceberg history queries have succeeded. The native Windows Fluss tablet failure and incomplete recovery experiments are documented in the validation report.


## Distributed processing and read models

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
    L --> A
    I --> A
    A --> R[React]
    C[PostgreSQL study policy] --> F
    M[Prometheus] --> G[Grafana]
```

The optional archive has been verified with 19 real, approved DICOM files. Fluss maintains the highest observed lifecycle stage per correlation and an independent append-only lifecycle log. The SQL Gateway provides an on-demand query for the API, while the PostgreSQL projection supports core dashboard endpoints. Iceberg stores historical event records and snapshots. Optional service failures are reported independently so the projected study list remains accessible. Kafka messages carry references and metadata. Database projection deduplication and acknowledged Kafka delivery support at-least-once processing; a failed worker can reprocess an uncommitted request.

## Deployment and telemetry

Linux Docker Compose offers independently enabled profiles. The isolated kind deployment uses Strimzi and the Flink Kubernetes Operator, application Helm values, StatefulSets and persistent claims. SeaweedFS mini uses its stable internal loopback address in the one-pod profile; applications reach the S3 interface through a private ClusterIP Service. Multi-node storage replication and network-policy enforcement require a suitable shared deployment and further verification.

Prometheus collects service and infrastructure metrics. Grafana provisions eight operational dashboards and React presents six views using API data. Missing metrics are displayed as unavailable. See the [status matrix](ROADMAP.md), [acceptance report](docs/FINAL_REPORT.md) and [deployment guide](docs/kubernetes.md) for observed outcomes and remaining limits.
