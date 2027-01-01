
# Hidden

### Intelligence beneath the surface.

[![Verify](https://github.com/arjunselvakumar93/Hidden/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/arjunselvakumar93/Hidden/actions/workflows/ci.yml)

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Apache Kafka](https://img.shields.io/badge/Apache%20Kafka-231F20?logo=apachekafka&logoColor=white)
![Apache Flink](https://img.shields.io/badge/Apache%20Flink-E6526F?logo=apacheflink&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?logo=pytorch&logoColor=white)
![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Kubernetes](https://img.shields.io/badge/Kubernetes-326CE5?logo=kubernetes&logoColor=white)
![Research](https://img.shields.io/badge/Status-Research%20Edition-blue)

**A real-time medical imaging research platform combining artificial intelligence, distributed stream processing, data engineering and cloud-native infrastructure.**

Hidden explores how medical images can be automatically received, processed, analysed using AI, monitored and stored within a reliable end-to-end system.

Unlike a standalone medical image classification model, Hidden focuses on the complete engineering infrastructure required to operate AI-driven medical imaging workflows.

![Hidden Dashboard](docs/screenshots/overview.png)

[Architecture](ARCHITECTURE.md) · [Local Demonstration](docs/presentation.md) · [Screenshots](docs/screenshots/README.md) · [Benchmarks](docs/benchmarks.md) · [Validation](docs/VALIDATION.md)

---

## 1. Motivation

Healthcare institutions generate large volumes of medical imaging data every day, including X-rays, CT scans and MRI scans.

However, receiving an image is only the beginning of a much larger workflow.

Medical images must be stored securely, processed correctly, associated with relevant metadata, analysed, monitored and made available to healthcare professionals.

As imaging volumes increase, managing these workflows efficiently becomes an important engineering challenge.

Traditional standalone AI applications often focus primarily on model accuracy while overlooking questions such as:

- How are incoming medical images processed automatically?
- How can multiple images be analysed concurrently?
- What happens when the same image arrives twice?
- How can processing recover after a system failure?
- How are AI results stored and retrieved?
- How can engineers monitor processing delays?
- How can historical imaging data be analysed?
- How can different system components scale independently?

Hidden was developed to explore these challenges through a practical research implementation.

The project was inspired by my experience attending StreamForward in Erlangen, where I explored real-time data processing and distributed streaming technologies.

I wanted to understand how these technologies could be combined with artificial intelligence in healthcare.

---

## 2. What is Hidden?

Hidden is an end-to-end medical imaging research platform that processes chest radiographs through an event-driven architecture.

The platform combines:

- Medical image ingestion and storage.
- Real-time event processing.
- Automated AI inference.
- Streaming data analytics.
- Historical data management.
- Interactive visualisation.
- Infrastructure monitoring.
- Failure recovery.
- Automated software testing.

The system uses publicly available, reviewed and de-identified medical imaging samples, alongside synthetic fixtures, to reproduce incoming imaging workflows.

It does not connect to a live hospital system.

### A simple example

Imagine a chest X-ray becoming available in an imaging system.

Hidden receives the image, stores it securely and creates an event containing information about the study.

The event travels through the streaming infrastructure, where it is validated and checked for duplicates.

An independent AI worker receives an inference request, processes the image and generates an experimental model score.

The result is stored, published as another event and displayed on the dashboard.

Historical information remains available for further analysis.

Engineers can monitor the entire processing lifecycle, including delays, failures and recovery.

---

## 3. Project Objectives

Hidden was designed around the following objectives:

| Objective | Description |
|---|---|
| Real-time processing | Process incoming imaging events continuously rather than waiting for scheduled batches. |
| AI integration | Integrate experimental medical imaging inference into an automated pipeline. |
| Scalability | Allow independent components and inference workers to scale separately. |
| Reliability | Handle duplicate events, retries and temporary infrastructure failures. |
| Traceability | Track individual imaging studies throughout their processing lifecycle. |
| Historical analytics | Preserve historical events and support snapshot-based analysis. |
| Observability | Monitor infrastructure health, processing latency and application behaviour. |
| Reproducibility | Provide documented environments, automated tests and repeatable experiments. |
| Accessibility | Enable a lightweight demonstration on ordinary Windows laptops. |
| Privacy | Keep medical images and model weights outside public source control. |

---

## 4. System Architecture

Hidden follows a modular, event-driven architecture in which different components have independent responsibilities.

```mermaid
flowchart TD
    A["Medical Image / DICOM"] --> B["Privacy and Validation Gate"]
    B --> C["Orthanc DICOM Server"]
    C --> D["SeaweedFS Object Storage"]
    D --> E["Apache Kafka"]
    E --> F["Apache Flink"]
    F --> G["CPU AI Inference Workers"]
    G --> E

    H["PostgreSQL Policy Data"] --> I["Change Data Capture"]
    I --> F

    E --> J["Apache Fluss"]
    E --> K["Apache Iceberg"]
    E --> L["PostgreSQL Projection"]

    J --> M["FastAPI Backend"]
    K --> M
    L --> M

    M --> N["React Dashboard"]

    O["Prometheus"] --> P["Grafana"]

    F -. Metrics .-> O
    G -. Metrics .-> O
    M -. Metrics .-> O
```

### Architectural principles

- Separation of image storage and event processing.
- Independent inference workers.
- Asynchronous communication between services.
- Durable event and result storage.
- Stable event identities and idempotent projections.
- Event-time processing.
- Independent service recovery.
- Containerised and reproducible deployment.

Kafka transports metadata and image references rather than large medical image files.

The actual image bytes remain in dedicated imaging and object storage systems.

This reduces unnecessary data transfer and separates the streaming infrastructure from large binary image storage.

---

## 5. End-to-End Processing Workflow

### Stage 1 — Medical Image Ingestion

Medical imaging samples enter the system through a privacy and validation gate.

DICOM stands for Digital Imaging and Communications in Medicine, a standard widely used for storing and exchanging medical images.

Orthanc provides a dedicated DICOM server for managing imaging studies.

Responsibilities include:

- Receiving medical imaging files.
- Managing imaging studies.
- Providing image retrieval.
- Supporting standardised medical imaging workflows.

### Stage 2 — Object Storage

Medical images can be archived in SeaweedFS using an S3-compatible storage interface.

The storage layer separates large image files from lightweight streaming events.

Image integrity is verified using checksums.

This allows the system to preserve and retrieve imaging files without repeatedly transmitting them through Kafka.

### Stage 3 — Event Streaming with Apache Kafka

When an imaging study becomes available, an event is published to Kafka.

Kafka acts as the communication layer connecting independent services.

Events contain information such as study identifiers, image references, timestamps and processing metadata.

Kafka supports:

- Asynchronous communication.
- Event retention and replay.
- Partition-based processing.
- Consumer groups.
- Offset management.
- Independent service consumption.

The system uses at-least-once processing with stable event identities and idempotent result projections.

It does not claim that every inference execution occurs exactly once.

### Stage 4 — Stream Processing with Apache Flink

Apache Flink processes incoming events continuously.

Its responsibilities include:

- Metadata validation.
- Duplicate detection.
- Stateful stream processing.
- Policy enrichment.
- Event-time processing.
- Tumbling and sliding window calculations.
- Handling late and out-of-order events.
- Checkpoint-based recovery.

For example, if the same imaging event arrives more than once, Flink can identify repeated events within its configured deduplication state.

Validated events are converted into inference requests.

### Stage 5 — AI Inference

Independent Python workers consume inference requests.

The AI layer uses:

- PyTorch.
- MONAI.
- TorchXRayVision.
- A pretrained, checksummed CPU model.

The inference workflow includes image retrieval, preprocessing, model execution and result publication.

Experimental model outputs are associated with model version, target and processing metadata.

Inference workers operate independently from Flink, allowing the stream-processing and model-execution layers to scale separately.

This project integrates an existing pretrained model rather than claiming to have trained a new clinically validated diagnostic model.

### Stage 6 — Streaming Storage with Apache Fluss

Apache Fluss provides a streaming storage layer.

Hidden uses Fluss for:

- Current imaging study state.
- Processing lifecycle information.
- Primary-key table updates.
- Append-only lifecycle events.
- Low-latency operational queries.

For example, a study may progress through ingestion, validation, inference and completion.

Fluss maintains the current observed state while preserving lifecycle events.

### Stage 7 — Historical Analytics with Apache Iceberg

Apache Iceberg provides the historical lakehouse layer.

Unlike current-state storage, the historical layer preserves information for longer-term analysis.

Hidden explores:

- Historical event storage.
- Table snapshots.
- Time-travel queries.
- Historical processing records.
- Persistent analytical datasets.

Iceberg data and metadata are stored using the private S3-compatible storage layer.

PostgreSQL hosts the development Iceberg JDBC catalog.

### Stage 8 — PostgreSQL and Change Data Capture

PostgreSQL serves as a durable application read model.

It stores projected event and inference information that can be efficiently retrieved by the API.

Change Data Capture (CDC) allows changes in policy data to be captured and incorporated into the streaming pipeline.

The PostgreSQL materialiser commits Kafka offsets after successful database transactions.

This supports reliable processing and reduces the risk of losing events during temporary database failures.

### Stage 9 — FastAPI Backend

FastAPI provides the interface between the data infrastructure and the frontend.

The backend exposes:

- Imaging study information.
- Experimental inference results.
- Processing lifecycle information.
- Historical analytics.
- Infrastructure status.
- Streaming information.

The distributed API can query PostgreSQL projections, Fluss and Iceberg-related information.

### Stage 10 — React Dashboard

The React dashboard brings together the different components of Hidden within a single interface.

Users can explore imaging studies, experimental model results, historical information and operational metrics.

The same dashboard is shared across the distributed implementation, lightweight presentation mode and recorded public demonstration.

---

## 6. Dashboard Features

Hidden provides six main dashboard views.

| Dashboard | Purpose |
|---|---|
| Overview | Provides a summary of imaging activity and system status. |
| Imaging Studies | Displays imaging studies and their processing lifecycle. |
| AI Inference | Displays experimental model outputs and inference performance. |
| Streaming Operations | Provides visibility into streaming activity and processing stages. |
| Infrastructure | Displays infrastructure health and service availability. |
| Historical Analytics | Provides access to historical processing information. |

An additional Recorded Evidence view provides access to documented results from distributed integration and recovery experiments.

### Dashboard preview

![Hidden Overview](docs/screenshots/overview.png)

Explore all verified dashboard screenshots:

[Dashboard Screenshot Gallery](docs/screenshots/README.md)

Public screenshots use synthetic imaging fixtures rather than private patient images.

---

## 7. Technology Stack

| Technology | Role in Hidden |
|---|---|
| Python | Backend development, AI inference and automation |
| React | Interactive frontend |
| TypeScript | Typed frontend application development |
| FastAPI | REST API and application backend |
| Apache Kafka | Distributed event streaming |
| Apache Flink | Stateful real-time stream processing |
| Apache Fluss | Streaming storage and current-state analytics |
| Apache Iceberg | Historical lakehouse storage |
| PostgreSQL | Durable application projections and policy data |
| Change Data Capture | Streaming database changes |
| Orthanc | Medical imaging and DICOM management |
| SeaweedFS | S3-compatible object storage |
| PyTorch | CPU-based model inference |
| MONAI | Medical imaging processing |
| TorchXRayVision | Pretrained chest radiography model |
| SQLite | Lightweight local presentation history |
| Docker Compose | Multi-service container environments |
| Kubernetes | Container orchestration |
| Strimzi | Kubernetes-based Kafka management |
| Flink Kubernetes Operator | Flink deployment and lifecycle management |
| Helm | Kubernetes application configuration |
| Prometheus | Metrics collection |
| Grafana | Infrastructure and performance visualisation |
| GitHub Actions | Automated integration and regression testing |
| Trivy | Container vulnerability scanning |
| Pytest | Python regression and integration testing |
| Playwright | Automated browser testing |

---

## 8. Three Ways to Experience Hidden

Hidden provides three independent execution modes.

| Feature | Local Presentation | Recorded Public Demo | Distributed Research |
|---|---|---|---|
| Interactive dashboard | Yes | Yes | Yes |
| Real-time AI inference | Yes | No | Yes |
| Local image processing | Yes | No | Yes |
| Actual Kafka infrastructure | No | No | Yes |
| Actual Flink processing | No | No | Yes |
| Actual Fluss and Iceberg | No | No | Yes |
| Historical information | SQLite | Recorded | Iceberg and PostgreSQL |
| Docker required | No | No | Yes |
| Kubernetes required | No | No | Optional |
| Intended purpose | Laptop demonstration | Public portfolio | Engineering research |

### Local Presentation Mode

Designed for ordinary Windows laptops.

This mode runs genuine CPU-based medical image inference without requiring Docker, WSL or Kubernetes.

It uses FastAPI, SQLite and the shared React dashboard.

Distributed lifecycle stages are explicitly labelled as simulated.

A separate Recorded Evidence view presents results from actual distributed experiments.

### Recorded Public Demonstration

A static, sanitised version of the dashboard designed for GitHub Pages.

Visitors can explore the interface and recorded synthetic results without installing dependencies.

The public version does not execute the Python model, accept live medical images or operate a distributed backend.

### Distributed Research Mode

The complete engineering implementation.

This mode runs actual Kafka, Flink, inference workers, Fluss, Iceberg, PostgreSQL and supporting infrastructure.

It is intended for integration testing, distributed systems experiments and engineering research.

---

## 9. Quick Start — Windows Laptop

The easiest way to experience Hidden is through its lightweight presentation mode.

### Requirements

- Windows.
- Python 3.11 or 3.12.
- Node.js 22 and npm.
- Internet access for initial setup.
- Several GB of available disk space.

Docker, Kubernetes and WSL are not required.

### Clone the repository

```bash
git clone https://github.com/arjunselvakumar93/Hidden.git
cd Hidden
```

### First-time setup

Double-click:

```text
Setup-Hidden.bat
```

The setup installs the required dependencies, verifies the model checksum and builds the frontend.

### Start Hidden

Double-click:

```text
Start-Hidden.bat
```

Open the dashboard:

http://127.0.0.1:8765

### Run your first inference

1. Open the dashboard.
2. Select an approved sample chest X-ray.
3. Preview the image.
4. Click Run inference.
5. Observe the processing lifecycle.
6. Explore the experimental model output.
7. View the study in the historical records.

### Stop Hidden

Double-click:

```text
Stop-Hidden.bat
```

The application shuts down while preserving local SQLite history.

For complete instructions, see the [Presentation Guide](docs/presentation.md).

---

## 10. Distributed Environment

The full distributed environment requires a working Linux Docker engine with Docker Compose v2 and adequate available memory.

Windows users require a working Docker Desktop WSL2 backend.

### Create a Python environment

```powershell
python -m venv .venv

.venv/Scripts/python -m pip install -r requirements.txt -r requirements-dev.txt
```

### Start the lightweight distributed profile

```powershell
.venv/Scripts/python -m scripts.demo start --project hidden-demo-light
```

### Execute the demonstration

```powershell
.venv/Scripts/python -m scripts.demo run --project hidden-demo-light
```

### Stop the environment

```powershell
.venv/Scripts/python -m scripts.demo stop --project hidden-demo-light
```

### Start the complete distributed profile

```powershell
.venv/Scripts/python -m scripts.demo start --profile full --project hidden-demo-full
```

### Execute the complete demonstration

```powershell
.venv/Scripts/python -m scripts.demo run --profile full --project hidden-demo-full
```

Linux users should replace `.venv/Scripts/python` with `.venv/bin/python`.

The full profile requires the documented model-cache prerequisite.

Refer to the [Run Profiles Guide](docs/run-profiles.md) for environment configuration, recovery procedures and resource requirements.

### Service interfaces

| Service | Local Address |
|---|---|
| React Dashboard | http://127.0.0.1:8080 |
| FastAPI Documentation | http://127.0.0.1:8000/docs |
| Apache Flink | http://127.0.0.1:8081 |
| Orthanc | http://127.0.0.1:8042 |
| Prometheus | http://127.0.0.1:9090 |
| Grafana | http://127.0.0.1:3000 |
| Windows Presentation | http://127.0.0.1:8765 |

Service availability depends on the selected execution profile.

---

## 11. Performance and Experimental Results

Hidden was evaluated through local inference experiments, distributed integration tests, event-streaming benchmarks and infrastructure recovery experiments.

### Windows Laptop Performance

Hardware: Intel Core i5, 16 GB RAM.

| Measurement | Observed Result |
|---|---:|
| Application startup | 1.79 seconds |
| Peak server and inference worker RAM | 536 MiB |
| Peak combined RAM including browser and test runner | 1,305 MiB |
| CPU model forward pass | 221–291 ms |
| Complete inference request | 7.37–8.67 seconds |
| Real inference requests | 4 |
| Failed inference requests | 0 |

The model runs inside a short-lived worker process.

After inference completes, the worker exits, allowing its memory to be released.

Complete request duration includes preprocessing, model loading, process creation and result persistence.

### Distributed Engineering Results

| Experiment | Observed Result |
|---|---|
| Approved real frontal radiographs | 19 processed, zero failures |
| CPU model forward-pass p95 | 216.75 ms |
| Kafka metadata burst | 10,000 events |
| Kafka consumed and committed throughput | 3,696.23 records/second |
| Missing events in metadata benchmark | 0 |
| Duplicate events in metadata benchmark | 0 |
| Full Docker Compose experiment | 33 synthetic studies |
| Full Kubernetes experiment | 9 synthetic results |
| Fluss lifecycle events | 36 unique events |
| Grafana dashboards | 8 |
| React dashboard views | 6 |
| Flink checkpoint restoration | 5 seconds in Phase 4 experiment |

The Kafka benchmark measures metadata event processing, not the number of medical images analysed per second.

These measurements represent specific experimental environments and workloads. They are not production capacity guarantees.

### Scaling Experiments

Independent inference workers were evaluated using equal 12-image batches.

Observed scaling improvements varied between experiments.

Some experiments showed increased throughput, while others showed limited or negative improvements due to shared resource contention.

The results demonstrate an important distributed systems principle:

Adding more workers does not automatically produce linear performance improvements.

See the [Benchmark Report](docs/benchmarks.md) for detailed measurements.

---

## 12. Reliability and Failure Recovery

A major objective of Hidden is to investigate how AI-driven pipelines behave when infrastructure components fail.

Recovery experiments included:

- Inference worker replacement.
- API pod replacement.
- API rolling updates.
- Flink checkpoint restoration.
- PostgreSQL recovery.
- Fluss tablet replacement.
- Object storage replacement.
- Historical data persistence.

### Selected recovery measurements

| Component | Observed Recovery |
|---|---:|
| Flink streaming jobs | 5 seconds |
| Kubernetes inference worker | 7 seconds |
| API rolling update | 12 seconds |
| Kubernetes storage replacement | 49 seconds |

These results were measured in specific Phase 4 integration experiments.

The system uses stable event identities, durable storage, checkpoints and idempotent projections to support recovery.

See [Failure Recovery Experiments](docs/failure-recovery.md).

---

## 13. Monitoring and Observability

Hidden integrates Prometheus and Grafana to monitor application and infrastructure behaviour.

Monitoring includes:

- Inference latency.
- Processing activity.
- Kafka consumer behaviour.
- Streaming infrastructure health.
- Application availability.
- Service performance.
- Infrastructure metrics.

Eight Grafana dashboards are provisioned in the full monitoring environment.

The React dashboard also exposes operational information through its infrastructure and streaming views.

Unavailable measurements are explicitly identified rather than replaced with fabricated values.

---

## 14. Kubernetes and Containerisation

Hidden supports containerised deployment through Docker Compose and Kubernetes.

Docker Compose provides a reproducible environment for local and Linux integration testing.

The Kubernetes implementation uses:

- kind.
- Strimzi Kafka Operator.
- Flink Kubernetes Operator.
- Helm.
- Kubernetes Services.
- StatefulSets.
- Persistent storage claims.

The Kubernetes experiments investigate:

- Service orchestration.
- Independent component deployment.
- Pod replacement.
- Application scaling.
- Persistent storage.
- Rolling updates.
- Recovery after failures.

The verified Kubernetes environment is an isolated research deployment, not a production multi-node hospital cluster.

See the [Kubernetes Deployment Guide](docs/kubernetes.md).

---

## 15. CI/CD and Automated Testing

Hidden uses GitHub Actions to automate software validation.

```mermaid
flowchart TD
    A["Code Change"] --> B["GitHub Pull Request"]
    B --> C["Automated CI Checks"]
    C --> D["Python Tests"]
    C --> E["Frontend Tests"]
    C --> F["Secret Scanning"]
    C --> G["Container Tests"]
    C --> H["Kubernetes Smoke Tests"]
    C --> I["Presentation Tests"]
    D --> J["Review"]
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K["Merge into Main"]
```

The latest verified presentation pull request completed all eight CI jobs successfully.

Validation includes:

- Python regression tests.
- Frontend build verification.
- Browser interaction tests.
- Secret scanning.
- Container integration.
- Kubernetes integration.
- Demonstration workflows.
- Real synthetic-image inference.

### Latest presentation validation

- 32 local regression tests passed.
- Three local integration tests were skipped.
- Both browser tests passed.
- Eight GitHub Actions jobs passed.
- Windows launcher startup and shutdown verified.

[Verified GitHub Actions Run](https://github.com/arjunselvakumar93/Hidden/actions/runs/53169291315)

Production image publication is controlled separately through a security-gated release workflow.

---

## 16. Engineering Challenges

Building Hidden involved challenges beyond implementing an AI model.

### Duplicate Event Processing

Distributed systems may deliver the same event multiple times.

Hidden uses stable event identifiers, bounded stream deduplication and idempotent database projections to reduce duplicate stored results.

### Large Medical Images

Transmitting large image files through the event broker would increase network and storage overhead.

Hidden separates image storage from metadata streaming.

### Independent AI Scaling

AI inference is computationally more expensive than ordinary metadata processing.

Inference workers are separated from Flink so that the two workloads can scale independently.

### Database Failures

A temporary database failure must not silently lose an event.

The PostgreSQL materialiser retries transient failures and commits Kafka offsets after successful database transactions.

### Historical Consistency

The system must preserve historical information while maintaining current operational state.

Hidden uses Fluss for current-state and lifecycle information and Iceberg for historical records.

### Resource Constraints

Running the entire distributed environment on a standard laptop can require substantial resources.

A separate lightweight presentation mode was developed to provide genuine inference without the distributed infrastructure.

The shared frontend preserves the user experience while clearly distinguishing actual local inference from simulated distributed stages.

---

## 17. Potential Healthcare Applications

Hidden explores infrastructure patterns that could be relevant to:

### Hospitals and Imaging Departments

- Automated imaging workflows.
- Processing lifecycle visibility.
- Management of incoming imaging studies.
- Monitoring of processing delays.

### Healthcare AI Researchers

- Reproducible model inference experiments.
- Evaluation of AI infrastructure.
- Historical analysis of experimental outputs.
- Investigation of processing reliability.

### Healthcare Technology Companies

- Integration of AI models into larger applications.
- Event-driven medical imaging platforms.
- Distributed inference infrastructure.
- Monitoring and operational analytics.

### Data Engineering Teams

- Real-time stream processing.
- Streaming lakehouse architectures.
- Stateful event processing.
- Reliable data pipelines.
- Distributed failure recovery.

These are potential application areas, not demonstrated clinical outcomes.

Hidden has not been validated to improve diagnostic accuracy, patient outcomes or hospital waiting times.

---

## 18. Data Privacy and Security

Medical imaging data requires careful handling.

Hidden uses reviewed, de-identified research samples and synthetic fixtures.

The project follows these development practices:

- Medical image privacy screening.
- Local storage of reviewed medical samples.
- Model checksum verification.
- Private image archive configuration.
- Exclusion of medical images and model weights from Git.
- Automated secret scanning.
- Container vulnerability scanning.
- Loopback-only local presentation API.
- Synthetic data for public demonstrations.

The public repository does not contain private patient data, credentials or pretrained model weights.

### Known Security Limitations

Container scanning eliminated previously identified critical vulnerabilities in the evaluated application images.

Remaining bundled Java and Debian vulnerability findings are documented.

The production release gate remains in place and blocks publication when fixable high or critical vulnerabilities are present.

See:

- [Security Documentation](docs/security.md)
- [Security Findings](docs/security-findings.md)

---

## 19. What Hidden Demonstrates

Hidden brings together practical concepts from multiple engineering disciplines.

### Data Engineering

- Event-driven architecture.
- Apache Kafka.
- Stateful stream processing.
- Change Data Capture.
- Event-time windows.
- Streaming lakehouse architecture.
- Data persistence and replay.

### Artificial Intelligence and MLOps

- Medical image preprocessing.
- Pretrained model integration.
- CPU inference.
- Independent inference workers.
- Model version tracking.
- Inference performance measurement.

### Software Engineering

- REST API development.
- Frontend development.
- Modular system design.
- Automated testing.
- Error handling.
- Database integration.

### DevOps and Distributed Systems

- Docker.
- Kubernetes.
- Helm.
- GitHub Actions.
- Infrastructure monitoring.
- Failure recovery.
- Container security.
- Resource optimisation.

The project demonstrates how these disciplines can work together within a single application.

---

## 20. Project Documentation

| Document | Description |
|---|---|
| [Architecture](ARCHITECTURE.md) | System architecture and engineering decisions |
| [Presentation Guide](docs/presentation.md) | Docker-free Windows demonstration |
| [Demonstration](docs/demo.md) | Distributed demonstration workflow |
| [Run Profiles](docs/run-profiles.md) | Execution environments and commands |
| [Benchmarks](docs/benchmarks.md) | Performance experiments |
| [Validation](docs/VALIDATION.md) | Integration and acceptance evidence |
| [Failure Recovery](docs/failure-recovery.md) | Recovery experiments |
| [Kubernetes](docs/kubernetes.md) | Kubernetes deployment |
| [CI/CD](docs/ci-cd.md) | Automated testing and release controls |
| [Security](docs/security.md) | Security architecture |
| [Security Findings](docs/security-findings.md) | Known vulnerability findings |
| [Screenshots](docs/screenshots/README.md) | Verified dashboard screenshots |
| [Learning Guide](docs/learning/phase2-lab.md) | Hands-on distributed systems learning |
| [Interview Guide](docs/learning/interview-guide.md) | Technical concepts and explanations |
| [Nontechnical Guide](docs/learning/nontechnical-guide.md) | Accessible project explanation |
| [Portfolio](docs/portfolio.md) | Portfolio and presentation material |
| [Final Report](docs/FINAL_REPORT.md) | Engineering acceptance report |
| [Roadmap](ROADMAP.md) | Implementation status and future work |

---

## 21. Future Improvements

Hidden remains an evolving research project.

Potential future improvements include:

- Resolving remaining container security findings.
- Sustained high-volume workload testing.
- Multi-node distributed infrastructure.
- Production-grade authentication and authorisation.
- Stronger network isolation.
- Additional medical imaging modalities.
- Model comparison and uncertainty estimation.
- GPU-based inference experiments.
- Extended model monitoring.
- Further clinical research and independent validation.

These improvements represent future research directions rather than currently implemented capabilities.

---

## 22. Research Disclaimer

Hidden is developed exclusively for research, engineering experimentation and educational purposes.

The experimental AI model outputs must not be used for medical diagnosis, treatment decisions or clinical recommendations.

The project is not a certified medical device and has not undergone clinical or regulatory validation.

The lightweight presentation mode contains explicitly simulated distributed stages.

The public static demonstration contains recorded synthetic evidence and does not execute live AI inference.

---

## 23. About the Developer

**Arjun Selvakumar**

M.Sc. Data Science  
Friedrich-Alexander-Universität Erlangen-Nürnberg (FAU), Germany

My interests include artificial intelligence, data engineering, medical imaging, real-time analytics and distributed systems.

Hidden was created as a practical exploration of how artificial intelligence can be integrated into reliable, scalable and observable engineering systems.

The project reflects my interest in going beyond model development and understanding the infrastructure required to support AI applications.

GitHub: [arjunselvakumar93](https://github.com/arjunselvakumar93)

---

## Acknowledgements

This project builds upon the work of the open-source communities behind Apache Kafka, Apache Flink, Apache Fluss, Apache Iceberg, PyTorch, MONAI, TorchXRayVision, Orthanc, SeaweedFS, PostgreSQL, Kubernetes and other supporting technologies.

The project was inspired by the practical insights into real-time data processing shared at StreamForward in Erlangen.

---

**Hidden — Intelligence beneath the surface.**

Building AI models is only part of the challenge. Building reliable systems around them is equally important.
