## Table of Contents

- [B-tree (default, PostgreSQL)](#b-tree-default-postgresql)
- [Unique index](#unique-index)
- [GIN for JSONB (PostgreSQL)](#gin-for-jsonb-postgresql)
- [Covering / INCLUDE (PostgreSQL 11+)](#covering-include-postgresql-11)
- [When to index (OLTP / serving DB)](#when-to-index-oltp-serving-db)
- [Warehouse clustering (not classic B-tree)](#warehouse-clustering-not-classic-b-tree)
- [Analyze after large loads](#analyze-after-large-loads)
- [Pitfalls](#pitfalls)
- [Interview & trick questions (data engineering)](#interview--trick-questions-data-engineering)

# Indexes

Indexes speed **selective reads** and enforce uniqueness; they add **write and storage** cost. In warehouses, prefer **partitioning and clustering**; in PostgreSQL serving layers, B-tree and specialty indexes matter.

**See also:** [DDL](01-ddl.md), [constraints](09-constraints.md), [performance](13-performance-tuning.md).

---

## B-tree (default, PostgreSQL)

```sql
CREATE INDEX idx_orders_customer_ts
ON staging.orders (customer_id, order_ts DESC);
```

Composite index on customer plus time supports “this customer’s recent orders” lookups and merge-friendly sorts.

```sql
-- Partial index: hot path only
CREATE INDEX idx_orders_open
ON staging.orders (order_ts)
WHERE status = 'open';
```

Partial indexes index only open orders—smaller and faster when most history is closed.

```sql
DROP INDEX CONCURRENTLY IF EXISTS idx_orders_customer_ts;  -- avoid long write locks in prod
```

**Avoid long write locks in prod:** plain `DROP INDEX` often takes an **`ACCESS EXCLUSIVE`** lock on the table, which blocks `INSERT` / `UPDATE` / `DELETE` until the drop finishes. On a busy `orders` table that can queue writers or look like an outage. **`DROP INDEX CONCURRENTLY`** (PostgreSQL) drops in phases with weaker locks so reads and writes can continue most of the time—slower, and **not** allowed inside a transaction block; `IF EXISTS` makes reruns idempotent. Not portable to all engines.

---

## Unique index

```sql
CREATE UNIQUE INDEX idx_events_event_id
ON staging.events (event_id);
```

Unique index on `event_id` backs dedupe and gives PostgreSQL a target for `ON CONFLICT` upserts.

Equivalent to `UNIQUE` constraint for many workloads; required for some `ON CONFLICT` targets.

---

## GIN for JSONB (PostgreSQL)

```sql
CREATE INDEX idx_events_payload_gin
ON staging.events USING GIN (payload jsonb_path_ops);

SELECT * FROM staging.events
WHERE payload @> '{"event_type": "purchase"}';
```

GIN speeds containment queries on JSONB—pair with `@>` predicates that match the index operator class.

---

## Covering / INCLUDE (PostgreSQL 11+)

```sql
CREATE INDEX idx_orders_customer_covering
ON staging.orders (customer_id)
INCLUDE (amount, status);  -- index-only scans when possible
```

`INCLUDE` stores extra columns in the index leaf so some queries avoid heap lookups entirely.

---

## When to index (OLTP / serving DB)

| Pattern | Index idea |
|---------|------------|
| FK lookups | Index on child FK column |
| Time-range dashboards on PG | `(event_ts)` or `(customer_id, event_ts)` |
| Low-cardinality only filters | Often **not** worth it alone |
| ETL bulk load staging | **Drop or defer** indexes, load, then rebuild |

---

## Warehouse clustering (not classic B-tree)

```sql
-- Snowflake: micro-partition pruning via clustering key
ALTER TABLE analytics.fact_events CLUSTER BY (event_date, user_id);

-- BigQuery: PARTITION BY DATE(event_ts), CLUSTER BY user_id in CREATE TABLE
```

Clustering co-locates related rows so filters on those columns scan less data in columnar stores.

---

## Analyze after large loads

```sql
ANALYZE staging.orders;  -- refresh planner stats (PostgreSQL)
```

Fresh statistics keep the optimizer from choosing seq scans when selective indexes exist.

---

## Pitfalls

- **Indexing every column** slows inserts and vacuum/maintenance.
- **Functions on columns** in predicates (`WHERE DATE(ts) = ...`) may skip plain indexes—use expression indexes or filter on ranges.
- **Redundant indexes**—`(a)` and `(a,b)` may overlap; audit periodically.

---

## Interview & trick questions (data engineering)

### Interview questions

**1. When do indexes help a data pipeline on PostgreSQL?**  
**Answer:** Serving lookups (job queues with `SKIP LOCKED`, incremental `WHERE updated_at > watermark`), FK validation, and selective probes—not full-table analytics scans. Load-heavy staging often defers indexes until after bulk insert.

**2. Why use GIN on `JSONB`?**  
**Answer:** Speed containment/path queries (`payload @> '{"event_type":"purchase"}'`). Choose `jsonb_ops` vs `jsonb_path_ops` based on query patterns (more operators vs smaller index).

**3. Partial index example in DE workloads?**  
**Answer:** `CREATE INDEX … ON orders (order_ts) WHERE status = 'open'`—indexes only hot subset, smaller and cheaper for open-order dashboards.

**4. Index vs partition vs cluster in a warehouse?**  
**Answer:** Warehouses lean on partition pruning and clustering/micro-partition sorting; classic B-tree on every column is rare. OLTP Postgres serving layer still needs thoughtful B-trees.

### Trick questions

**1. “We indexed `DATE(event_ts)` so nightly jobs are fast.”**  
**Answer:** Expression indexes help only if the predicate matches exactly. Range on `event_ts >= :start AND event_ts < :end` often uses a plain index on `event_ts` better than wrapping in `DATE()`.

**2. “More indexes always mean faster queries.”**  
**Answer:** Each index slows inserts/updates/vacuum and uses disk. Audit unused indexes; composite index column order matters for composite predicates.
