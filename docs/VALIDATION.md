# Validation record

Environment inspected on 2026-12-28: Windows 11 build 22631, Git 2.47.0, Node 24.20.0, npm 11.19.0, accessible Python 3.12.15 via uv. Python 3.10 registry launcher was inaccessible. Docker CLI 29.8.2 and Compose were discovered in Docker-old. Docker daemon connection failed because the docker_engine named pipe did not exist. No local or remote cluster was identified. Helm 3.18.6 was downloaded and SHA-256 verified within the ignored project tools directory.

## Executed

- Python pytest with workspace basetemp: 8 passed, one dependency deprecation warning (Starlette/anyio).
- Python compileall: passed.
- Frontend TypeScript check: passed.
- Vite production build: passed; bundle size warning for chart library.
- Docker Compose config --quiet: passed.
- Helm lint: one chart linted, zero failed.
- Helm template with cloud values: passed.

## Measured benchmark

Command: python -m benchmarks.event_validation --count 10000

On Python 3.12.15, Windows 11, 10,000 local schema decodes: 175,188.72 events/sec, p50 5.2 microseconds, p95 7.1 microseconds, p99 9.7 microseconds. This is a local CPU microbenchmark. Network throughput, model inference performance and end-to-end performance have not been measured. Hardware CPU model and memory utilization were not recorded for this run.

## Unverified

Docker daemon unavailable: no container build, Kafka traffic, Orthanc upload, Flink, CDC, inference, Fluss or Iceberg runtime result has been measured. Kubernetes deployment and failure recovery remain unverified. No model accuracy result is available.

Official integration references reviewed:
- https://flink.apache.org/downloads/
- https://strimzi.io/docs/operators/0.45.0/deploying
- https://orthanc.uclouvain.be/book/users/rest.html
- https://fluss.apache.org/docs/0.8/engine-flink/getting-started/
- https://iceberg.apache.org/docs/1.8.1/flink-configuration/
- https://physionet.org/content/vindr-cxr/1.0.0/
