# CI and release workflow

The Verify workflow runs Python lint, formatting and unit tests, the React production build, real Compose services plus synthetic-only ingestion, and an isolated kind Kubernetes smoke test. Logs are retained by GitHub; the Python report contains test results only. The Compose Fluss test has a bounded timeout to prevent a hung SQL client from consuming the full job allocation.

Publishing versioned API, inference, streaming and frontend images requires a manual workflow dispatch. The repository `release` environment was configured with the repository owner as required reviewer and only `main` as an allowed release branch. The owner can approve their own dispatch because this repository has one owner configured as reviewer. Verify the branch checks are green before approval. The workflow records immutable image digests. No real DICOM, model cache or local runtime artifacts belong in the repository or images.

See the [draft PR](https://github.com/arjunselvakumar93/Hidden/pull/1) and [Verify runs](https://github.com/arjunselvakumar93/Hidden/actions/workflows/ci.yml). No release has been dispatched.

The publishing workflow also refuses an existing version tag when the registry reports it, labels all images with the commit and version, and scans each image for fixable high/critical vulnerabilities before pushing. The Verify job reports all high/critical findings separately. The initial API scan reported 59 high and zero critical findings; the subsequent Python dependency patch and base-image pin require a repeat scan.

For rollback, record the deployed image digests and Helm revision before upgrade. Use `helm history hidden -n hidden-app --kube-context kind-hidden-dev` and `helm rollback hidden REVISION -n hidden-app --kube-context kind-hidden-dev`, then `kubectl --context kind-hidden-dev -n hidden-app rollout status deployment/hidden-api` and confirm API counts and consumer lag. A production deployment uses its separately authorized context and verified digests.

Phase 3's routing job is run by push, pull request and manual events. A non-default branch push checks GitHub for an existing open PR on that branch. When present it skips heavy jobs and lets the PR synchronization event verify the commit. The first corrected push run 52577311885 completed with routing success and all five heavy jobs skipped; PR run 52577319138 executed separately. Local routing checks exercised main, open-PR feature, no-PR feature, pull-request and manual paths.
