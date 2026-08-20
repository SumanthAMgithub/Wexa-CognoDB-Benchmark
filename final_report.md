# Wexa CognoDB Graph Database Benchmark

## 1. Project Overview

This project evaluates and compares the performance of four graph database
systems under a common benchmark workload:

1. CognoDB
2. Neo4j
3. Memgraph
4. Apache AGE

The benchmark evaluates query latency and concurrency performance using the
same graph dataset and a common set of graph operations.

The primary objective is to understand how the databases perform for
different graph query patterns and under increasing concurrent workloads.

---

## 2. Dataset

The benchmark uses the Pokec benchmark dataset.

Dataset size:

- Nodes: 49,683
- Relationships: 100,000
- Relationship type: FOLLOWS
- Node label: User

The same logical dataset was loaded into the tested graph database systems.

---

## 3. Benchmark Environment

The benchmark was executed using Python scripts with 20 warm-up runs and
100 measured runs for each query.

The benchmark queries were:

- Point lookup
- One-hop traversal
- Two-hop traversal
- Three-hop traversal
- Aggregation

A separate concurrency benchmark was executed using:

- 1 concurrent worker
- 5 concurrent workers
- 10 concurrent workers
- 25 concurrent workers
- 50 concurrent workers

---

# 4. Single-Query Benchmark

The following table presents the p50 latency results.

| Query | CognoDB | Neo4j | Memgraph | Apache AGE |
|---|---:|---:|---:|---:|
| Point Lookup | 246.325 ms | 84.742 ms | 92.925 ms | **10.424 ms** |
| One-Hop | 247.533 ms | 86.666 ms | 94.068 ms | **10.703 ms** |
| Two-Hop | 274.668 ms | 115.368 ms | 110.693 ms | **12.244 ms** |
| Three-Hop | 534.894 ms | 202.997 ms | 232.439 ms | **58.610 ms** |
| Aggregation | 235.859 ms | 82.210 ms | 97.318 ms | **66.680 ms** |

## 4.1 Single-Query Findings

Apache AGE achieved the lowest p50 latency for all five benchmark query
types in this experiment.

The strongest AGE results were observed for:

- Point lookup: 10.424 ms
- One-hop traversal: 10.703 ms
- Two-hop traversal: 12.244 ms

Neo4j was the second-fastest database for most of the measured query types.

CognoDB showed the highest p50 latency among the four databases for all
five query categories.

---

# 5. Three-Hop Query Analysis

The three-hop query produced the following p50 results:

| Database | p50 |
|---|---:|
| Apache AGE | **58.610 ms** |
| Neo4j | 202.997 ms |
| Memgraph | 232.439 ms |
| CognoDB | 534.894 ms |

Apache AGE was significantly faster for this traversal workload in the
current benchmark configuration.

The p95 latency for AGE was 181.300 ms, compared with:

- Neo4j: 278.212 ms
- Memgraph: 244.195 ms
- CognoDB: 760.799 ms

---

# 6. Concurrency Benchmark

The concurrency benchmark measured throughput and latency while increasing
the number of concurrent workers.

## 6.1 Throughput at 50 Concurrent Workers

| Database | Throughput |
|---|---:|
| Neo4j | **443.03 req/s** |
| Apache AGE | 82.19 req/s |
| Memgraph | 82.12 req/s |
| CognoDB | 54.30 req/s |

Neo4j achieved the highest throughput at 50 concurrent workers.

---

## 6.2 Concurrency Results

### CognoDB

| Concurrency | Throughput | p50 | p95 |
|---:|---:|---:|---:|
| 1 | 3.79 req/s | 261.95 ms | 274.44 ms |
| 5 | 16.59 req/s | 250.18 ms | 286.74 ms |
| 10 | 31.79 req/s | 257.61 ms | 326.09 ms |
| 25 | 50.53 req/s | 404.72 ms | 796.63 ms |
| 50 | 54.30 req/s | 783.86 ms | 1425.20 ms |

### Neo4j

| Concurrency | Throughput | p50 | p95 |
|---:|---:|---:|---:|
| 1 | 10.77 req/s | 87.29 ms | 99.45 ms |
| 5 | 49.49 req/s | 84.29 ms | 105.41 ms |
| 10 | 97.73 req/s | 83.17 ms | 110.24 ms |
| 25 | 231.14 req/s | 85.03 ms | 188.73 ms |
| 50 | **443.03 req/s** | 87.99 ms | 154.68 ms |

### Memgraph

| Concurrency | Throughput | p50 | p95 |
|---:|---:|---:|---:|
| 1 | 10.78 req/s | 92.72 ms | 95.17 ms |
| 5 | 42.26 req/s | 101.06 ms | 136.30 ms |
| 10 | 72.77 req/s | 117.33 ms | 157.85 ms |
| 25 | 80.10 req/s | 292.48 ms | 328.92 ms |
| 50 | 82.12 req/s | 566.21 ms | 647.68 ms |

### Apache AGE

| Concurrency | Throughput | p50 | p95 |
|---:|---:|---:|---:|
| 1 | 13.97 req/s | 38.42 ms | 79.32 ms |
| 5 | **102.59 req/s** | 45.30 ms | 67.78 ms |
| 10 | **115.64 req/s** | 82.33 ms | 119.55 ms |
| 25 | 93.38 req/s | 224.20 ms | 515.13 ms |
| 50 | 82.19 req/s | 513.44 ms | 1038.60 ms |

---

# 7. Concurrency Analysis

Neo4j demonstrated the strongest scaling behavior in the concurrency
benchmark.

Its throughput increased from:

10.77 req/s at one worker

to:

443.03 req/s at 50 workers.

Its p50 latency also remained relatively stable, increasing from
87.29 ms at one worker to 87.99 ms at 50 workers.

Apache AGE achieved very good throughput at 5 and 10 concurrent workers,
reaching 102.59 req/s and 115.64 req/s respectively.

However, AGE throughput decreased as concurrency increased beyond 10
workers, while latency increased considerably.

Memgraph showed moderate scalability but experienced a significant latency
increase at higher concurrency.

CognoDB reached 54.30 req/s at 50 workers and experienced a substantial
increase in p50 and p95 latency.

---

# 8. Overall Comparison

| Category | Best Performer |
|---|---|
| Point Lookup Latency | Apache AGE |
| One-Hop Latency | Apache AGE |
| Two-Hop Latency | Apache AGE |
| Three-Hop Latency | Apache AGE |
| Aggregation Latency | Apache AGE |
| High-Concurrency Throughput | Neo4j |
| High-Concurrency p50 Stability | Neo4j |

Therefore, there is no single database that is the best for every workload
in this experiment.

Apache AGE performed particularly well for individual graph queries,
while Neo4j demonstrated substantially better scalability under high
concurrency.

---

# 9. Key Findings

### Finding 1: Apache AGE has very low single-query latency

Apache AGE achieved the lowest p50 latency for every single-query benchmark
performed in this experiment.

### Finding 2: Neo4j scales strongly under concurrency

Neo4j reached 443.03 requests per second at 50 concurrent workers, which
was substantially higher than the other tested systems.

### Finding 3: AGE performs best at moderate concurrency

AGE achieved its highest measured throughput of 115.64 req/s at 10
concurrent workers.

### Finding 4: CognoDB experienced higher latency

CognoDB had higher latency than the other tested databases for the selected
query workload and showed significant latency growth at high concurrency.

### Finding 5: Workload characteristics matter

The results demonstrate that database performance depends strongly on the
type of workload being evaluated.

A database that performs very well for individual queries may not necessarily
provide the highest throughput under heavy concurrent workloads.

---

# 10. Limitations

The results should be interpreted within the conditions of this benchmark.

Important limitations include:

- The databases were not necessarily deployed on identical infrastructure.
- Network latency may affect cloud-hosted databases.
- Database-specific configuration and optimization can affect performance.
- The benchmark uses one dataset size.
- Only five query patterns were evaluated.
- The concurrency test uses a fixed number of requests per worker.
- Results can vary depending on network conditions and cloud resources.

Therefore, these results represent the observed performance under the
specific benchmark configuration rather than a universal ranking of graph
databases.

---

# 11. Conclusion

This benchmark compared CognoDB, Neo4j, Memgraph, and Apache AGE using a
common graph dataset and five query workloads.

Apache AGE achieved the lowest single-query p50 latency across all tested
query types. Its strongest performance was observed in point lookups and
short graph traversals.

Neo4j demonstrated the strongest performance under high concurrency,
achieving 443.03 requests per second at 50 concurrent workers while
maintaining a p50 latency of 87.99 ms.

Memgraph provided intermediate performance across most workloads.

CognoDB showed higher latency and lower throughput under the tested
conditions, particularly as concurrency increased.

The overall conclusion is that performance depends on the workload.
Apache AGE was strongest for the measured single-query latency workloads,
while Neo4j was strongest for high-concurrency throughput and latency
stability.

---

# 12. Generated Benchmark Charts

The following charts were generated from the benchmark results:

- `results/charts/single_query_p50.png`
- `results/charts/single_query_p95.png`
- `results/charts/concurrency_throughput.png`
- `results/charts/concurrency_p50.png`
- `results/charts/concurrency_p95.png`

---

# 13. Benchmark Reproducibility

The benchmark can be reproduced using the scripts in the `benchmarks`
directory.

Examples:

```powershell
python benchmarks/benchmark_cognodb.py
python benchmarks/benchmark_neo4j.py
python benchmarks/benchmark_memgraph.py
python benchmarks/benchmark_age.py
python benchmarks/benchmark_concurrency.py
python benchmarks/plot_results.py