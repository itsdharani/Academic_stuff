import argparse
import datetime
import json

from config.spark_config import PHASE_EXPORTS, K1, B, DAMPING
from utils import meta
from utils.errors import fail
from utils.hdfs import delete, write_text
from utils.paths import export_path
from utils.spark_session import get_spark
from utils.validate import validate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=list(PHASE_EXPORTS))
    a = ap.parse_args()

    info = meta.load(a.phase)
    if info.get("pagerank_iterations", 0) < 10:
        fail("pagerank has not been run with at least 10 iterations")
    spark = get_spark(f"export_{a.phase}")
    ready = export_path(a.phase, "_READY")
    delete(spark, ready)

    stats = validate(spark, a.phase)  # exits with an error if anything is wrong
    manifest = {
        "phase": a.phase,
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "iceberg_table": info["table"],
        "snapshot_id": info["snapshot_id"],
        "counts": stats,
        "params": {"k1": K1, "b": B, "damping": DAMPING,
                   "pagerank_iterations": info["pagerank_iterations"]},
    }
    write_text(spark, export_path(a.phase, "manifest.json"), json.dumps(manifest, indent=2))
    write_text(spark, ready, "ok\n")  # written last, only after everything passed
    print(json.dumps(manifest, indent=2))
    spark.stop()


if __name__ == "__main__":
    main()
