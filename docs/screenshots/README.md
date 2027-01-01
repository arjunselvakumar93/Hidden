# Synthetic dashboard screenshots

These six screenshots were captured by Chromium against the deployed React container and real API in the isolated kind cluster, during [workflow run 53119293537](https://github.com/arjunselvakumar93/Hidden/actions/runs/53119293537). The nine input studies were generated engineering DICOM fixtures. The API reported nine completed results and zero failures. No medical dataset, actual patient identifiers or model weights are included.

The run captured the dashboard after successful storage and inference pod replacement, API rolling update and monitoring deployment. The screenshots display nine Iceberg records, two snapshots, two data files, zero consumer lag and 23 ready Hidden pods. Imaging Studies shows an actual terminal Fluss current-state response for the selected synthetic study. The browser test passed all six views, light/dark mode and the 390 px mobile width. All eight Grafana dashboards returned numeric panels. See the [validation report](../VALIDATION.md) for the corresponding runtime evidence.

- [Overview](overview.png)
- [Imaging Studies](imaging-studies.png)
- [AI Inference](ai-inference.png)
- [Streaming Operations](streaming-operations.png)
- [Infrastructure](infrastructure.png)
- [Historical Analytics](historical-analytics.png)
