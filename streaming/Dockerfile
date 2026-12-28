FROM flink:1.20.1-scala_2.12-java17
USER root
ADD https://repo.maven.apache.org/maven2/org/apache/flink/flink-sql-connector-kafka/3.3.0-1.20/flink-sql-connector-kafka-3.3.0-1.20.jar /opt/flink/lib/
ADD https://repo.maven.apache.org/maven2/org/apache/flink/flink-sql-connector-postgres-cdc/3.4.0/flink-sql-connector-postgres-cdc-3.4.0.jar /opt/flink/lib/
ADD https://repo.maven.apache.org/maven2/org/apache/fluss/fluss-flink-1.20/0.8.0-incubating/fluss-flink-1.20-0.8.0-incubating.jar /opt/flink/lib/
RUN chmod 644 /opt/flink/lib/*.jar
RUN mkdir -p /opt/flink/checkpoints && chown flink:flink /opt/flink/checkpoints
USER flink
