# Failure recovery

Replay was executed twice against native Orthanc, Kafka and Flink, producing 38 received records with 19 unique event IDs. The stateful validation and inference-request outputs remained at 19 unique records. This verifies duplicate suppression during the active job and bounded state lifetime.

The native Flink job reported a completed checkpoint with 8,679 bytes of state and 98 ms duration at the first observation. Checkpoint creation and restoration are separate operations.

For Kubernetes, use only context kind-hidden-dev. After Helm deployment, check the selected workload and pod labels. Record Kafka offsets, API counts, and checkpoint IDs before executing a controlled restart or rolling update. After recovery, compare unique event identities, missing correlations, checkpoint restoration records and elapsed time. Never delete persistent volume claims for recovery testing. No Kubernetes experiment was executed because Docker Desktop is unavailable.

Example isolated restart after a successful deployment:

```powershell
kubectl --context kind-hidden-dev -n hidden-app rollout restart deployment/hidden-api
kubectl --context kind-hidden-dev -n hidden-app rollout status deployment/hidden-api
```

Native experiments completed: worker restart 11.912 seconds to readiness; TaskManager restart 16.271 seconds to restored RUNNING state. The Flink checkpoint restoration counter increased from zero to one. The final unique result count remained 19 and every correlation had an inference result. The second native TaskManager increased registered slots from four to six. No Kubernetes experiment was performed.

Native API restart recovered in 1.881 seconds, unchanged 19 studies and 19 results. SeaweedFS restarted in 2.233 seconds; querying Iceberg after restart returned the same 19 rows and 19 unique correlations, confirming persisted historical records. Fluss native tablet recovery did not resolve the RocksDB debug runtime dependency; this component remains blocked for supported Linux validation.
