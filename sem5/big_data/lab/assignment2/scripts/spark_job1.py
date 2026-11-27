import os
import shutil
import sys
import tempfile
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    DoubleType,
)


BASE_DIR = Path(__file__).resolve().parent.parent

OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

INPUT_FILE = (
    Path(sys.argv[1]).expanduser().resolve()
    if len(sys.argv) > 1
    else OUTPUT_DIR / "orders_landed.jsonl"
)

OUTPUT_FILE = OUTPUT_DIR / "order_metrics.jsonl"

TIMESTAMP_FORMAT = "yyyy-MM-dd HH:mm:ss"

INPUT_SCHEMA = StructType([
    StructField("order_id", StringType(), True),
    StructField("customer_id", StringType(), True),
    StructField("restaurant_id", StringType(), True),
    StructField("delivery_partner_id", StringType(), True),
    StructField("city", StringType(), True),
    StructField("order_timestamp", StringType(), True),
    StructField("accepted_timestamp", StringType(), True),
    StructField("picked_up_timestamp", StringType(), True),
    StructField("expected_delivery_timestamp", StringType(), True),
    StructField("delivered_timestamp", StringType(), True),
    StructField("distance_km", DoubleType(), True),
    StructField("order_amount", DoubleType(), True),
    StructField("delivery_fee", DoubleType(), True),
    StructField("status", StringType(), True),
])

TIMESTAMP_COLUMNS = [
    "order_timestamp",
    "accepted_timestamp",
    "picked_up_timestamp",
    "expected_delivery_timestamp",
    "delivered_timestamp",
]

REQUIRED_TEXT_COLUMNS = [
    "order_id",
    "customer_id",
    "restaurant_id",
    "delivery_partner_id",
    "city",
    "status",
]


def main():
    if not INPUT_FILE.is_file():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}"
        )

    print(f"Input file: {INPUT_FILE}")
    print(f"Output file: {OUTPUT_FILE}")

    spark = (
        SparkSession.builder
        .appName("FoodOrderingSparkJob1")
        .master("local[2]")
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")
    spark.sparkContext._jsc.hadoopConfiguration().set(
        "fs.defaultFS", "file:///"
    )

    temp_output = None
    final_temp = None

    try:
        raw = spark.read.text(INPUT_FILE.as_uri())

        parsed = raw.select(
            F.from_json(
                F.col("value"), INPUT_SCHEMA
            ).alias("record")
        )

        df = parsed.select("record.*")

        for column in TIMESTAMP_COLUMNS:
            df = df.withColumn(
                f"_{column}",
                F.to_timestamp(
                    F.col(column), TIMESTAMP_FORMAT
                ),
            )

        valid = df

        # Remove records with missing required text fields.
        for column in REQUIRED_TEXT_COLUMNS:
            valid = valid.filter(
                F.col(column).isNotNull()
                & (F.length(F.trim(F.col(column))) > 0)
            )

        # Remove records with invalid timestamps.
        for column in TIMESTAMP_COLUMNS:
            valid = valid.filter(
                F.col(f"_{column}").isNotNull()
            )

        # Validate numeric fields and delivered status.
        valid = valid.filter(
            F.col("distance_km").isNotNull()
            & (~F.isnan("distance_km"))
            & (F.abs(F.col("distance_km")) != float("inf"))
            & (F.col("distance_km") > 0)
            & F.col("order_amount").isNotNull()
            & (~F.isnan("order_amount"))
            & (F.abs(F.col("order_amount")) != float("inf"))
            & (F.col("order_amount") > 0)
            & F.col("delivery_fee").isNotNull()
            & (~F.isnan("delivery_fee"))
            & (F.abs(F.col("delivery_fee")) != float("inf"))
            & (
                F.upper(F.trim(F.col("status")))
                == "DELIVERED"
            )
        )

        # Remove exact duplicate source records.
        valid = valid.dropDuplicates(
            INPUT_SCHEMA.fieldNames()
        )

        # Calculate preparation, delivery, and fulfillment times.
        valid = (
            valid
            .withColumn(
                "preparation_time_min",
                (
                    F.col("_picked_up_timestamp").cast("long")
                    - F.col("_accepted_timestamp").cast("long")
                ) / 60.0,
            )
            .withColumn(
                "delivery_time_min",
                (
                    F.col("_delivered_timestamp").cast("long")
                    - F.col("_picked_up_timestamp").cast("long")
                ) / 60.0,
            )
            .withColumn(
                "fulfillment_time_min",
                (
                    F.col("_delivered_timestamp").cast("long")
                    - F.col("_order_timestamp").cast("long")
                ) / 60.0,
            )
            .withColumn(
                "delay_min",
                F.greatest(
                    F.lit(0.0),
                    (
                        F.col("_delivered_timestamp").cast("long")
                        - F.col("_expected_delivery_timestamp").cast("long")
                    ) / 60.0,
                ),
            )
        )

        # Calculate delivery speed.
        valid = valid.withColumn(
            "delivery_speed_kmph",
            F.when(
                F.col("delivery_time_min") > 0,
                F.col("distance_km")
                / (F.col("delivery_time_min") / 60.0),
            ).otherwise(F.lit(None).cast("double")),
        )

        # Classify delivery status and delay severity.
        valid = (
            valid
            .withColumn(
                "delivery_status",
                F.when(
                    F.col("delay_min") == 0, "ON_TIME"
                ).otherwise("DELAYED"),
            )
            .withColumn(
                "delay_category",
                F.when(
                    F.col("delay_min") == 0, "ON_TIME"
                )
                .when(
                    F.col("delay_min") <= 15, "SLIGHT_DELAY"
                )
                .when(
                    F.col("delay_min") <= 30, "MODERATE_DELAY"
                )
                .otherwise("SEVERE_DELAY"),
            )
        )

        # Round calculated metrics to two decimal places.
        for column in [
            "preparation_time_min",
            "delivery_time_min",
            "fulfillment_time_min",
            "delivery_speed_kmph",
            "delay_min",
        ]:
            valid = valid.withColumn(
                column, F.round(F.col(column), 2)
            )

        result = valid.select(
            "order_id",
            "customer_id",
            "restaurant_id",
            "delivery_partner_id",
            "city",
            "order_amount",
            "delivery_fee",
            "distance_km",
            "preparation_time_min",
            "delivery_time_min",
            "fulfillment_time_min",
            "delivery_speed_kmph",
            "delay_min",
            "delivery_status",
            "delay_category",
        )

        record_count = result.count()
        print(f"Valid, deduplicated records: {record_count}")

        # Write Spark output to a temporary directory inside output/.
        temp_output = Path(
            tempfile.mkdtemp(
                prefix="spark_job1_output_",
                dir=str(OUTPUT_DIR),
            )
        )

        # Spark requires the destination directory not to exist.
        shutil.rmtree(temp_output)

        result.coalesce(1).write.mode("errorifexists").json(
            temp_output.as_uri()
        )

        part_files = list(temp_output.glob("part-*.json"))

        if len(part_files) != 1:
            raise RuntimeError(
                f"Expected one Spark part file, found {len(part_files)}"
            )

        # Stage the final file in output/ before replacing the old one.
        fd, temp_name = tempfile.mkstemp(
            prefix="order_metrics_",
            suffix=".tmp",
            dir=str(OUTPUT_DIR),
        )
        os.close(fd)
        final_temp = Path(temp_name)

        shutil.copyfile(part_files[0], final_temp)
        os.replace(final_temp, OUTPUT_FILE)
        final_temp = None

        print(f"Output written to: {OUTPUT_FILE}")
        print(f"Output record count: {record_count}")

    finally:
        if final_temp is not None and final_temp.exists():
            final_temp.unlink()

        if temp_output is not None and temp_output.exists():
            shutil.rmtree(temp_output, ignore_errors=True)

        spark.stop()


if __name__ == "__main__":
    main()
