# Five-minute interview demonstration

Prepare the full profile in advance using [Run Hidden](run-profiles.md). On a constrained laptop, open the six screenshots and the latest verified GitHub Actions results while the local Docker/WSL setup is unavailable. Cold builds, model download and checkpoint recovery are outside the five-minute presentation window.

| Time | Show | Explain |
| --- | --- | --- |
| 0:00–0:45 | Architecture diagram and React Overview | Imaging bytes stay in Orthanc and private content-addressed S3, while Kafka moves event metadata. |
| 0:45–1:45 | Run the three-image synthetic batch from the terminal | The same images are replayed twice; compare three new studies and requests with six received records. Stable correlation IDs and Flink deduplication prevent duplicate requests. |
| 1:45–2:30 | Imaging Studies and AI Inference | Select a synthetic study to read the terminal Fluss state. The CPU model runs genuine inference on synthetic pixels; the score is experimental. |
| 2:30–3:15 | Historical Analytics | Iceberg records match completed results after a checkpoint; show snapshots and data files. |
| 3:15–4:00 | Streaming Operations, Infrastructure and Grafana | Inspect Kafka lag, checkpoints, inference latency, service state and eight provisioned dashboards. |
| 4:00–5:00 | Controlled recovery | Restart the isolated data service with the recovery command. Confirm the same counts, verified archive bytes and history after recovery. If a checkpoint or storage restart takes longer, show the measured past recovery evidence and let the command finish. |

## Commands during the demonstration

From the running full profile, PowerShell:

```powershell
.venv/Scripts/python -m scripts.demo run --profile full --project hidden-demo-full
.venv/Scripts/python -m scripts.demo recover --profile full --project hidden-demo-full
```

Linux:

```bash
.venv/bin/python -m scripts.demo run --profile full --project hidden-demo-full
.venv/bin/python -m scripts.demo recover --profile full --project hidden-demo-full
```

Open [React](http://127.0.0.1:8080), [FastAPI OpenAPI](http://127.0.0.1:8000/docs), [Flink](http://127.0.0.1:8081), [Prometheus](http://127.0.0.1:9090), and [Grafana](http://127.0.0.1:3000). For a clean three-image run, expect three completed results, no failed studies, three archived objects and three historical records. The project creates a new fixture directory for each run. Each fresh batch adds three to the existing count.

### Evidence when local Docker is unavailable

Use the [actual dashboard screenshots](screenshots/README.md), [benchmark report](benchmarks.md), [recovery measurements](failure-recovery.md) and [full verification run](https://github.com/arjunselvakumar93/Hidden/actions/runs/53121070122). That run completed 33 synthetic Compose studies and nine Kubernetes studies, verified six archived objects and 36 unique lifecycle events, and exercised eight Grafana dashboards and six browser views. The local research-model benchmark used 19 approved frontal medical images. These are engineering and integration results, with no clinical accuracy claim.
