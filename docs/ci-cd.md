# CI and release workflow

The Verify workflow runs Python lint, formatting and unit tests, the React production build, real Compose services plus synthetic-only ingestion, and an isolated kind Kubernetes smoke test. Logs are retained by GitHub; the Python report contains test results only. The Compose Fluss test has a bounded timeout to prevent a hung SQL client from consuming the full job allocation.

Publishing versioned API, inference, streaming and frontend images requires a manual workflow dispatch. The repository `release` environment was configured with the repository owner as required reviewer and only `main` as an allowed release branch. The owner can approve their own dispatch because this repository has one owner configured as reviewer. Verify the branch checks are green before approval. The workflow records immutable image digests. No real DICOM, model cache or local runtime artifacts belong in the repository or images.

See the [draft PR](https://github.com/arjunselvakumar93/Hidden/pull/1) and [Verify runs](https://github.com/arjunselvakumar93/Hidden/actions/workflows/ci.yml). No release has been dispatched.
