## Table of Contents

- [Lakehouse idea](#lakehouse-idea)
- [Delta Lake](#delta-lake)
- [Delta operations](#delta-operations)
- [Medallion on Databricks](#medallion-on-databricks)
- [Interview Q&A](#interview-qa)

# Lakehouse and Delta Lake

---

## Lakehouse idea

Combine **cheap object storage** with **warehouse-like** features: ACID, schemas, governance, SQL performance.

**Databricks** positions **Delta Lake** as default open table format (also Iceberg support evolving).

---

## Delta Lake

**Parquet files** + **transaction log** (`_delta_log`) = ACID tables on S3/ADLS.

| Feature | Benefit |
|---------|---------|
| **ACID writes** | Concurrent readers/writers |
| **Time travel** | `VERSION AS OF` / `TIMESTAMP AS OF` |
| **Schema enforcement** | `mergeSchema` optional |
| **UPSERT** | `MERGE INTO` for CDC |

---

## Delta operations

```sql
OPTIMIZE sales ZORDER BY (customer_id);
VACUUM sales RETAIN 168 HOURS;
```

- **OPTIMIZE:** compact small files; **Z-order** multi-dimensional locality
- **VACUUM:** remove old files no longer in retention (breaks old time travel beyond retention)

**Streaming:** `foreachBatch` + `MERGE` for bronze→silver.

---

## Medallion on Databricks

Bronze Delta (raw) → Silver (cleaned) → Gold (metrics)—often **Unity Catalog** schemas `bronze.sales`, etc.

---

## Interview Q&A

**1. Delta vs Parquet?**  
**Answer:** Delta = Parquet + **log** for transactions, time travel, DML.

**2. What is liquid clustering (newer)?**  
**Answer:** Incremental clustering replacement/improvement over Z-order on some runtimes—mention if asked on latest runtime.

### Trick questions

**1. “VACUUM is harmless.”**  
**Answer:** Removes files—**breaks** time travel for versions older than retention; breaks concurrent readers if mis-timed.