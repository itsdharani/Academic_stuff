from pyspark.sql import functions as F

from utils.errors import fail

REQUIRED = ["doc_id", "url", "title", "text", "links"]


def _blank(c):
    return F.col(c).isNull() | (F.trim(F.col(c)) == "")


def check_source(df):
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        fail(f"source table is missing columns {missing}")
    n = df.count()
    if n == 0:
        fail("source table is empty")
    if df.filter(_blank("doc_id")).count():
        fail("null or empty doc_id in source table")
    if df.select("doc_id").distinct().count() != n:
        fail("duplicate doc_id in source table")
    if df.filter(_blank("url")).count():
        fail("null or empty url in source table")
    # null title/text/links are allowed and treated as empty
    return n
