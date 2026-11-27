from config.spark_config import EXPECTED_SCHEMA
from utils.consistency import check_content
from utils.errors import fail
from utils.paths import export_path


def validate(spark, phase):
    dfs = {}
    for name, cols in EXPECTED_SCHEMA.items():
        df = spark.read.parquet(export_path(phase, name))
        if sorted(df.dtypes) != sorted(cols):
            fail(f"{name} schema is {df.dtypes}")
        if df.limit(1).count() == 0:
            fail(f"{name} is empty")
        dfs[name] = df
    return check_content(dfs)
