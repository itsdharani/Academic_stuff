import sys

from config.spark_config import EXPORT_BASE
from utils.spark_session import get_spark

spark = get_spark("q")
for v in ("v0", "v1"):
    for name in ("documents", "postings", "pagerank"):
        try:
            spark.read.parquet(f"{EXPORT_BASE}/{v}/{name}").createOrReplaceTempView(f"{v}_{name}")
        except Exception:
            pass
spark.sql(sys.argv[1]).show(20, truncate=False)
spark.stop()
