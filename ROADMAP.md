# Phase status

- 0 Foundation: source created; environment blockers recorded.
- 1–2 Replay and events: implemented for DICOM input; synthetic fixture and schema tests pass; real dataset acquisition and integration checks pending.
- 3 Streaming: SQL dedup and standalone CDC source supplied; window SQL supplied; execution, enrichment and recovery pending.
- 4 Fluss and Iceberg: table DDL and result write SQL supplied; connector deployment, write execution, tiering and verification pending.
- 5 Inference: TorchScript worker implemented; model acquisition, evaluation and runtime validation pending.
- 6 Kubernetes: namespace, Kafka CRs, Flink session CR and Helm chart supplied; Helm lint and render pass. Full cluster and deployment verification pending.
- 7 API and dashboard: Python API tests, TypeScript checking and production build pass; live integration verification pending.
- 8 Monitoring: basic Prometheus scrape and Grafana provisioning supplied; distributed metrics pending.
- 9 Integration and recovery: pending.
- 10 CI: starter workflow supplied; remote workflow run pending.
- 11 Benchmark: local event schema validation measured; distributed performance pending.
- 12 Release: research prototype foundation documented; portfolio release pending completion of runtime criteria.
