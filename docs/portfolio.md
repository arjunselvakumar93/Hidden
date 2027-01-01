# Hidden portfolio and interview materials

## One sentence

Hidden is a research imaging platform that ingests private DICOM files, orchestrates Kafka and Flink event processing, performs experimental CPU inference, and connects live operational state with historical lakehouse analytics and cloud-native monitoring.

## 30-second introduction

I built Hidden to explore the engineering behind a reliable imaging workflow. It accepts synthetic or reviewed chest radiographs, stores them privately, moves metadata through Kafka and Flink, runs a real research model on CPU, and displays live and historical results. I verified the architecture using automated Docker and Kubernetes integration tests, controlled recovery experiments and measured inference benchmarks. The emphasis is on data engineering, MLOps, observability and reproducibility.

## Two-minute technical explanation

A DICOM privacy gate validates reviewed inputs, Orthanc stores original prepared images and SeaweedFS maintains a hash-addressed archive. Kafka carries only metadata references keyed by correlation ID. Flink performs validation, stateful deduplication, event-time windows and PostgreSQL CDC enrichment. Independent CPU inference workers consume requests and publish versioned, experimental TorchXRayVision results. Fluss retains current state and an append-only lifecycle log, Iceberg stores historical snapshots on private object storage, and PostgreSQL serves a durable idempotent API projection.

The materializer commits Kafka offsets after persistence and reconnects on transient database failure. FastAPI exposes the projection and optional current-state/history endpoints; React presents six views. Prometheus and eight Grafana dashboards show measured lag, checkpoint health, inference latency and workload metrics. Docker Compose provides local profiles; Kubernetes uses Strimzi, the Flink Operator, persistent claims and Helm. GitHub Actions executes real synthetic-only integration and recovery tests alongside application tests and container scanning.

The project processed 19 reviewed real DICOM copies locally and 33 generated studies in Compose. A full Kubernetes test completed nine synthetic studies, checked six archive hashes, nine historical records and 36 unique lifecycle events. Replacing the storage and inference pods and rolling the API retained results. Equal 12-image experiments showed positive and negative scaling outcomes, a reminder that small shared-runner jobs measure scheduling contention as well as worker parallelism. Experimental scores have no established clinical accuracy; production release is still subject to the security gate.

## CV bullets

- **Data engineering:** Implemented a traceable Kafka/Flink imaging event pipeline with stateful deduplication, event-time windows, PostgreSQL CDC, Fluss current-state tables and Iceberg snapshot history. Verified 33 synthetic Compose results and a ten-thousand-event metadata test without missing or duplicate events.
- **AI engineering / MLOps:** Integrated checksummed TorchXRayVision CPU inference with privacy-screened DICOM ingestion and versioned result events; processed 19 approved real frontal images with zero processing failures, and measured scaling across equal synthetic workload batches.
- **Cloud engineering:** Packaged the application with Docker, Helm and operator-managed Kubernetes, automated Linux CI and Trivy scans, and verified recoveries with retained archive checksums, nine synthetic kind results, eight live Grafana dashboards and six browser-tested views.

## LinkedIn project description

Hidden is my research and portfolio project exploring a distributed medical-imaging workflow. It uses Kafka, Flink, Fluss, Iceberg, PostgreSQL CDC, Orthanc, SeaweedFS, PyTorch, FastAPI, React and Kubernetes. The platform demonstrates reproducible synthetic imaging ingestion, real research-model inference, operational and historical analytics, durable state, measured recovery and observability. All public artifacts use generated fixtures. The model outputs are experimental and the project remains research-only.

## LinkedIn announcement draft

I've completed a major research engineering milestone for Hidden, a distributed imaging workflow portfolio project.

I used Kafka and Flink for event processing, Fluss for current state, Iceberg for history, and CPU-based PyTorch inference. The system runs through Docker Compose and Kubernetes, with automated tests, Prometheus/Grafana monitoring and actual recovery verification. I learned particularly from debugging checkpoint serialization, storage networking, event-time windows and database reconnect behavior.

The public repository includes architecture diagrams, benchmarks, six genuine synthetic dashboard screenshots, an interview walkthrough and transparent security findings. The project is for research and learning, with experimental model outputs and no claim of clinical readiness.

Repository: https://github.com/arjunselvakumar93/Hidden

## Architecture discussion and evidence

Use the [architecture diagram](../ARCHITECTURE.md) to discuss metadata-versus-payload boundaries, partition keys, state and checkpoints, current state versus historical snapshots, offset ordering and independently available read models. Explain the trade-offs of private single-node development storage, CPU worker scaling and bounded retention. The [benchmarks](benchmarks.md) and [validation](VALIDATION.md) contain measured results with sample sizes and concrete CI runs. The [security review](security.md) identifies outstanding risks. Do not equate event throughput with clinical inference throughput; the five benchmark repeats and later CI samples measure small equal-size synthetic batches. See the [five-minute demonstration](demo.md) and [interview guide](learning/interview-guide.md).
