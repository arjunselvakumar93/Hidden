# Kubernetes deployment status

Use an explicitly identified local cluster. The repository includes namespace declarations, Strimzi Kafka and topic CRs, a Flink operator session deployment and the application Helm chart.

Install the operators using their official release instructions. Strimzi 0.45.0 targets Kafka 3.9.0. Flink Kubernetes Operator 1.10 supports Flink 1.20.

Build the streaming image from streaming/Dockerfile and load it into the identified cluster. Configure the Flink service account via the operator's official chart. Apply the session deployment. Submit the real SQL application through the Flink SQL client after replacing the Compose Kafka address with the cluster bootstrap DNS.

Before enabling fault-recovery tests, configure durable shared checkpoints and savepoints using a supported object store filesystem plugin. The session deployment does not demonstrate high availability.

For Fluss 0.8, follow the official Helm deployment at https://fluss.apache.org/docs/0.8/install-deploy/deploying-with-helm/ and provision its required ZooKeeper ensemble separately. Configure coordinator DNS, storage and the compatible Flink connector before running lakehouse/fluss.sql. For Iceberg, provision a compatible REST catalog and object storage, then configure the official runtime connector.

The isolated kind deployment was executed on GitHub Actions, with the local Windows cluster still unavailable.

Optional SQL jobs: streaming/windows.sql calculates minute windows using event time and a 30-second watermark; late events beyond the watermark are excluded. The lakehouse result-source.sql and result-writes.sql files define an independent result pipeline after both catalog DDL files are loaded. Fluss updates the live result per correlation and Iceberg appends deduplicated historical results. These jobs require runtime validation, compatible connectors and actual catalog endpoints.

## Isolated lightweight cluster

The approved local cluster name is `hidden-dev` and its kubeconfig context is `kind-hidden-dev`. With Docker Desktop running and kind, kubectl and Helm installed:

```powershell
kind create cluster --name hidden-dev
kubectl --context kind-hidden-dev cluster-info
kubectl --context kind-hidden-dev apply -f infrastructure/kubernetes/namespaces.yaml
```

Install Strimzi and the Flink Kubernetes Operator using their release instructions, targeting `hidden-streaming`, then apply `kafka.yaml`, `topics.yaml` and `flink-session.yaml` after loading the streaming image into kind. Configure the development-only Secrets before applying `data.yaml`: `hidden-postgres` must contain POSTGRES_USER=hidden, POSTGRES_DB=hidden and POSTGRES_PASSWORD; `hidden-orthanc` must contain ORTHANC__REGISTERED_USERS as a JSON map. Create the initialization ConfigMap using the application SQL:

```powershell
kubectl --context kind-hidden-dev -n hidden-data create configmap hidden-postgres-init --from-file=init.sql=lakehouse/init.sql
kubectl --context kind-hidden-dev apply -f infrastructure/kubernetes/data.yaml
kubectl --context kind-hidden-dev -n hidden-data rollout status statefulset/postgres
kubectl --context kind-hidden-dev -n hidden-data rollout status statefulset/orthanc
```

Create `hidden-config` in hidden-app containing the matching test credentials and service endpoints: DATABASE_URL targets `postgres.hidden-data.svc.cluster.local:5432/hidden`, ORTHANC_URL targets `http://orthanc.hidden-data.svc.cluster.local:8042`, and KAFKA_BOOTSTRAP targets `hidden-kafka-bootstrap.hidden-streaming.svc.cluster.local:9092`. Build the app and optional inference images, load them into the named kind cluster, and install the app chart with explicit context. To enable inference, apply `model-pvc.yaml` and set `inference.enabled=true`. The first run downloads the pinned XRV weights locally to the claim.

The native Windows pipeline was validated separately; the Docker daemon and Kubernetes cluster remain unavailable. The isolated Linux kind smoke profile was runtime verified on GitHub Actions run 52502375454. The full Kubernetes profile remains unverified.


## Profiles

- Lightweight development: native or Compose core services, with optional `web`, `archive`, `inference`, `monitoring` and `lakehouse` profiles.
- Isolated integration: the Verify workflow builds and loads project images, installs Strimzi and verifies persistent data workloads and application recovery.
- Full stack: use a resourced cluster and shared durable checkpoint/object storage. The Flink session manifest plus `flink-state-pvc.yaml` provide a single-node kind test volume. Multi-node deployments require a shared filesystem or supported object store and suitable replication, TLS, operator webhooks and external secret management.

Enable the optional React workload using `--set frontend.enabled=true`; it proxies `/api/` to the internal `hidden-api` Service. The app chart supports CPU autoscaling for inference, bounded at three replicas to match the request topic partitions. Production scaling needs Metrics Server and a shared model cache or separately provisioned model volume. KEDA Kafka scaling can use the inference consumer group and topic with a lag threshold, but has not been installed or measured.
