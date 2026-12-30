## Table of Contents

- [Scalar subquery](#scalar-subquery)
- [Subquery in FROM (derived table)](#subquery-in-from-derived-table)
- [IN / NOT IN](#in-not-in)
- [EXISTS / NOT EXISTS](#exists-not-exists)
- [CTE — WITH (single statement)](#cte-with-single-statement)
- [Chained CTEs for ETL readability](#chained-ctes-for-etl-readability)
- [Recursive CTE (hierarchies)](#recursive-cte-hierarchies)
- [CTE vs subquery vs temp table](#cte-vs-subquery-vs-temp-table)
- [LATERAL (correlated FROM)](#lateral-correlated-from)
- [Pitfalls](#pitfalls)
- [Interview & trick questions (data engineering)](#interview--trick-questions-data-engineering)

# Subqueries and CTEs

Nested queries and **common table expressions (CTEs)** break complex pipeline logic into readable steps. In modern warehouses, prefer CTEs over opaque nested subqueries in FROM clauses.

**See also:** [DQL](03-dql.md), [joins](04-joins.md), [window functions](06-window-functions.md).

---

## Scalar subquery

```sql
SELECT
  order_id,
  amount,
  (SELECT AVG(amount) FROM staging.orders) AS overall_avg
FROM staging.orders;
```

A scalar subquery adds one global benchmark column to every row—fine for small tables, watch cost on huge scans.

```sql
-- Correlated: per-customer average comparison
SELECT o.order_id, o.amount
FROM staging.orders o
WHERE o.amount > (
  SELECT AVG(o2.amount)
  FROM staging.orders o2
  WHERE o2.customer_id = o.customer_id
);
```

Correlated subqueries recompute per outer row—expresses “above this customer’s average” without a self-join upfront.

---

## Subquery in FROM (derived table)

```sql
SELECT customer_id, total_spend
FROM (
  SELECT customer_id, SUM(amount) AS total_spend
  FROM staging.orders
  GROUP BY customer_id
) t
WHERE total_spend > 10000;
```

Aggregate in an inner query, filter on the alias outside—`HAVING` could work too; derived table keeps the threshold obvious.

---

## IN / NOT IN

```sql
SELECT * FROM staging.customers
WHERE customer_id IN (
  SELECT DISTINCT customer_id FROM staging.orders WHERE order_ts >= CURRENT_DATE - 30
);
```

`IN` with a distinct subquery lists active customers—readable membership test for recent activity.

```sql
-- NOT IN + NULL trap: if subquery returns NULL, result may be empty
SELECT * FROM staging.products
WHERE product_id NOT IN (
  SELECT product_id FROM staging.discontinued WHERE product_id IS NOT NULL
);
-- Prefer NOT EXISTS for safety
```

Filtering NULLs inside the subquery avoids the NOT IN NULL trap that can empty the whole result.

---

## EXISTS / NOT EXISTS

```sql
SELECT c.*
FROM staging.customers c
WHERE EXISTS (
  SELECT 1
  FROM staging.orders o
  WHERE o.customer_id = c.customer_id
    AND o.status = 'paid'
);
```

`EXISTS` checks paid-order membership without duplicating customer columns from a join.

```sql
SELECT p.*
FROM staging.products p
WHERE NOT EXISTS (
  SELECT 1 FROM staging.order_lines ol WHERE ol.product_id = p.product_id
);
```

Products never sold surface as catalog gaps or stale SKU candidates.

---

## CTE — WITH (single statement)

```sql
WITH daily AS (
  SELECT
    DATE_TRUNC('day', order_ts) AS order_day,
    customer_id,
    SUM(amount) AS revenue
  FROM staging.orders
  GROUP BY 1, 2
),
ranked AS (
  SELECT
    *,
    ROW_NUMBER() OVER (
      PARTITION BY order_day
      ORDER BY revenue DESC
    ) AS revenue_rank
  FROM daily
)
SELECT order_day, customer_id, revenue
FROM ranked
WHERE revenue_rank <= 10;  -- top 10 customers per day
```

Named CTEs chain roll-up then rank—easier to debug than one nested SELECT.

```sql
-- Break a messy join into named steps
WITH clean_orders AS (
  SELECT * FROM staging.orders WHERE status <> 'cancelled'
),
enriched AS (
  SELECT o.*, c.region
  FROM clean_orders o
  LEFT JOIN staging.customers c USING (customer_id)
)
SELECT region, SUM(amount) FROM enriched GROUP BY region;
```

Filter cancelled rows once upstream so downstream joins and sums stay clean.

---

## Chained CTEs for ETL readability

```sql
WITH src AS (
  SELECT * FROM raw.events WHERE ingested_at >= CURRENT_DATE
),
deduped AS (
  SELECT DISTINCT ON (event_id) *
  FROM src
  ORDER BY event_id, ingested_at DESC
),
typed AS (
  SELECT
    event_id,
    user_id,
    (payload->>'amount')::NUMERIC(12,2) AS amount
  FROM deduped
)
INSERT INTO staging.events (event_id, user_id, amount)
SELECT event_id, user_id, amount FROM typed;
```

CTE pipeline documents ingest stages in order: slice, dedupe, cast, then load—readable in code review.

---

## Recursive CTE (hierarchies)

```sql
WITH RECURSIVE org AS (
  -- ANCHOR: where to start (roots)
  SELECT employee_id, manager_id, 1 AS depth
  FROM staging.employees
  WHERE manager_id IS NULL
  UNION ALL
  -- RECURSIVE: add children of rows already in org
  SELECT e.employee_id, e.manager_id, org.depth + 1
  FROM staging.employees e
  JOIN org ON e.manager_id = org.employee_id
)
SELECT * FROM org;
```

Anchor rows are roots; recursive part walks children—builds org trees and bill-of-materials in pure SQL.

**One-line interview answer:** A recursive CTE walks **parent–child hierarchies** (org, BOM, paths) with **anchor + recursive member until no new rows**, and you **cap depth / detect cycles** in production.

**Snowflake / SQL Server:** similar `WITH RECURSIVE` support; **Spark SQL:** limited—use graph APIs or iterative jobs for deep hierarchies.

---

## CTE vs subquery vs temp table

| Pattern | When |
|--------|------|
| CTE | Readable multi-step SELECT in one job |
| Temp table | Materialize intermediate result for reuse across statements |
| Subquery in FROM | Small derived tables; one-off |

PostgreSQL **does not** guarantee CTE optimization fences in recent versions (`MATERIALIZED` / `NOT MATERIALIZED` can be specified)—see [performance-tuning](13-performance-tuning.md).

---

## LATERAL (correlated FROM)

```sql
SELECT c.customer_id, recent.order_id, recent.amount
FROM staging.customers c
JOIN LATERAL (
  SELECT order_id, amount
  FROM staging.orders o
  WHERE o.customer_id = c.customer_id
  ORDER BY order_ts DESC
  LIMIT 3
) recent ON TRUE;  -- last 3 orders per customer
```

`LATERAL` runs the subquery per customer with its own `LIMIT`—top-N per group without a full window pass.

---

## Pitfalls

- **Correlated subqueries** in SELECT list run per row—can be slow; consider joins or windows.
- **`NOT IN` and NULLs**—use `NOT EXISTS`.
- **Deep CTE chains** without selective predicates—push filters into the earliest CTE possible.

---

## Interview & trick questions (data engineering)

### Interview questions

**1. `NOT IN` vs `NOT EXISTS`—which do you use for anti-joins and why?**  
**Answer:** Prefer `NOT EXISTS`. `NOT IN` returns unknown (filters nothing) if the subquery yields any NULL in the compared column. `NOT EXISTS` handles NULLs safely.

**2. When are CTEs better than nested subqueries in pipeline SQL?**  
**Answer:** Readability, named stages (`deduped`, `enriched`), and reuse within one statement. Push date filters into the earliest CTE to limit scan size—don’t rely on “optimization fence” myths without measuring your engine.

**3. What problem does a recursive CTE solve for DE?**  
**Answer:** Hierarchies: org trees, BOM explosions, folder paths. Anchor + recursive member until fixpoint; cap depth or cycle-detect in production.

**4. CTE vs temp table vs materialized table?**  
**Answer:** CTE: single-query, no persistence. Temp table: session-scoped materialization for multi-step scripts or probe cardinality. Mart table/MV: shared, scheduled refresh for BI SLAs.

### Trick questions

**1. “This scalar subquery in the SELECT list is fine—it’s only one column.”**  
**Answer:** It may execute per output row—O(n²) on facts. Rewrite to `JOIN` or window when the same lookup repeats.

**2. “`WHERE id NOT IN (SELECT parent_id FROM …)` excluded all orphans correctly.”**  
**Answer:** If `parent_id` has NULLs, `NOT IN` can return no rows at all. Use `NOT EXISTS`.
