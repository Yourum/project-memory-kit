"""Compute the median of the bundled synthetic observations."""

import csv
from pathlib import Path
from statistics import median

with Path(__file__).with_name("times.csv").open(encoding="utf-8", newline="") as source:
    times = [int(row["ms"]) for row in csv.DictReader(source)]
print(f"n={len(times)} median_ms={median(times)}")
