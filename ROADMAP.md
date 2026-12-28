# Implementation status

| Capability | Status |
| --- | --- |
| Real medical data download and metadata preparation | Implemented and runtime verified: 20 acquired, 19 frontal copies passed local gate |
| Orthanc ingestion and Kafka publication | Implemented and runtime verified |
| Stateful Flink deduplication and inference requests | Implemented and runtime verified |
| Event-time tumbling aggregation | Implemented and runtime verified, eight observed records |
| Sliding window SQL | Implemented and runtime verified; 21 observed records |
| PostgreSQL CDC enrichment | Implemented and runtime verified, real insert and update propagated |
| CPU model and inference worker | Implemented and runtime verified, 19 completed |
| PostgreSQL projection, FastAPI and React | Implemented and runtime verified |
| Iceberg historical result storage and S3 | Implemented and runtime verified, 19 unique records queried |
| Fluss live-state | Partially implemented; native Windows RocksDB dependency blocks reliable tablet leader and writes |
| Prometheus and Grafana | Implemented and runtime verified for native app, worker, Kafka/Flink metrics; Kubernetes/Fluss detail unavailable |
| Native worker and Flink recovery | Implemented and runtime verified |
| Kubernetes local and full profiles | Blocked by Docker Desktop/WSL; initial manifests and Helm render verified |
| Automated testing | 19 Python tests and one six-view Playwright test passed |
| Distributed benchmarking | Partially implemented; real Kafka/API/CPU inference and local recovery measured, sustained end-to-end and Kubernetes benchmarks pending |
| Clinical evaluation, high availability and production hardening | Not implemented |
