import gzip
import csv
from pathlib import Path

INPUT_FILE = Path(
    "datasets/raw/soc-pokec-relationships.txt.gz"
)

OUTPUT_FILE = Path(
    "datasets/processed/pokec_benchmark.csv"
)

MAX_NODES = 150_000
TARGET_RELATIONSHIPS = 100_000


print("Creating controlled benchmark dataset...")
print(f"Maximum nodes: {MAX_NODES:,}")
print(f"Target relationships: {TARGET_RELATIONSHIPS:,}")


nodes = set()
edges = []

with gzip.open(INPUT_FILE, "rt", encoding="utf-8") as f:

    for line in f:

        line = line.strip()

        if not line or line.startswith("#"):
            continue

        source, target = map(int, line.split()[:2])

        # Skip self-loops
        if source == target:
            continue

        new_nodes = 0

        if source not in nodes:
            new_nodes += 1

        if target not in nodes:
            new_nodes += 1

        if len(nodes) + new_nodes > MAX_NODES:
            continue

        nodes.add(source)
        nodes.add(target)

        edges.append((source, target))

        if len(edges) >= TARGET_RELATIONSHIPS:
            break


print()
print("Dataset created")
print("-----------------------------")
print(f"Relationships: {len(edges):,}")
print(f"Unique nodes: {len(nodes):,}")
print()


OUTPUT_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)

with open(
    OUTPUT_FILE,
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.writer(f)

    writer.writerow([
        "source",
        "target"
    ])

    writer.writerows(edges)


print(f"Output: {OUTPUT_FILE}")