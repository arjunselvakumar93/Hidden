# Hidden technical interview guide

Hidden is a research imaging pipeline for studying event-driven ingestion, streaming state, inference and historical analytics. It demonstrates how to verify infrastructure with real engineering experiments while keeping medical data private.

## Architecture decisions

| Question | Hidden design and trade-off |
| --- | --- |
| Why keep DICOM bytes outside Kafka? | Orthanc understands imaging instances and provides retrieval. The private S3 archive provides durable, content-addressed bytes. Kafka carries smaller metadata events and references, which reduces broker volume and avoids replicating image bytes across the streaming transport. |
| Why use a correlation ID and partition key? | A stable per-instance correlation follows the workflow and keeps related records together in a Kafka partition. Ordering is partition-local. Stable event IDs make the relational projection idempotent under retry and replay. |
| Why separate Flink from the inference worker? | Flink owns stream state, event-time windows and joins. CPU inference workers can scale independently through Kafka consumer groups; long-running model work is isolated from Flink tasks. |
| What does Fluss add? | A real primary-key streaming table retains current state while an append-only log retains lifecycle records. A SQL Gateway point read is suitable for on-demand operational state. Stage ranking protects the terminal record against an earlier stage arriving late. |
| What does Iceberg add? | Object-backed data files and catalog metadata provide historical snapshots, SQL queries and time travel. Historical analysis is independent of the current-state table. The JDBC catalog uses PostgreSQL; physical data lives in S3. |
| Why keep PostgreSQL? | It serves a transactional event projection for the API, records stable event IDs, and provides a policy change stream via CDC. It also hosts the development Iceberg JDBC metadata catalog. |
| Why Kubernetes operators? | Strimzi and Flink Operator reconcile Kafka and Flink domain resources. StatefulSets and PVCs retain persistent data. Deployments reconcile application replicas and support pod replacement and rolling updates. |

## Scaling and resource management

The inference request topic has three partitions. One or two consumers share those partitions, while a fourth consumer in the same group cannot add partition parallelism. A 12-image synthetic test measured 2.223 images/s with one worker and 3.592 images/s with two, about 1.616x speedup and 80.79% efficiency. A repeat on a shared runner measured 5.851 and 4.208 images/s respectively (0.719x), showing that contention and short measurement windows affect observed scaling. Per-request worker p95 increased under concurrent activity in both runs. CPU inference is deliberately supported. The isolated kind profile uses modest CPU reservations with separate limits because the hosted runner has four cores and the full stack has several JVMs.

A CPU HPA can scale inference workers up to the topic partition count, but its production behavior depends on a metrics provider and sustained load. Kafka lag-based scaling is a reasonable future KEDA integration; this repository has not validated KEDA. CPU starvation, skewed keys, model startup time and shared storage constraints can all affect performance.

## Consistency and fault tolerance

- Kafka acknowledgement and offset commit are different operations. Workers publish an inference result before committing an input offset. A crash between those operations can cause repeat execution.
- The event projection ignores duplicated stable event IDs. Flink keeps deduplication state with a bounded lifetime and writes checkpoints. These mechanisms support idempotent outcomes with at-least-once delivery; external side effects require their own consistency guarantees.
- Watermarks describe event-time progress. A late event after a window closes should be handled by the documented lateness policy. Processing-time deduplication and event-time aggregation solve different problems.
- Fluss current state ranks terminal events above earlier lifecycle stages. Iceberg historical append maintains independently queryable snapshots; it is not appropriate to overwrite history merely to display the latest result.
- Recovery experiments measure before and after counts and correlation consistency, not just process liveness. Linux Compose verified Fluss tablet and S3/Iceberg restart recovery, PostgreSQL projection recovery, duplicate replay, real CPU inference, CDC and sanitized invalid-event handling. Earlier Windows tests also observed a recovered Flink checkpoint and worker restart.

## Deployment and security

The architecture uses loopback-bound local services and private Kubernetes ClusterIP services. CI runs synthetic DICOM fixtures through actual workloads; real medical images, restricted weights and local runtime data are never committed. Prepared files undergo metadata checks and a privacy review. The cached research model is checksummed, CPU-capable and experimentally evaluated for pipeline behavior only.

The verification workflow routes feature pushes without open pull requests to full CI, and skips duplicate heavy push jobs when pull request synchronization already exercises the same commit. A separate approval-controlled release workflow builds versioned, digest-recorded images and scans fixable high/critical vulnerabilities before publishing. Release readiness still depends on outstanding runtime checks and vulnerability assessment.

## Explain the evidence in an interview

1. Walk through one synthetic study from Orthanc to archived object, Kafka metadata, Flink request, worker result, Fluss current state, Iceberg history and API projection.
2. Explain why 19 real frontal images with zero processing failures demonstrate software integration but not clinical accuracy.
3. Compare the synthetic equal-size scaling benchmark with the native 10,000-event metadata burst and real model forward-pass measurements. They exercise different boundaries.
4. Describe the Fluss tablet restart and storage restart tests, the actual record counts, and what remains unproven for a production multi-node deployment.
5. Discuss the Kubernetes CPU scheduling and SeaweedFS internal endpoint failures, how the earlier logs identified them, and why private service discovery and pod-address advertisement differ.

Evidence and exact measurements are in [validation](../VALIDATION.md), [benchmarks](../benchmarks.md) and [failure recovery](../failure-recovery.md). Use the actual draft pull request and CI links when presenting the project.
