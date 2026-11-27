from pyspark.sql import SparkSession

from config.spark_config import (
    SPARK_MASTER, WAREHOUSE, ICEBERG_CATALOG, ICEBERG_CATALOG_TYPE,
    DRIVER_HOST, DRIVER_PORT, BLOCK_MANAGER_PORT,
)


def get_spark(app_name):
    cat = f"spark.sql.catalog.{ICEBERG_CATALOG}"
    spark = (
        SparkSession.builder.appName(app_name)
        .master(SPARK_MASTER)
        .config("spark.driver.host", DRIVER_HOST)
        .config("spark.driver.bindAddress", "0.0.0.0")
        .config("spark.driver.port", DRIVER_PORT)
        .config("spark.driver.blockManager.port", BLOCK_MANAGER_PORT)
        .config("spark.sql.extensions",
                "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions")
        .config(cat, "org.apache.iceberg.spark.SparkCatalog")
        .config(f"{cat}.type", ICEBERG_CATALOG_TYPE)
        .config(f"{cat}.warehouse", WAREHOUSE)
        .getOrCreate()
    )
    spark.sparkContext.setLogLevel("WARN")
    return spark
