# Hidden performance and benchmark report

## Scope and environment

The native tests ran on Windows 11 build 22631, Intel Core i5-1135G7 (4 physical cores, 8 logical processors), approximately 15.7 GiB usable RAM, Python 3.12.15, JDK 17.0.21.1, Kafka 3.9.0, Flink 1.20.1. Linux Compose tests used GitHub-hosted Ubuntu 24.04 with the pinned Docker images, CPU model and three Kafka partitions; observed container memory limit was 15.61 GiB. Separate workloads and measurement boundaries are shown independently. All clinical predictions are experimental research outputs.

## Real medical-image processing

| Measurement | Images | Success/failure | Throughput | p50 ms | p95 ms | p99 ms |
| --- | ---: | --- | ---: | ---: | ---: | ---: |
| Native CPU model forward pass, initial run | 19 | 19 / 0 | 3.35/s | 240.56 | 403.80 | 590.03 |
| Native CPU model forward pass, patched pydicom rerun | 19 | 19 / 0 | 4.79/s | 194.73 | 327.50 | 345.11 |
| Recorded full worker inference lifecycle | 19 | 19 / 0 | — | 3021.56 | 3732.72 | 3824.54 |

The forward-pass runs processed the same 19 approved frontal DICOM copies. They exclude decoding, preprocessing, queueing and Kafka delivery. The worker measurement includes fetching and decoding. The preserved real pipeline receipt-to-result p95 was 146,358.6 ms, including earlier queue and scheduling delays. All 19 were archived and SHA-256 verified (181,025,250 bytes). No diagnostic accuracy, calibration or clinical outcome was evaluated.

## Linux Compose synthetic end-to-end scaling

[Actual CI run 52525513837](https://github.com/arjunselvakumar93/Hidden/actions/runs/52525513837). Equal batches of 12 freshly generated synthetic DICOM fixtures followed ingestion, S3 archive, Kafka, Flink, CPU inference and result observation.

| Worker replicas | Completed/failed | Wall seconds | Images/s | Worker p50/p95/p99 ms | Pipeline p50/p95/p99 ms |
| ---: | --- | ---: | ---: | --- | --- |
| 1 | 12 / 0 | 5.399 | 2.223 | 145.30 / 260.18 / 303.54 | 1279.50 / 1846.35 / 1874.07 |
| 2 | 12 / 0 | 3.340 | 3.592 | 173.89 / 343.40 / 435.92 | 1184.00 / 1839.85 / 1915.97 |

Observed speedup 1.616x; scaling efficiency 80.79%. The two workers shared three partitions. Post-batch container memory was 322.6 MiB for one inference worker and 322.6 + 319.1 MiB for two. The Flink task manager was approximately 960 MiB and job manager 521–527 MiB. These are point-in-time Docker stats, not peak memory or sustained CPU averages. After both batches, 33 historical rows and 33 unique correlations were verified; an earlier snapshot returned its original nine rows. The synthetic tests are unrelated to clinical accuracy.

## Native Kafka metadata-only bursts

| Events | Sent/received | Missing/duplicate | End lag | Publish/s | Consume/commit roundtrip/s | p50 ms | p95 ms | p99 ms | Broker RSS MiB |
| ---: | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 100/100 | 0/0 | 0 | 90.67 | 35.10 | 1306.55 | 1310.14 | 1310.86 | 366.2 |
| 1,000 | 1000/1000 | 0/0 | 0 | 1875.52 | 375.22 | 1121.08 | 1133.93 | 1141.27 | 353.7 |
| 10,000 | 10000/10000 | 0/0 | 0 | 16100.38 | 3696.23 | 1087.65 | 1168.97 | 1188.10 | 386.1 |

The 10k run divided 3347/3291/3362 records across the three partitions. The benchmark batches publication then consumes and commits all messages; latency includes group initialization and queueing. It ran against a separate native test broker, not the full imaging pipeline. Broker interval CPU readings were 23.4%, 2.9% and 14.9%; host RAM utilization was 92.4%, 92.3% and 92.6% respectively.

## Baseline measurements

| Experiment | Count | Rate | p50 | p95 | p99 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Local schema decoding microbenchmark | 10,000 | 175,188.72/s | 5.2 µs | 7.1 µs | 9.7 µs |
| Kafka synchronous publish, consume and commit | 100 | 72.39/s | 2.08 ms | 3.88 ms | 16.14 ms |
| Kafka synchronous publish, consume and commit | 1,000 | 324.09/s | 1.49 ms | 4.09 ms | 6.32 ms |
| API overview sequential requests | 100 | 17.35/s | 47 ms | 156 ms | 187 ms |

Synchronous Kafka tests had one outstanding event at a time and zero missing/duplicates. The schema decoding measurement is in-process only and does not measure a distributed runtime.

## Recovery and processing evidence

The January 1 patched model-runtime repeat used the same 19 reviewed medical copies, the same checksummed DenseNet and preprocessing, and the same laptop. With Python 3.12, PyTorch 2.10.0+cpu, torchvision 0.25.0+cpu and MONAI 1.6.1, all 19 succeeded. Forward-pass p50/p95/p99 were 163.64/216.75/274.70 ms and throughput was 5.753 images/s. The displayed score range stayed 0.001373–0.644603. Earlier real-image results remain recorded for comparison; this does not establish a general performance improvement.

### Phase 3 repeat scaling measurement

The equal 12-image batches in [run 52584092264](https://github.com/arjunselvakumar93/Hidden/actions/runs/52584092264) both completed without failures. The same test also recovered the nine prior results, then verified 33 unique historical rows and the earlier nine-row snapshot (8762983178907407089).

| CPU workers | Wall time | Images/s | Inference p50/p95/p99 (ms) | Pipeline p50/p95/p99 (ms) | Observed worker memory |
| ---: | ---: | ---: | --- | --- | --- |
| 1 | 2.051 s | 5.851 | 58.11 / 121.96 / 131.20 | 591.5 / 973.35 / 1133.07 | 316.6 MiB |
| 2 | 2.852 s | 4.208 | 74.4 / 276.69 / 374.58 | 550.0 / 1398.8 / 1418.16 | 316.7 + 320.2 MiB |

The repeat yielded 0.719x speedup and 35.96% scaling efficiency, in contrast to the earlier measured 1.616x and 80.79%. These small batches on shared runners demonstrate distributed processing and substantial run-to-run variance. Higher worker count alone does not establish a throughput improvement. Sustained repetitions on dedicated resources are needed for a reliable capacity estimate.

A third comparable run on January 1, [53116010237](https://github.com/arjunselvakumar93/Hidden/actions/runs/53116010237), repeated the same fixture count, CPU model, topic partition count and hosted runner profile. Both 12-image batches completed without failures.

| CPU workers | Wall time | Images/s | Inference p50/p95/p99 (ms) | Pipeline p50/p95/p99 (ms) | Observed worker memory |
| ---: | ---: | ---: | --- | --- | --- |
| 1 | 3.295 s | 3.642 | 66.27 / 102.27 / 106.16 | 620.0 / 1450.8 / 2006.96 | 316.7 MiB |
| 2 | 4.087 s | 2.936 | 56.55 / 241.79 / 297.04 | 1086.0 / 1976.45 / 2698.49 | 317.0 + 318.1 MiB |

Observed speedup 0.806x and efficiency 40.31%. The repeated negative scaling, alongside the earlier positive scaling, is consistent with resource and scheduling variability in short shared-runner batches. Recovery again took 14 seconds for the Fluss tablet, 18 seconds for S3/Iceberg and 3 seconds for PostgreSQL projection. Actual CDC insert/update observations were 4092.33/352.10 ms.

A fourth experiment, [run 53117770393](https://github.com/arjunselvakumar93/Hidden/actions/runs/53117770393), used the patched PyTorch and streaming runtime. The fixture count, CPU workers and Kafka partition setup were retained; dependency versions changed, so compare within this run. Both batches had twelve successes and zero failures.

| CPU workers | Wall time | Images/s | Inference p50/p95/p99 (ms) | Pipeline p50/p95/p99 (ms) | Observed worker memory |
| ---: | ---: | ---: | --- | --- | --- |
| 1 | 1.302 s | 9.218 | 35.63 / 72.75 / 86.39 | 340.5 / 537.5 / 585.9 | 333.7 MiB |
| 2 | 1.659 s | 7.235 | 31.76 / 171.53 / 219.52 | 978.5 / 1080.8 / 1091.36 | 334.0 + 340.3 MiB |

Observed speedup 0.785x and efficiency 39.24%. The patched Compose runtime recovered Fluss in 14 s, S3/Iceberg in 9 s and PostgreSQL in 3 s. CDC insert/update observations were 4098.00/717.25 ms.

A fifth repeat, [run 53119293537](https://github.com/arjunselvakumar93/Hidden/actions/runs/53119293537), retained the patched runtime and twelve fixtures per batch. Both batches completed without failures. The same runner also passed all three live integration tests and the strengthened late-event barrier.

| CPU workers | Wall time | Images/s | Inference p50/p95/p99 (ms) | Pipeline p50/p95/p99 (ms) |
| ---: | ---: | ---: | --- | --- |
| 1 | 4.242 s | 2.829 | 198.04 / 270.25 / 310.54 | 1611.5 / 2336.75 / 2413.75 |
| 2 | 4.000 s | 3.000 | 250.72 / 467.13 / 533.61 | 1546.5 / 2038.6 / 2112.52 |

Observed speedup 1.060x, efficiency 53.02%. The five within-run results include two positive and three negative speedups. Compose recovery measured 15 s for Fluss, 21 s for S3/Iceberg and 2 s for PostgreSQL. CDC insert/update observations were 4096.23/607.44 ms.

| Experiment | Recovery duration | Consistency |
| --- | ---: | --- |
| Native CPU inference worker restart | 11.912 s | 19 complete, no missing unique results |
| Native Flink checkpoint restoration | 16.271 s | Restored count increased; 19 complete |
| Native API restart | 1.881 s | 19 studies and results |
| Native SeaweedFS restart | 2.233 s | 19 historical rows, 19 correlations |
| Linux Fluss tablet restart | 13–16 s across runs | Terminal record retained after duplicate replay |
| Linux Iceberg read following S3 restart | 12–18 s across runs | 9 rows and 9 correlations before/after |
| Linux PostgreSQL restart | 2–3 s across runs | 9 projected studies and results |
| kind API pod recreation | 5–7 s across runs | 3 projected studies retained, 2 ready API replicas |

The initial native Flink checkpoint completed in 98 ms with 8,679 bytes of state. Native Iceberg batch query elapsed 12.58 seconds initially and 14.19 seconds after object-store restart. Native CDC insert/update observations were 1092.77/626.73 ms; Linux CDC insert/update observations were 4104.03/632.75 ms. Native duplicate replay received 38 events for 19 unique requests and results. Twenty-one sliding-window records were observed after watermark advancement.

## Reproduction

Run tests in an explicitly isolated, healthy runtime. From the repository root:

```powershell
python -m benchmarks.kafka_roundtrip --bootstrap 127.0.0.1:19092 --count 100
python -m benchmarks.kafka_roundtrip --bootstrap 127.0.0.1:19092 --count 1000
python -m benchmarks.kafka_burst --help
python -m benchmarks.api_latency --url http://127.0.0.1:8000/api/overview --count 100
python -m benchmarks.model_inference data/ricord-prepared
python -m benchmarks.pipeline_inference data/new-synthetic-batch --count 12
```

For synthetic scaling use a fresh directory per batch and a fixed consumer count, with both groups assigned before measurement. See the Verify workflow for the actual Compose orchestration. Kubernetes demonstrated real inference and API recovery; the Compose speedup is not a Kubernetes throughput benchmark. Sustained multi-node throughput, clinical calibration, Fluss write latency in isolation and production HA remain unmeasured.

## Phase 4 repeated benchmark observations

Post-merge [main run 53124366446](https://github.com/arjunselvakumar93/Hidden/actions/runs/53124366446) measured 4.835 vs 3.729 images/s (0.771x); the Hadoop 3.5 candidate [run 53125024098](https://github.com/arjunselvakumar93/Hidden/actions/runs/53125024098) measured 3.936 vs 2.932 (0.745x). Both runs retained the same twelve-fixture per worker-count test. All batches completed with zero inference failures. Compare measurements within each run; shared runners and different dependency stacks vary across runs.

The retained runtime [run 53161101168](https://github.com/arjunselvakumar93/Hidden/actions/runs/53161101168) measured 2.779 images/s with one worker and 4.535 with two (1.632x speedup, 81.59% efficiency). The twelve-image batches both completed, zero failures. This followed explicit TaskManager checkpoint restoration. The benchmark is one within-run observation, with the earlier negative speedups preserved in the report.
