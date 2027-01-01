# Failure recovery

Replay was executed twice against native Orthanc, Kafka and Flink, producing 38 received records with 19 unique event IDs. The stateful validation and inference-request outputs remained at 19 unique records. This verifies duplicate suppression during the active job and bounded state lifetime.

The native Flink job reported a completed checkpoint with 8,679 bytes of state and 98 ms duration at the first observation. Checkpoint creation and restoration are separate operations.

For Kubernetes, use only context kind-hidden-dev. After Helm deployment, check the selected workload and pod labels. Record Kafka offsets, API counts, and checkpoint IDs before executing a controlled restart or rolling update. After recovery, compare unique event identities, missing correlations, checkpoint restoration records and elapsed time. Never delete persistent volume claims for recovery testing. The laptop Docker engine is unavailable. Kubernetes experiments ran in isolated Linux CI instead.

Example isolated restart after a successful deployment:

```powershell
kubectl --context kind-hidden-dev -n hidden-app rollout restart deployment/hidden-api
kubectl --context kind-hidden-dev -n hidden-app rollout status deployment/hidden-api
```

Native experiments completed: worker restart 11.912 seconds to readiness; TaskManager restart 16.271 seconds to restored RUNNING state. The Flink checkpoint restoration counter increased from zero to one. The final unique result count remained 19 and every correlation had an inference result. The second native TaskManager increased registered slots from four to six. Subsequent Linux CI resumed Kubernetes experiments.

Native API restart recovered in 1.881 seconds, unchanged 19 studies and 19 results. SeaweedFS restarted in 2.233 seconds; querying Iceberg after restart returned the same 19 rows and 19 unique correlations, confirming persisted historical records. Fluss native tablet recovery did not resolve the RocksDB debug runtime dependency; the native component remains blocked; Linux CI verified actual Fluss writes and recovery.


## Phase 2 controlled Linux experiments

| Failure | Initial / final records | Recovery/result |
| --- | --- | --- |
| Kubernetes API pod deletion | 3 / 3 | New ready pod after 5 seconds (first CI) and 6 seconds (expanded CI); subsequently 2 replicas ready |
| Exact-event replay after inference | 9 / 9 unique results | Flink/Fluss retained terminal status; API count unchanged |
| Fluss tablet restart | 9 results / terminal row retained | Point read recovered in 14 seconds |
| SeaweedFS restart | 9 Iceberg rows, 9 correlations both before and after | Batch history read recovered in 18 seconds |
| PostgreSQL restart | 9 / 9 API studies and successful results | API read recovered in 2 seconds |

All were synthetic-only isolated GitHub Actions experiments; no medical images or historical results were uploaded. Results show idempotent terminal projection and recovery, with at-least-once delivery. See runs 52505817857 and 52521398712 in `VALIDATION.md`.

## January 1 full kind recovery

The full Kubernetes job passed in [run 53116010237](https://github.com/arjunselvakumar93/Hidden/actions/runs/53116010237).

| Experiment | Measured time | Consistency |
| --- | ---: | --- |
| SeaweedFS pod replacement | 47 s | Same PVC, three archive object checksums and six historical results verified |
| CPU inference worker pod replacement | 6 s | Two ready replicas, three subsequent new studies completed, nine total |
| API rolling update | 11 s | Nine studies and results visible via frontend proxy |

The final history query returned nine unique results, six archived objects passed checksum verification, Kafka reported nine correlations at each lifecycle stage, and Fluss returned 36 unique log events. No missing results or failed inference were observed. This is single-node development recovery evidence.

The upgraded streaming and inference images repeated the full experiment successfully in [run 53117770393](https://github.com/arjunselvakumar93/Hidden/actions/runs/53117770393), measuring 45 seconds for storage replacement and verified archive/history, 6 seconds for inference worker replacement and 11 seconds for API rolling update, with nine unique completed results.

The final implementation run [53119293537](https://github.com/arjunselvakumar93/Hidden/actions/runs/53119293537) repeated the same full kind recovery successfully, measuring 51 s for storage replacement, 6 s for inference worker replacement and 12 s for API rolling update. The selected-study Fluss UI query passed after the diagnostic reader released its slot. All nine unique results remained available.

Phase 4 verification also deliberately restarted the Compose TaskManager after all three active streaming jobs had completed checkpoints. In [run 53161101168](https://github.com/arjunselvakumar93/Hidden/actions/runs/53161101168), all three returned to RUNNING with one restored checkpoint each in 5 seconds. Nine unique Iceberg historical rows and nine successful API results remained available; the subsequent batches and late-event checks completed successfully.

The same retained runtime passed full kind recovery: 49 seconds for storage replacement with retained archive/history, 7 seconds for CPU worker replacement and 12 seconds for API rolling update. Nine results remained available and all eight dashboards and six views were verified.
