import argparse

from pyspark.sql import functions as F

from config.spark_config import PHASE_EXPORTS
from utils.hdfs import delete
from utils.paths import export_path
from utils.reader import read_pages
from utils.source_check import check_source
from utils.spark_session import get_spark
from utils.tokens import tokens_col


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=list(PHASE_EXPORTS))
    a = ap.parse_args()

    spark = get_spark(f"build_index_{a.phase}")
    delete(spark, export_path(a.phase, "_READY"))  # export is no longer valid

    pages = read_pages(spark, a.phase).cache()
    print(f"source check passed for {check_source(pages)} documents")
    docs = pages.withColumn("tokens", tokens_col())
    documents = docs.select(
        "doc_id", "url",
        F.coalesce("title", F.lit("")).alias("title"),
        F.coalesce("text", F.lit("")).alias("text"),
        F.size("tokens").cast("long").alias("doc_length"),
    )
    postings = (
        docs.select("doc_id", F.explode("tokens").alias("term"))
        .groupBy("term", "doc_id")
        .agg(F.count("*").cast("long").alias("tf"))
    )
    documents.write.mode("overwrite").parquet(export_path(a.phase, "documents"))
    postings.write.mode("overwrite").parquet(export_path(a.phase, "postings"))
    spark.stop()


if __name__ == "__main__":
    main()
