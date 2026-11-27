import json
import sys
from pathlib import Path

from kafka import KafkaProducer

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from config.kafka_config import (
    BOOTSTRAP_SERVERS,
    ORDER_METRICS_TOPIC,
)

OUTPUT_DIR = BASE_DIR / "output"
INPUT_FILE = OUTPUT_DIR / "order_metrics.jsonl"
TOPIC = ORDER_METRICS_TOPIC


def main():
    if not INPUT_FILE.is_file():
        raise FileNotFoundError(
            f"Processed file not found: {INPUT_FILE}"
        )

    records = []

    with INPUT_FILE.open("r", encoding="utf-8") as source:
        for line_number, line in enumerate(source, start=1):
            record = line.strip()

            if not record:
                continue

            try:
                json.loads(record)
            except json.JSONDecodeError as exc:
                raise ValueError(
                    f"Invalid JSON on line {line_number}: {exc}"
                ) from exc

            records.append(record)

    if not records:
        raise ValueError(
            f"No records to publish in {INPUT_FILE}"
        )

    producer = KafkaProducer(
        bootstrap_servers=BOOTSTRAP_SERVERS,
        acks="all",
        retries=10,
        max_in_flight_requests_per_connection=5,
        key_serializer=None,
        value_serializer=None,
    )

    sent = 0

    try:
        for record in records:
            metadata = producer.send(
                TOPIC,
                value=record.encode("utf-8"),
                key=None,
            ).get(timeout=60)

            sent += 1

            print(
                f"Published {sent}/{len(records)}: "
                f"partition={metadata.partition}, "
                f"offset={metadata.offset}"
            )

        producer.flush(timeout=60)

        print(
            f"Producer 2 completed. Published {sent} records."
        )
        print(f"Topic: {TOPIC}")
        print(f"Input file: {INPUT_FILE}")

    finally:
        producer.close(timeout=60)


if __name__ == "__main__":
    main()
