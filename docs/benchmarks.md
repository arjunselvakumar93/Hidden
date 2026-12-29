# Benchmarks

Runs on Windows 11 build 22631, Intel Core i5-1135G7 (4 physical cores, 8 logical processors), 16 GB RAM reported by owner, Python 3.12.15, JDK 17.0.21.1, Kafka 3.9.0, Flink 1.20.1. Services ran natively on loopback because Docker Desktop could not start. Kafka heap 512 MiB; two Flink TaskManagers each budget 1.5 GiB process memory, six slots overall. Measurements are from separate experiments, not a simultaneous sustained load.

| Experiment | Count | Rate | p50 | p95 | p99 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Local event schema decoding (foundation) | 10,000 | 175,188.72/s | 5.2 µs | 7.1 µs | 9.7 µs |
| Kafka synchronous publish, consume and commit | 100 | 72.39/s | 2.08 ms | 3.88 ms | 16.14 ms |
| Kafka synchronous publish, consume and commit | 1,000 | 324.09/s | 1.49 ms | 4.09 ms | 6.32 ms |
| API overview requests (sequential) | 100 | 17.35/s | 47 ms | 156 ms | 187 ms |
| XRV single-image CPU forward pass | 19 | 3.35/s | 240.56 ms | 403.80 ms | 590.03 ms |

Both measured Kafka workloads received all records with zero duplicate and missing records. The Kafka tests include synchronous acknowledgements and synchronous offset commits with one outstanding event at a time; they are not maximum broker throughput. API benchmark used the platform timer with coarser Windows resolution. Inference times exclude DICOM decoding, preprocessing, queueing and Kafka output. No diagnostic accuracy or clinical calibration was measured.

Actual pipeline per-study evidence: 19 real frontal images uploaded, 19 stable unique requests, 19 inference results, 19 persisted Iceberg rows. Duplicate replay and controlled timestamp inputs did not create additional inference requests or results. API and Kafka counts agreed. The CDC insert was observed in 1,092.77 ms and update in 626.73 ms; the first observation includes consumer initialization.

A first Flink checkpoint completed in 98 ms with 8,679 bytes of state. Native worker restart took 11.912 seconds until metrics readiness. Native Flink TaskManager restart took 16.271 seconds until the main job reported RUNNING with one restored checkpoint. No missing or duplicate unique inference results observed after either experiment.

Commands:
```powershell
python -m benchmarks.kafka_roundtrip --bootstrap 127.0.0.1:19092 --count 100
python -m benchmarks.kafka_roundtrip --bootstrap 127.0.0.1:19092 --count 1000
python -m benchmarks.api_latency --url http://127.0.0.1:8000/api/overview --count 100
python -m benchmarks.model_inference data/ricord-prepared
```

Unmeasured: sustained maximum throughput, end-to-end percentile latency at sustained load, Fluss write latency, Kubernetes resource utilization/recovery, multi-node availability and model evaluation. Process-specific CPU utilization was not sampled during the benchmark.

Native backend restart recovered in 1.881 seconds; SeaweedFS restart recovered in 2.233 seconds, with a subsequent actual Iceberg batch query again returning 19 unique historical results. Iceberg query elapsed 12.58 seconds initially and 14.19 seconds after object-store restart. Sliding window output of 21 records was observed after watermark advancement.


## Phase 2 metadata bursts and real pipeline latency

The isolated native Kafka 100, 1,000 and 10,000-event burst results are in `VALIDATION.md`. The 10k run achieved 16,100.38 acknowledged publications/s, 3,696.23 consumed/committed records/s and zero end lag, missing or duplicate events. The end-to-end burst measurement includes consumer group startup and queuing. The preserved real medical pipeline's recorded inference worker p50/p95/p99 are 3021.56/3732.72/3824.54 ms; pipeline receipt-to-result p95 is 146358.6 ms. These are historical 19-sample measurements, including scheduling and backlog.

`python -m benchmarks.pipeline_inference data/new-synthetic-batch --count 12` generates and processes a fresh synthetic workload, measures wall-clock throughput, checks correlation uniqueness and reports batch-specific worker and pipeline latency percentiles. Use a fresh directory, a running isolated pipeline and a fixed replica count. The CI benchmark runs equal batches at one and two inference replicas, then computes observed speedup and efficiency.

Patched-parser real model rerun: 19/19 approved frontal DICOMs processed, zero failures, 4.79 forward-pass images/s, p50 194.73 ms, p95 327.50 ms and p99 345.11 ms. This repeats the same source studies for engineering comparison.

The 12-image synthetic scaling batches in run 52525513837 completed 12/12 with a single worker in 5.399 seconds (2.223 images/s) and with two workers in 3.340 seconds (3.592 images/s); 1.616x speedup and 80.79% scaling efficiency. Worker p95 was 260.18 ms versus 343.40 ms and pipeline p95 1846.35 ms versus 1839.85 ms. This includes archive, ingestion, streaming, model execution and result observation.
