import json
import os
import sys
import tempfile
import time
from pathlib import Path

from kafka import KafkaConsumer

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from config.kafka_config import (
    BOOTSTRAP_SERVERS,
    ORDERS_TOPIC,
    EXPECTED_ORDERS,
)

GROUP_ID = "food-orders-vm4-consumer1"

OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE = OUTPUT_DIR / "orders_landed.jsonl"

EXPECTED_MESSAGES = EXPECTED_ORDERS
IDLE_TIMEOUT_SECONDS = 120
POLL_TIMEOUT_MS = 3000


def main():
    consumer = KafkaConsumer(
        ORDERS_TOPIC,
        bootstrap_servers=BOOTSTRAP_SERVERS,
        group_id=GROUP_ID,
        auto_offset_reset="earliest",
        enable_auto_commit=False,
        value_deserializer=None,
    )

    messages = []
    last_message_time = time.monotonic()

    print(f"Topic: {ORDERS_TOPIC}")
    print(f"Consumer group: {GROUP_ID}")
    print(f"Expected messages: {EXPECTED_MESSAGES}")
    print(f"Output: {OUTPUT_FILE}")

    try:
        while len(messages) < EXPECTED_MESSAGES:
            records = consumer.poll(
                timeout_ms=POLL_TIMEOUT_MS,
                max_records=500,
            )

            for partition_records in records.values():
                for message in partition_records:
                    if message.value is None:
                        raise ValueError(
                            "Received a null Kafka message"
                        )

                    raw_value = message.value.decode("utf-8")

                    # Verify that each message contains valid JSON.
                    json.loads(raw_value)

                    messages.append(raw_value)
                    last_message_time = time.monotonic()

                    if len(messages) >= EXPECTED_MESSAGES:
                        break

                if len(messages) >= EXPECTED_MESSAGES:
                    break

            print(
                f"Received {len(messages)}/{EXPECTED_MESSAGES} messages",
                end="\r",
                flush=True,
            )

            if (
                len(messages) < EXPECTED_MESSAGES
                and time.monotonic() - last_message_time
                >= IDLE_TIMEOUT_SECONDS
            ):
                raise TimeoutError(
                    f"Received only {len(messages)} of "
                    f"{EXPECTED_MESSAGES} messages. "
                    "Existing output was preserved."
                )

        # Create the temporary file inside output/.
        fd, temp_name = tempfile.mkstemp(
            prefix="orders_landed_",
            suffix=".tmp",
            dir=str(OUTPUT_DIR),
        )

        try:
            with os.fdopen(fd, "w", encoding="utf-8") as output:
                for raw_value in messages:
                    output.write(raw_value + "\n")

            # Replace the output only after all messages are written.
            os.replace(temp_name, OUTPUT_FILE)

        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)

        # Commit offsets only after the output file has been saved.
        consumer.commit()

        print(
            f"\nConsumer 1 completed: {len(messages)} messages"
        )
        print(f"Output file: {OUTPUT_FILE}")

    finally:
        consumer.close()


if __name__ == "__main__":
    main()
