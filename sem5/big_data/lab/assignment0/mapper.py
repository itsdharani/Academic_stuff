#!/usr/bin/env python3

import sys
import json

for line in sys.stdin:
    record = json.loads(line)

    category = record["category"]
    quantity = record["quantity"]
    price = record["price"]

    sales_amount = quantity * price
    
    print(f"{category}\t{sales_amount}")
