#!/bin/sh
set -eu
cd "$(dirname "$0")"
sh compose.sh up -d --wait
sh compose.sh exec -T kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:29092 --create --if-not-exists \
  --topic orders --partitions 1 --replication-factor 1
echo 'Kafka UI at http://localhost:8080'
