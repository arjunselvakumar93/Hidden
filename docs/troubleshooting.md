# Local runtime troubleshooting

The laptop has firmware virtualization enabled, but the Windows hypervisor is absent and WSL is not functional. Docker Desktop's Linux daemon pipe is missing. In an administrator terminal, follow the official [WSL installation](https://learn.microsoft.com/windows/wsl/install) and [Docker Desktop Windows installation](https://docs.docker.com/desktop/setup/install/windows-install/) instructions. Reboot when required, enable the WSL2 backend and confirm `wsl --status`, `wsl --list --verbose`, and `docker version` show a working Linux server. Use the existing backed-up Docker installation only for recovery via official tooling.

Run `docker compose config --quiet`, start the core services, then enable optional profiles independently. The 16 GiB laptop was already above 92% memory usage during the Kafka burst; stop unneeded development processes before launching additional JVM or model workers. Preserve Kafka, PostgreSQL, object storage and Orthanc data volumes; avoid volume removal during troubleshooting.

Native Fluss tablet initialization fails because RocksDB JNI imports Windows debug CRT libraries. Use the Linux Fluss profile. Native Flink task managers previously ran out of metaspace; Compose now reserves a larger metaspace and four slots. Revalidate checkpoints and consumer lag after any restart. A reachable Flink job manager with zero task managers is degraded.


## Administrator recovery commands

From an elevated PowerShell, enable WSL without downloading an unnecessary development distribution:

```powershell
wsl --install --no-distribution
```

Restart Windows if requested. If Windows reports unavailable optional features, from the elevated terminal enable only the required features, then restart:

```powershell
dism.exe /online /enable-feature /featurename:Microsoft-Windows-Subsystem-Linux /all /norestart
dism.exe /online /enable-feature /featurename:VirtualMachinePlatform /all /norestart
```

After the restart:

```powershell
wsl --update
wsl --set-default-version 2
wsl --status
wsl --list --verbose
```

Run the official Docker Desktop Windows installer repair/update, enable the WSL 2 engine, and check `docker context ls`, `docker context use desktop-linux` (when that context exists), and `docker version`. The Server section must report Linux. Do not reset Docker Desktop storage or remove existing volumes. See the [official WSL](https://learn.microsoft.com/windows/wsl/install) and [Docker WSL 2](https://docs.docker.com/desktop/features/wsl/) instructions.

## Phase 4 host check

The read-only January 1 host diagnosis found WSL answering its legacy usage interface rather than returning a functional distribution status, Docker was unavailable on PATH, and free physical memory was about 0.76 GiB. Continue using the Linux GitHub Actions runner for heavyweight experiments. The administrator instructions above remain the manual repair path. No WSL reset, volume deletion or system-security change was performed.

The host reported `HypervisorPresent=False`, and the standard Docker Desktop CLI path `C:\Program Files\Docker\Docker\resources\bin\docker.exe` was absent. The optional-feature queries require administrator elevation. In an elevated PowerShell, inspect them before using the repair instructions above:

```powershell
Get-WindowsOptionalFeature -Online -FeatureName Microsoft-Windows-Subsystem-Linux
Get-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform
```

After the required administrator repair and reboot, verify the Linux Docker server with `docker version` and `docker compose version` before starting even the lightweight profile.
