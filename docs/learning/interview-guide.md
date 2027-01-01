# Hidden technical interview guide

Hidden is a research imaging pipeline for studying event-driven ingestion, streaming state, inference and historical analytics. It demonstrates how to verify infrastructure with real engineering experiments while keeping medical data private.

## Architecture decisions

| Question | Hidden design and trade-off |
| --- | --- |
| Why keep DICOM bytes outside Kafka? | Orthanc understands imaging instances and provides retrieval. The private S3 archive provides durable, content-addressed bytes. Kafka carries smaller metadata events and references, which reduces broker volume and avoids replicating image bytes across the streaming transport. |
| Why use a correlation ID and partition key? | A stable per-instance correlation follows the workflow and keeps related records together in a Kafka partition. Ordering is partition-local. Stable event IDs make the relational projection idempotent under retry and replay. |
| Why separate Flink from the inference worker? | Flink owns stream state, event-time windows and joins. CPU inference workers can scale independently through Kafka consumer groups; long-running model work is isolated from Flink tasks. |
| What does Fluss add? | A real primary-key streaming table retains current state while an append-only log retains lifecycle records. A SQL Gateway point read is suitable for on-demand operational state. Stage ranking protects the terminal record against an earlier stage arriving late. |
| What does Iceberg add? | Object-backed data files and catalog metadata provide historical snapshots, SQL queries and time travel. Historical analysis is independent of the current-state table. The JDBC catalog uses PostgreSQL; physical data lives in S3. |
| Why keep PostgreSQL? | It serves a transactional event projection for the API, records stable event IDs, and provides a policy change stream via CDC. It also hosts the development Iceberg JDBC metadata catalog. |
| Why Kubernetes operators? | Strimzi and Flink Operator reconcile Kafka and Flink domain resources. StatefulSets and PVCs retain persistent data. Deployments reconcile application replicas and support pod replacement and rolling updates. |

## Scaling and resource management

The inference request topic has three partitions. One or two consumers share those partitions, while a fourth consumer in the same group cannot add partition parallelism. A 12-image synthetic test measured 2.223 images/s with one worker and 3.592 images/s with two, about 1.616x speedup and 80.79% efficiency. A repeat on a shared runner measured 5.851 and 4.208 images/s respectively (0.719x), showing that contention and short measurement windows affect observed scaling. Per-request worker p95 increased under concurrent activity in both runs. CPU inference is deliberately supported. The isolated kind profile uses modest CPU reservations with separate limits because the hosted runner has four cores and the full stack has several JVMs.

A CPU HPA can scale inference workers up to the topic partition count, but its production behavior depends on a metrics provider and sustained load. Kafka lag-based scaling is a reasonable future KEDA integration; this repository has not validated KEDA. CPU starvation, skewed keys, model startup time and shared storage constraints can all affect performance.

## Consistency and fault tolerance

- Kafka acknowledgement and offset commit are different operations. Workers publish an inference result before committing an input offset. A crash between those operations can cause repeat execution.
- The event projection ignores duplicated stable event IDs. Flink keeps deduplication state with a bounded lifetime and writes checkpoints. These mechanisms support idempotent outcomes with at-least-once delivery; external side effects require their own consistency guarantees.
- Watermarks describe event-time progress. A late event after a window closes should be handled by the documented lateness policy. Processing-time deduplication and event-time aggregation solve different problems.
- Fluss current state ranks terminal events above earlier lifecycle stages. Iceberg historical append maintains independently queryable snapshots; it is not appropriate to overwrite history merely to display the latest result.
- Recovery experiments measure before and after counts and correlation consistency, not just process liveness. Linux Compose verified Fluss tablet and S3/Iceberg restart recovery, PostgreSQL projection recovery, duplicate replay, real CPU inference, CDC and sanitized invalid-event handling. Earlier Windows tests also observed a recovered Flink checkpoint and worker restart.

## Deployment and security

The architecture uses loopback-bound local services and private Kubernetes ClusterIP services. CI runs synthetic DICOM fixtures through actual workloads; real medical images, restricted weights and local runtime data are never committed. Prepared files undergo metadata checks and a privacy review. The cached research model is checksummed, CPU-capable and experimentally evaluated for pipeline behavior only.

The verification workflow routes feature pushes without open pull requests to full CI, and skips duplicate heavy push jobs when pull request synchronization already exercises the same commit. A separate approval-controlled release workflow builds versioned, digest-recorded images and scans fixable high/critical vulnerabilities before publishing. Release readiness still depends on outstanding runtime checks and vulnerability assessment.

## Explain the evidence in an interview

1. Walk through one synthetic study from Orthanc to archived object, Kafka metadata, Flink request, worker result, Fluss current state, Iceberg history and API projection.
2. Explain why 19 real frontal images with zero processing failures demonstrate software integration but not clinical accuracy.
3. Compare the synthetic equal-size scaling benchmark with the native 10,000-event metadata burst and real model forward-pass measurements. They exercise different boundaries.
4. Describe the Fluss tablet restart and storage restart tests, the actual record counts, and what remains unproven for a production multi-node deployment.
5. Discuss the Kubernetes CPU scheduling and SeaweedFS internal endpoint failures, how the earlier logs identified them, and why private service discovery and pod-address advertisement differ.

Evidence and exact measurements are in [validation](../VALIDATION.md), [benchmarks](../benchmarks.md) and [failure recovery](../failure-recovery.md). Use the actual draft pull request and CI links when presenting the project.

## Technology-by-technology interview notes

Each section progresses from the basic concept through a specific Hidden implementation and its engineering trade-off.

### Apache Kafka
- **What and why:** A durable partitioned event log decouples ingestion, processing and inference so each can progress independently.
- **Hidden:** `compose.yaml`, `infrastructure/kubernetes/kafka.yaml`, `scripts/create_topics.py`, `services/kafka_io.py` and `services/events.py`. Three partitions, stable correlation key, explicit acknowledged producer delivery and consumer commits. Topics represent lifecycle stages. Schema version supports contract evolution.
- **Alternatives and trade-offs:** RabbitMQ offers queue routing; Pulsar offers distributed storage. Kafka replay and independent groups suit our event history, while partition count constrains parallelism and retention needs management.
- **Interview Q:** Why does a fourth worker add no useful parallelism? **A:** Three request partitions can be assigned to at most three active consumers in one group. Partition ordering is local, so related events use a stable key.

### Apache Flink
- **What and why:** Stateful stream processing supports deduplication, event-time windows and joins. Checkpoints record state and input positions for recovery.
- **Hidden:** `streaming/pipeline.sql`, `windows.sql`, `sliding-windows.sql`, `cdc-enrichment.sql`, `streaming/Dockerfile`. The SQL deduplicates by correlation, creates stable IDs, uses seven-day state TTL and a thirty-second watermark with safe non-null timestamp. The 4-slot session cluster fits development resources.
- **Alternatives:** Kafka Streams embeds processing in applications; Spark Structured Streaming uses micro-batches in common deployments. Flink provides low-latency stateful SQL but adds JVM and checkpoint complexity.
- **Interview Q:** Why distinguish event time and processing time? **A:** Event-time grouping honors arrival-independent timestamps. Processing time bounds deduplication and operational scheduling. Watermarks close windows, and late input follows the documented policy.

### Apache Fluss
- **What and why:** Streaming lakehouse storage provides low-latency keyed state and changelog reads. Operational state must reflect the latest lifecycle stage.
- **Hidden:** `lakehouse/current-state.sql`, `fluss-log-read.sql`, `services/live_state.py`, `infrastructure/kubernetes/full-lakehouse.yaml`. Primary key is correlation ID; stage ranking prevents regression; append log preserves lifecycle events. ZooKeeper coordinates the development deployment. The API uses the SQL Gateway v2 session API.
- **Alternatives:** PostgreSQL upserts, Kafka compacted topics, or a cache such as Redis. Fluss combines streaming tables with Flink connectors. Its distributed runtime is resource-intensive and native Windows support failed in testing.
- **Interview Q:** How do we prevent an earlier event from overwriting completion? **A:** Order by lifecycle stage, event time and stable event ID; store the highest-ranked result per key.

### Apache Iceberg
- **What and why:** An open table format stores files plus versioned metadata, allowing consistent snapshots, schema evolution and time travel over object storage.
- **Hidden:** `lakehouse/iceberg-compose.sql`, `iceberg-verify-compose.sql`, `services/history.py`. The JDBC catalog lives in PostgreSQL, S3FileIO stores Parquet and metadata in SeaweedFS, and the Flink sink commits as checkpoints succeed. Format version 2 is explicit.
- **Alternatives:** Delta Lake and Hudi offer table formats with different ecosystem and update characteristics. Iceberg decouples historical storage from the serving database but requires catalog and snapshot lifecycle management.
- **Interview Q:** Why does job RUNNING not prove history is written? **A:** Writes become visible after successful checkpoints and commits. Query actual rows and snapshot metadata, as Hidden does.

### PostgreSQL and CDC
- **What and why:** PostgreSQL provides relational transactions and unique keys for the API read model; change data capture streams committed policy changes using the write-ahead log.
- **Hidden:** `lakehouse/init.sql`, `services/materializer.py`, `streaming/cdc-enrichment.sql`. Unique event IDs use `ON CONFLICT DO NOTHING`, logical WAL and `pgoutput` feed the CDC slot `hidden_enrichment_v2`. Kafka offsets commit after persistence; retries reconnect on transient failure.
- **Alternatives:** MySQL binlog CDC, Debezium standalone, or polling a timestamp column. CDC avoids periodic polling delay and provides changes, but replication slots and schema evolution need care.
- **Interview Q:** What happens if a database transaction succeeds and offset commit fails? **A:** Kafka can redeliver the event; its unique event ID makes the projection idempotent.

### Orthanc and DICOM
- **What and why:** DICOM standardizes clinical imaging objects and metadata, while Orthanc handles storage and retrieval over an authenticated imaging server API.
- **Hidden:** `services/replay.py`, `scripts/prepare_ricord.py`, `scripts/synthetic_dicom.py`, `docs/dataset.md`. The gate requires prepared CR/DX copies, privacy markers and reviewed metadata/pixel annotation; Orthanc returns instance references.
- **Alternatives:** dcm4chee, commercial PACS or a custom DICOM service. Orthanc is compact and easy to integrate, but real clinical deployment requires privacy, regulatory and access-control review.
- **Interview Q:** Does removing patient name alone de-identify a study? **A:** No; review private tags, dates, identifiers, pixel annotations and provenance. The synthetic demo avoids real medical content.

### SeaweedFS
- **What and why:** Object storage holds large image bytes and historical data files; the S3-compatible interface permits portable clients.
- **Hidden:** `services/archive.py`, `scripts/verify_archive.py`, `infrastructure/kubernetes/full-lakehouse.yaml`. The archive key is SHA-256 of bytes and stored metadata records the digest. Mini mode uses persistent storage and a stable internal loopback address, serving S3 through a private service.
- **Alternatives:** AWS S3, MinIO or Ceph. Mini is low-overhead for demos; single-node availability and durability differ from a replicated production service.
- **Interview Q:** How did we prove recovery? **A:** Replace the isolated storage pod; read the original object bytes, compare checksums and verify history rows afterward.

### PyTorch and MONAI
- **What and why:** PyTorch supplies tensor computation and model inference; MONAI offers medical-imaging transforms and research utilities. Hidden uses the pinned MONAI dependency alongside TorchXRayVision model preprocessing and real PyTorch CPU inference.
- **Hidden:** `ml/xrv.py`, `ml/requirements.txt`, `services/worker.py`, `infrastructure/docker/Dockerfile.inference`. The checksummed XRV DenseNet-121 accepts validated frontal grayscale images, uses fixed normalization/crop/resize and returns a named experimental score. PyTorch 2.10 CPU, torchvision 0.25 and MONAI 1.6.1 were verified as a package combination.
- **Alternatives:** TensorFlow, ONNX Runtime or GPU inference. CPU runs widely and is easy to reproduce, but throughput depends on image workload and hardware; the project does not claim model training or clinical calibration.
- **Interview Q:** Does 19/19 successful inference establish diagnosis accuracy? **A:** It establishes engineering compatibility and successful forwards on the selected cohort. A clinical validation study would require representative data, labels, calibration and evaluation.

### FastAPI
- **What and why:** Python web framework exposing typed HTTP endpoints and OpenAPI contracts for the UI and integrations.
- **Hidden:** `services/api.py`, `services/live_state.py`, `services/history.py`, `tests/test_api.py`. Core endpoints query the durable PostgreSQL projection; optional Fluss/history responses report reachability and use bounded timeouts. Uvicorn listens on port 8000, behind the local frontend proxy.
- **Alternatives:** Flask, Django REST Framework or a Go server. FastAPI integrates Python validation and research libraries, while synchronous database and gateway work still needs resource isolation.
- **Interview Q:** Why retain the API when Fluss is unreachable? **A:** The PostgreSQL projection provides an independently durable read model; the UI identifies unavailable optional data.

### React
- **What and why:** A component-based frontend renders live operational state and enables user exploration.
- **Hidden:** `frontend/src/main.tsx`, `frontend/vite.config.ts`, `frontend/e2e/live-dashboard.spec.ts`. Six views, periodic refresh, theme selection, current-state detail and history; the container proxies `/api` and `/health` to FastAPI. Playwright verifies actual UI content, responsive width and terminal Fluss state.
- **Alternatives:** Vue, Svelte or server-rendered templates. React works well for dynamic datasets but requires bundle and accessibility care.
- **Interview Q:** How do you handle partial outages? **A:** The optional state and storage requests are independent of core data; missing metrics remain unavailable rather than showing artificial zero.

### Docker
- **What and why:** Images package code and dependencies into reproducible runtime environments; containers isolate processes.
- **Hidden:** `infrastructure/docker/Dockerfile*`, `streaming/Dockerfile`, `.dockerignore`. Pin application dependencies and base digests; non-root application users; build only approved sources; no data or weight caches in images.
- **Alternatives:** Native installations, virtual machines or Podman. Docker offers portability; resource budgets and base vulnerabilities remain responsibilities.
- **Interview Q:** Image versus container? **A:** An image is immutable packaged content; a container is an executing instance with its own writable layer and attached volumes.

### Docker Compose
- **What and why:** Declares multi-container services, networks, health checks and volumes for local development.
- **Hidden:** `compose.yaml`, `scripts/demo.py`, `docs/run-profiles.md`. Light and full profiles select explicit services and namespaced synthetic state; Gateway startup uses `--no-deps --no-recreate` so an active JobManager survives. Ports bind loopback.
- **Alternatives:** Native scripts or Kubernetes. Compose is simple on one host with predictable networking, but lacks Kubernetes operator reconciliation and multi-node scheduling.
- **Interview Q:** Why stop instead of removing volumes? **A:** Stopping preserves persisted records. Reusing an old archive with a new Flink state requires a deliberate recovery plan.

### Kubernetes
- **What and why:** A declarative orchestrator reconciles workloads, service discovery, replica counts and persistent claims.
- **Hidden:** `infrastructure/kubernetes/`, `infrastructure/helm/hidden`, CI kind job. Strimzi and Flink Operator reconcile Kafka and Flink; stateful data services have PVCs; application deployments support controlled replacement. The isolated test context is `kind-hidden-dev`.
- **Alternatives:** ECS, Nomad or Compose. Kubernetes is flexible and cloud-agnostic, but operational complexity and resource reservations are substantial.
- **Interview Q:** Deployment versus StatefulSet? **A:** Deployments suit interchangeable replicas; StatefulSets provide stable identity and claims suited to data workloads. A replacement pod must mount the same PVC for persistence.

### Helm
- **What and why:** Templates and values define repeatable Kubernetes releases with configurable workload settings.
- **Hidden:** `infrastructure/helm/hidden/Chart.yaml`, `values-local.yaml`, `values-full.yaml`, `values-kind.yaml`, templates. CI lints and applies the chart with named context. Kind values reduce reservation pressure while retaining limits.
- **Alternatives:** Kustomize, direct YAML or operators. Helm supports reusable packaging and rollback history, but template rendering must be validated.
- **Interview Q:** How can a release rollback be verified? **A:** Retain image digests and revision, roll back on the named context, then verify real counts and consumer lag.

### GitHub Actions
- **What and why:** Hosted runner automation executes repository workflows in isolated environments.
- **Hidden:** `.github/workflows/ci.yml`, `release.yml`. Routing avoids duplicate expensive jobs when an open PR receives sync; workflow runs tests, synthetic services, security scans and screenshots. A controlled release environment exists for main.
- **Alternatives:** GitLab CI, Jenkins or Azure DevOps. Hosted automation minimizes local resource requirements, with shared-runner variability and time limits.
- **Interview Q:** What makes a green CI result meaningful? **A:** Match the commit SHA and inspect actual workload assertions, not only build exit codes.

### CI/CD
- **What and why:** Continuous integration checks changes automatically; delivery prepares versioned, reproducible deployment artifacts.
- **Hidden:** `docs/ci-cd.md` and the Verify/release workflows. Python tests, frontend build, secret scan, live Compose, kind and Trivy validate behavior. Versioned container publishing requires owner approval and passes the fixable high/critical scan gate.
- **Alternatives:** Manual deployment or GitOps controllers such as Argo CD. Automation improves traceability; distribution approval and rollback remain separate from verification.
- **Interview Q:** Why has Hidden not published production images? **A:** The security gate still reports fixable bundled Java high findings, and production hardening needs further validation.

### Prometheus
- **What and why:** A pull-based time-series monitoring system scrapes labeled metrics and evaluates alerts.
- **Hidden:** `monitoring/prometheus.yml`, `monitoring/alerts.yml`, `services/metrics_exporter.py`, `infrastructure/kubernetes/prometheus.yml`. Exported metrics cover lag, checkpoints, request latency, catalog and projection counts. Kubernetes adds readiness and resource series.
- **Alternatives:** OpenTelemetry with another metrics backend, VictoriaMetrics or a managed service. Prometheus fits Kubernetes discovery; label cardinality and retention need control.
- **Interview Q:** How do you distinguish zero from missing data? **A:** A zero series is a measurement; absent data indicates unavailable scrape or metric. The UI reports this distinction.

### Grafana
- **What and why:** Visualizes time-series metrics in dashboards with data source queries and panels.
- **Hidden:** `monitoring/grafana/dashboards/`, `monitoring/grafana/provisioning/`, `scripts/inspect_monitoring.py`. Eight dashboards are provisioned as JSON; the audit performs actual PromQL queries and checks numeric panels per dashboard.
- **Alternatives:** Kibana, custom dashboards or cloud monitoring surfaces. Grafana offers flexible datasources, while query correctness and meaningful alert thresholds remain engineering work.
- **Interview Q:** How did we verify dashboard data? **A:** Query each provisioned panel against Prometheus, assert numeric series and independently check the expected services.

### Trivy
- **What and why:** Container vulnerability scanner identifies OS and language-package advisories from image contents.
- **Hidden:** `ci.yml`, `release.yml`, `docs/security.md`, `docs/security-findings.md`. Scan four application images for high and critical packages; retain JSON artifacts. Release refuses fixable high/critical findings. Earlier upgrades reduced all critical findings to zero.
- **Alternatives:** Grype, Snyk or a registry scanner. Package scanning gives actionable evidence but does not establish exploitability or guarantee an image is secure. Shaded JARs need connector-compatible upstream releases.
- **Interview Q:** Why not replace every bundled Java JAR by hand? **A:** Shaded dependencies relocate classes and participate in connector compatibility. Upgrading at the upstream artifact boundary and running end-to-end tests preserves behavior; unresolved findings stay visible.

## Actual debugging stories

| Problem observed | Diagnosis and implemented fix | Verification |
| --- | --- | --- |
| SeaweedFS pod replacement lost archive reads | Mini advertised a changing pod address; its internal volume HTTP requests timed out. Use stable loopback inside the all-in-one pod and a private S3 ClusterIP. | Archived object SHA-256, Iceberg history and new inference after pod replacement. |
| Iceberg checkpoint committed zero rows on kind | The operator-generated Java 17 configuration omitted standard module-access options. Kryo raised `InaccessibleObjectException`. Restored the Flink distribution options. | Actual successful checkpoints and count-distinct history queries. |
| PostgreSQL restart broke projection writes | The materializer held a stale connection. Reconnect and retry the same uncommitted event with bounded backoff. | Unit tests for retry/offset ordering and 33 subsequent synthetic results. |
| Gateway current-state endpoint failed or removed running jobs | Flink 1.20 SQL Gateway needs v2 session configuration and execution timeout zero. Starting it through Compose previously recreated JobManager. Build in advance and use `--no-deps --no-recreate`. | Real terminal Fluss read and original Flink job ID still RUNNING. |
| Out-of-order test crashed or failed planning | Null parsed timestamps caused row-time failure; a filtered view caused a Calcite planner assertion. Use computed `safe_event_time`, a non-advancing sentinel, and filter null events before aggregation. | Actual tumble 3, slide 3/3, and late input excluded after a later barrier closes both window outputs. |

## Practice

Start with the [five-minute demonstration](../demo.md), then walk through the relevant code before describing alternatives. Use the [measured benchmarks](../benchmarks.md) and [validation](../VALIDATION.md) for precise claims. Explain how each failure was diagnosed through real logs and data consistency, and state where the single-node research profile limits conclusions.
