# Validation record

## Runtime phase, 2026-12-28

Windows 11 build 22631; Intel Core i5-1135G7, 4 cores, 8 threads; 16 GB RAM reported by owner. Docker Desktop executable was found under Docker-old; startup failed to create the desktop-linux engine pipe; WSL version and distribution queries returned installation usage. Docker and Kubernetes runtime work is blocked pending a functioning Docker Desktop/WSL installation. The existing commits were pushed to the authorized GitHub repository and the remote hash verified.

An isolated native fallback uses only loopback and ignored project-local tools/storage. Actual services verified:

| Service | Version / endpoint | Runtime evidence |
| --- | --- | --- |
| Kafka | 3.9.0 / 19092 | Ten pipeline topics plus policy and benchmark topics; real publication, partition keys, group offsets; 100 and 1000 unique record roundtrips |
| Orthanc | 1.12.7 / 18042 | 19 DICOM instances stored |
| Flink | 1.20.1 / 18081 | Stateful dedup job, CDC join, tumbling and sliding windows and Iceberg sink; actual checkpoint and restoration. Two TaskManagers / six slots |
| PostgreSQL | 16.16 / 15432 | Idempotent event projection; logical WAL and active CDC slot |
| Inference | TorchXRayVision 1.3.5 / 19101 metrics | 19 completed results, 0 failures, all persisted |
| FastAPI | 8000 | Overview showed 19 studies, 19 completed, 0 failed |
| React | 5173 | Browser test exercised all six views using real API responses |
| SeaweedFS | 4.27 / 18333 | S3-compatible local bucket used by real Iceberg historical table |
| Iceberg | 1.8.1 | Flink result sink checkpointed; SQL batch query returned 19 rows and 19 unique correlations |
| Fluss | 0.8.0 / 19123 | ZooKeeper, coordinator, tablet start, catalog/table created; KV write and point read failed because embedded Windows RocksDB JNI needs debug CRT libraries (MSVCP140D, VCRUNTIME140D, VCRUNTIME140_1D, ucrtbased). Sink canceled to avoid continuous retries. Linux deployment is required for supported validation |
| Prometheus | 3.3.0 / 19090 | Three scrape targets up (API, inference and streaming metrics), Kafka group lag aggregate 0 |
| Grafana | 12.0.0 / 13000 | API health database ok, provisioned API and streaming dashboards |
| Kubernetes | target kind-hidden-dev | Blocked by Docker/WSL; no cluster created |

### Medical data

Downloaded TCIA MIDRC-RICORD-1C, 20 distinct CR chest studies, 197,604,850 bytes. The 20 upstream files had explicit privacy and burned-in annotation markers but pseudonymous names and private tags. All failed Hidden's stricter gate. Derived local copies remove private tags and pseudonymous names, further minimize identifiable fields and preserve real pixels and existing provider privacy markers. One lateral view was excluded; all 19 frontal copies passed the gate. Do not treat this procedure as a general de-identification pipeline. Original and derived images remain excluded from Git.

Model: xrv-1.3.5-densenet121-res224-all, Pneumonia research score, official CC BY weights, locally observed SHA-256 pinned. CPU forward-pass benchmark 19 successes, 0 failed; observed score range 0.001373 to 0.644603, mean 0.204257. No ground truth evaluation was performed.

### Data flow and consistency

Initial replay: received 19, validated 19, inferred requested 19. Duplicate replay: received 38, unique 19, validated/requested remained 19. All 19 results completed, 0 failed/missing. Controlled out-of-order time events reused correlation and event identities; Flink produced eight observed tumbling window records and 21 observed sliding window records. Later Flink REST reported one dropped late record; a second controlled event did not produce an additional observed counter increment. Final pipeline counts remained 19 unique validated, requested and completed; synthetic duplicate timestamps did not add clinical studies.

PostgreSQL CDC: first job failed on UPDATE because replica identity did not expose a before row. Corrected initialization SQL with REPLICA IDENTITY FULL, resubmitted with distinct slot. Actual policy insert FALSE observed and subsequent UPDATE TRUE observed in the compacted Kafka enrichment topic. Source active. Insert observation 1092.77 ms; update observation 626.73 ms.

Iceberg: used PostgreSQL JDBC catalog and SeaweedFS S3FileIO. SQL connector required explicit catalog implementation and parent-first classloader in native client. Checkpoint count 8 at one observation, no failures then. Actual count query returned 19 rows and 19 distinct correlations. Fluss was not replaced.

### Recovery

- Worker restarted after verifying exact process; readiness recovered in 11,912 ms. All 19 unique results remained present.
- Flink TaskManager stopped and restarted after a successful checkpoint. Main job recovered to RUNNING with restored checkpoint count 0 → 1 in 16,271 ms. No missing or duplicated unique results.
- Second isolated TaskManager added: 2 TaskManagers, six slots. This is native resource scaling, not Kubernetes pod scaling.
- Native FastAPI restart recovered in 1,881 ms with unchanged 19 studies and 19 completions. SeaweedFS restart reached ready state in 2,233 ms; a subsequent actual Iceberg query again returned 19 rows and 19 unique correlations. Kubernetes recovery, multi-node availability and production delivery guarantees are unverified.

### Executed tests

- 19 Python tests passed (16 unit, 3 actual integration) with one existing Starlette/anyio deprecation warning. The Windows pytest directory ownership conflict was handled by using a fresh ignored project-local temporary directory.
- Frontend TypeScript check and Vite production build passed (bundle size warning).
- Playwright Edge browser test against real API: 1 passed, all six views, six screenshots saved under the ignored artifacts/dashboard directory.
- Docker Compose config validation passed.
- Helm lint and render with inference enabled passed.
- Python compileall passed.

### Benchmarks

See docs/benchmarks.md for numeric measurements. No full cluster or sustained throughput benchmark, Fluss performance, clinical model accuracy or Kubernetes recovery claim.

### Official sources

- https://docs.docker.com/desktop/features/wsl/
- https://wiki.cancerimagingarchive.net/pages/viewpage.action?pageId=163875825
- https://github.com/mlmed/torchxrayvision/blob/main/LICENSE
- https://nightlies.apache.org/flink/flink-cdc-docs-release-3.4/docs/connectors/flink-sources/postgres-cdc/
- https://fluss.apache.org/docs/0.8/install-deploy/deploying-local-cluster/
- https://iceberg.apache.org/docs/1.8.1/jdbc/
- https://github.com/seaweedfs/seaweedfs/wiki/Quick-Start-with-weed-mini

## Phase 2 validation (2026-12-29)

| Test | Result |
| --- | --- |
| Linux CI Compose | Kafka, PostgreSQL, Orthanc, Flink, API and projection started; three generated synthetic DICOM studies produced real inference requests. Fluss primary-key table creation, write and point read passed in the subsequent run. |
| Isolated kind CI | Strimzi Kafka/KRaft and topics Ready; PostgreSQL 5Gi and Orthanc 10Gi claims bound; Helm deployed API and materializer; three synthetic DICOM studies reached the API. |
| Kubernetes resilience | API pod recreated in 5 seconds; deployment scaled to 2 ready replicas and retained all 3 records. |
| S3 DICOM archive | 19 previously approved frontal copies replayed and downloaded from SeaweedFS; SHA-256 verified all 19 objects (181,025,250 bytes). |
| Python | 20 passed, 3 live integration tests skipped because the original native broker is down. Ruff checks passed. |

CI evidence: [run 52502375454](https://github.com/arjunselvakumar93/Hidden/actions/runs/52502375454). The temporary CI cluster was removed during cleanup. The laptop has no working Docker Linux engine or WSL2 runtime, so the Kubernetes smoke test runs on a GitHub-hosted Linux runner. This smoke profile has Kafka, Orthanc, PostgreSQL and API/projection; Flink operator, inference, Fluss and historical lakehouse have not been validated in Kubernetes.

The native PostgreSQL/API still report 19 completed studies. The original Windows Kafka log directory is preserved, but its broker failed on a memory-mapped segment rename during retention cleanup. Both task managers failed with metaspace exhaustion, leaving the job manager reachable with zero task managers. A separate local Kafka test instance was used for metadata benchmarks and archive replay. SeaweedFS restarted on its existing data directory following a heartbeat panic. The archive replay is not a second model evaluation. The new stage-ranked Fluss table and append-only log SQL require live Linux verification.

### Native benchmark (isolated Kafka, three partitions)

| Events | Sent/received | Missing/duplicate | End lag | Publish/s | Round trip/s | p50 ms | p95 ms | p99 ms | Broker RSS MiB |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 100/100 | 0/0 | 0 | 90.67 | 35.10 | 1306.55 | 1310.14 | 1310.86 | 366.2 |
| 1,000 | 1000/1000 | 0/0 | 0 | 1875.52 | 375.22 | 1121.08 | 1133.93 | 1141.27 | 353.7 |
| 10,000 | 10000/10000 | 0/0 | 0 | 16100.38 | 3696.23 | 1087.65 | 1168.97 | 1188.10 | 386.1 |

`python -m benchmarks.kafka_burst` measures batch publication followed by consumption and commit, including consumer startup and queue time. It does not measure medical pipeline latency. The 10k run distributed 3347/3291/3362 records across partitions; host memory utilization ranged from 92.3% to 92.6%. See earlier results above for actual model and streaming measurements.

Linux Fluss evidence: [run 52504968941](https://github.com/arjunselvakumar93/Hidden/actions/runs/52504968941). The previous query failed with a pending slot request timeout. Increasing Flink to four task slots fixed it; Fluss accepted the real `study.validated` event from Kafka via Flink, and a batch SQL point read returned one row in 2.36 seconds. This verifies coordinator/tablet operation and primary-key writes/reads in Linux. Append-log and multi-stage update verification are the next smoke-test targets.

All four Verify jobs succeeded for commit 73341a8 (run 52504968941): Python, frontend, actual Compose including Fluss and isolated kind. The next expanded workflow adds lifecycle log streaming, archive, CPU scaling and operator deployment tests; these additions require independent verification.

Expanded Verify run [52505817857](https://github.com/arjunselvakumar93/Hidden/actions/runs/52505817857), commit `30c7297`, passed all four jobs. Linux Compose downloaded and hashed three synthetic archive objects (26,874 bytes). Fluss current state returned `inference.requested` from three lifecycle stages in 1.75 seconds, and a real streaming read from the append-only log delivered nine distinct event IDs spanning received, validated and requested. Two real CPU model consumers were assigned partitions (2) and (0,1); nine synthetic images completed with zero failures. These are engineering fixtures, not clinical evaluations. In kind, Flink Kubernetes Operator 1.10.0 deployed a session cluster and submitted actual Flink SQL; three studies produced three inference requests. The React container proxied the API and the recreated API pod recovered in six seconds, then scaled to two ready replicas.

The repository owner was configured as required reviewer for the `release` environment, with `main` as the only deployment branch. No release was dispatched.

Recovery run [52521398712](https://github.com/arjunselvakumar93/Hidden/actions/runs/52521398712), commit `ef3a957`, passed the substantive Compose runtime tests through recovery. Nine synthetic studies completed with zero failures. Fluss updated its current-state row to `inference.completed`, retained that state after replaying three earlier events, and returned the row after a tablet restart (14 seconds). Iceberg returned nine history rows and nine distinct correlations before and after the object-store restart (18 seconds). PostgreSQL restart to successful projection read took 2 seconds with all nine records retained. The overall run failed in the later Prometheus inference scrape assertion and Kubernetes operator chart download timeout; both are being retried with bounded readiness polling/download retries. Python, frontend and secret scan passed.

The native dashboard was refreshed against the existing 19 real imaging-study projections, and the six-view browser test passed. Measured end-to-end worker p50/p95/p99 were 3021.56/3732.72/3824.54 ms, distinct from the earlier isolated model forward-pass timings. Pipeline p95 from recorded receipt to result was 146358.6 ms, including the earlier queue and scheduling delays. Kafka/current inference workers were unavailable locally, so the UI accurately showed unavailable lag and degraded zero-task-manager Flink status. Prometheus returned Kafka source `0`, PostgreSQL source `1`, Flink source `1` with zero task managers, one registered Iceberg table and 19 unique events at each of received, validated, requested and completed stages. Grafana provisioned eight dashboards. Updated screenshots are local under `artifacts/dashboard/`, ignored by Git.

Security scan evidence: Trivy run 52521398712 reported 53 high-severity Debian package findings and 6 high-severity Python findings, zero critical findings. The Python findings included pydicom, Starlette and packaging tools. FastAPI 0.170.2, Starlette 1.11.2 and pydicom 3.0.2 were installed and tested locally; 22 unit tests passed, three explicitly selected live integration tests were skipped. The Dockerfiles now pin the Python base digest and updated packaging tools. The advisory scan must be repeated before a release, and remaining OS/dependency findings must be assessed and remediated.

A stricter local privacy gate rejects unprepared patient IDs and nonempty identifying name/metadata fields. All 19 previously prepared files still passed, totaling 181,025,250 bytes. The local Iceberg snapshot inspector retrieved genuine catalog metadata from SeaweedFS: 17 snapshots, one data file and 19 total records in the oldest and newest snapshot. No compaction was needed for that one-file native workload. The Linux benchmark adds a distinct-snapshot time-travel experiment.

The patched pydicom 3.0.2 parser and unchanged checksummed model successfully processed the same 19 approved frontal medical images in a new local CPU forward-pass benchmark: 19 successes, 0 failures, p50 194.73 ms, p95 327.50 ms, p99 345.11 ms and 4.79 images/s. The results are experimental scores and the workload is a repeated measurement of the same approved studies.

Run 52523035589, commit 1224cd6, passed the full Compose job, including real Prometheus queries for Flink managers, checkpoints, Kafka group lag/audit topic offsets, Iceberg catalog tables and inference requests, the API's 9-sample operational latency endpoint and Grafana dashboards. Recovery repeated with 16 seconds for Fluss tablet, 12 seconds for Iceberg after object storage and 2 seconds for PostgreSQL projection. The pinned Flink Operator source chart resolved the archive timeout. The full kind extension failed at scheduling: four additional storage workloads were Pending with Insufficient cpu. The earlier smoke stages succeeded. Development CPU reservations were lowered while keeping bounded CPU limits and unchanged memory budgets; next CI run retests the profile.

The historical analytics view now reads actual Iceberg aggregate metadata through FastAPI and the private S3 endpoint. Native `/api/history/storage` returned 19 historical rows, 17 retained snapshots and one data file. The refreshed six-view browser test passed and the screenshot shows those real counts alongside recorded event activity.

Run [52525513837](https://github.com/arjunselvakumar93/Hidden/actions/runs/52525513837) (commit `8b9b359`) passed the full Compose job, Python, frontend and secret scan. It verified 33 unique historical results after the two additional batches and read the earlier nine-row snapshot (ID 4329373510361745196) through an actual Iceberg snapshot query. Real PostgreSQL policy CDC insert/update observations were 4104.03 ms and 632.75 ms; a malformed synthetic event produced a sanitized metadata-only dead letter, with all 33 studies completed and zero failures. Repeated recovery timings: Fluss tablet 13 s, object-store/Iceberg 17 s, PostgreSQL 3 s.

| CPU workers | Synthetic images | Completed / failed | Wall s | Images/s | Worker p50/p95/p99 ms | Pipeline p50/p95/p99 ms |
| ---: | ---: | --- | ---: | ---: | --- | --- |
| 1 | 12 | 12 / 0 | 5.399 | 2.223 | 145.3 / 260.18 / 303.54 | 1279.5 / 1846.35 / 1874.07 |
| 2 | 12 | 12 / 0 | 3.340 | 3.592 | 173.89 / 343.4 / 435.92 | 1184.0 / 1839.85 / 1915.97 |

Observed speedup 1.616x; scaling efficiency 80.79%. Post-batch container memory was 322.6 MiB for one inference worker and 322.6 + 319.1 MiB for two. Flink task manager was approximately 960 MiB and job manager approximately 521-527 MiB. These are point-in-time container snapshots, not peak memory or sustained CPU averages.

The patched API image scan reduced the six high Python findings to one (obsolete setuptools 70.3.0 bootstrap content; installed setuptools 84.2.1 had zero reported findings). Debian's 53 high-severity findings remained, with no critical findings or fixed Debian versions shown in the report. The runtime Dockerfiles remove the specific obsolete bootstrap wheel when present; repeat scanning is required.

The revised kind deployment successfully scheduled the previously Pending data and lakehouse workloads and reached combined workload ingestion. The S3 upload then timed out because SeaweedFS advertised a ClusterIP service that exposed only its S3 port, leaving its internal volume port 9340 unreachable. The fix advertises the pod IP for internal storage communication and keeps S3 access on its private service.

The native SeaweedFS mini process again encountered its Windows heartbeat panic (`send on closed channel`). During that real outage the dashboard originally waited on the optional S3 request before showing core data. The optional Iceberg and operations requests were decoupled from core refresh, and all six browser views passed while S3 was offline. The project-only SeaweedFS process was restarted on its preserved data directory; the API returned the same 19 historical rows, 17 snapshots and one file, and all six browser views passed again. The native recurrence reinforces Linux deployment as the dependable validation path.


## Phase 3 stabilization evidence

Run [52532630763](https://github.com/arjunselvakumar93/Hidden/actions/runs/52532630763), commit `5122ce1`, confirmed that the internal SeaweedFS pod-address fix worked in kind. All intended data and inference workloads scheduled, six synthetic DICOM studies completed without failures, three synthetic DICOM objects were verified against SHA-256 (26,874 bytes), and the Fluss terminal-state point query returned `inference.completed`. The subsequent API Fluss query failed, leaving the kind Iceberg and monitoring assertions incomplete.

Phase 3 commit `df9090f` corrected the workflow routing and REST API version. Push run [52577311885](https://github.com/arjunselvakumar93/Hidden/actions/runs/52577311885) completed successfully with the heavy jobs skipped because the feature branch has an open draft PR. PR run [52577319138](https://github.com/arjunselvakumar93/Hidden/actions/runs/52577319138) independently executed the real checks. Its gateway logs showed `UnsupportedOperationException: SqlGatewayService doesn't support timeout mechanism now` for positive `executionTimeout`. The client was corrected to send zero and retain network and polling timeouts.

The local six-view Playwright test was expanded to verify dark/light mode and mobile width. It detected a horizontal grid overflow at 390 px, which was corrected by explicit zero minimum column sizing and mobile spacing. The expanded browser test subsequently passed. Alert rule tests also passed for representative healthy and degraded Flink task capacity, Kafka lag and source availability.

Phase 3 inspected all eight provisioned native Grafana dashboards by executing their actual Prometheus queries. Six dashboards had numeric panels; the inference and Kubernetes dashboards had no numeric series because those workloads were unavailable on the laptop. The native exporter returned zero registered Flink task managers and available slots, Kafka source availability 0, PostgreSQL source availability 1, one registered Iceberg table and 19 projection events per lifecycle stage. These zero values are real degraded-state measurements, separate from unavailable series. With only 1.7 GiB free RAM the verified isolated benchmark broker was stopped, preserving its test data; available RAM increased to approximately 2.1 GiB. No heavyweight native stack was launched.

The downloaded Trivy advisory report from run 52579053610 contains 53 high Debian findings (no fixed versions listed), one high Python finding and zero critical findings. The Python finding was CVE-2025-47273 for setuptools 70.3.0 in the pip installation layer. Inspecting the exact pip 26.3.1 wheel showed its own vendor manifest and SBOM declare setuptools 70.3.0 for the vendored pkg_resources code. The actual separately installed setuptools 84.2.1 is patched. The runtime images now uninstall pip after all build-time dependencies are installed. This reduces unnecessary packaging code in the running image and still leaves the scanner enabled. A follow-up scan must verify its effect.

Run [52579053610](https://github.com/arjunselvakumar93/Hidden/actions/runs/52579053610) (commit `d6f134f`) verified actual SQL Gateway point reads in both Compose and kind. The kind response was a real terminal `inference.completed` record with model `xrv-1.3.5-densenet121-res224-all`, experimental score, duration and retry metadata. Compose also completed the repeat recovery stages: Fluss tablet 13 s, object-store/Iceberg 18 s, PostgreSQL 2 s. Two distinct remaining failures were observed: after PostgreSQL shutdown the materializer's persistent connection failed on the next new event, preventing the benchmark from completing; the kind Iceberg job submitted but repeatedly reported zero committed rows. The materializer now reconnects and retries the same uncommitted event on psycopg operational/interface errors, retaining offset-commit ordering and idempotent event insertion. Two regression tests verify reconnect and exhausted retry behavior. The kind job now probes writable checkpoint paths and queries the Iceberg job's state, exceptions and completed checkpoint counters explicitly. The streaming writer configuration sets its shared checkpoint directory and checkpoint timeout. Root cause of the kind zero-row result remains to be determined from those diagnostics.

The downloaded post-remediation Trivy JSON artifact from [run 52581683375](https://github.com/arjunselvakumar93/Hidden/actions/runs/52581683375) shows 53 Debian high findings, zero Python high findings and zero critical findings. This eliminates all six earlier Python findings (including pip's obsolete vendored code) while preserving the original 53 unresolved Debian package findings. No fixed Debian versions were listed. See `docs/security.md`.

Run 52581683375 showed why the later Compose benchmark still timed out after the projection retry fix: its logs explicitly record the JobManager being recreated by `docker compose --profile lakehouse up -d sql-gateway`. In consequence the existing Flink pipeline and live-state jobs were lost; the later Iceberg writer still read nine prior results, but new inputs did not complete. The SQL Gateway image is now built before the pipeline and started with `--no-deps --no-recreate`. A real REST assertion checks that the original Flink job ID is still running immediately after the Gateway read. Benchmark failure logs now include actual API projection counts and Flink job state.

Kind diagnostics in run 52581683375 identified the actual Iceberg failure: the writer restarted five times and never completed a checkpoint. Job exceptions reported Java 17 `InaccessibleObjectException` in Kryo's `ArraysAsListSerializer`, specifically the missing `java.base/java.util` module open. The Flink Operator replaces the container configuration and omitted the Java 17 module-access defaults present in the official Flink 1.20.1 distribution. The session manifest now restores that exact shipped `env.java.opts.all` list (no Windows security or host settings changed). The next run is required to verify checkpoint commit and real Iceberg rows in kind.

The Compose job in [run 52584092264](https://github.com/arjunselvakumar93/Hidden/actions/runs/52584092264), commit `c7750b9`, passed the original Flink job survival assertion after SQL Gateway startup, 33 completed synthetic studies, zero failures, actual Fluss terminal-state reads, Iceberg history/recovery and time travel, Prometheus/Grafana, CDC insert/update and sanitized dead-letter checks. The final new isolated window step failed with `RowTime field should not be null`: the test sent `+00:00` timestamps while the pipeline emits UTC `Z`, and the parser suppressed the invalid timestamp to null. The fixtures now generate `Z` timestamps and both window jobs filter null row time before their window table functions. The next run must verify counts and actual late-event exclusion. Local lint passed and 27 unit tests passed (three live-integration tests skipped).

Repeat synthetic scaling results at 12 studies each: one worker 5.851 images/s (2.051 s), two workers 4.208 images/s (2.852 s), producing 0.719x throughput and 35.96% efficiency. Both batches had zero failures. See the full percentile table in `docs/benchmarks.md`. The repeat demonstrates variability compared with the earlier 1.616x result.

Full-image security reports from the same run were downloaded and inspected: frontend 75 high/3 critical, streaming 93 high/4 critical, inference 61 high/1 critical. The base distribution packages for the frontend and Flink images are now upgraded during build; the new scan will determine the resulting counts. The patched MONAI requires a newer PyTorch than the validated pinned runtime, and shaded Java dependencies require coordinated upgrade testing. See `docs/security.md` for the actual findings and release gate.

Run [53116010237](https://github.com/arjunselvakumar93/Hidden/actions/runs/53116010237), commit `af76ccb`, again passed SQL Gateway job-survival, projection recovery, Fluss, Iceberg history/time travel, 33 completed synthetic studies, CDC and sanitized invalid-event handling. The repeat benchmark showed 3.642 images/s for one worker and 2.936 for two (0.806x). The new window test failed at SQL planning with Calcite's `belongs to a different planner` assertion for a filtered view in the window table function. Both queries now compute a non-null `safe_event_time` watermark column, apply a null-time filter before aggregation (verified in the optimized local Flink 1.20.1 physical plans) and retain the actual timestamp for filtering. The isolated test also sends a null timestamp. The full event-time assertions await Linux execution.

January 1 regression tests now explicitly assert that the materializer commits a Kafka offset only after successful persistence and leaves it uncommitted on exhausted database failure. Local results are 29 passed and three skipped. The patched PyTorch/MONAI versions processed the 19 approved real frontal images with zero failures, and forward-pass p95 was 216.75 ms. The base-package rescan eliminated all frontend findings and all streaming Ubuntu findings; see the full security table in `docs/security.md`.

**Full Kubernetes milestone passed** in run [53116010237](https://github.com/arjunselvakumar93/Hidden/actions/runs/53116010237), commit `af76ccb`. The previous run's replacement SeaweedFS process timed out on its own advertised pod-IP volume HTTP connection, despite its open S3 port. The stable loopback address in the all-in-one mini process corrected the failure. Initial archive checksum verification passed for three synthetic objects (26,874 bytes); Fluss SQL and Gateway readback and six distinct Iceberg history rows passed. The S3 pod was deleted and recreated with its original PVC, and the same three objects and six history rows were verified in 47 seconds. A CPU worker was replaced in six seconds, two replicas became ready, three more studies completed, and six archived objects and nine historical rows were verified. Kafka had nine unique correlations per lifecycle stage, zero missing results or failures, and the independent Fluss append-only audit verified 36 unique events across nine correlations. The API rolling update took 11 seconds and the frontend proxy returned all nine results. The actual Prometheus queries returned numeric results, including checkpoint counts, Kafka lag, inference, Iceberg, Kubernetes readiness and container resource metrics. All eight Grafana dashboards had numeric panels (3 AI, 2 API, 4 reliability, 5 Flink, 3 Kafka, 3 Kubernetes, 4 streaming/inference, 6 lakehouse). The six-view Chromium test passed responsive and theme checks. [Synthetic screenshots](screenshots/README.md) show nine studies, zero failures, five consumer groups at zero lag, nine Iceberg rows in two data files/snapshots and 23 ready pods.

**Full Compose milestone passed with the upgraded framework and connectors** in [run 53117770393](https://github.com/arjunselvakumar93/Hidden/actions/runs/53117770393), commit `bf808dc`. Flink SQL Gateway reported version 1.20.4 and the existing job ID remained RUNNING after Gateway startup. All 33 synthetic studies completed without failure, retention and time travel passed, CDC observed both policy values, and the sanitized dead letter was recorded. The tumbling and sliding SQL jobs both submitted successfully and the isolated test observed three within-watermark events in the tumbling window, three in each of two overlapping sliding windows, and no new result after the late input. The null timestamp did not contribute. The subsequent strengthened test additionally requires both later barrier windows to close, and the existing three opt-in integration tests now run against the healthy Compose services before the deliberately malformed event.

The upgraded image reports show zero critical findings across all four images, zero frontend high findings, zero Python high findings in both Python images, 54 Debian high findings per Python image and 30 high bundled Java findings in streaming. The earlier Flink, Iceberg and framework advisories were materially reduced while preserving Compose functionality. The release gate remains in effect; see the detailed security comparison.

All six Verify jobs in [run 53117770393](https://github.com/arjunselvakumar93/Hidden/actions/runs/53117770393) succeeded. The upgraded kind job repeated full recovery with 45 seconds for S3 pod replacement and verified data, 6 seconds for CPU worker replacement and 11 seconds for API rolling update. All nine synthetic studies completed with zero failures, six archived objects and nine historical rows were verified, and the same eight Grafana dashboards returned numeric panels. Chromium passed all six views. The final follow-up verification stops the diagnostic Fluss log reader after the audit to free a slot for interactive point reads, then checks the actual study detail UI. Workflow syntax was also checked with actionlint locally.

The final Compose job in [run 53119293537](https://github.com/arjunselvakumar93/Hidden/actions/runs/53119293537), commit `9224012`, succeeded. The Python job reported 29 passed and three opted-out integration tests; all three live tests separately passed in 0.32 s against Kafka, PostgreSQL, FastAPI and Flink, for 32 executed test cases in total. The actual strengthened window audit reported `within_watermark_events=3`, `tumbling_count=3`, `sliding_counts=[3,3]` and `late_event_excluded=true` after both later barrier windows closed. SQL Gateway job survival, 33 unique results, Fluss recovery, Iceberg history and time travel, CDC and sanitized DLQ checks again passed. Repeat scaling yielded 2.829 versus 3.000 images/s, a 1.060x positive speedup. The four Trivy JSON artifacts were downloaded and confirmed identical counts to the previous run: API 54 high, streaming 30 high, inference 54 high, frontend zero, and zero critical findings across all four.

**Final implementation verification passed all six jobs** in run 53119293537. The full kind deployment repeated nine successful synthetic studies, six verified archive objects, nine distinct history rows and 36 unique Fluss lifecycle events. Storage recovery with verified retained data took 51 s, CPU worker pod replacement took 6 s, and the API rolling update took 12 s. Three ongoing Flink jobs remained after stopping the diagnostic audit reader, preserving capacity for interactive point reads. All eight Grafana dashboards again had numeric panels (3 AI, 2 API, 4 reliability, 5 Flink, 3 Kafka, 3 Kubernetes, 4 streaming/inference, 6 lakehouse). The final Chromium test passed in 7.2 s, including an actual selected-study Fluss terminal-state response, six views, themes and mobile width. The checked-in [six synthetic screenshots](screenshots/README.md) show that response, the nine history rows and live monitoring state.

## Phase 4 post-merge and candidate evidence

PR #2 was merged manually into main at `1f8c053d936a4160678d623dab97b255dd732241`. Local main was fast-forwarded, previous branches preserved and `feature/v1-research-release` created. [Main verification 53124366446](https://github.com/arjunselvakumar93/Hidden/actions/runs/53124366446) passed all six jobs. Three live tests passed, watermark output was 3/3/3 and late exclusion true, the full kind run repeated storage recovery in 22 s, worker replacement in 6 s, API rolling update in 11 s, and the browser test passed.

[Phase 4 candidate run 53125024098](https://github.com/arjunselvakumar93/Hidden/actions/runs/53125024098) passed all seven jobs. Hadoop 3.5.0 was runtime compatible in this test, including Flink, CDC, Fluss and Iceberg. The initial resource-light profile processed three archived studies and generated three actual inference requests; the full profile completed all three real CPU inferences, verified Fluss terminal state, Iceberg history and recovery. Archive verification succeeded on three generated objects. The final light profile now also includes one CPU worker so both profiles demonstrate genuine inference. The candidate scan showed 31 high Java findings versus 30 previously, so the final branch returns to Hadoop 3.4.3 and adds an explicit full TaskManager checkpoint-restore experiment. See [security review](security.md).
