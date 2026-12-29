# Kubernetes practice in Hidden

The local target context is kind-hidden-dev. The namespace layout isolates application, streaming, data and monitoring workloads. PostgreSQL and Orthanc StatefulSets use stable network identities, persistent claims and resource budgets. Kafka uses Strimzi and Flink uses the official operator, where installed. API and inference workers are stateless Deployments; persistent model artifacts and DICOM data belong in volumes.

Readiness determines whether traffic should reach a pod. Liveness detects a process that needs restarting. Startup allows expensive model initialization. Resource requests inform scheduling; limits bound CPU and memory. A Deployment rollout changes replicas in a controlled manner, while the StatefulSet preserves storage.

Interview questions:
- Why is Postgres a StatefulSet and FastAPI a Deployment?
- What happens when a Kafka worker resumes from its committed offset?
- Which evidence demonstrates recovery of Flink state?
- How does a resource request differ from a limit?
