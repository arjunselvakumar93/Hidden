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

Inference requires an independently evaluated TorchScript model accepting a single-channel 224x224 intensity-scaled tensor and returning one binary logit. Place it at models/model.pt, then run `docker compose --profile inference up -d --build inference`. No model weights or clinical performance claims are included.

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

This chart covers API and projection workloads. Full distributed Kubernetes, Fluss, Iceberg, integrated CDC, model evaluation and recovery validation remain open. See docs/VALIDATION.md, docs/kubernetes.md and ROADMAP.md.
