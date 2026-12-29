# Docker execution profiles

After repairing Docker Desktop, verify `docker version` shows a Linux server, then run `docker compose config --quiet` and `docker compose up -d --build --wait kafka postgres orthanc jobmanager taskmanager api materializer`. Run `python -m scripts.create_topics`, submit `streaming/pipeline.sql` using the Flink SQL client, then ingest a synthetic fixture directory.

Enable optional profiles independently: `docker compose --profile web up -d --build frontend`, `docker compose --profile archive up -d object-store`, `docker compose --profile inference up -d --build inference`, `docker compose --profile monitoring up -d`, and `docker compose --profile lakehouse up -d zookeeper coordinator-server tablet-server`. The 16 GiB laptop should avoid running every profile at once. Ports are bound to loopback. `docker compose --profile lakehouse down` preserves named volumes.

The archive profile uses local-only example credentials and a private development endpoint. Set the SDK credential environment and archive endpoint/bucket before replaying approved files. Store real credentials outside source control. The Linux runner verified the core services, three synthetic DICOM events and Flink requests; see `VALIDATION.md` for current status.
