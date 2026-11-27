#!/usr/bin/env python3

import sys

current_category = None
total_sales = 0

for line in sys.stdin:
    category, sales_amount = line.strip().split("\t")

    sales_amount = float(sales_amount)

    if category == current_category:
        total_sales += sales_amount
    else:
        if current_category is not None:
            print(f"{current_category}\t{total_sales:.2f}")

        current_category = category
        total_sales = sales_amount

if current_category is not None:
    print(f"{current_category}\t{total_sales:.2f}")
