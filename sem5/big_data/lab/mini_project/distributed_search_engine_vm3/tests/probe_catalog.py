from config.spark_config import ICEBERG_TABLE
from utils.spark_session import get_spark

spark = get_spark("probe_catalog")
spark.sql("SHOW NAMESPACES IN iceberg_catalog").show(truncate=False)
try:
    spark.sql("SHOW TABLES IN iceberg_catalog.search").show(truncate=False)
except Exception as e:
    print("SHOW TABLES failed:", str(e)[:300])
try:
    print("rows:", spark.table(ICEBERG_TABLE).count())
    spark.sql(f"SELECT * FROM {ICEBERG_TABLE}.history").show(truncate=False)
except Exception as e:
    print("table not readable:", str(e)[:300])
spark.stop()
