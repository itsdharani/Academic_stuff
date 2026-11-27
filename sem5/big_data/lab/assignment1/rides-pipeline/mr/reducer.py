#!/usr/bin/env python3
import sys

current_city = None
total = 0.0
count = 0

def emit(city, total, count):
    if city is not None and count > 0:
        print(f"{city}\t{total / count}")

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    city, value = line.split("\t")
    value = float(value)
    if city == current_city:
        total += value
        count += 1
    else:
        emit(current_city, total, count)
        current_city = city
        total = value
        count = 1

emit(current_city, total, count)
