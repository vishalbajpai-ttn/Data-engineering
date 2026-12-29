## Table of Contents

- [ETL vs ELT](#etl-vs-elt)
- [Staging and quality](#staging-and-quality)
- [Medallion architecture](#medallion-architecture)
- [CDC patterns](#cdc-patterns)
- [Batch vs micro-batch](#batch-vs-micro-batch)
- [Interview Q&A](#interview-qa)

# ETL, ELT, and medallion

---

## ETL vs ELT

| | **ETL** | **ELT** |
|--|---------|---------|
| **Transform where** | Outside warehouse (Spark, Informatica) | **Inside** warehouse (SQL) |
| **Load** | Curated tables | Raw landing first, then SQL transforms |
| **When** | Legacy, strict pre-cleaning | **Cloud MPP** (Snowflake, BigQuery) with elastic compute |

**Modern DE:** often **ELT** + versioned SQL (dbt) + orchestration (Airflow).

---

## Staging and quality

Typical layers:

1. **Extract** — incremental watermark, CDC, or snapshot
2. **Stage** — typed columns, raw-ish, **no business keys trusted**
3. **Validate** — null checks, referential sanity, dedupe keys
4. **Transform** — business rules, conformed dims
5. **Load** — fact/dim **merge** into mart

**Idempotency:** same pipeline re-run → same result (merge keys, partition overwrite).

---

## Medallion architecture

| Layer | Also called | Content |
|-------|-------------|---------|
| **Bronze** | Raw | Append-only source fidelity |
| **Silver** | Cleansed | Typed, deduped, conformed keys |
| **Gold** | Curated | Star schemas, KPI tables, features |

Maps to **lakehouse** on object storage + table format (Delta/Iceberg).

---

## CDC patterns

| Pattern | How | Pros / cons |
|---------|-----|-------------|
| **Query watermark** | `WHERE updated_at > :last_run` | Simple; misses hard deletes |
| **Log-based CDC** | Debezium, DB logs | Complete changes; ops overhead |
| **Snapshot diff** | Compare daily extracts | Heavy for large tables |

**Deletes in warehouse:** soft delete flag, **Type 1** overwrite, or partition rebuild.

---

## Batch vs micro-batch

| | **Daily batch** | **Micro-batch / streaming** |
|--|-----------------|----------------------------|
| **Latency** | Hours | Minutes |
| **Complexity** | Lower | Watermarks, late data |
| **Warehouse cost** | Predictable | More frequent loads |

---

## Interview Q&A

**1. Why ELT on Snowflake?**  
**Answer:** Warehouse **scales compute** for transforms; store cheap; SQL maintainable by analytics engineers.

**2. What is idempotent pipeline?**  
**Answer:** Re-running after failure doesn’t duplicate—use `MERGE`, partition `INSERT OVERWRITE`, or deterministic keys.

**3. Bronze vs silver?**  
**Answer:** Bronze **preserves source** for replay; silver applies **schema, DQ, keys** for downstream trust.

### Trick questions

**1. “Transform in Python always before load.”**  
**Answer:** Fine for complex ML features; pushes logic away from **SQL testability**—often split: heavy cleansing in Spark, metrics in SQL.

**2. “Medallion replaces dimensional modeling.”**  
**Answer:** Medallion is **layering**; **gold** is still often **star schemas**.