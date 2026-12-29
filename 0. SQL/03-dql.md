## Table of Contents

- [Statement shape](#statement-shape)
- [SELECT and DISTINCT](#select-and-distinct)
- [WHERE — comparisons and logic](#where-comparisons-and-logic)
- [Pattern match: LIKE and ILIKE](#pattern-match-like-and-ilike)
- [IN and lists](#in-and-lists)
- [ORDER BY and LIMIT](#order-by-and-limit)
- [Aggregates](#aggregates)
- [GROUP BY and HAVING](#group-by-and-having)
- [CASE and conditionals](#case-and-conditionals)
- [NULL handling](#null-handling)
- [Date and time](#date-and-time)
- [Set operations: UNION vs UNION ALL](#set-operations-union-vs-union-all)
- [Sampling and row filters (warehouses)](#sampling-and-row-filters-warehouses)
- [Pitfalls](#pitfalls)
- [Interview & trick questions (data engineering)](#interview--trick-questions-data-engineering)

# DQL — querying and analysis SQL

Reference for **SELECT**-heavy work: profiling sources, validating loads, and ad hoc analysis. Examples use **PostgreSQL**; `ILIKE` and `DISTINCT ON` are Postgres-specific—use `LOWER(col) LIKE` or window dedupe elsewhere.

**See also:** [joins](04-joins.md), [subqueries & CTEs](05-subqueries.md), [window functions](06-window-functions.md).

---

## Statement shape

```sql
SELECT col1, col2                    -- 5 projection
FROM   schema.table AS t             -- 1 source
WHERE  col1 IS NOT NULL              -- 2 row filter (before groups)
GROUP BY col1                        -- 3 aggregation groups
HAVING COUNT(*) > 1                  -- 4 filter on aggregates
ORDER BY col2 DESC                   -- 6 sort
LIMIT 100 OFFSET 0;                  -- 7 page (OFFSET costly at scale)
```

Execution order is **not** top-to-bottom in the text (see numbered comments): `FROM` → `WHERE` → `GROUP BY` → `HAVING` → `SELECT` → `ORDER BY` → `LIMIT`/`OFFSET`. `HAVING` is for group-level gates only.

---

## SELECT and DISTINCT

```sql
SELECT order_id, customer_id, amount
FROM staging.orders
WHERE order_ts >= CURRENT_DATE - INTERVAL '7 days';
```

A time-bounded slice is the default first probe on any fact table—validates freshness and row counts before deeper QA.

```sql
SELECT DISTINCT customer_id FROM staging.orders;           -- unique customers with orders
SELECT COUNT(DISTINCT customer_id) FROM staging.orders;    -- count unique
```

`DISTINCT` lists keys; `COUNT(DISTINCT)` summarizes cardinality for dashboards and data profiling.

```sql
-- PostgreSQL: keep one row per key without a subquery
SELECT DISTINCT ON (customer_id)
  customer_id, email, updated_at
FROM staging.customers
ORDER BY customer_id, updated_at DESC;
```

`DISTINCT ON` picks the winning row per key via `ORDER BY`—handy for “latest record per entity” without a window.

---

## WHERE — comparisons and logic

```sql
SELECT * FROM staging.orders
WHERE amount > 100
  AND status IN ('paid', 'shipped')
  AND order_ts BETWEEN DATE '2026-01-01' AND DATE '2026-01-31';
```

Combining range, set, and comparison filters mirrors how analysts slice cohorts and reporting windows.

```sql
SELECT * FROM staging.events
WHERE (event_type = 'purchase' OR event_type = 'refund')
  AND NOT (user_id IS NULL);
```

Parentheses control precedence so OR branches do not accidentally broaden AND logic.

```sql
-- Three-valued logic: NULL fails most predicates
SELECT * FROM staging.customers WHERE email IS NULL;         -- unknown emails
SELECT * FROM staging.customers WHERE email IS NOT NULL;
```

Explicit `IS NULL` / `IS NOT NULL` avoids the trap that `= NULL` never matches—critical for quality checks.

---

## Pattern match: LIKE and ILIKE

```sql
SELECT * FROM staging.customers WHERE email LIKE '%@corp.com';
SELECT * FROM staging.customers WHERE phone LIKE '415-%';    -- prefix
SELECT * FROM staging.skus WHERE sku LIKE 'AB__12';         -- _ = one char
```

`%` and `_` encode suffix, prefix, and fixed-width patterns for light string validation without regex.

```sql
-- PostgreSQL: case-insensitive
SELECT * FROM staging.customers WHERE email ILIKE '%GMAIL%';
```

`ILIKE` skips manual `LOWER()` when hunting inconsistent casing in user-entered fields.

Escape wildcards when matching literals: `LIKE '%100\%%' ESCAPE '\'`.

---

## IN and lists

```sql
SELECT * FROM staging.orders
WHERE region IN ('US', 'CA', 'MX');
```

`IN` is readable shorthand for a small discrete allowlist—common for region or status filters.

```sql
-- NULL in IN list: still unknown semantics
WHERE status IN ('open', NULL);  -- does not match NULL status rows
```

A NULL member in the list does not mean “match NULL status”—use `IS NULL` separately or prefer `EXISTS`.

---

## ORDER BY and LIMIT

```sql
SELECT order_id, amount
FROM staging.orders
ORDER BY amount DESC, order_id ASC
LIMIT 50;
```

Top-N by metric with a tie-breaker column gives stable, inspectable samples for spot checks.

```sql
-- Stable paging: tie-break with unique key
SELECT * FROM staging.events
ORDER BY event_ts DESC, event_id DESC
LIMIT 1000 OFFSET 2000;  -- prefer keyset paging in production APIs
```

Offset paging is fine for small pages; deep offsets scan skipped rows—keyset paging scales better on large facts.

---

## Aggregates

```sql
SELECT
  DATE_TRUNC('month', order_ts) AS month,
  COUNT(*) AS orders,
  SUM(amount) AS revenue,
  AVG(amount) AS avg_order,
  MIN(amount),
  MAX(amount),
  STDDEV_POP(amount) AS spread
FROM staging.orders
GROUP BY 1;
```

`GROUP BY 1` (or `1, 2`, …) means group by the **1st (and 2nd, …) expression in the `SELECT` list**—positional shorthand, not the literal number `1`.

Monthly rollups with spread (stddev) show whether averages hide outliers—useful before trusting a single KPI.

```sql
-- Percentile (PostgreSQL)
SELECT
  region,
  PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY amount) AS median_amount
FROM staging.orders
GROUP BY region;
```

Median by region resists skew from a few huge orders better than mean alone.

---

## GROUP BY and HAVING

```sql
SELECT customer_id, COUNT(*) AS order_count, SUM(amount) AS spend
FROM staging.orders
GROUP BY customer_id
HAVING SUM(amount) > 5000;           -- filter groups, not rows
```

`HAVING` keeps only heavy spenders after aggregation—WHERE cannot filter on `SUM(amount)` before grouping.

All non-aggregated SELECT columns must appear in `GROUP BY` (or be functionally dependent in engines that allow it).

---

## CASE and conditionals

```sql
SELECT
  order_id,
  CASE
    WHEN amount >= 1000 THEN 'high'
    WHEN amount >= 100  THEN 'medium'
    ELSE 'low'
END AS value_tier
FROM staging.orders;
```

Bucketed labels turn continuous amounts into segments for reporting without a separate lookup table.

```sql
-- Pivot-style conditional aggregate
SELECT
  DATE_TRUNC('week', order_ts) AS week,
  SUM(CASE WHEN channel = 'web' THEN amount ELSE 0 END) AS web_revenue,
  SUM(CASE WHEN channel = 'app' THEN amount ELSE 0 END) AS app_revenue
FROM staging.orders
GROUP BY 1;
```

Conditional sums build a simple pivot: one row per week with channel columns side by side.

---

## NULL handling

```sql
SELECT COALESCE(phone, backup_phone, 'unknown') AS phone_display FROM staging.customers;
SELECT NULLIF(TRIM(email), '') AS email_clean FROM staging.customers;  -- '' -> NULL
```

`COALESCE` chains fallbacks for display; `NULLIF` normalizes empty strings to NULL so counts and joins behave consistently.

```sql
SELECT COUNT(*) AS rows, COUNT(email) AS rows_with_email  -- COUNT(col) ignores NULLs
FROM staging.customers;
```

Comparing `COUNT(*)` to `COUNT(email)` quickly measures completeness of a column.

---

## Date and time

```sql
SELECT
  order_ts AT TIME ZONE 'UTC' AT TIME ZONE 'America/Los_Angeles' AS local_ts,
  DATE_TRUNC('day', order_ts) AS order_day,
  EXTRACT(DOW FROM order_ts) AS day_of_week
FROM staging.orders;
```

Convert once in SQL for local reporting while keeping storage in UTC; truncation aligns events to reporting grains.

Store **UTC** in `TIMESTAMPTZ`; convert for reporting in the query or BI layer.

---

## Set operations: UNION vs UNION ALL

```sql
-- UNION removes duplicate rows (sort/hash cost)
SELECT customer_id FROM staging.orders_2024
UNION
SELECT customer_id FROM staging.orders_2025;
```

`UNION` dedupes across years when you need the set of customers who ordered in either period.

```sql
-- UNION ALL keeps duplicates—preferred for stack-and-keep loads
SELECT * FROM staging.events_mobile
UNION ALL
SELECT * FROM staging.events_web;
```

`UNION ALL` stacks homogenous feeds without dedupe cost—typical when sources are disjoint by design.

`INTERSECT` / `EXCEPT` are useful for reconciliation checks between two snapshots.

---

## Sampling and row filters (warehouses)

```sql
-- Snowflake
SELECT * FROM analytics.fact_events SAMPLE (1);  -- ~1% sample

-- PostgreSQL
SELECT * FROM staging.events TABLESAMPLE SYSTEM (1);
```

Table sampling approximates distribution on huge tables when full scans are too expensive for exploratory SQL.

**Snowflake `QUALIFY`** filters on window results without a subquery wrapper—see [window-functions](06-window-functions.md).

---

## Pitfalls

- `**SELECT *` in production views** breaks when columns are added—name columns explicitly in curated layers.
- `**HAVING` without need:** prefer `WHERE` on raw rows when possible (cheaper).
- `**OFFSET` pagination** on huge tables—use keyset (`WHERE id > :cursor`).

---

## Interview & trick questions (data engineering)

### Interview questions

**1. `WHERE` vs `HAVING`—where do you filter in aggregate pipelines?**  
**Answer:** `WHERE` drops rows before aggregation (cheaper). `HAVING` filters groups after `GROUP BY`. Put time windows and partition keys in `WHERE`; use `HAVING` only for conditions on aggregates (e.g. `SUM(amount) > 1000`).

**2. Why do DE jobs prefer `UNION ALL` over `UNION`?**  
**Answer:** `UNION` dedupes with a sort/hash pass—expensive at scale. `UNION ALL` stacks disjoint feeds (e.g. `events_mobile` + `events_web`) when you know sources don’t overlap or dedupe happens later.

**3. How do NULLs affect `COUNT(*)`, `COUNT(col)`, and `AVG(col)`?**  
**Answer:** `COUNT(*)` counts rows including NULLs. `COUNT(col)` ignores NULL `col`. `AVG` ignores NULL inputs—can hide missing data; use `COUNT` of non-nulls in QA.

**4. How do you paginate event exports without killing the warehouse?**  
**Answer:** Keyset pagination on indexed `(event_ts, event_id)` with `WHERE (event_ts, event_id) > (:ts, :id)`—not `OFFSET` on billions of rows.

### Trick questions

**1. “`SELECT COUNT(DISTINCT user_id)` equals unique users this month.”**  
**Answer:** Only if `user_id` is never NULL and one row per user per grain. Shared accounts, bots, NULLs, and multiple rows per user break the story—define grain explicitly.

**2. “`WHERE status IN ('open', NULL)` finds open and unknown.”**  
**Answer:** `IN` never matches NULL; unknown status needs `status IS NULL OR status = 'open'`.
