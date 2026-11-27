import json

with open("sales.json", "r") as f:
    data = json.load(f)

with open("sales.jsonl", "w") as f:
    for record in data:
        f.write(json.dumps(record) + "\n")
