# Hidden Phase 3 acceptance report

## Release status

Hidden is an implemented research imaging platform with verified native medical processing and substantial synthetic Linux and Kubernetes integration. The draft PR remains open while the final integration checks and security remediation are being completed. The results here describe observed engineering behavior; clinical deployment, sustained multi-node capacity and production HA have not been established.

See the [component status matrix](../ROADMAP.md), [validation evidence](VALIDATION.md), [architecture](../ARCHITECTURE.md), [benchmarks](benchmarks.md), [failure recovery](failure-recovery.md), [security review](security.md), [beginner lab](learning/phase2-lab.md) and [interview guide](learning/interview-guide.md).

## Acceptance evidence

| Area | Observed outcome |
| --- | --- |
| Python | 27 passed, three explicitly selected live integration tests skipped; lint passed. |
| Frontend | Production TypeScript build passed; native six-view Playwright run passed including light/dark mode and 390 px viewport. |
| Alert rules and Helm | Prometheus rule tests and Helm lint passed. |
| Real imaging | 19 approved frontal TCIA DICOM copies out of 20 acquired; 19 archived objects SHA-256 verified (181,025,250 bytes); 19 completed and zero failed. Data and weights remain local. |
| Synthetic Compose | 33 unique results, zero failed, Fluss current and lifecycle SQL reads, Iceberg history and earlier nine-row snapshot, CDC and sanitized invalid-event handling. Latest repeat added a dedicated late-event test, whose null timestamp failure was corrected and awaits rerun. |
| Kafka and Flink | Native 100/1,000/10,000-event metadata tests delivered every event with no duplicates or end lag; 38 repeated input events produced 19 unique requests and results. Checkpoint restore observed. |
| Full Kubernetes | Strimzi Kafka, Flink operator, ZooKeeper, Fluss, PostgreSQL, Orthanc, SeaweedFS, Iceberg, inference, API and React loaded in isolated kind. Six synthetic results, three archived objects, terminal Fluss SQL/API result, completed Iceberg checkpoint and six unique history rows verified. Extended recovery and monitoring checks in progress. |
| Monitoring | Compose Prometheus and eight Grafana dashboards verified. Native audit returned numeric panels in six dashboards; unavailable inference/Kubernetes metrics were reported as unavailable. |
| Security | Secret scan passed. API Python high findings reduced from six to zero; Linux OS, Java and framework findings remain. No release dispatched. |
| GitHub | CI concurrency routing corrected. Feature push with open PR routes heavy checks to the independent pull-request workflow. Source and documentation pushed incrementally. |

## Performance and recovery

| Experiment | Measured result |
| --- | --- |
| Real CPU inference (19 approved DICOM) | 4.7946 images/s; forward-pass p50/p95/p99 194.73/327.50/345.11 ms |
| Native end-to-end recorded worker latency | p50/p95/p99 3021.56/3732.72/3824.54 ms |
| Metadata Kafka burst (10k) | 16,100.38 published/s; 3,696.23 consumed/committed/s; p95 1168.97 ms |
| Synthetic Linux scaling (12 images per batch) | 2.223 to 3.592 images/s in the earlier run (1.616x); 5.851 to 4.208 in the repeat (0.719x); both runs zero failures |
| Native Flink checkpoint restoration | 16.271 s; restored count incremented; 19 complete |
| Native inference and API recovery | 11.912 s / 1.881 s |
| Compose Fluss tablet, Iceberg after S3 and PostgreSQL restart | 13–16 s / 12–18 s / 2–3 s across verified runs |
| kind initial API pod replacement | 5–7 s across runs, 2 ready API replicas |

Inference and Kafka burst timings measure different workloads. Shared hosted runner measurements varied considerably. The tests establish pipeline functionality, recovery and observed capacity under these specific conditions.

## GitHub evidence and reproduction

- [Feature branch](https://github.com/arjunselvakumar93/Hidden/tree/feature/hidden-platform-foundation)
- [Draft pull request #1](https://github.com/arjunselvakumar93/Hidden/pull/1)
- [Successful expanded baseline run 52505817857](https://github.com/arjunselvakumar93/Hidden/actions/runs/52505817857), commit `30c7297`
- [Successful full Compose job 52525513837](https://github.com/arjunselvakumar93/Hidden/actions/runs/52525513837), commit `8b9b359`
- [Latest extended integration run 52584092264](https://github.com/arjunselvakumar93/Hidden/actions/runs/52584092264), commit `c7750b9`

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
- Complete final integration confirmation and address the remaining high and critical package findings with coordinated framework and connector upgrades, then revalidate. The owner-controlled main-only release workflow scans all images and refuses fixable high/critical findings. The feature branch must pass review before merging.
- Multi-node HA, sustained load, production TLS/secret management and clinical validation remain outside the observed single-node integration evidence.
