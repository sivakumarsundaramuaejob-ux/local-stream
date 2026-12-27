"""Bridge the café JSON stream to the local orders topic."""
import argparse
import sys
from kafka import KafkaConsumer, KafkaProducer
from consumer import consume

BROKER = "127.0.0.1:9092"
TOPIC = "orders"


def publish():
    producer = KafkaProducer(bootstrap_servers=BROKER, acks="all")
    try:
        for line in sys.stdin.buffer:
            result = producer.send(TOPIC, line.rstrip()).get(timeout=15)
            print(f"Published {result.topic} at offset {result.offset}", flush=True)
    finally:
        producer.close()


def read(replay):
    client = KafkaConsumer(
        TOPIC, bootstrap_servers=BROKER, auto_offset_reset="earliest",
        group_id=None if replay else "cafe-sales", enable_auto_commit=False,
        consumer_timeout_ms=5000 if replay else float("inf"),
    )

    def lines():
        for message in client:
            yield message.value
            if not replay:
                client.commit()

    try:
        consume(lines())
    finally:
        client.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["publish", "consume", "replay"])
    args = parser.parse_args()
    try:
        if args.mode == "publish":
            publish()
        else:
            read(args.mode == "replay")
    except KeyboardInterrupt:
        pass
