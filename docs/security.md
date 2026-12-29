# Security and privacy review

## Actual image scan comparison

| API container scan | Debian high findings | Python high findings | Critical findings |
| --- | ---: | ---: | ---: |
| Initial run 52521398712 | 53 | 6 | 0 |
| Patched Python run 52525513837 | 53 | 1 | 0 |
| Post-remediation run 52581683375 | 53 | 0 | 0 |

The counts are package findings, not counts of unique CVE identifiers. The initial Python results identified pydicom, Starlette, wheel and packaging code. FastAPI 0.170.2, Starlette 1.11.2, pydicom 3.0.2 and updated packaging tools were tested. The last Python finding was the obsolete setuptools vendored by pip; removing the unused package installer from the final runtime layer eliminated that finding. The scan is still enabled and publishes an advisory JSON artifact. The latest report shows 52 Debian findings as affected and one as fix deferred, with no fixed package versions listed. Container base digests are pinned; monitor vendor security updates and rebuild/re-scan when fixes become available.

The remaining high findings are unresolved production-release risks. The API and inference workers are non-root, their Kubernetes containers disallow privilege escalation and drop Linux capabilities, and storage/broker data interfaces are private. These measures reduce exposure but do not establish that the remaining advisories are harmless. The full image set must be reviewed before publishing. See [the post-remediation run and report artifact](https://github.com/arjunselvakumar93/Hidden/actions/runs/52581683375).

## Data handling

- The original TCIA files and separately prepared DICOM copies stay local. The ingestion gate requires provider privacy markers, a pseudonymized or removed patient ID, no private tags, and no identifying names or listed demographic/institutional identifiers. Pair those checks with a review of burned-in annotation and dataset provenance.
- DICOM payloads live in authenticated Orthanc and a private content-addressed S3 archive. Kafka records include correlation IDs and metadata references. No raw image bytes are transmitted in Kafka.
- Public CI uses generated, nonmedical DICOM fixtures only. Local caches, datasets, model weights, secrets, `.tools` and dashboard artifacts are excluded by Git and Docker ignore rules. The secret-scan job checks tracked paths and common credential signatures. Development passwords in Compose are local-only examples; Kubernetes credentials are provisioned as Secrets.
- Research scores are experimentally generated model predictions. The project is not clinically validated. Keep real-study screenshots local and use synthetic CI screenshots for public documentation.

## Infrastructure and release boundaries

The laptop profile binds development service ports to loopback. The Kubernetes deployment uses private ClusterIP Services and optional namespace ingress policies; the default kind CNI does not establish network-policy enforcement. The Flink operator validation webhook is disabled for isolated CI only; shared deployments require the supported cert-manager-backed webhook, TLS, a suitable CNI and proper access policy. Kubernetes monitoring uses dedicated service accounts with scoped read permissions and isolated node metrics proxy access. Further production security and multi-node availability work remains open.

The GitHub release environment is restricted to `main` and requires the repository owner to approve manual publishing. The workflow records versioned image digests, rejects existing version tags when detected by the registry, and scans fixable high/critical vulnerabilities before pushing. No release has been dispatched. The feature branch and draft PR remain unmerged.
