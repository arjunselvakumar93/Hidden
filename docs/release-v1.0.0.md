# Hidden v1.0.0 research milestone — draft release notes

## Overview

Hidden is an integrated chest-radiography research engineering platform for private DICOM ingestion, event processing, real CPU research-model inference, operational state and historical lakehouse analytics. This milestone prepares a reproducible research and professional portfolio reference.

## Features and architecture

- Orthanc ingestion with prepared metadata checks and private SHA-256-addressed SeaweedFS archive.
- Kafka event transport, Flink validation and bounded stateful deduplication, event-time windows, PostgreSQL CDC and checkpointing.
- Real CPU XRV inference, versioned events, database reconnect and offset commit ordering.
- Fluss current-state and append-only lifecycle tables, Iceberg historical snapshots and time travel, PostgreSQL projection, FastAPI and six React views.
- Docker Compose light/full demo commands, Kubernetes kind manifests, operator-managed Kafka/Flink, Helm, Prometheus, eight Grafana dashboards and CI integration.

## Verified capabilities

The prior implementation's final all-green Verify run 53121070122 covered 29 unit/regression plus three live integration tests, 33 successful synthetic Compose studies and nine successful kind studies, six verified archived objects and 36 Fluss lifecycle events. The local patched research-model test processed all 19 approved frontal medical images. Kubernetes storage, worker and API replacement recovered in 47, 6 and 12 seconds in that run. Six genuine synthetic dashboard screenshots and measured performance are linked below.

## Performance and limits

The approved local 19-image CPU test achieved 5.753 images/s of forward passes with p95 216.75 ms. Six equal 12-image Linux scaling measurements ranged from 0.719x to 1.616x; all batches completed with zero failures. These are small workloads on shared infrastructure and measure different boundaries from Kafka metadata throughput or clinical performance.

## Installation and documentation

- [Run profiles](run-profiles.md) and [demonstration](demo.md)
- [Architecture](../ARCHITECTURE.md), [validation](VALIDATION.md), [benchmarks](benchmarks.md) and [recovery](failure-recovery.md)
- [Security and limitations](security.md) and [advisory inventory](security-findings.md)
- [Portfolio materials](portfolio.md), [interview guide](learning/interview-guide.md) and [screenshots](screenshots/README.md)

## Known issues and release status

The retained Phase 4 security scan has zero critical findings across all four application images, zero frontend high findings, 54 Debian high findings per Python image without listed fixes and 30 fixable high findings in bundled Java dependencies. See the Phase 4 security review and latest CI comparison before considering release. Existing release publication requires a main-only owner approval and passing the fixable high/critical gate. No production images or release are published while unresolved fixable findings remain.

The 16 GB Windows laptop needs administrator WSL2/Docker repair. Full Linux/kind tests use isolated runners. The single-node development profile does not establish multi-node HA, production clinical safety, regulatory compliance, or performance under sustained load. Research and educational use only; no clinical deployment readiness claim.

The Phase 4 final branch retains Hadoop 3.4.3 after actual candidate 3.5.0 testing increased the Java high findings from 30 to 31 despite passing runtime integration. The retained branch passed all seven Verify jobs, including both demonstrations, explicit three-job checkpoint restoration and full Kubernetes recovery. See the [Phase 4 acceptance report](PHASE4_ACCEPTANCE.md) for all test and security evidence.
