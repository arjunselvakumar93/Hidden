# Kubernetes and imaging inference

A Deployment manages replicas of stateless pods. A StatefulSet gives stateful workloads stable identities and storage. Scheduling considers requests, node constraints and availability. Limits constrain resource consumption. Horizontal scaling adds replicas; Kafka partition count bounds consumption concurrency.

Helm renders reusable deployment templates using environment values. Operators reconcile domain-specific custom resources, such as Kafka brokers and Flink jobs. Recovery requires durable checkpoints, persistent volumes and coordinated offset handling. Replica count alone cannot demonstrate availability.

Medical image preprocessing must match the model training contract. Patient-level dataset splits prevent leakage. AUROC measures ranking discrimination, while precision and recall depend on thresholds and prevalence. Calibration compares scores to observed outcomes. Experimental output must be independently evaluated.

MLOps covers reproducible model artifacts, preprocessing, versioning, evaluation and deployment. Observability combines structured logs, traces and metrics. Correlation IDs connect events across services. Prometheus measures time series; Grafana visualizes them.

## Interview questions

- When should a worker use a Deployment instead of a StatefulSet?
- How can a checkpoint be restored after job termination?
- Why does model calibration matter independently of AUROC?
- Which signals distinguish Kafka lag from slow inference?
