# Spark cluster
SPARK_MASTER = "spark://10.147.19.103:7077"

# HDFS
HDFS_URI = "hdfs://10.147.19.218:9000"
WAREHOUSE = f"{HDFS_URI}/warehouse"

# Iceberg
ICEBERG_CATALOG = "iceberg_catalog"
ICEBERG_NAMESPACE = "search"
ICEBERG_TABLE = f"{ICEBERG_CATALOG}.{ICEBERG_NAMESPACE}.pages"

# Input table columns
DOC_ID = "doc_id"
URL = "url"
TITLE = "title"
TEXT = "text"
LINKS = "links"

# Export paths
EXPORT_BASE = f"{HDFS_URI}/search/exports"

PHASE_EXPORTS = {
    "phase0": f"{EXPORT_BASE}/v0",
    "phase1": f"{EXPORT_BASE}/v1",
}

# BM25 configuration
K1 = 1.2
B = 0.75

# PageRank configuration
DAMPING = 0.85
PAGERANK_ITERS = 10

# Iceberg catalog type, must match how Node1 created the table
ICEBERG_CATALOG_TYPE = "hadoop"

# Driver runs on VM3, so executors on VM2 must reach it on fixed ports
DRIVER_HOST = "10.147.19.103"
DRIVER_PORT = "40000"
BLOCK_MANAGER_PORT = "40001"

# Expected Parquet schemas (checked by export.py)
EXPECTED_SCHEMA = {
    "documents": [("doc_id", "string"), ("url", "string"), ("title", "string"),
                  ("text", "string"), ("doc_length", "bigint")],
    "postings": [("term", "string"), ("doc_id", "string"), ("tf", "bigint")],
    "pagerank": [("doc_id", "string"), ("pagerank", "double")],
}
