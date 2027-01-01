# Hidden Phase 3 acceptance report

## Release status

Hidden is an implemented research imaging platform with verified native medical processing and successful full synthetic Compose and Kubernetes integration. The original PR #1 was merged on December 29 outside this work session. The follow-up draft PR #2 includes the fixes and security upgrades, verified by all-green runs 53117770393 and 53119293537, including the final live integration and UI assertions. Release remains blocked by the remaining fixable high findings. The results here describe observed engineering behavior; clinical deployment, sustained multi-node capacity and production HA have not been established.

See the [component status matrix](../ROADMAP.md), [validation evidence](VALIDATION.md), [architecture](../ARCHITECTURE.md), [benchmarks](benchmarks.md), [failure recovery](failure-recovery.md), [security review](security.md), [beginner lab](learning/phase2-lab.md) and [interview guide](learning/interview-guide.md).

## Acceptance evidence

| Area | Observed outcome |
| --- | --- |
| Python | 29 unit/regression tests passed in CI and locally, three opt-in integration checks passed separately against live Compose, 32 total executed tests; lint passed. |
| Frontend | Production TypeScript build passed; native six-view Playwright run passed including light/dark mode and 390 px viewport. |
| Alert rules and Helm | Prometheus rule tests and Helm lint passed. |
| Real imaging | 19 approved frontal TCIA DICOM copies out of 20 acquired; 19 archived objects SHA-256 verified (181,025,250 bytes); 19 completed and zero failed. Data and weights remain local. |
| Synthetic Compose | Runs 53117770393 and 53119293537 passed 33 unique results, zero failed, Fluss current and lifecycle SQL reads, Iceberg history and earlier nine-row snapshot, CDC, sanitized invalid-event handling, out-of-order and late-event windows. The latter also passed the stronger later-window barrier test and three explicit live tests. |
| Kafka and Flink | Native 100/1,000/10,000-event metadata tests delivered every event with no duplicates or end lag; 38 repeated input events produced 19 unique requests and results. Checkpoint restore observed. |
| Full Kubernetes | Runs 53116010237, 53117770393 and 53119293537 passed full deployment, Fluss SQL/API, completed Iceberg checkpoints, object-store and inference worker pod replacement, API rolling update, nine synthetic results and six archived objects; 36 unique Fluss lifecycle events verified. |
| Monitoring | Compose and kind Prometheus and eight Grafana dashboards verified. All eight kind dashboards had numeric panels. Six actual kind UI screenshots, including the selected-study Fluss response, are [available here](screenshots/README.md). |
| Security | Secret scan passed. All four upgraded images scanned: API 54 high/0 critical, frontend 0/0, streaming 30/0, inference 54/0. All Python findings eliminated. Remaining fixable Java high findings block release. No release dispatched. |
| GitHub | CI concurrency routing corrected. Feature push with open PR routes heavy checks to the independent pull-request workflow. Source and documentation pushed incrementally. |

## Performance and recovery

| Experiment | Measured result |
| --- | --- |
| Real CPU inference (19 approved DICOM) | Patched PyTorch: 5.753 images/s; forward-pass p50/p95/p99 163.64/216.75/274.70 ms |
| Native end-to-end recorded worker latency | p50/p95/p99 3021.56/3732.72/3824.54 ms |
| Metadata Kafka burst (10k) | 16,100.38 published/s; 3,696.23 consumed/committed/s; p95 1168.97 ms |
| Synthetic Linux scaling (12 images per batch) | 2.223 to 3.592 images/s (1.616x); 5.851 to 4.208 (0.719x); 3.642 to 2.936 (0.806x); patched runtime 9.218 to 7.235 (0.785x) and 2.829 to 3.000 (1.060x); all batches zero failures |
| Native Flink checkpoint restoration | 16.271 s; restored count incremented; 19 complete |
| Native inference and API recovery | 11.912 s / 1.881 s |
| Compose Fluss tablet, Iceberg after S3 and PostgreSQL restart | 13–16 s / 12–18 s / 2–3 s across verified runs |
| kind initial API pod replacement | 5–7 s across runs, 2 ready API replicas |
| kind storage, CPU worker and API replacement | 45–51 s / 6 s / 11–12 s, nine final unique results |

Inference and Kafka burst timings measure different workloads. Shared hosted runner measurements varied considerably. The tests establish pipeline functionality, recovery and observed capacity under these specific conditions.

## GitHub evidence and reproduction

- [Feature branch](https://github.com/arjunselvakumar93/Hidden/tree/feature/hidden-platform-foundation)
- [Original pull request #1, merged December 29](https://github.com/arjunselvakumar93/Hidden/pull/1)
- [Follow-up draft pull request #2](https://github.com/arjunselvakumar93/Hidden/pull/2)
- [Successful expanded baseline run 52505817857](https://github.com/arjunselvakumar93/Hidden/actions/runs/52505817857), commit `30c7297`
- [Successful full Compose job 52525513837](https://github.com/arjunselvakumar93/Hidden/actions/runs/52525513837), commit `8b9b359`
- [Successful full kind job 53116010237](https://github.com/arjunselvakumar93/Hidden/actions/runs/53116010237), commit `af76ccb`; Compose failed only at the new window query planner step, since corrected locally.
- [All-green upgraded dependency and window PR verification 53117770393](https://github.com/arjunselvakumar93/Hidden/actions/runs/53117770393), commit `bf808dc`.
- [All-green final implementation verification 53119293537](https://github.com/arjunselvakumar93/Hidden/actions/runs/53119293537), commit `9224012`.

From the repository root in PowerShell, with a working Linux Docker engine:

```powershell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt -r requirements-dev.txt
docker compose config --quiet
docker compose up -d --build --wait kafka postgres orthanc jobmanager taskmanager api materializer
./scripts/start-streaming.ps1
.venv/Scripts/python -m scripts.synthetic_dicom data/synthetic --count 3
.venv/Scripts/python -m services.replay data/synthetic --rate 1
```

For all services, follow the exact [Compose profile commands](docker.md) and [kind deployment commands](kubernetes.md). Open the frontend on localhost:8080 after enabling the web profile. The CI workflow contains the full isolated synthetic-only verification steps.

## Remaining work and manual steps

- Repair the Windows WSL2/Docker Linux engine using the [administrator steps](troubleshooting.md). The laptop has limited free memory; keep the heavy full deployment off the native Windows runtime. Native Fluss remains blocked by a Windows debug CRT dependency. Preserve the existing local data directories and volumes.
- Review and address the remaining 30 fixable bundled Java high findings and 54 Debian high findings per Python image for production release. All four application images have zero reported critical findings. The owner-controlled main-only release workflow scans all images and refuses fixable high/critical findings. The draft feature branch has green implementation checks and requires security review before a release-ready merge.
- Multi-node HA, sustained load, production TLS/secret management and clinical validation remain outside the observed single-node integration evidence.
