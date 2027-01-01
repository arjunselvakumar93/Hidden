# Hidden

**Intelligence beneath the surface.**

Hidden is a research engineering platform for real-time chest-radiography ingestion, event processing, CPU inference and streaming lakehouse analytics. It addresses the engineering challenge of carrying imaging studies through a traceable, durable pipeline while keeping DICOM bytes private, workloads independently scalable and operational state measurable. Model outputs are experimental research predictions.

## Architecture

```mermaid
flowchart LR
    A[DICOM privacy gate] --> B[Orthanc]
    B --> C[SeaweedFS S3 archive]
    C --> D[Kafka metadata]
    D --> E[Flink stream processing]
    E --> F[CPU inference workers]
    F --> D
    D --> G[Fluss current state and lifecycle log]
    D --> H[Iceberg historical storage]
    D --> I[PostgreSQL projection]
    I --> J[FastAPI]
    G --> J
    H --> J
    J --> K[React dashboard]
    L[PostgreSQL policy CDC] --> E
    M[Prometheus] --> N[Grafana]
```

Kafka transports metadata references in keyed partitions. Flink deduplicates, validates, enriches via CDC and computes event-time windows. CPU inference consumes requests and publishes versioned results. Fluss maintains current-state and append-only lifecycle tables; Iceberg stores historical snapshots on object storage. FastAPI exposes the durable PostgreSQL projection, the optional Fluss point query and the Iceberg snapshot summary. React displays six operational views. Acknowledged event delivery and idempotent projection support at-least-once processing with bounded deduplication, without an end-to-end exactly-once claim.

**Stack:** Python/FastAPI, React/TypeScript, PostgreSQL, Orthanc, Kafka 3.9, Flink 1.20, Fluss 0.8, Iceberg, SeaweedFS, TorchXRayVision model, PyTorch CPU, Docker Compose, Kubernetes, Strimzi, Flink Kubernetes Operator, Helm, Prometheus, Grafana and GitHub Actions. The Linux image pins and security upgrade history are in the [security review](docs/security.md); native validation used the earlier Flink 1.20.1 and Iceberg 1.8.1 versions.

## Evidence at a glance

- Nineteen approved real frontal DICOM copies were archived and SHA-256 verified; the patched CPU model rerun processed all 19 with zero failures and a 327.50 ms forward-pass p95.
- A 10,000-event native metadata burst delivered all messages without missing records, duplicates or end lag at 3,696.23 consumed/committed records per second.
- Equal 12-image synthetic Linux batches initially achieved 2.223 images/s with one worker and 3.592 images/s with two (1.616x speedup); repeats measured 0.719x, 0.806x, 0.785x and 1.060x. Every batch completed. Iceberg was queried at 33 unique historical rows and its earlier nine-row snapshot.
- Linux Compose verified Fluss lifecycle and terminal writes, log streaming, Iceberg persistence and multiple recovery experiments. Full kind CI passed on January 1, with nine synthetic results, six archived objects, Fluss and Iceberg queries, storage and worker pod replacement, API rolling update, eight live Grafana dashboards and six browser views.

See the [Phase 3 acceptance report](docs/FINAL_REPORT.md), [implementation status matrix](ROADMAP.md), [actual validation](docs/VALIDATION.md), [benchmark report](docs/benchmarks.md), [failure recovery](docs/failure-recovery.md), [architecture](ARCHITECTURE.md) and [synthetic dashboard screenshots](docs/screenshots/README.md).

## Local development

Prerequisites: a working Linux Docker engine with Compose v2, approximately 8+ GiB available for the core profile, Python 3.11 and Node 22. The optional profiles increase resource usage. On the 16 GiB laptop start only what fits, and use CI for full-stack verification. See [Docker setup](docs/docker.md) and [Windows troubleshooting](docs/troubleshooting.md).

From the repository root in PowerShell, with a working Docker engine:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt -r requirements-dev.txt
docker compose config --quiet
docker compose up -d --build --wait kafka postgres orthanc jobmanager taskmanager api materializer
./scripts/start-streaming.ps1
.venv/Scripts/python -m scripts.synthetic_dicom data/synthetic --count 3
.venv/Scripts/python -m services.replay data/synthetic --rate 1
```

Run the UI locally:

```powershell
cd frontend
npm ci
npm run dev
```

Open http://127.0.0.1:5173, API http://127.0.0.1:8000/docs, Orthanc http://127.0.0.1:8042 and Flink http://127.0.0.1:8081. Orthanc uses isolated development credentials documented in Compose. Use only authorized, reviewed, de-identified imaging data; privacy markers alone do not prove anonymity.

Enable independently as resources permit:

```powershell
docker compose --profile web up -d --build frontend
docker compose --profile archive up -d object-store
docker compose --profile inference up -d --build inference
docker compose --profile lakehouse build sql-gateway
docker compose --profile lakehouse up -d zookeeper coordinator-server tablet-server
docker compose --profile lakehouse up -d --no-deps --no-recreate sql-gateway
docker compose --profile monitoring up -d --build metrics-exporter prometheus grafana
```

Configure the optional archive and live/history API endpoints before starting the API, using private development credentials. Submit Fluss and Iceberg SQL using the steps in the Verify workflow and [Docker setup](docs/docker.md). The CPU model downloads a locally cached checksummed weight artifact; data and weights are excluded from Git.

## Kubernetes and CI/CD

Use the isolated cluster name `hidden-dev` and context `kind-hidden-dev`. The [Kubernetes guide](docs/kubernetes.md) shows pinned operator installation, Helm values, workload verification, private Services, PVCs, monitoring and rollback. `values-kind.yaml` reduces CPU reservations for the hosted integration node while retaining memory budgets and burst limits.

The Verify workflow runs actual tests on pull requests, main pushes, manually dispatched runs and feature pushes without open PRs. Covered tests include lint/format, Python, TypeScript build, secret scan, Compose runtime, synthetic DICOM, Fluss, Iceberg, recovery, scaling, Helm and kind. The [CI/CD guide](docs/ci-cd.md) describes the main-only approval-controlled GHCR release workflow and digest-based rollback. No release has been dispatched.

## Research data and security

The local TCIA MIDRC-RICORD-1C subset is licensed for non-commercial research. The preparation and audit scripts preserve original files, reject identifying metadata and require explicit privacy markers. The archive is private and content-addressed. Source data, local model caches, native runtime and screenshots containing real study projections are excluded from Git. Public CI uses generated synthetic DICOMs. Container scan results and remaining findings are documented in [security and privacy](docs/security.md) and [validation](docs/VALIDATION.md); production release and clinical deployment require further review.

## Learn Hidden

- [Beginner-friendly distributed lab](docs/learning/phase2-lab.md)
- [Streaming fundamentals](docs/learning/streaming.md)
- [Streaming lakehouse](docs/learning/streaming-lakehouse.md)
- [Kubernetes and Helm](docs/learning/kubernetes.md)
- [Technical interview guide](docs/learning/interview-guide.md)

Full multi-node HA, production security hardening, sustained maximum-load tests and clinical validation remain outside the verified research scope.
