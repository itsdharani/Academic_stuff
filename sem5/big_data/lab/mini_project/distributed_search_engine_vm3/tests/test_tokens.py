from pyspark.sql import SparkSession

from utils.tokenization import tokenize_document
from utils.tokens import tokens_col

ROWS = [
    ("Spark Search", "The Distributed Search Engine uses Spark."),
    ("Hadoop-Spark", "2026!"),
    ("", ""),
    (None, "Only text"),
    ("Only title", None),
]

spark = SparkSession.builder.master("local[1]").appName("tok_test").getOrCreate()
df = spark.createDataFrame(ROWS, "title string, text string")
got = [r[0] for r in df.select(tokens_col()).collect()]
for (title, text), g in zip(ROWS, got):
    assert g == tokenize_document(title, text), (title, text, g)
print("tokenizer parity OK")
spark.stop()
