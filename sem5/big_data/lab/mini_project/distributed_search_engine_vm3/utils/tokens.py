from pyspark.sql import functions as F


def tokens_col(title="title", text="text"):
    """Same rules as utils/tokenization.py: lowercase, split on [^a-z0-9]+."""
    s = F.lower(F.concat_ws(" ", F.col(title), F.col(text)))
    return F.filter(F.split(s, "[^a-z0-9]+"), lambda t: t != "")
