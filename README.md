# Wexa CognoDB Benchmark

A performance benchmark comparing four graph databases using a common graph dataset, query workloads, and concurrency tests.

## Databases

This project benchmarks:

- CognoDB
- Neo4j
- Memgraph
- Apache AGE

## Dataset

The benchmark uses a processed Pokec social-network graph dataset.

Dataset characteristics:

- Nodes: 49,683
- Relationships: 100,000
- Relationship type: `FOLLOWS`

The raw dataset is intentionally excluded from GitHub because it exceeds GitHub's 100 MB file-size limit.

The processed benchmark datasets are included in:

```text
datasets/processed/