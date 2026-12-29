# Docker execution profiles

After repairing Docker Desktop, verify `docker version` shows a Linux server, then run `docker compose config --quiet` and `docker compose up -d --build --wait kafka postgres orthanc jobmanager taskmanager api materializer`. Run `python -m scripts.create_topics`, submit `streaming/pipeline.sql` using the Flink SQL client, then ingest a synthetic fixture directory.

Enable optional profiles independently: `docker compose --profile web up -d --build frontend`, `docker compose --profile archive up -d object-store`, `docker compose --profile inference up -d --build inference`, `docker compose --profile monitoring up -d`, and `docker compose --profile lakehouse up -d zookeeper coordinator-server tablet-server`. The 16 GiB laptop should avoid running every profile at once. Ports are bound to loopback. `docker compose --profile lakehouse down` preserves named volumes.

The archive profile uses local-only example credentials and a private development endpoint. Set the SDK credential environment and archive endpoint/bucket before replaying approved files. Store real credentials outside source control. The Linux runner verified the core services, three synthetic DICOM events and Flink requests; see `VALIDATION.md` for current status.

## Reproduce the full synthetic journey on a resourced Linux Docker engine

Run this once in a fresh isolated development stack, with the Python virtual environment prepared as in the README. The values below are the local-only test profile credentials. Use the normal credential provider chain or managed Secrets for any other environment.

```powershell
$env:AWS_ACCESS_KEY_ID = 'hidden-dev'
$env:AWS_SECRET_ACCESS_KEY = 'hidden-local-test'
$env:IMAGE_ARCHIVE_ENDPOINT = 'http://127.0.0.1:8333'
$env:IMAGE_ARCHIVE_BUCKET = 'hidden-imaging'
$env:KAFKA_BOOTSTRAP = 'localhost:9092'
$env:ICEBERG_S3_ENDPOINT = 'http://object-store:8333'
$env:FLUSS_SQL_GATEWAY_URL = 'http://sql-gateway:8083'
$env:FLUSS_BOOTSTRAP = 'coordinator-server:9123'
docker compose up -d --build --wait kafka postgres orthanc jobmanager taskmanager api materializer
docker compose --profile archive up -d object-store
docker compose --profile lakehouse build sql-gateway
docker compose --profile lakehouse up -d zookeeper coordinator-server tablet-server
docker compose --profile lakehouse up -d --no-deps --no-recreate sql-gateway
.venv/Scripts/python -m scripts.create_topics
./scripts/start-streaming.ps1
```

Wait for the S3 service, then create the two private development buckets if they are absent:

```powershell
.venv/Scripts/python -c "from services.archive import ImageArchive; a=ImageArchive.from_environment(); existing={b['Name'] for b in a.client.list_buckets()['Buckets']}; [a.client.create_bucket(Bucket=b) for b in ('hidden-imaging','hidden-history') if b not in existing]"
New-Item -ItemType Directory -Force models | Out-Null
docker compose --profile inference up -d --build inference
.venv/Scripts/python -m scripts.synthetic_dicom data/synthetic-full --count 3
.venv/Scripts/python -m services.replay data/synthetic-full --rate 5
.venv/Scripts/python -m scripts.verify_archive
```

On Linux a host bind mount for `models` must permit the worker's UID 10001 to write. Avoid changing unrelated permissions. Submit the real continuous lakehouse jobs:

```powershell
docker compose cp lakehouse/current-state.sql jobmanager:/tmp/fluss.sql
docker compose exec -T jobmanager /opt/flink/bin/sql-client.sh -Dexecution.target=remote -Drest.address=jobmanager -f /tmp/fluss.sql
docker compose cp lakehouse/iceberg-compose.sql jobmanager:/tmp/iceberg.sql
docker compose exec -T jobmanager /opt/flink/bin/sql-client.sh -Dexecution.target=remote -Drest.address=jobmanager -f /tmp/iceberg.sql
docker compose cp lakehouse/iceberg-verify-compose.sql jobmanager:/tmp/iceberg-query.sql
docker compose exec -T jobmanager /opt/flink/bin/sql-client.sh -Dexecution.target=remote -Drest.address=jobmanager -f /tmp/iceberg-query.sql
```

The batch query should eventually return the same historical result and unique-correlation counts after a successful checkpoint. Use the API overview and historical metadata endpoint for actual counts, and the UUID from `/api/studies` to query `/api/live-state/{correlation_id}`. For the independent Fluss append-only streaming read, submit `lakehouse/fluss-log-read.sql` using the same client. The four-slot development profile can run the three streaming jobs plus a query; stop the diagnostic streaming reader before a point query when every slot is occupied. Follow the workflow assertions for controlled recovery and audit queries.

```powershell
docker compose --profile web up -d --build frontend
docker compose --profile monitoring up -d --build metrics-exporter prometheus grafana
```

Open http://127.0.0.1:8080, Prometheus http://127.0.0.1:9090 and Grafana http://127.0.0.1:3000. Use only synthetic fixtures or approved locally prepared DICOM copies. Do not delete named volumes during recovery. If the laptop does not have enough resources, use the public-repository synthetic-only Linux CI verification instead.
