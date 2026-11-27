from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"

RAW_INPUT_FILE = DATA_DIR / "orders.jsonl"
LANDED_ORDERS_FILE = BASE_DIR / "orders_landed.jsonl"
ORDER_METRICS_FILE = BASE_DIR / "order_metrics.jsonl"

EXPECTED_ORDERS = 62
