import argparse

from confluent_kafka.admin import AdminClient, NewTopic
from services.events import TOPICS
from services.kafka_io import DEAD_LETTER_TOPIC


def create_topics(bootstrap):
    admin = AdminClient({"bootstrap.servers": bootstrap})
    names = [
        *TOPICS,
        "pipeline.metrics",
        "pipeline.metrics.sliding",
        "pipeline.fluss.audit",
        "study.policy.enriched",
        DEAD_LETTER_TOPIC,
    ]
    metadata = admin.list_topics(timeout=10)
    requests = [
        NewTopic(
            name,
            num_partitions=3,
            replication_factor=1,
            config={"cleanup.policy": "compact"}
            if name == "study.policy.enriched"
            else {"retention.ms": "604800000"},
        )
        for name in names
        if name not in metadata.topics
    ]
    for name, result in admin.create_topics(requests).items():
        result.result(20)
        print(f"Created {name}")
    metadata = admin.list_topics(timeout=10)
    for name in names:
        if name not in metadata.topics or metadata.topics[name].error:
            raise RuntimeError(f"Topic unavailable: {name}")
        print(f"{name}: {len(metadata.topics[name].partitions)} partitions")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--bootstrap", default="localhost:9092")
    create_topics(parser.parse_args().bootstrap)
