## Table of Contents

- [Spark vs MapReduce](#spark-vs-mapreduce)
- [Spark vs Flink](#spark-vs-flink)
- [Spark vs Hive-on-Tez](#spark-vs-hive-on-tez)
- [Batch vs micro-batch streaming](#batch-vs-micro-batch-streaming)
- [Spark 3 themes](#spark-3-themes)
- [Spark 4 themes (high level)](#spark-4-themes-high-level)
- [Interview Q&A](#interview-qa)

# Comparisons and evolution

---

## Spark vs MapReduce

| | MapReduce | Spark |
|--|-----------|-------|
| **Model** | Map → reduce only (chained jobs) | **DAG** arbitrary stages |
| **Between stages** | HDFS round-trip | Memory/disk shuffle in-app |
| **API** | MapReduce Java | SQL, DataFrame, RDD |
| **Latency** | High | Lower for multi-pass |
| **When MR still mentioned** | Hadoop fundamentals, legacy |

---

## Spark vs Flink

| | Spark Streaming | Flink |
|--|-----------------|-------|
| **Model** | **Micro-batch** (Structured Streaming) | **True streaming** (event-time) |
| **Latency** | Seconds typical | Sub-second CE |
| **State** | Checkpoint + state store | Native streaming state |
| **DE interview** | Spark ubiquitous for batch+lake | Flink for real-time CE pipelines |

**Line:** “Spark for lake ETL and unified batch+near-real-time; Flink when **millisecond** SLA and complex event time.”

---

## Spark vs Hive-on-Tez

Both on YARN; **Hive** is SQL compiler + metastore; **Spark** is general engine. Spark SQL often **faster** for iterative and complex DAGs; Hive acceptable for scheduled SQL ETL.

---

## Batch vs micro-batch streaming

Structured Streaming = continuous **logical** plan, **discrete** triggers executing micro-batches unless continuous processing mode (niche).

**Tradeoff:** simpler exactly-once with checkpoint vs **latency floor** of trigger interval.

---

## Spark 3 themes

- **Adaptive Query Execution** default path
- **Dynamic partition pruning**
- **ANSI SQL** compatibility improvements
- **DataSource V2** API for connectors

---

## Spark 4 themes (high level)

Check current release notes for interview version—themes often include **connect** maturity, **streaming** improvements, **Python** API evolution, performance. Say you read release notes for the version the company uses.

---

## Interview Q&A

**1. Why Spark won batch on Hadoop clusters?**  
**Answer:** **Speed** on iterative and multi-stage ETL; **one** engine for SQL/ML/streaming.

**2. Spark weaknesses?**  
**Answer:** **Tuning complexity**, shuffle cost, not best **sub-second** streaming vs Flink; small file pain without lake formats.

### Trick questions

**1. “Spark replaces Kafka.”**  
**Answer:** Spark **consumes** Kafka; doesn't replace log buffer.