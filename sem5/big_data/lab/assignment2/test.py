import json
from pathlib import Path

raw_path = Path("output/orders_landed.jsonl")
metrics_path = Path("output/order_metrics.jsonl")

def load(path):
    with path.open() as f:
        return [json.loads(line) for line in f if line.strip()]

raw = load(raw_path)
metrics = load(metrics_path)

raw_ids = [r["order_id"] for r in raw]
metric_ids = [r["order_id"] for r in metrics]

print("Raw records:", len(raw))
print("Processed records:", len(metrics))
print("Duplicate raw order IDs:", len(raw_ids) - len(set(raw_ids)))
print("Duplicate processed order IDs:", len(metric_ids) - len(set(metric_ids)))
print("Processed IDs missing from raw:", len(set(metric_ids) - set(raw_ids)))
print("Raw IDs not processed:", len(set(raw_ids) - set(metric_ids)))
print("All processed IDs exist in raw:", set(metric_ids).issubset(set(raw_ids)))
