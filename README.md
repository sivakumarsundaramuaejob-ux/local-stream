# Local café stream

## Quick start without Docker

Use Python 3.9 or newer. Open a terminal in the repository root and run the following command.
The demo uses only the Python standard library and sends no data to BigQuery.

```sh
python3 producer.py | python3 consumer.py
```

The producer sends one simulated café order per second. The pipe carries newline-delimited JSON. The consumer prints each order and adds its price to the running total. Prices are stored as integer fils (100 fils per AED). Press Ctrl+C to stop.

## Record and replay five orders

```sh
python3 producer.py --count 5 --interval 0.5 | tee orders.jsonl | python3 consumer.py
python3 consumer.py < orders.jsonl
```

Replay should give the same total. Each run starts at zero. The pipe has no broker, persistence or automatic retries. Only the optional recording saves events, replacing any previous orders.jsonl in this directory.

## Optional Kafka mode

The Python pipe and file replay have been tested locally. The Kafka client
has been tested with mocks only. The broker and UI still need a live test.
This mode requires Docker Compose and free local ports 9092 and 8080.

Start Docker Desktop and finish its first-run setup. From the repository root, prepare Python once if the virtual environment is missing.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

Start the single KRaft broker, read-only UI and one-partition orders topic. The first run downloads container images.

```sh
sh start.sh
.venv/bin/python stream.py consume
```

In a second terminal in the same folder, send five orders. Omit --count 5 for continuous publishing.

```sh
python3 producer.py --count 5 | .venv/bin/python stream.py publish
```

Open [Kafka UI](http://localhost:8080) and select Topics → orders → Messages. Each producer run starts IDs at 1. Kafka offsets distinguish successive records.

The cafe-sales group resumes at its committed offset. Totals cover only the current process. Press Ctrl+C to stop consuming. Replay reads all retained orders independently and exits after five idle seconds.

```sh
.venv/bin/python stream.py replay
sh compose.sh down
```

Stopping the stack preserves the Kafka volume. This demo uses local plaintext listeners and one replica. Use simulated data only.
