#!/usr/bin/env python3
import sys

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    parts = line.split(",")
    if len(parts) < 7:
        continue
    trip_id, driver_id, city, pickup_ts, dropoff_ts, distance_km, fare = parts[:7]
    try:
        distance = float(distance_km)
        fare_val = float(fare)
        if distance <= 0:
            continue
        print(f"{city}\t{fare_val / distance}")
    except (ValueError, TypeError):
        continue
