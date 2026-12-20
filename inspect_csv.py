import csv
import sys

path = sys.argv[1] if len(sys.argv) > 1 else "data/raw.csv"
with open(path, newline="", encoding="utf-8", errors="replace") as f:
    reader = csv.DictReader(f)
    print("COLUMNS:", reader.fieldnames)
    for i, row in enumerate(reader):
        if i == 2:
            break
        print({k: (v or "")[:60] for k, v in row.items()})
    print("ROWS:", i + 1 + sum(1 for _ in reader))
