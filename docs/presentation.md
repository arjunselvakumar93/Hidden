# Windows presentation mode

Hidden has three independent ways to explore the same React dashboard.

| Mode | Inference | Data and infrastructure |
| --- | --- | --- |
| Local presentation | Real CPU model, on demand | SQLite, simulated distributed lifecycle |
| Recorded public demo | Recorded synthetic CI result | Static, sanitized evidence; no API |
| Distributed research | Real CPU workers | Actual Kafka, Flink, Fluss, Iceberg and monitoring |

## Setup and launch

Install Python 3.11 or 3.12 and Node.js 22 (including npm) on Windows. Internet access is needed for the initial dependency and official model download. In the repository root, double-click `Setup-Hidden.bat` or run `./Setup-Hidden.ps1` in PowerShell where script execution is allowed. The setup verifies the official model checksum and builds the React dashboard in an isolated local directory. Allow several GB of disk space for dependencies. The model weights, private fixtures, SQLite history and generated builds stay local.

Double-click `Start-Hidden.bat`. It checks the setup, starts FastAPI on loopback and opens http://127.0.0.1:8765 when ready. Double-click `Stop-Hidden.bat` to stop the verified Hidden process and its workers. The browser can be closed separately. History is preserved in the local presentation data directory. No Docker, WSL, Kubernetes or Node development server is required at runtime.

The setup and launcher report missing dependencies, invalid model weights, port conflicts and insufficient available memory. Inference requires at least 768 MiB available RAM at request time. Close unnecessary applications if Windows is under memory pressure. A single short-lived worker loads the checked model only for a request, using two CPU threads, and exits afterward.

## Five-minute presentation

1. Open Overview and point out the local presentation banner and offline infrastructure labels.
2. Select an approved synthetic sample, inspect its preview and click Run inference. Follow the actual model start/completion and the explicitly simulated Kafka, Flink, Fluss and Iceberg stages.
3. Show the experimental Pneumonia score and real inference duration. Illustrate repeatability by selecting the same sample again.
4. Open Imaging Studies and filter the SQLite history. Select the study to inspect its lifecycle. Explore AI Inference, Streaming Operations, Infrastructure and Historical Analytics.
5. Open Recorded Evidence to show verified full-stack CI measurements and source links. Explain that local infrastructure stages are simulations and the recorded metrics came from distributed experiments.

Synthetic fixtures are included for demonstrations. Reviewed local DICOM fixtures in `data/ricord-prepared` are discovered using the existing privacy gate. Select only approved, de-identified frontal radiographs when uploading DICOM, PNG or JPEG files. Uploaded image bytes are processed locally and removed afterward; SQLite stores result and lifecycle information. Experimental scores are for research demonstrations and must not inform clinical decisions. Public recordings contain only synthetic data and aggregate measurements.

## Actual Windows measurements

Measured on the user's Intel Core i5, 16 GB Windows laptop using `python -m scripts.benchmark_presentation`. At baseline Windows reported 1,343.4 MiB available RAM. Four real requests completed successfully, including repeated synthetic DICOM, synthetic PNG and one reviewed local DICOM.

| Measurement | Observed |
| --- | ---: |
| API startup | 1.787 s |
| Startup peak process-tree working set | 86.9 MiB |
| Peak server plus worker working set | 535.7 MiB |
| Peak worker working set | 435.1 MiB |
| Synthetic forward pass / end-to-end | 291.27 ms / 7.666 s |
| Repeated synthetic forward pass / end-to-end | 264.79 ms / 7.371 s |
| Synthetic PNG forward pass / end-to-end | 237.16 ms / 7.448 s |
| Reviewed DICOM forward pass / end-to-end | 220.88 ms / 8.670 s |

Both synthetic requests returned the same experimental score (0.238348931). The peak is sampled process-tree working set at 100 ms intervals and excludes browser and unrelated applications. End-to-end includes preprocessing, model load, process creation and persistence. The passing Windows browser interaction test sampled a combined server, worker and browser/test working set of 1,304.7 MiB during actual inference. All six dashboard views, filtering, study lifecycle, recorded evidence and responsive layout passed. The static variant also passed browser navigation with zero API requests. Windows can still refuse inference when unrelated applications exhaust available memory. These are local observations, with no distributed throughput or clinical accuracy claim.

To repeat the measurement, run the benchmark with the installed presentation interpreter and `--synthetic-only` for public-safe results. The CI presentation job also runs real synthetic inference and browser tests. Existing distributed regression and security jobs remain in place.

## Public static demo

From `frontend`, run `npm ci` and `npm run build:recorded`. Serve the generated `dist-recorded` directory with a local static HTTP server, for example `python -m http.server 8770 --bind 127.0.0.1 --directory dist-recorded`. Relative asset paths support hosting under the repository's GitHub Pages path. The static variant exposes the six dashboard views and Recorded Evidence, with no API calls or live model execution. The Pages workflow publishes only the static build, after the branch has been reviewed and merged and the repository Pages source is configured to GitHub Actions. Run the workflow manually on main. Do not copy model weights, medical fixtures or local history into the static build.
