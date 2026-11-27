import json
import os

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "output")


def _file(phase):
    return os.path.join(_DIR, f"meta_{phase}.json")


def _read(phase):
    try:
        with open(_file(phase)) as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


def load(phase):
    data = _read(phase)
    if "snapshot_id" not in data:
        raise SystemExit(f"{phase} has no pinned snapshot: run jobs/pin_snapshot.py first")
    return data


def update(phase, **kv):
    os.makedirs(_DIR, exist_ok=True)
    data = _read(phase)
    data.update(kv)
    with open(_file(phase), "w") as f:
        json.dump(data, f, indent=2)
