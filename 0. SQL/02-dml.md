## Table of Contents

- [INSERT](#insert)
- [INSERT … ON CONFLICT (PostgreSQL upsert)](#insert-on-conflict-postgresql-upsert)
- [MERGE (SQL standard / Snowflake / SQL Server)](#merge-sql-standard-snowflake-sql-server)
- [UPDATE](#update)
- [DELETE](#delete)
- [Incremental replace pattern](#incremental-replace-pattern)
- [TRUNCATE (fast empty, not logged row-by-row)](#truncate-fast-empty-not-logged-row-by-row)
- [Pitfalls](#pitfalls)

# DML — data manipulation

DML loads, corrects, and removes rows in staging and warehouse tables. Patterns below focus on **idempotent loads** and **safe updates** in pipeline jobs.

**See also:** [transactions](08-transactions.md), [DDL CTAS](01-ddl.md), [performance](13-performance-tuning.md).

---

## INSERT

```sql
INSERT INTO staging.customers (customer_id, email, updated_at)
VALUES (1001, 'user@example.com', NOW());
```

Single-row inserts suit fixes and seed data; production pipelines usually bulk-load from queries or files.

```sql
-- Bulk insert from query (typical ETL step)
INSERT INTO analytics.fact_orders (order_id, customer_id, amount, order_date)
SELECT order_id, customer_id, amount, DATE(order_ts)
FROM staging.orders
WHERE order_ts >= CURRENT_DATE - INTERVAL '1 day';
```

Insert-select is the core incremental pattern: transform in SQL, land only the slice you need into the mart.

```sql
-- Multi-row values (batch API loads)
INSERT INTO staging.events (user_id, event_type, event_ts)
VALUES
  (1, 'login',  NOW()),
  (2, 'purchase', NOW());
```

Multi-value INSERT reduces round trips from small app or API batches before you merge into larger loads.

---

## INSERT … ON CONFLICT (PostgreSQL upsert)

```sql
INSERT INTO analytics.dim_customer AS d (customer_id, email, valid_from)
VALUES (1001, 'new@example.com', CURRENT_DATE)
ON CONFLICT (customer_id) DO UPDATE
SET
  email      = EXCLUDED.email,
  valid_from = LEAST(d.valid_from, EXCLUDED.valid_from),
  updated_at = NOW();
```

Upsert makes dimension reloads idempotent: same natural key updates in place instead of failing or duplicating.

---

## MERGE (SQL standard / Snowflake / SQL Server)

```sql
-- Illustrative MERGE into a slowly changing snapshot
MERGE INTO analytics.dim_product AS t
USING staging.product_delta AS s
ON t.product_id = s.product_id
WHEN MATCHED AND s.op = 'U' THEN
  UPDATE SET product_name = s.product_name, updated_at = s.load_ts
WHEN MATCHED AND s.op = 'D' THEN
  DELETE
WHEN NOT MATCHED AND s.op IN ('I', 'U') THEN
  INSERT (product_id, product_name, updated_at)
  VALUES (s.product_id, s.product_name, s.load_ts);
```

CDC-style `op` columns map cleanly to MERGE branches—one statement applies inserts, updates, and deletes from a delta feed.

**PostgreSQL 15+** supports `MERGE`; older versions use `ON CONFLICT` or `DELETE` + `INSERT`.

---

## UPDATE

```sql
UPDATE staging.orders o
SET status = 'shipped'
FROM staging.shipments s
WHERE s.order_id = o.order_id
  AND s.shipped_at IS NOT NULL
  AND o.status = 'pending';
```

PostgreSQL `UPDATE ... FROM` joins a driver table to enrich the rows you change—common for status sync from another staging table.

```sql
-- Always constrain updates—avoid table-wide fixes without a predicate
UPDATE analytics.fact_sales
SET currency = 'USD'
WHERE currency IS NULL
  AND sale_date >= DATE '2024-01-01';
```

Bounded predicates limit blast radius when correcting bad loads and keep updates partition-friendly.

---

## DELETE

```sql
-- Partition-style delete: drop a day of bad data before reload
DELETE FROM staging.events
WHERE event_ts >= TIMESTAMP '2026-01-01'
  AND event_ts <  TIMESTAMP '2026-01-02';
```

Half-open time ranges delete exactly one day without edge duplicates—pair with re-insert for idempotent day replays.

```sql
-- Anti-join delete: remove orphans
DELETE FROM staging.order_lines ol
WHERE NOT EXISTS (
  SELECT 1 FROM staging.orders o WHERE o.order_id = ol.order_id
);
```

Orphan cleanup preserves referential integrity when FKs are not enforced on staging.

---

## Incremental replace pattern

```sql
BEGIN;
DELETE FROM analytics.daily_revenue
WHERE revenue_date = CURRENT_DATE - 1;

INSERT INTO analytics.daily_revenue
SELECT DATE(order_ts), SUM(amount)
FROM staging.orders
WHERE DATE(order_ts) = CURRENT_DATE - 1
GROUP BY 1;
COMMIT;
```

Delete-then-insert for one business date inside a transaction yields a clean re-run: readers see either the old or the new day, not a half-updated aggregate.

---

## TRUNCATE (fast empty, not logged row-by-row)

```sql
TRUNCATE TABLE staging.bulk_load_buffer;
-- TRUNCATE staging.events RESTART IDENTITY CASCADE;  -- resets serials, drops dependents
```

TRUNCATE is the fast reset for scratch buffers between load attempts; use CASCADE only when you intend to wipe dependent objects.

---

## Pitfalls

- **`UPDATE`/`DELETE` without `WHERE`** in automation scripts—use guard predicates or row limits in ad hoc tools.
- **Upsert race conditions:** unique constraint must match conflict keys used in `ON CONFLICT`.
- **MERGE semantics** differ by engine (matched-only updates, error on multiple matches).
