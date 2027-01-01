# Run Hidden

These profiles use the existing research pipeline and generated DICOM fixtures. Start with a working Linux Docker engine and Compose v2. The Windows host needs a functioning WSL2-backed Docker Desktop. The lightweight profile needs roughly 8 GiB available to Docker and the host, depending on other processes. The full profile is intended for a resourced Linux host (the CI runner has about 16 GiB and four CPU cores); avoid running it alongside the native JVM stack on a constrained laptop.

## Setup

Clone the repository and enter it. Install Python 3.11 or later, Docker with Compose v2 and, for local frontend development, Node 22. The containerized frontend requires no host Node installation.

Windows PowerShell:

```powershell
git clone https://github.com/arjunselvakumar93/Hidden.git
cd Hidden
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt -r requirements-dev.txt
docker version
docker compose version
```

Linux shell:

```bash
git clone https://github.com/arjunselvakumar93/Hidden.git
cd Hidden
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt -r requirements-dev.txt
docker version
docker compose version
```

The Server section of `docker version` must show Linux. See [Windows troubleshooting](troubleshooting.md) for administrator repair instructions. The demo command uses a separately named Compose project (`hidden-demo` or `hidden-demo-<id>`), fixed local-only ports and synthetic fixtures under ignored `data/demo`. Stop any competing local project using those ports before starting. The commands never delete named volumes. Start needs a fresh project name; for a second demonstration on a running project, use `run` again. For a stopped project with persisted data, use a fresh name instead of silently resubmitting historical streaming jobs.

## Lightweight demonstration

This launches Kafka, PostgreSQL, Orthanc, Flink, the S3 archive, FastAPI, materializer, one CPU inference worker and React. It exercises genuine ingestion, SHA-256 archival, Kafka events, Flink deduplication and real inference with three synthetic images per batch. Fluss, Iceberg and monitoring are omitted to conserve memory. No mock inference results are generated. The first run downloads the checksummed public model; the project-local models directory must be writable by UID 10001 (on Linux, mkdir -p models and sudo chown 10001:10001 models as described below).

PowerShell:

```powershell
.venv/Scripts/python -m scripts.demo start --project hidden-demo-light
.venv/Scripts/python -m scripts.demo run --project hidden-demo-light
.venv/Scripts/python -m scripts.demo check --project hidden-demo-light
.venv/Scripts/python -m scripts.demo recover --project hidden-demo-light
.venv/Scripts/python -m scripts.demo stop --project hidden-demo-light
```

Linux uses `.venv/bin/python` in the same commands:

```bash
.venv/bin/python -m scripts.demo start --project hidden-demo-light
.venv/bin/python -m scripts.demo run --project hidden-demo-light
.venv/bin/python -m scripts.demo recover --project hidden-demo-light
.venv/bin/python -m scripts.demo stop --project hidden-demo-light
```

The final overview of an empty project after one batch should show `studies: 3`, `completed: 3`, `failed: 0`; `inference.requested` should have three events even though six received records were sent by replay. The archive audit verifies three objects. The PostgreSQL restart checks the retained projection. The UI accurately displays absent optional service metrics.

## Full Docker Compose

The full profile retains actual CPU inference using the checksummed XRV DenseNet and adds Fluss, Iceberg, SQL Gateway, Prometheus and Grafana. The first launch builds images and downloads the cached public model weights. Allow several minutes for startup and checkpointing. Linux container worker UID 10001 needs write access to the project-local `models` directory. On Linux, create it with `mkdir -p models` and, on this dedicated folder only, `sudo chown 10001:10001 models`. Docker Desktop normally supplies compatible bind-mount access; verify the worker can write the folder. The host model cache and DICOM files are ignored by Git.

PowerShell:

```powershell
.venv/Scripts/python -m scripts.demo start --profile full --project hidden-demo-full
.venv/Scripts/python -m scripts.demo run --profile full --project hidden-demo-full
.venv/Scripts/python -m scripts.demo check --profile full --project hidden-demo-full
.venv/Scripts/python -m scripts.demo recover --profile full --project hidden-demo-full
.venv/Scripts/python -m scripts.demo stop --project hidden-demo-full
```

Linux:

```bash
.venv/bin/python -m scripts.demo start --profile full --project hidden-demo-full
.venv/bin/python -m scripts.demo run --profile full --project hidden-demo-full
.venv/bin/python -m scripts.demo check --profile full --project hidden-demo-full
.venv/bin/python -m scripts.demo recover --profile full --project hidden-demo-full
.venv/bin/python -m scripts.demo stop --project hidden-demo-full
```

Expected on a fresh stack: three unique studies, three completed real model results, zero failed, three checksum-verified objects, terminal `inference.completed` in Fluss and three Iceberg historical records after a checkpoint. The output score is an experimental research prediction on generated pixels. Recovery restarts the isolated PostgreSQL and S3 services and checks retained counts, history and archive bytes. See [the lower-level Compose commands](docker.md) and [five-minute demonstration](demo.md).

## Kubernetes

Follow the [isolated kind deployment](kubernetes.md) with the explicit context `kind-hidden-dev`. The full profile includes Strimzi and Flink Operator, application Helm chart, SeaweedFS, Fluss, PostgreSQL, Orthanc and monitoring. The GitHub Actions Verify workflow has the exact automated build, Secret creation, operator, SQL submission, fixture, recovery and health commands. For a resource-constrained laptop, use the public synthetic-only workflow by pushing a branch or manually dispatching Verify instead of building all images locally.

With GitHub CLI authenticated, dispatch the full synthetic deployment on the release branch from either PowerShell or Linux:

```bash
gh workflow run ci.yml --repo arjunselvakumar93/Hidden --ref feature/v1-research-release
gh run list --repo arjunselvakumar93/Hidden --branch feature/v1-research-release --limit 3
gh run watch RUN_ID --repo arjunselvakumar93/Hidden --exit-status
```

Replace `RUN_ID` with the newly dispatched workflow ID. The runner creates the isolated kind cluster, runs the actual full pipeline, captures synthetic screenshots and removes its ephemeral cluster. For an already deployed local kind profile, use separate terminals for the following commands:

```bash
kubectl --context kind-hidden-dev -n hidden-app port-forward svc/hidden-frontend 8080:8080
kubectl --context kind-hidden-dev -n hidden-app port-forward svc/hidden-api 8000:8000
kubectl --context kind-hidden-dev -n hidden-streaming port-forward svc/hidden-flink-rest 8081:8081
kubectl --context kind-hidden-dev -n hidden-monitoring port-forward svc/prometheus 9090:9090
kubectl --context kind-hidden-dev -n hidden-monitoring port-forward svc/grafana 3000:3000
```

## URLs

| Service | Compose URL | Kubernetes access |
| --- | --- | --- |
| React | http://127.0.0.1:8080 | port-forward `svc/hidden-frontend` in `hidden-app` |
| FastAPI | http://127.0.0.1:8000/docs | port-forward `svc/hidden-api` in `hidden-app` |
| Orthanc | http://127.0.0.1:8042 | private `hidden-data` service |
| Flink | http://127.0.0.1:8081 | port-forward `svc/hidden-flink-rest` in `hidden-streaming` |
| Prometheus | http://127.0.0.1:9090 | port-forward `svc/prometheus` in `hidden-monitoring` |
| Grafana | http://127.0.0.1:3000 | port-forward `svc/grafana` in `hidden-monitoring` |

Grafana and Orthanc use the isolated local development accounts documented in the manifests. Keep the interfaces loopback-bound. Do not expose the demo to a shared network.
