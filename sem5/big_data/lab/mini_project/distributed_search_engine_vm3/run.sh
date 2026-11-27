#!/usr/bin/env bash
# usage: bash run.sh jobs/build_index.py --phase phase0
ICEBERG_JAR=/opt/iceberg/iceberg-spark-runtime-3.3_2.12-1.8.1.jar
cd "$(dirname "$0")" || exit 1
PYTHONPATH=. exec /opt/spark/bin/spark-submit --driver-memory 2g \
  --jars "$ICEBERG_JAR" --driver-class-path "$ICEBERG_JAR" "$@"
