#!/usr/bin/env python3
import sys
from datetime import datetime

FMT = "%Y-%m-%d %H:%M:%S"

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    parts = line.split(",")
    if len(parts) < 7:
        continue
    trip_id, driver_id, city, pickup_ts, dropoff_ts, distance_km, fare = parts[:7]
    try:
        pickup = datetime.strptime(pickup_ts, FMT)
        dropoff = datetime.strptime(dropoff_ts, FMT)
        distance = float(distance_km)
        duration_min = (dropoff - pickup).total_seconds() / 60.0
        if duration_min <= 0 or distance <= 0:
            continue
        speed_kmph = distance / (duration_min / 60.0)
        print(f"{city}\t{speed_kmph}")
    except (ValueError, TypeError):
        continue
