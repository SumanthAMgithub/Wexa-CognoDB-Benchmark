import gzip
import random
import csv
from pathlib import Path

INPUT_FILE = Path("datasets/raw/soc-pokec-relationships.txt.gz")
OUTPUT_FILE = Path("datasets/processed/pokec_200k_edges.csv")

SAMPLE_SIZE = 200_000
SEED = 42

random.seed(SEED)

reservoir = []
total_edges = 0

print("Reading original dataset...")
print(f"Input: {INPUT_FILE}")
print(f"Target relationships: {SAMPLE_SIZE}")

with gzip.open(INPUT_FILE, "rt", encoding="utf-8") as f:

    for line in f:

        line = line.strip()

        if not line or line.startswith("#"):
            continue

        parts = line.split()

        if len(parts) < 2:
            continue

        source = int(parts[0])
        target = int(parts[1])

        total_edges += 1

        edge = (source, target)

        # Reservoir sampling
        if len(reservoir) < SAMPLE_SIZE:
            reservoir.append(edge)
        else:
            index = random.randint(0, total_edges - 1)

            if index < SAMPLE_SIZE:
                reservoir[index] = edge

        if total_edges % 1_000_000 == 0:
            print(f"Processed {total_edges:,} relationships...")

print()
print(f"Total original relationships: {total_edges:,}")
print(f"Sampled relationships: {len(reservoir):,}")

# Sort for reproducibility
reservoir.sort()

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:

    writer = csv.writer(f)

    writer.writerow(["source", "target"])

    for source, target in reservoir:
        writer.writerow([source, target])

print()
print("Dataset created successfully!")
print(f"Output: {OUTPUT_FILE}")