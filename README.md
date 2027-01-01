# Hidden

[![Verify](https://github.com/arjunselvakumar93/Hidden/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/arjunselvakumar93/Hidden/actions/workflows/ci.yml)

**Intelligence beneath the surface.**

Hidden is a research engineering platform for real-time chest-radiography ingestion, event-driven processing, experimental CPU inference and streaming lakehouse analytics. Imaging workflows involve large private files, multiple processing stages and infrastructure that can fail independently. Hidden explores how researchers, imaging informatics teams and engineering teams can trace each study, preserve results, investigate delays and recover processing through independently scalable components.

![Real synthetic dashboard from the verified kind deployment](docs/screenshots/overview.png)

[Six genuine synthetic dashboard views](docs/screenshots/README.md) · [Five-minute demonstration](docs/demo.md) · [Portfolio and interview materials](docs/portfolio.md) · [Phase 4 acceptance evidence](docs/PHASE4_ACCEPTANCE.md)

## Architecture

```mermaid
flowchart LR
    A[DICOM privacy gate] --> B[Orthanc]
    B --> C[Private SeaweedFS S3 archive]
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

Kafka carries references rather than image payloads. Flink validates metadata, deduplicates, enriches via CDC and computes event-time windows. Independent CPU workers publish versioned research-model results. Fluss serves the current state and lifecycle log; Iceberg stores historical snapshots on private object storage. FastAPI exposes the durable PostgreSQL projection, Fluss queries and Iceberg metadata. React presents six views, and Prometheus/Grafana provide observed health and performance. Stable event IDs and acknowledgement ordering support at-least-once delivery with idempotent projections.

**Stack:** Python/FastAPI, React/TypeScript, PostgreSQL and CDC, Orthanc, Kafka 3.9, Flink 1.20, Fluss 0.8, Iceberg, SeaweedFS, PyTorch CPU, MONAI, TorchXRayVision, Docker Compose, Kubernetes, Strimzi, Flink Kubernetes Operator, Helm, GitHub Actions, Prometheus, Grafana and Trivy.

## Windows presentation mode without Docker

Use the [local presentation guide](docs/presentation.md) to run genuine CPU inference on Windows with the shared dashboard, SQLite history, explicitly simulated distributed stages and recorded CI evidence. Double-click `Setup-Hidden.bat` once, then `Start-Hidden.bat`. A separate sanitized static build supports GitHub Pages.

## Quick start

Requires a Linux Docker engine with Compose v2, Python 3.11+ and adequate free memory. For Windows use PowerShell with Docker Desktop's working WSL2 backend. Clone the repository and enter it.

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt -r requirements-dev.txt
.venv/Scripts/python -m scripts.demo start --project hidden-demo-light
.venv/Scripts/python -m scripts.demo run --project hidden-demo-light
.venv/Scripts/python -m scripts.demo stop --project hidden-demo-light
```

Linux uses `.venv/bin/python` in place of `.venv/Scripts/python`. The lightweight profile exercises ingestion, archive checksums, Kafka, real Flink requests and a single CPU model worker with three synthetic images, and omits the lakehouse and monitoring services to conserve memory. For Fluss/Iceberg and monitoring, use `--profile full --project hidden-demo-full` with the same commands and the documented model-cache prerequisite. Use a fresh demo project name for each stopped environment because named volumes are retained. The [run profiles guide](docs/run-profiles.md) has exact cross-platform commands, health/recovery steps, expected outputs, private service URLs and full kind Kubernetes instructions.

Open [React](http://127.0.0.1:8080), [FastAPI OpenAPI](http://127.0.0.1:8000/docs), [Flink](http://127.0.0.1:8081) and [Orthanc](http://127.0.0.1:8042). Full Compose also exposes [Prometheus](http://127.0.0.1:9090) and [Grafana](http://127.0.0.1:3000). A constrained Windows laptop can use synthetic-only CI while its Docker/WSL environment is repaired.

## Measured evidence

| Experiment | Observed result |
| --- | --- |
| Approved real frontal radiographs | 19 processed, zero failures; patched CPU forward-pass p95 216.75 ms |
| Native 10,000-event metadata burst | 3,696.23 consumed/committed records/s; no missing or duplicate events, zero end lag |
| Linux 12-image scaling | 1.616x, 0.719x, 0.806x, 0.785x, 1.060x, 1.367x measured in separate equal-batch experiments; all batches completed |
| Full Compose | 33 synthetic studies, zero failures; Iceberg time travel and live CDC |
| Full Kubernetes | 9 synthetic results, 6 archived objects, 36 unique Fluss lifecycle events; 8 Grafana dashboards and 6 browser views |
| Kubernetes recovery | Phase 4 retained runtime: storage replacement 49 s, worker replacement 7 s, API rolling update 12 s |
| Flink checkpoint restoration | All three streaming jobs restored in 5 s; nine unique historical results retained |

See the [benchmark report](docs/benchmarks.md), [recovery evidence](docs/failure-recovery.md), [full validation history](docs/VALIDATION.md) and [implementation status](ROADMAP.md). The prior merged implementation passed all six checks in [run 53121070122](https://github.com/arjunselvakumar93/Hidden/actions/runs/53121070122); the badge tracks the main branch.

## Research and security

Real TCIA data and model weights remain local, excluded from source control. The local cohort is approved, reviewed and privacy-screened, with 19 real frontal copies used for engineering tests. All public CI and screenshots use generated fixtures. Model outputs are experimental, and the platform is intended for research and education. Clinical validation, multi-node production HA, sustained capacity and regulatory readiness remain outside the verified scope.

The prior application-image scan eliminated all critical, frontend and Python high findings. Bundled Java high findings and Debian advisories remain; see the [security review](docs/security.md) and [advisory inventory](docs/security-findings.md). The main-only approval-controlled release workflow blocks fixable high/critical vulnerabilities. See the [v1.0.0 draft release notes](docs/release-v1.0.0.md).

## Learn and reproduce

- [Architecture and engineering decisions](ARCHITECTURE.md)
- [Complete technical interview guide](docs/learning/interview-guide.md)
- [Nontechnical overview](docs/learning/nontechnical-guide.md)
- [Beginner distributed lab](docs/learning/phase2-lab.md)
- [Kubernetes deployment](docs/kubernetes.md)
- [CI/CD and rollback](docs/ci-cd.md)
- [Windows troubleshooting](docs/troubleshooting.md)
