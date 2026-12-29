$ErrorActionPreference = 'Stop'
$topics = @('study.received','study.validated','study.rejected','inference.requested','inference.completed','inference.failed','study.status.changed','pipeline.alerts','pipeline.metrics','pipeline.metrics.sliding','pipeline.fluss.audit','study.policy.enriched','pipeline.dead-letter')
foreach ($topic in $topics) {
  if ($topic -eq "study.policy.enriched") {
    docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 --create --if-not-exists --topic $topic --partitions 3 --replication-factor 1 --config cleanup.policy=compact
  } else {
    docker compose exec -T kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server kafka:29092 --create --if-not-exists --topic $topic --partitions 3 --replication-factor 1
  }
  if ($LASTEXITCODE -ne 0) { throw "Topic creation failed: $topic" }
}
docker compose cp streaming/pipeline.sql jobmanager:/tmp/hidden-pipeline.sql
if ($LASTEXITCODE -ne 0) { throw 'Flink SQL copy failed' }
docker compose exec -T jobmanager /opt/flink/bin/sql-client.sh -Dexecution.target=remote -Drest.address=jobmanager -f /tmp/hidden-pipeline.sql
if ($LASTEXITCODE -ne 0) { throw 'Flink SQL submission failed' }
