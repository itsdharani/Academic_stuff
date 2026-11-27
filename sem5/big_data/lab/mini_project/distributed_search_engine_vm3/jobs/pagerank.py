import argparse

from pyspark.sql import functions as F

from config.spark_config import PHASE_EXPORTS, DAMPING, PAGERANK_ITERS
from utils import meta
from utils.hdfs import delete
from utils.paths import export_path
from utils.reader import read_pages
from utils.spark_session import get_spark


def build_edges(pages, ids):
    e = pages.select(F.col("doc_id").alias("src"), F.explode("links").alias("dst"))
    e = e.join(ids.withColumnRenamed("doc_id", "dst"), "dst").distinct()
    deg = e.groupBy("src").agg(F.count("*").alias("deg"))
    return e.join(deg, "src"), deg


def step(ranks, edges, deg, n, d):
    dangling = (
        ranks.join(deg.withColumnRenamed("src", "doc_id"), "doc_id", "left_anti")
        .agg(F.sum("rank")).first()[0] or 0.0
    )
    contrib = (
        edges.join(ranks.withColumnRenamed("doc_id", "src"), "src")
        .select(F.col("dst").alias("doc_id"), (F.col("rank") / F.col("deg")).alias("c"))
        .groupBy("doc_id").agg(F.sum("c").alias("s"))
    )
    new = ranks.select("doc_id").join(contrib, "doc_id", "left")
    s = F.coalesce(F.col("s"), F.lit(0.0))
    return new.select("doc_id", ((1 - d) / n + d * (s + dangling / n)).alias("rank"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True, choices=list(PHASE_EXPORTS))
    ap.add_argument("--iterations", type=int, default=PAGERANK_ITERS)
    a = ap.parse_args()
    iters = max(a.iterations, 10)

    spark = get_spark(f"pagerank_{a.phase}")
    delete(spark, export_path(a.phase, "_READY"))
    pages = read_pages(spark, a.phase).select("doc_id", "links").cache()
    ids = pages.select("doc_id").distinct()
    n = ids.count()
    if n == 0:
        raise SystemExit("no documents in table")
    edges, deg = build_edges(pages, ids)
    edges.cache()
    deg.cache()
    ranks = ids.withColumn("rank", F.lit(1.0 / n)).cache()
    ranks.count()
    for i in range(iters):
        new = step(ranks, edges, deg, n, DAMPING).cache()
        new.count()  # materialize before dropping the previous iteration
        new = spark.createDataFrame(new.rdd, new.schema).cache()  # cut lineage
        new.count()
        ranks.unpersist()
        ranks = new
        print(f"iteration {i + 1}/{iters} done")
    out = ranks.select("doc_id", F.col("rank").cast("double").alias("pagerank"))
    out.write.mode("overwrite").parquet(export_path(a.phase, "pagerank"))
    for df in (edges, deg, pages):
        df.unpersist()
    meta.update(a.phase, pagerank_iterations=iters)
    print(f"pagerank written for {n} docs, {iters} iterations")
    spark.stop()


if __name__ == "__main__":
    main()
