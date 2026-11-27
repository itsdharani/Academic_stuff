import argparse

from config.spark_config import PHASE_EXPORTS, ICEBERG_TABLE
from utils import meta
from utils.spark_session import get_spark


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=list(PHASE_EXPORTS))
    ap.add_argument("--snapshot-id", default=None)
    a = ap.parse_args()

    spark = get_spark(f"pin_{a.phase}")
    if a.snapshot_id:
        sid = int(a.snapshot_id)
        q = f"SELECT 1 FROM {ICEBERG_TABLE}.snapshots WHERE snapshot_id = {sid}"
        if spark.sql(q).first() is None:
            raise SystemExit(f"snapshot {sid} not found in {ICEBERG_TABLE}")
    else:
        row = spark.sql(
                f"SELECT snapshot_id FROM {ICEBERG_TABLE}.snapshots "
                 "ORDER BY committed_at DESC LIMIT 1"
                 ).first()
        if row is None:
            raise SystemExit("table has no snapshots yet")
        sid = row[0]
    meta.update(a.phase, snapshot_id=sid, table=ICEBERG_TABLE)
    print(f"{a.phase} pinned to snapshot {sid}")
    spark.stop()


if __name__ == "__main__":
    main()
