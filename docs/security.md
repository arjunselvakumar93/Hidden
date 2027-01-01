# Security and privacy review

## Actual image scan comparison

| API container scan | Debian high findings | Python high findings | Critical findings |
| --- | ---: | ---: | ---: |
| Initial run 52521398712 | 53 | 6 | 0 |
| Patched Python run 52525513837 | 53 | 1 | 0 |
| Post-remediation run 52581683375 | 53 | 0 | 0 |
| January 1 rescan 53116010237 | 54 | 0 | 0 |

The counts are package findings, not counts of unique CVE identifiers. The initial Python results identified pydicom, Starlette, wheel and packaging code. FastAPI 0.170.2, Starlette 1.11.2, pydicom 3.0.2 and updated packaging tools were tested. The last Python finding was the obsolete setuptools vendored by pip; removing the unused package installer from the final runtime layer eliminated that finding. The scan is still enabled and publishes an advisory JSON artifact. The latest report shows 52 Debian findings as affected and one as fix deferred, with no fixed package versions listed. Container base digests are pinned; monitor vendor security updates and rebuild/re-scan when fixes become available.

The remaining high findings are unresolved production-release risks. The API and inference workers are non-root, their Kubernetes containers disallow privilege escalation and drop Linux capabilities, and storage/broker data interfaces are private. These measures reduce exposure but do not establish that the remaining advisories are harmless. The full image set must be reviewed before publishing. See [the post-remediation run and report artifact](https://github.com/arjunselvakumar93/Hidden/actions/runs/52581683375).

## Full application image audit

The advisory reports from [run 52584092264](https://github.com/arjunselvakumar93/Hidden/actions/runs/52584092264) cover the remaining three built images. Counts below are actual package findings from the scan before the subsequent base-package upgrades.

| Image | High | Critical | Findings with a fixed version listed |
| --- | ---: | ---: | ---: |
| Frontend | 75 | 3 | 78 |
| Streaming | 93 | 4 | 97 |
| Inference | 61 | 1 | 9 |

After the compatible base-distribution upgrades, [run 53116010237](https://github.com/arjunselvakumar93/Hidden/actions/runs/53116010237) reported the following actual results. All 78 frontend Alpine and all 21 streaming Ubuntu findings were eliminated. The scanner's updated Debian advisory database now reported 54 high findings with no fixed versions, an increase of one in both Python-based images. Java and inference framework upgrades are separate changes to be rescanned.

| Image | High | Critical | Findings with a fixed version listed |
| --- | ---: | ---: | ---: |
| API | 54 | 0 | 0 |
| Frontend | 0 | 0 | 0 |
| Streaming | 72 | 4 | 76 |
| Inference | 62 | 1 | 9 |

Frontend critical findings concern Brotli and OpenSSL packages. Streaming findings include 21 Ubuntu and 76 Java package advisories, including critical Netty, Avro, HTTP client and Parquet advisories. The frontend and Flink Dockerfiles now upgrade packages within their existing base distribution, retaining the non-root runtime user. Repeat scans and full runtime tests are required to quantify the result. Updating bundled Java dependencies requires a compatible connector and Flink release rather than replacing shaded JARs independently.

Inference originally contained the same 53 Debian high findings as the API, eight high and one critical Python findings for MONAI and PyTorch. The fixed MONAI 1.6.1 release declares `torch>=2.8.0`; the PyTorch advisory lists 2.10.0 as fixed. The CPU framework, torchvision and MONAI are now pinned together at 2.10.0, 0.25.0 and 1.6.1. In a separate local environment the patched stack processed the same 19 reviewed frontal DICOM copies with zero failures and unchanged displayed score range (0.001373–0.644603). Synthetic container verification and a new scan are required before approving publication.

The streaming image also pins the Flink 1.20.4 patch release, Postgres JDBC 42.7.15, Hadoop 3.4.3, CDC 3.7.0-1.20 and Iceberg 1.12.0 artifacts built for Flink 1.20. These address the reported bundled Java dependency advisories through upstream releases, including Hadoop's Avro update, while the history table retains Iceberg format version 2. The post-upgrade Trivy comparison below records the remaining findings. The release workflow blocks fixable high and critical findings in all four images.

## January 1 post-upgrade scan

The actual JSON reports from [run 53117770393](https://github.com/arjunselvakumar93/Hidden/actions/runs/53117770393), commit `bf808dc`, verify the coordinated framework and connector changes.

| Application image | Initial high / critical | Latest high / critical | Findings with a fixed version listed |
| --- | ---: | ---: | ---: |
| API | 59 / 0 | 54 / 0 | 0 |
| Frontend | 75 / 3 | 0 / 0 | 0 |
| Streaming | 93 / 4 | 30 / 0 | 30 |
| Inference | 61 / 1 | 54 / 0 | 0 |

All six initial API Python findings and all nine earlier inference Python findings have been eliminated. The remaining API and inference findings are Debian packages with no fixed versions listed. Streaming has zero OS findings and 30 high Java package findings in three bundled artifacts: Hadoop client runtime 3.4.3 (13), Flink PostgreSQL CDC 3.7.0-1.20 (12) and Iceberg Flink runtime 1.12.0 (5). The latter two are the latest published artifacts targeting Flink 1.20 at the time of this check. Remaining advisories concern Jackson core/databind, JLine, Guava, Jetty and protobuf. Some Guava findings list only an Android fixed variant. The newer Hadoop 3.5.0 POM still lists JLine 3.9.0, Jetty 9.4.58 and Jackson 2.18.6, below versions listed for several reported fixes. Replacing individual shaded classes or untested cross-version dependencies risks breaking the verified connectors. These 30 fixable findings remain a release gate. The scanner remains enabled and reports all severities requested. The source report artifacts are attached to the linked run.

The follow-up [run 53119293537](https://github.com/arjunselvakumar93/Hidden/actions/runs/53119293537) rescanned all four images and reproduced the same totals from the downloaded JSON reports. The [sanitized remaining advisory inventory](security-findings.md) records each reported package, advisory identifier and available fixed version. The security release gate remains blocked by the 30 fixable Java high findings.

## Data handling

- The original TCIA files and separately prepared DICOM copies stay local. The ingestion gate requires provider privacy markers, a pseudonymized or removed patient ID, no private tags, and no identifying names or listed demographic/institutional identifiers. Pair those checks with a review of burned-in annotation and dataset provenance.
- DICOM payloads live in authenticated Orthanc and a private content-addressed S3 archive. Kafka records include correlation IDs and metadata references. No raw image bytes are transmitted in Kafka.
- Public CI uses generated, nonmedical DICOM fixtures only. Local caches, datasets, model weights, secrets, `.tools` and dashboard artifacts are excluded by Git and Docker ignore rules. The secret-scan job checks tracked paths and common credential signatures. Development passwords in Compose are local-only examples; Kubernetes credentials are provisioned as Secrets.
- Research scores are experimentally generated model predictions. The project is not clinically validated. Keep real-study screenshots local and use synthetic CI screenshots for public documentation.

## Infrastructure and release boundaries

The laptop profile binds development service ports to loopback. The Kubernetes deployment uses private ClusterIP Services and optional namespace ingress policies; the default kind CNI does not establish network-policy enforcement. The Flink operator validation webhook is disabled for isolated CI only; shared deployments require the supported cert-manager-backed webhook, TLS, a suitable CNI and proper access policy. Kubernetes monitoring uses dedicated service accounts with scoped read permissions and isolated node metrics proxy access. Further production security and multi-node availability work remains open.

The GitHub release environment is restricted to `main` and requires the repository owner to approve manual publishing. The workflow records versioned image digests, rejects existing version tags when detected by the registry, and scans fixable high/critical vulnerabilities before pushing. No release has been dispatched. The feature branch and draft PR remain unmerged.

## Phase 4 security investigation

The January 1 upstream Maven metadata check confirms the most recent published artifacts targeting Flink 1.20 are CDC `3.7.0-1.20` and Iceberg `1.12.0`. Hadoop publishes `3.5.0`; its project POM upgrades Jackson to 2.18.6, Avro to 1.11.5 and Jetty to 9.4.58 while retaining JLine 3.9.0. Some scanner-fixed versions remain newer. The candidate updates Hadoop client API and runtime together, preserving the Flink 1.20, Iceberg and CDC connector versions. The existing Compose, kind and demo tests will determine compatibility and Trivy will quantify the findings. No individual shaded classes are replaced. Guava advisories list an Android fixed variant; substituting that artifact into a JRE bundle needs upstream compatibility evidence.

- [CDC Maven metadata](https://repo.maven.apache.org/maven2/org/apache/flink/flink-sql-connector-postgres-cdc/maven-metadata.xml)
- [Iceberg Flink 1.20 metadata](https://repo.maven.apache.org/maven2/org/apache/iceberg/iceberg-flink-runtime-1.20/maven-metadata.xml)
- [Hadoop 3.5.0 dependency POM](https://repo.maven.apache.org/maven2/org/apache/hadoop/hadoop-project/3.5.0/hadoop-project-3.5.0.pom)

The official Python 3.11 slim and slim-trixie tags had the same digest as the existing pinned image. The supported slim-bookworm variant has a different digest. The new CI comparison scans both base variants as a separate advisory experiment; moving to an older distribution must be justified by vulnerability and local CPU wheel compatibility evidence. An Alpine migration is unsuitable without additional musl-compatible model-runtime validation. The release scanner and gate remain in place.

### Observed Phase 4 outcome

[Candidate run 53125024098](https://github.com/arjunselvakumar93/Hidden/actions/runs/53125024098) passed all seven CI jobs, including the full Compose and Kubernetes stacks and both demo profiles. Hadoop 3.5.0 resolved CVE-2025-52999 in the Hadoop Jackson-core 2.12.7 component, but introduced CVE-2026-68497 (Jackson-databind 2.18.6) and CVE-2026-89407 (Jackson-core 2.18.6). Comparing advisory, package and bundled-artifact identities found 29 unchanged, one resolved and two new findings. Streaming rose from 30 to 31 high, zero critical. For the release branch we retained 3.4.3 rather than accepting a net security regression. No individual bundles were manipulated. Both candidate and retained versions are documented with actual test evidence; the final repeat explicitly tests TaskManager checkpoint restoration with retained history.

| Image | Merged baseline high / critical | Hadoop 3.5 candidate high / critical | Retained target |
| --- | ---: | ---: | --- |
| API | 54 / 0 | 54 / 0 | Pinned Trixie |
| Frontend | 0 / 0 | 0 / 0 | Unchanged |
| Streaming | 30 / 0 | 31 / 0 | Hadoop 3.4.3 |
| Inference | 54 / 0 | 54 / 0 | Pinned Trixie |

The same run scanned the official Python Debian base variants before application installation. Trixie had 56 high and zero critical, with two fixable packaging findings; Bookworm had 90 high and two critical, with two fixable findings. The API/inference build removes obsolete packaging installer code and measured 54 high, zero critical. Retain the current Trixie digest. Changing to Bookworm would worsen the measured baseline. See `python-base-variant-reports` and `other-container-vulnerability-reports` on the linked run. The 30 remaining fixable Java high findings require upstream compatible release updates; the release gate remains blocked.

[Retained runtime run 53161101168](https://github.com/arjunselvakumar93/Hidden/actions/runs/53161101168), commit `1cc1834`, reproduced the original 30 high/zero critical streaming count. API and inference each reported 54 high/zero critical and frontend zero. The base comparisons again reported Trixie 56 high/zero critical and Bookworm 90 high/two critical. Compose and both demonstration profiles passed; the explicit TaskManager restart restored all three streaming jobs and retained historical rows. The findings and approval-controlled release gate remain visible.
