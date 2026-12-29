# Implementation status

| Capability | Status |
| --- | --- |
| Real medical data download and metadata preparation | Implemented and runtime verified: 20 acquired, 19 frontal copies passed local gate |
| Orthanc ingestion and Kafka publication | Implemented and runtime verified |
| Stateful Flink deduplication and inference requests | Implemented and runtime verified |
| Event-time tumbling aggregation | Implemented and runtime verified, eight observed records |
| Sliding window SQL | Implemented and runtime verified; 21 observed records |
| PostgreSQL CDC enrichment | Implemented and runtime verified, real insert and update propagated |
| CPU model and inference worker | Runtime verified: 19 real frontal images previously, 9 synthetic images in Linux CI with two workers |
| PostgreSQL projection, FastAPI and React | Implemented and runtime verified |
| Iceberg historical result storage and S3 | Implemented and runtime verified, 19 unique records queried |
| Fluss live-state | Linux CI runtime verified: real primary-key writes and multi-stage current-state read, append-log streaming; Windows native blocked |
| Prometheus and Grafana | Implemented and runtime verified for native app, worker, Kafka/Flink metrics; Kubernetes/Fluss detail unavailable |
| Native worker and Flink recovery | Implemented and runtime verified |
| Kubernetes local and full profiles | Isolated Linux kind smoke runtime verified with Strimzi and Flink operators, app/React and PVCs; full profile and local Docker/WSL remain blocked |
| Automated testing | 20 Python tests passed, 3 live native tests skipped; prior six-view Playwright test passed |
| Distributed benchmarking | Partially implemented; real Kafka/API/CPU inference, 100/1k/10k metadata bursts and Kubernetes API recovery measured; sustained end-to-end and distributed inference scaling pending |
| Clinical evaluation, high availability and production hardening | Not implemented |
