# Implementation status

| Component | Classification | Evidence and limitations |
| --- | --- | --- |
| Medical preparation and Orthanc ingestion | Runtime verified | 20 acquired locally, 19 approved frontal copies passed privacy gates and ingested. |
| Content-addressed S3 DICOM archive | Runtime verified | 19 real objects SHA-256 verified locally; synthetic archive verified in Compose and kind. |
| Kafka transport and deduplication | Runtime verified | 100/1k/10k metadata bursts delivered without missing/duplicate records; 38 received events to 19 requests in native pipeline. |
| Flink event processing and CDC | Runtime verified | Stateful request generation, checkpoint recovery, native tumbling/sliding outputs, actual CDC insert and update. Run 53119293537 passed late-event and null-timestamp verification, the later-window barrier and all three live integration tests. |
| CPU model and Kafka consumer scaling | Runtime verified | 19 real images, 33 synthetic Linux studies through duplicate/recovery/scale experiments, six synthetic studies in kind. |
| Fluss primary-key state and append-only log | Runtime verified | Linux Compose writes, point reads, lifecycle log streaming, terminal state recovery. Kind SQL and SQL Gateway API terminal read passed. |
| Iceberg historical storage and time travel | Runtime verified | Native 19 unique rows, Linux 33 rows after two batches, nine-row earlier snapshot read. Kind checkpoint and six unique historical rows plus API storage metadata verified. |
| PostgreSQL event projection and FastAPI | Runtime verified | Native 19, Linux Compose recovery with nine, six synthetic in kind. Native storage API reports actual Iceberg metadata. |
| React UI and browser tests | Runtime verified | All six local views against 19 real study projections, including outage handling and actual historical snapshot data. |
| Prometheus and Grafana | Runtime verified | Linux Compose and full kind genuine metrics; all eight dashboards had numeric panels in run 53116010237. |
| Kubernetes smoke profile | Runtime verified | Real Strimzi Kafka, Flink Operator and SQL, PVCs, API/React pod recovery and two ready API replicas. |
| Full-stack Kubernetes profile | Runtime verified | Runs 53116010237, 53117770393 and 53119293537 scheduled the full stack, verified nine synthetic results, six archived objects, Fluss/Iceberg readbacks, storage and worker replacement, API rolling update, eight Grafana dashboards and six browser views. The final run verified the actual selected-study Fluss UI. |
| Native Windows full runtime | Blocked | WSL/Docker Linux daemon unavailable; native Fluss debug CRT dependency and native Kafka/Flink failures. See troubleshooting. |
| CI/CD | Partially verified | All six Verify jobs passed in runs 53117770393 and 53119293537. Draft PR #2 awaits security review; owner-approved main-only release environment configured. Registry publishing not dispatched. |
| Application security | Partially verified | Secret scan passed. All reported critical, frontend and Python package findings eliminated; 54 unresolved Debian high findings per Python image and 30 fixable bundled Java high findings remain. |
| Multi-node HA, production hardening, clinical evaluation | Configuration only / blocked | No production or clinical validation. No high-availability guarantee. |
