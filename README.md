# Hidden

**Intelligence beneath the surface.**

Research prototype for medical imaging event processing. This foundation is under development. It is not a clinically validated diagnostic product.

## Local development

Prerequisites: Docker Desktop (Compose v2), 8+ GB available Docker memory, Python 3.11 and Node 20+. Use only authorized, de-identified public DICOM data. A de-identification marker is necessary but does not independently prove anonymity; verify dataset provenance, metadata and burned-in identifiers before replay.

From the repository root in PowerShell:

```powershell
docker compose up -d --build
./scripts/start-streaming.ps1
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/python -m services.replay C:/approved-dicom --rate 1
cd frontend
npm install
npm run dev
```

Open the URL Vite prints. The dashboard reads API data on localhost:8000. Flink UI is on localhost:8081. Orthanc uses local-only test credentials hidden / hidden-local. Use a private test machine.

Inference uses the TorchXRayVision DenseNet-121 research model with a locally cached, pinned release weight hash. Run `docker compose --profile inference up -d --build inference`. Weights are acquired locally and excluded from Git. No clinical evaluation is claimed.

Enable Prometheus and Grafana (localhost:3000) with `docker compose --profile monitoring up -d prometheus grafana`.

## Kubernetes foundation

Identify a local kind context explicitly before running deployment commands. Build and load the API image, install Strimzi 0.45.0 separately, and provision PostgreSQL with lakehouse/init.sql and Orthanc. Create hidden-config in hidden-app containing DATABASE_URL, KAFKA_BOOTSTRAP and Orthanc environment variables using local test values.

```powershell
kubectl --context kind-hidden apply -f infrastructure/kubernetes/namespaces.yaml
kubectl --context kind-hidden apply -f infrastructure/kubernetes/kafka.yaml
kubectl --context kind-hidden apply -f infrastructure/kubernetes/topics.yaml
docker build -t hidden-app:0.1.0 -f infrastructure/docker/Dockerfile .
kind load docker-image hidden-app:0.1.0 --name hidden
helm lint infrastructure/helm/hidden
helm upgrade --install hidden infrastructure/helm/hidden -n hidden-app --kube-context kind-hidden -f infrastructure/helm/hidden/values-local.yaml
```

Roll back a previously deployed revision with `helm rollback hidden REVISION -n hidden-app --kube-context kind-hidden`.

This chart covers API and projection workloads. Linux Compose has verified Fluss, Iceberg, CPU inference, recovery and monitoring; the isolated kind smoke has verified Kafka/Flink operators and persistent application deployment. Full Kubernetes validation is in progress, and clinical evaluation remains open. See docs/VALIDATION.md, docs/kubernetes.md and ROADMAP.md.

## Verified native Windows runtime

The Windows runtime fallback has been exercised on real TCIA imaging data without Docker. The local services are available while their development processes are running:

- Hidden dashboard: http://127.0.0.1:5173
- FastAPI: http://127.0.0.1:8000/docs
- Flink: http://127.0.0.1:18081
- Orthanc: http://127.0.0.1:18042 (local test account hidden / hidden-local)
- Prometheus: http://127.0.0.1:19090
- Grafana: http://127.0.0.1:13000 (local test account hidden / hidden-local)

The native PostgreSQL, Kafka, Flink, Orthanc, inference worker, API projection, SeaweedFS object storage, Iceberg sink and monitoring were tested on the named loopback ports. See docs/VALIDATION.md and docs/benchmarks.md for measured evidence and docs/data-sources.md for data provenance. Fluss table initialization is blocked by its bundled Windows RocksDB debug runtime. Use the supported Linux container profile once Docker Desktop is repaired. Kubernetes testing requires the explicit kind-hidden-dev context.

## Phase 2 runtime status

The Linux CI kind smoke test has validated Kafka, persistent PostgreSQL/Orthanc volumes, the Helm API and projection, synthetic ingestion, pod replacement and two API replicas. See [validation evidence](docs/VALIDATION.md), [CI and release](docs/ci-cd.md), and [runtime troubleshooting](docs/troubleshooting.md). Linux distributed model and lakehouse deployment has been verified through Compose; full kind validation is in progress.

Optional DICOM archive: set `IMAGE_ARCHIVE_ENDPOINT` and `IMAGE_ARCHIVE_BUCKET`, and provide S3 credentials through the normal AWS SDK credential chain. Replay stores content-addressed, SHA-256-verified bytes, then publishes metadata references only. Use `python -m scripts.verify_archive` to verify stored objects against the actual Kafka references.
