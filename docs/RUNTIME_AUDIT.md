# Runtime technical audit

Audit of foundation commits 4ccbdad and c3327a0, 2026-12-28. Both were present locally. The configured origin matched the authorized repository and both commits were pushed; the remote branch hash was confirmed as c3327a02674f8be22bd8e1e232854c35d700e285. A tracked-path and common credential-signature scan found no matches; the development password is explicitly public/local and is not a production credential.

## Findings and implementation priorities

| Component | Findings at audit |
| --- | --- |
| Host | Intel i5-1135G7, 4 cores, 8 threads; user reports 16 GB RAM. Docker executable exists under Docker-old, but neither default nor desktop-linux engine pipes are present. WSL version and distribution commands return installation usage. An attempted Docker Desktop start did not expose a server. |
| Kafka | KRaft single broker config, stable correlation key, synchronous delivery. Consumers crash on malformed JSON; no dead-letter topic. Commit occurs after database transaction or result publication, with duplicate delivery possible. |
| DICOM | Strict privacy markers, private tag rejection, stable UID hash. No dataset acquisition or pixel validation in replay; no frontal orientation requirement; repeated replay deduplicates by instance. |
| Flink | SQL processing-time first-row dedup; event-time minute aggregation separate and not automatically submitted. No sliding window, no tested job plan or recovery; local checkpoint directory configured. |
| CDC | Source-only query, policy changes not used by main processing. Separate slot and logical WAL configured; snapshot/update behavior unknown. |
| Lakehouse | Fluss and Iceberg definitions and sink SQL exist; no actual services, connector jars, REST catalog or object storage. Full result write and tiering remain unverified. |
| Inference | Binary TorchScript contract accepts any local model; no acquired weights or evaluation; preprocessing lacks explicit modality/photometric validation; worker fails on malformed input and lacks retry categorization. |
| Compose | Missing host PostgreSQL endpoint for host API development, object storage, explicit Flink REST health, monitoring profile startup; no daemon for validation. |
| Kubernetes | Namespaces, Strimzi and Flink CRs and API/projection chart only. No cluster, persistent PostgreSQL/Orthanc resources, frontend or inference workload. Flink service account and shared durable checkpoint path are external prerequisites. |
| Backend | PostgreSQL read model; no real infrastructure checks, bounded DB connection deadline or clear unavailable responses. |
| Frontend | Uses backend data; all six views exist. Infrastructure view incorrectly implies connectivity before first fetch; no live service telemetry, image preview or E2E tests. |
| Observability | API latency and request totals only; Grafana basic datasource/graphs. No worker metrics, lag or checkpoint telemetry. |
| Tests and CI | Eight unit tests, frontend build and Compose/Helm config checks. No live integration suite, browser test, failure experiments or distributed benchmarks. |
| Security | Local plaintext Kafka and test credentials only. No real data committed. Harden runtime deployments before production exposure. |

## Blockers

Docker Desktop requires repair/startup on the interactive Windows account and a functioning WSL2 or supported Hyper-V backend. Installing Windows features or rebooting is a system-level operation. No cluster has been created; no unrelated cluster will be modified.

## Source verification

- https://docs.docker.com/desktop/setup/install/windows-install/
- https://docs.docker.com/desktop/features/wsl/
- https://wiki.cancerimagingarchive.net/display/Public/NBIA+Search+REST+API+Guide
- https://wiki.cancerimagingarchive.net/pages/viewpage.action?pageId=163875825
- https://github.com/mlmed/torchxrayvision

## Observed fixes and remaining limitation

- Acquired real data and implemented collection-specific additional privacy minimization.
- Added safe Kafka dead-letter handling, actual CDC join, inference model and runtime telemetry.
- Fixed PostgreSQL CDC UPDATE rejection by requiring REPLICA IDENTITY FULL.
- Verified Iceberg through a real JDBC catalog and S3-compatible SeaweedFS store, including a restart persistence query.
- Fluss table metadata and sink submission succeeded, but key-value replicas failed. Direct RocksDB JNI load produced UnsatisfiedLinkError; PE import inspection of the bundled Windows DLL showed MSVCP140D.dll, VCRUNTIME140D.dll, VCRUNTIME140_1D.dll and ucrtbased.dll. Those are debug runtime dependencies rather than the standard installed release runtime. Fluss officially documents Unix-like support. Use its supported Linux container deployment after Docker is repaired.
- Native recovery and browser tests were actually executed. Docker/Kubernetes remains blocked by host prerequisites.

The first Linux CI run exposed two additional cross-platform issues: uppercase Compose filename was not discovered on Linux, and the original Orthanc tag did not exist. The Compose file was renamed to compose.yaml and Orthanc 25.4.0 was verified against Docker Hub before configuration was updated.
