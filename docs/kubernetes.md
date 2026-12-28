# Kubernetes deployment status

Use an explicitly identified local cluster. The repository includes namespace declarations, Strimzi Kafka and topic CRs, a Flink operator session deployment and the application Helm chart.

Install the operators using their official release instructions. Strimzi 0.45.0 targets Kafka 3.9.0. Flink Kubernetes Operator 1.10 supports Flink 1.20.

Build the streaming image from streaming/Dockerfile and load it into the identified cluster. Configure the Flink service account via the operator's official chart. Apply the session deployment. Submit the real SQL application through the Flink SQL client after replacing the Compose Kafka address with the cluster bootstrap DNS.

Before enabling fault-recovery tests, configure durable shared checkpoints and savepoints using a supported object store filesystem plugin. The session deployment does not demonstrate high availability.

For Fluss 0.8, follow the official Helm deployment at https://fluss.apache.org/docs/0.8/install-deploy/deploying-with-helm/ and provision its required ZooKeeper ensemble separately. Configure coordinator DNS, storage and the compatible Flink connector before running lakehouse/fluss.sql. For Iceberg, provision a compatible REST catalog and object storage, then configure the official runtime connector.

No cluster deployment was executed in the development environment.

Optional SQL jobs: streaming/windows.sql calculates minute windows using event time and a 30-second watermark; late events beyond the watermark are excluded. The lakehouse result-source.sql and result-writes.sql files define an independent result pipeline after both catalog DDL files are loaded. Fluss updates the live result per correlation and Iceberg appends deduplicated historical results. These jobs require runtime validation, compatible connectors and actual catalog endpoints.
