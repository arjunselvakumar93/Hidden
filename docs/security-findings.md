# Remaining container advisories

Sanitized package findings from Trivy image reports in [run 53119293537](https://github.com/arjunselvakumar93/Hidden/actions/runs/53119293537), commit `9224012`. The reports contain zero critical findings. The API and inference Debian package findings are identical and shown once. Frontend has zero high or critical findings. This list preserves the scanner-reported installed and fixed versions; it does not assert exploitability or successful remediation.

## Streaming image ? 30 high findings

| Advisory | Package | Installed | Fixed versions listed | Bundled artifact |
| --- | --- | --- | --- | --- |
| CVE-2020-36518 | com.fasterxml.jackson.core:jackson-databind | 2.13.2 | 2.13.2.1, 2.12.6.1 | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2022-42003 | com.fasterxml.jackson.core:jackson-databind | 2.13.2 | 2.12.7.1, 2.13.4.2 | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2022-42004 | com.fasterxml.jackson.core:jackson-databind | 2.13.2 | 2.12.7.1, 2.13.4 | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2024-7254 | com.google.protobuf:protobuf-java | 3.19.6 | 3.25.5, 4.27.5, 4.28.2 | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2025-52999 | com.fasterxml.jackson.core:jackson-core | 2.12.7 | 2.15.0 | hadoop-client-runtime-3.4.3.jar |
| CVE-2025-52999 | com.fasterxml.jackson.core:jackson-core | 2.13.2 | 2.15.0 | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2026-102554 | com.google.guava:guava | 30.1.1-jre | 33.7.2-android | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2026-102554 | com.google.guava:guava | 33.4.8-jre | 33.7.2-android | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-102554 | com.google.guava:guava | 33.7.1-jre | 33.7.2-android | iceberg-flink-runtime-1.20-1.12.0.jar |
| CVE-2026-2332 | org.eclipse.jetty:jetty-http | 9.4.57.v20241219 | 12.1.7, 12.0.33, 11.0.29, 10.0.28, 9.4.60 | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-54512 | com.fasterxml.jackson.core:jackson-databind | 2.12.7.1 | 2.18.8, 3.1.4, 2.21.4 | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-54512 | com.fasterxml.jackson.core:jackson-databind | 2.13.2 | 2.18.8, 3.1.4, 2.21.4 | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2026-54513 | com.fasterxml.jackson.core:jackson-databind | 2.12.7.1 | 2.18.8, 2.21.4, 3.1.4 | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-54513 | com.fasterxml.jackson.core:jackson-databind | 2.13.2 | 2.18.8, 2.21.4, 3.1.4 | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2026-56740 | org.jline:jline-remote-telnet | 3.9.0 | 4.2.1, 4.0.16, 3.30.14 | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-56741 | org.jline:jline-remote-telnet | 3.9.0 | 4.2.1, 4.0.16, 3.30.14 | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-68494 | com.fasterxml.jackson.core:jackson-core | 2.12.7 | 2.18.8, 2.21.4 | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-68494 | com.fasterxml.jackson.core:jackson-core | 2.13.2 | 2.18.8, 2.21.4 | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2026-77422 | org.jline:jline-builtins | 3.9.0 | 4.3.1, 3.30.15 | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-77423 | org.jline:jline-builtins | 3.9.0 | 3.30.15, 4.3.1 | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-89407 | com.fasterxml.jackson.core:jackson-core | 2.22.2 | 2.18.11, 2.21.7, 2.22.3 | iceberg-flink-runtime-1.20-1.12.0.jar |
| CVE-2026-89425 | com.fasterxml.jackson.core:jackson-core | 2.12.7 | 2.21.7, 2.22.3, 2.18.11 | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-89425 | com.fasterxml.jackson.core:jackson-core | 2.13.2 | 2.21.7, 2.22.3, 2.18.11 | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2026-89425 | com.fasterxml.jackson.core:jackson-core | 2.22.2 | 2.21.7, 2.22.3, 2.18.11 | iceberg-flink-runtime-1.20-1.12.0.jar |
| CVE-2026-91776 | com.fasterxml.jackson.core:jackson-databind | 2.12.7.1 | 2.18.11, 2.21.7, 2.22.3 | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-91776 | com.fasterxml.jackson.core:jackson-databind | 2.13.2 | 2.18.11, 2.21.7, 2.22.3 | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2026-91776 | com.fasterxml.jackson.core:jackson-databind | 2.22.2 | 2.18.11, 2.21.7, 2.22.3 | iceberg-flink-runtime-1.20-1.12.0.jar |
| CVE-2026-91777 | com.fasterxml.jackson.core:jackson-databind | 2.12.7.1 | 2.21.7, 2.18.11, 2.22.3 | hadoop-client-runtime-3.4.3.jar |
| CVE-2026-91777 | com.fasterxml.jackson.core:jackson-databind | 2.13.2 | 2.21.7, 2.18.11, 2.22.3 | flink-sql-connector-postgres-cdc-3.7.0-1.20.jar |
| CVE-2026-91777 | com.fasterxml.jackson.core:jackson-databind | 2.22.2 | 2.21.7, 2.18.11, 2.22.3 | iceberg-flink-runtime-1.20-1.12.0.jar |

## API and inference images ? 54 high findings per image

| Advisory | Package | Installed | Scanner status | Fixed version |
| --- | --- | --- | --- | --- |
| CVE-2025-69720 | libncursesw6 | 6.5+20250216-2 | affected | None listed |
| CVE-2025-69720 | libtinfo6 | 6.5+20250216-2 | affected | None listed |
| CVE-2025-69720 | ncurses-base | 6.5+20250216-2 | affected | None listed |
| CVE-2025-69720 | ncurses-bin | 6.5+20250216-2 | affected | None listed |
| CVE-2026-119373 | libsqlite3-0 | 3.46.1-7+deb13u2 | affected | None listed |
| CVE-2026-119374 | libsqlite3-0 | 3.46.1-7+deb13u2 | affected | None listed |
| CVE-2026-119379 | libsqlite3-0 | 3.46.1-7+deb13u2 | affected | None listed |
| CVE-2026-119586 | libsqlite3-0 | 3.46.1-7+deb13u2 | affected | None listed |
| CVE-2026-146838 | libc-bin | 2.41-12+deb13u6 | affected | None listed |
| CVE-2026-146838 | libc6 | 2.41-12+deb13u6 | affected | None listed |
| CVE-2026-154739 | libsqlite3-0 | 3.46.1-7+deb13u2 | affected | None listed |
| CVE-2026-154740 | libsqlite3-0 | 3.46.1-7+deb13u2 | affected | None listed |
| CVE-2026-159452 | libsqlite3-0 | 3.46.1-7+deb13u2 | affected | None listed |
| CVE-2026-16742 | libsystemd0 | 257.13-1~deb13u1 | affected | None listed |
| CVE-2026-16742 | libudev1 | 257.13-1~deb13u1 | affected | None listed |
| CVE-2026-54369 | libacl1 | 2.3.2-2+b1 | affected | None listed |
| CVE-2026-76642 | bsdutils | 1:2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-76642 | libblkid1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-76642 | liblastlog2-2 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-76642 | libmount1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-76642 | libsmartcols1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-76642 | libuuid1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-76642 | login | 1:4.16.0-2+really2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-76642 | mount | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-76642 | util-linux | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78408 | bsdutils | 1:2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78408 | libblkid1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78408 | liblastlog2-2 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78408 | libmount1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78408 | libsmartcols1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78408 | libuuid1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78408 | login | 1:4.16.0-2+really2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78408 | mount | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78408 | util-linux | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78409 | bsdutils | 1:2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78409 | libblkid1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78409 | liblastlog2-2 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78409 | libmount1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78409 | libsmartcols1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78409 | libuuid1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78409 | login | 1:4.16.0-2+really2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78409 | mount | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78409 | util-linux | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78410 | bsdutils | 1:2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78410 | libblkid1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78410 | liblastlog2-2 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78410 | libmount1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78410 | libsmartcols1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78410 | libuuid1 | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78410 | login | 1:4.16.0-2+really2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78410 | mount | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-78410 | util-linux | 2.41.5-0+deb13u1 | affected | None listed |
| CVE-2026-91094 | dpkg | 1.22.22 | affected | None listed |
| CVE-2026-9538 | perl-base | 5.40.1-6+deb13u1 | fix_deferred | None listed |

See [security review](security.md) for the mitigation comparison, compatible upgrades and release gate.
