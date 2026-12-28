$ErrorActionPreference = 'Stop'
$topics = @('study.received','study.validated','study.rejected','inference.requested','inference.completed','inference.failed','study.status.changed','pipeline.alerts')
foreach ($topic in $topics) {
  docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 --create --if-not-exists --topic $topic --partitions 3 --replication-factor 1
  if ($LASTEXITCODE -ne 0) { throw "Topic creation failed: $topic" }
}
Get-Content -Raw streaming/pipeline.sql | docker compose exec -T jobmanager /opt/flink/bin/sql-client.sh -Dexecution.target=remote -Drest.address=jobmanager
if ($LASTEXITCODE -ne 0) { throw 'Flink SQL submission failed' }
