## Table of Contents

- [EXPLAIN (PostgreSQL)](#explain-postgresql)
- [Predicate pushdown habits](#predicate-pushdown-habits)
- [Join order and cardinality](#join-order-and-cardinality)
- [Aggregations](#aggregations)
- [CTE materialization (PostgreSQL 12+)](#cte-materialization-postgresql-12)
- [Anti-patterns](#anti-patterns)
- [Stats and maintenance (PostgreSQL)](#stats-and-maintenance-postgresql)
- [Warehouse-specific levers](#warehouse-specific-levers)
- [Pitfalls](#pitfalls)
- [Interview & trick questions (data engineering)](#interview--trick-questions-data-engineering)

# Performance tuning

Tune SQL for **predictable pipeline runtime**: selective predicates, correct joins, fresh stats, and plans that match how the engine stores data (partitions, clusters, indexes).

**See also:** [indexes](07-indexes.md), [DQL](03-dql.md), [window functions](06-window-functions.md).

---

## EXPLAIN (PostgreSQL)

```sql
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT)
SELECT customer_id, SUM(amount)
FROM staging.orders
WHERE order_ts >= CURRENT_DATE - INTERVAL '30 days'
GROUP BY customer_id;
```

`ANALYZE` runs the query and shows actual row counts and buffer hits—your ground truth for slow pipeline steps.

Read for: **Seq Scan** on huge tables, **nested loop** with large inner sides, **rows estimate vs actual** mismatch (stale stats).

---

## Predicate pushdown habits

```sql
-- Good: filter before join
SELECT o.order_id, c.region
FROM staging.orders o
JOIN staging.customers c ON c.customer_id = o.customer_id
WHERE o.order_ts >= DATE '2026-01-01';
```

Filter the large fact on `order_ts` before the join so fewer rows participate in the hash or nested loop.

```sql
-- Bad for partition pruning: function on partition column
WHERE DATE(order_ts) = DATE '2026-01-01';
-- Better:
WHERE order_ts >= TIMESTAMP '2026-01-01'
  AND order_ts <  TIMESTAMP '2026-01-02';
```

Range on the raw timestamp column lets partition pruning and indexes work; wrapping the column in `DATE()` often defeats them.

---

## Join order and cardinality

```sql
-- Shrink driving set first in a CTE when one side is tiny
WITH recent_orders AS (
  SELECT * FROM staging.orders
  WHERE order_ts >= CURRENT_DATE - 7
)
SELECT r.order_id, p.product_name
FROM recent_orders r
JOIN staging.order_lines ol ON ol.order_id = r.order_id
JOIN staging.products p ON p.product_id = ol.product_id;
```

Narrow the fact set in a CTE first so later joins process thousands of rows, not the full history.

Validate **one-to-many** direction: facts should not multiply when attaching dimensions on unique keys.

---

## Aggregations

```sql
-- Pre-filter before GROUP BY
SELECT customer_id, SUM(amount)
FROM staging.orders
WHERE status = 'paid'
GROUP BY customer_id;
```

`WHERE status = 'paid'` shrinks input rows before aggregation—cheaper than `HAVING` on unpaid rows after grouping.

Use approximate distinct (`APPROX_COUNT_DISTINCT` in Snowflake/BQ) for huge cardinality sketches when exact count is unnecessary.

---

## CTE materialization (PostgreSQL 12+)

```sql
WITH big AS MATERIALIZED (
  SELECT * FROM staging.events WHERE event_ts >= CURRENT_DATE - 1
)
SELECT event_type, COUNT(*) FROM big GROUP BY event_type;
```

`MATERIALIZED` scans yesterday’s events once—useful when the CTE is referenced multiple times.

```sql
WITH cheap AS NOT MATERIALIZED (
  SELECT * FROM staging.config WHERE active
)
SELECT * FROM staging.orders o JOIN cheap c ON c.region = o.region;
```

`NOT MATERIALIZED` lets the planner fold a tiny config CTE into the outer query for better pushdown.

Force materialization when a CTE is scanned multiple times; avoid when it blocks pushdown.

---

## Anti-patterns

| Symptom | Typical cause | Fix |
|---------|---------------|-----|
| Full table scan | No selective `WHERE`, wrong type cast | Range on indexed/partition column |
| Exploding row count | Join on non-unique key | Dedupe dimension or use `QUALIFY`/window |
| Sort spills to disk | Large `ORDER BY` without limit | Sort after filter; increase `work_mem` cautiously |
| Slow `OFFSET` | Deep pages | Keyset pagination |

```sql
-- Keyset instead of OFFSET
SELECT * FROM staging.events
WHERE (event_ts, event_id) < (:cursor_ts, :cursor_id)
ORDER BY event_ts DESC, event_id DESC
LIMIT 100;
```

Keyset pagination uses the last seen tuple as a cursor—constant-time pages on indexed sort keys.

---

## Stats and maintenance (PostgreSQL)

```sql
ANALYZE staging.orders;
VACUUM (ANALYZE) staging.orders;  -- after large DELETE/UPDATE
```

Run after heavy DML so planners see current row counts and dead tuple bloat is reclaimed.

---

## Warehouse-specific levers

- **Snowflake:** warehouse size, clustering, `QUERY_PROFILE`, result caching (same query fingerprint).
- **BigQuery:** partition filter required, slot contention, bytes scanned in job info.
- **Spark SQL:** shuffle partitions, broadcast join hints for small dims (use sparingly).

---

## Pitfalls

- **`SELECT *` in production paths** scans extra columns in columnar stores.
- **Correlated subqueries** in SELECT list on large facts—rewrite to join or window.
- **Tuning without measurement**—always capture before/after plan or job metrics.

---

## Interview & trick questions (data engineering)

### Interview questions

**1. Walk through how you’d debug a slow incremental model query.**  
**Answer:** `EXPLAIN (ANALYZE, BUFFERS)`, check seq vs index scan, row estimates vs actual, filters on partition keys, join order/cardinality, stale stats (`ANALYZE`), missing selective predicate pushdown.

**2. What is predicate pushdown and a common failure mode?**  
**Answer:** Filter applied as early as possible (partition prune, index scan). Failure: filter on wrapped column (`DATE(ts)`), OR across partitions, or join before filter bloating rows.

**3. Why is `SELECT *` expensive in columnar warehouses?**  
**Answer:** Scans all columns’ micro-partitions/bytes—wide rows multiply cost. Select only needed columns in marts and BI.

**4. Keyset vs offset pagination at scale?**  
**Answer:** Keyset uses indexed cursor; `OFFSET N` skips N rows physically—cost grows with page depth.

### Trick questions

**1. “Seq scan is always bad—we added indexes until it index-scanned.”**  
**Answer:** Seq scans are correct when most of table is read or table is tiny; wrong index can be slower. Read costs and row counts, not scan type alone.

**2. “Making the CTE `MATERIALIZED` fixed performance.”**  
**Answer:** Materialize can help or hurt—spills work to disk, blocks pushdown. PostgreSQL 12+ inlining changed behavior; always measure both plans.
