from config.spark_config import ICEBERG_TABLE
from utils import meta


def read_pages(spark, phase):
    """Read the Iceberg pages table at the snapshot pinned for this phase."""
    sid = str(meta.load(phase)["snapshot_id"])
    return spark.read.format("iceberg").option("snapshot-id", sid).load(ICEBERG_TABLE)
