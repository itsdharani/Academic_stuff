from pyspark.sql import functions as F

from utils.errors import fail


def _blank(c):
    return F.col(c).isNull() | (F.trim(F.col(c)) == "")


def check_content(dfs):
    docs, post, pr = dfs["documents"], dfs["postings"], dfs["pagerank"]
    ids = docs.select("doc_id")
    n = docs.count()
    if docs.filter(_blank("doc_id")).count():
        fail("blank doc_id in documents")
    if ids.distinct().count() != n:
        fail("duplicate doc_id in documents")
    if post.filter(_blank("term") | _blank("doc_id")).count():
        fail("blank term or doc_id in postings")
    if post.filter(F.col("tf").isNull() | (F.col("tf") <= 0)).count():
        fail("tf must be positive")
    pairs = post.count()
    if post.select("term", "doc_id").distinct().count() != pairs:
        fail("duplicate (term, doc_id) in postings")
    if post.select("doc_id").distinct().exceptAll(ids).count():
        fail("postings reference unknown doc_id")
    pr_ids = pr.select("doc_id")
    if pr.count() != n or pr_ids.distinct().count() != n or ids.exceptAll(pr_ids).count():
        fail("documents and pagerank doc_ids differ")
    if pr.filter(F.col("pagerank").isNull() | F.isnan("pagerank")
                 | (F.col("pagerank") < 0)).count():
        fail("pagerank has null, NaN or negative values")
    total = pr.agg(F.sum("pagerank")).first()[0]
    if abs(total - 1.0) > 1e-6:
        fail(f"pagerank sums to {total}, expected 1.0")
    sums = post.groupBy("doc_id").agg(F.sum("tf").alias("s"))
    bad = docs.join(sums, "doc_id", "left").filter(
        F.coalesce(F.col("s"), F.lit(0)) != F.col("doc_length")).count()
    if bad:
        fail(f"{bad} documents where doc_length != sum(tf)")
    avgdl = docs.agg(F.avg("doc_length")).first()[0]
    return {"documents": n, "postings": pairs, "pagerank": n, "avgdl": avgdl}
