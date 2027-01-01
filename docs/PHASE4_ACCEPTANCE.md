# Hidden v1.0 Research Edition — acceptance report

## Repository and scope

PR #2 was manually merged into main at `1f8c053d936a4160678d623dab97b255dd732241`. Local main was updated by fast-forward, the prior feature branch preserved, and `feature/v1-research-release` created. [Main verification 53124366446](https://github.com/arjunselvakumar93/Hidden/actions/runs/53124366446) passed all six checks. [Draft PR #3](https://github.com/arjunselvakumar93/Hidden/pull/3) contains the Phase 4 changes. All public evidence uses generated fixtures, and the 19 approved real images and cached weights remain local.

## Observed engineering evidence

| Area | Result |
| --- | --- |
| Python | 29 unit/regression passed, 3 separate live tests passed (32 executed) |
| Frontend | Production build; six browser-tested views, themes, mobile layout and actual Fluss point query |
| Light demonstration | Three synthetic studies, three verified archive objects, three actual CPU inference completions, PostgreSQL recovery |
| Full demonstration | Three synthetic studies and real CPU inference, Fluss terminal state, Iceberg history, React, monitoring, retained archive and projection after restart |
| Full Compose integration | 33 synthetic studies, zero failures, history and time travel, CDC, DLQ, late-event and watermark barrier |
| Flink checkpoint restoration | Three streaming jobs restored after TaskManager restart in 5 s; nine unique historical rows and API results retained before the subsequent benchmark |
| Full Kubernetes | Main, Hadoop candidate and retained-runtime runs passed, nine studies, six archived objects, 36 lifecycle events, eight live Grafana dashboards and six UI views |
| Security | Secret scanning, all four Trivy application scans, independent Trixie/Bookworm base comparison; release gate preserved |

Evidence: [candidate run 53125024098](https://github.com/arjunselvakumar93/Hidden/actions/runs/53125024098) and [retained runtime run 53161101168](https://github.com/arjunselvakumar93/Hidden/actions/runs/53161101168), commit `1cc1834`. All seven jobs passed in both. The latter Compose and demonstration jobs included three live integration tests and all three checkpoint restore assertions. Actual logs report `restored: 1` for the pipeline, Fluss and Iceberg jobs. The period between TaskManager restart and all three restored jobs running was five seconds. The subsequent benchmark completed 33 synthetic studies and the event-time audit returned 3 tumbling events, 3/3 sliding counts and late-event exclusion true. Kind verified all eight Grafana dashboards and six browser views with the selected-study Fluss response.

## Security outcome

| Image | Merged baseline HIGH / CRITICAL | Hadoop 3.5 candidate | Retained release branch |
| --- | ---: | ---: | ---: |
| API | 54 / 0 | 54 / 0 | 54 / 0 |
| Frontend | 0 / 0 | 0 / 0 | 0 / 0 |
| Streaming | 30 / 0 | 31 / 0 | 30 / 0 |
| Inference | 54 / 0 | 54 / 0 | 54 / 0 |

Hadoop 3.5.0 passed the runtime candidate tests and removed one Jackson advisory but introduced two new ones. The branch retains Hadoop 3.4.3 because that artifact produces the lower aggregate high finding count. The latest compatible CDC and Iceberg versions were confirmed from Maven metadata. The independent Python base-image scan measured Trixie 56 high/0 critical and Bookworm 90 high/2 critical. The Python application packaging hardening leaves 54 high/0 critical per application image, without available Debian fixes in the report. Thirty fixable Java high findings remain bundled upstream; see [detailed security review](security.md) and [advisory inventory](security-findings.md). The release gate is still blocked.

## Performance and recovery

The earlier real model benchmark processed 19 approved images with p95 216.75 ms and 5.753 images/s forward-pass throughput. Post-merge main measured 4.835 vs 3.729 images/s (0.771x); Hadoop candidate 3.936 vs 2.932 (0.745x); retained runtime 2.779 vs 4.535 (1.632x). All equal 12-image batches completed. Earlier repeats include 1.616x, 0.719x, 0.806x, 0.785x, 1.060x and 1.367x. These measurements reflect small batches on shared runners. Main kind storage/worker/API replacement took 22/6/11 seconds; the candidate kind run took 20/6/12 seconds. The retained runtime repeated kind recovery in 49/7/12 seconds.

## Reproduction and portfolio materials

- [Run profiles and exact commands](run-profiles.md), including PowerShell and Linux commands, dashboard URLs and kind workflow dispatch.
- [Five-minute demo](demo.md), [genuine synthetic screenshots](screenshots/README.md).
- [Technical interview guide](learning/interview-guide.md), [nontechnical guide](learning/nontechnical-guide.md), [CV and LinkedIn drafts](portfolio.md).
- [Architecture](../ARCHITECTURE.md), [benchmarks](benchmarks.md), [validation](VALIDATION.md), [draft v1.0.0 notes](release-v1.0.0.md).

## Readiness

Research and engineering demonstration milestones are verified. The Windows host needs administrator WSL2/Docker repair; no heavyweight local stack was started. Remaining fixable shaded dependency findings block release publishing, meaning a release-ready merge requires security assessment and upstream updates. The PR remains draft and no production image, tag or release was published. Clinical accuracy, multi-node HA and sustained-capacity claims remain outside the scope of the evidence.
