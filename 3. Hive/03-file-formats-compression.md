## Table of Contents

- [Formats](#formats)
- [SerDe](#serde)
- [Compression](#compression)
- [Columnar benefits](#columnar-benefits)
- [Interview Q&A](#interview-qa)

# File formats and compression

---

## Formats

| Format | Type | Notes |
|--------|------|-------|
| **TextFile** | Row | CSV/logs; no types enforced; slow |
| **SequenceFile** | Row binary | Hadoop legacy |
| **Avro** | Row + schema | Evolution; Kafka ingest |
| **ORC** | Columnar | Hive-optimized, stripes, stats |
| **Parquet** | Columnar | Wide ecosystem (Spark, Presto) |

**Interview default today:** **Parquet** or **ORC** for analytics tables.

---

## SerDe

**Serializer/Deserializer** — how Hive maps bytes → rows (`LazySimpleSerDe`, `OpenCSVSerde`, `ParquetHiveSerDe`).

Wrong SerDe → NULL columns or parse errors despite “correct” SQL.

---

## Compression

| Codec | Tradeoff |
|-------|----------|
| **Snappy** | Fast, light ratio—common in ORC/Parquet |
| **ZSTD** | Better ratio, still reasonable CPU |
| **Gzip** | Smaller files; often **unsplittable** for text |

Columnar formats compress **per column** well (repeated values).

---

## Columnar benefits

- Read only **columns in SELECT**
- **Predicate pushdown** via file/stripe statistics
- Better compression on homogeneous columns

---

## Interview Q&A

**1. ORC vs Parquet?**  
**Answer:** Both columnar; **ORC** tight with Hive/Tez; **Parquet** lingua franca across Spark/Athena. Many shops standardize on one.

**2. Why not CSV in production mart?**  
**Answer:** No schema enforcement, poor compression, full scan for one column, typing cost at read.

### Trick questions

**1. “Parquet is always faster.”**  
**Answer:** Small row-wide reads or heavy UDF row processing may differ; need **file size**, **stats**, and **predicate** use.