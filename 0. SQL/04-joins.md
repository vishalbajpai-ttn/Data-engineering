## Table of Contents

- [INNER JOIN](#inner-join)
- [LEFT OUTER JOIN](#left-outer-join)
- [RIGHT OUTER JOIN](#right-outer-join)
- [FULL OUTER JOIN](#full-outer-join)
- [CROSS JOIN](#cross-join)
- [Semi and anti joins (pipeline idioms)](#semi-and-anti-joins-pipeline-idioms)
- [Join predicates beyond equality](#join-predicates-beyond-equality)
- [Pitfalls](#pitfalls)
- [Interview & trick questions (data engineering)](#interview--trick-questions-data-engineering)

# Joins

Joins combine entities for enrichment, fact-dimension loads, and reconciliation. Always be explicit about **join keys**, **cardinality**, and **NULL** behavior from outer joins.

**Visual primer (Venn diagrams per join type):** [SQL Joins Venn Diagram — Visual Join Breakdown](https://red9.com/blog/sql-joins-venn-diagram/#visual-join-breakdown) — useful when mapping INNER / LEFT / RIGHT / FULL to “which rows survive.” Treat diagrams as intuition; the **ON** predicate and NULL rules from this doc are what you execute in pipelines.

**See also:** [DQL](03-dql.md), [subqueries](05-subqueries.md).

---

## INNER JOIN

```sql
SELECT o.order_id, o.amount, c.email
FROM staging.orders o
INNER JOIN staging.customers c
  ON c.customer_id = o.customer_id;
```

Inner join returns only orders with a matching customer—use when orphan facts should be excluded from the result.

```sql
-- Multi-table (star schema style)
SELECT
  o.order_id,
  p.product_name,
  d.calendar_date
FROM staging.orders o
JOIN staging.order_lines ol ON ol.order_id = o.order_id
JOIN staging.products p ON p.product_id = ol.product_id
JOIN analytics.dim_date d ON d.date_key = DATE(o.order_ts);
```

In SQL, bare `JOIN` means **`INNER JOIN`**. Every table is inner-joined to the others: a row appears only if it matches **all** `ON` conditions (orders without lines, lines without products, or dates missing from `dim_date` are dropped). Use `LEFT` / `RIGHT` / `FULL` explicitly when you need to keep non-matching rows.

Chaining facts → bridge → dimensions is the classic star join path for enriched facts or flat exports.

---

## LEFT OUTER JOIN

```sql
-- Keep all orders even if customer row is missing (data quality check)
SELECT o.order_id, c.email
FROM staging.orders o
LEFT JOIN staging.customers c
  ON c.customer_id = o.customer_id
WHERE c.customer_id IS NULL;  -- orders with no matching customer
```

Left join plus `WHERE dim.key IS NULL` is the anti-join pattern for orphan facts—primary DQ check after loads.

```sql
SELECT o.order_id, COALESCE(s.discount, 0) AS discount
FROM staging.orders o
LEFT JOIN staging.promotions s
  ON s.order_id = o.order_id;  -- NULL discount when no promotion
```

Outer join optional attributes, then `COALESCE` in the SELECT so missing matches appear as zero or default—not dropped rows.

---

## RIGHT OUTER JOIN

```sql
-- Rare in practice; rewrite as LEFT JOIN for readability
SELECT c.customer_id, o.order_id
FROM staging.orders o
RIGHT JOIN staging.customers c
  ON c.customer_id = o.customer_id;
-- Equivalent:
-- FROM staging.customers c LEFT JOIN staging.orders o ...
```

Right join preserves every customer; flipping to LEFT JOIN from the preserved table is the style most teams standardize on.

---

## FULL OUTER JOIN

```sql
-- Reconcile two systems: keys in either source
SELECT
  COALESCE(a.id, b.id) AS id,
  a.val AS system_a_val,
  b.val AS system_b_val
FROM system_a a
FULL OUTER JOIN system_b b
  ON a.id = b.id
WHERE a.val IS DISTINCT FROM b.val;  -- mismatches only (PostgreSQL)
```

Full outer join surfaces keys present on only one side or with differing values—ideal for system-to-system reconciliation.

---

## CROSS JOIN

```sql
-- Generate a date spine × product grid (small dimension tables only)
SELECT d.dt, p.product_id
FROM analytics.dim_date d
CROSS JOIN staging.products p
WHERE d.dt BETWEEN DATE '2026-01-01' AND DATE '2026-01-07';
```

Cross join builds every combination of small dimensions—useful for dense grids, calendars, or filling sparse series.

---

## Semi and anti joins (pipeline idioms)

```sql
-- Semi join: rows in A with a match in B (use EXISTS or IN)
SELECT o.*
FROM staging.orders o
WHERE EXISTS (
  SELECT 1 FROM staging.shipments s WHERE s.order_id = o.order_id
);
```

`EXISTS` stops at the first match—often cheaper than joining when you only need a yes/no per order.

```sql
-- Anti join: rows in A with no match in B
SELECT o.*
FROM staging.orders o
LEFT JOIN staging.shipments s ON s.order_id = o.order_id
WHERE s.order_id IS NULL;
```

Same orphan logic as the customer example: facts without shipments for fulfillment gap analysis.

---

## Join predicates beyond equality

```sql
-- Interval overlap (sessions)
SELECT a.user_id, a.session_start, b.session_start AS overlap_start
FROM staging.sessions a
JOIN staging.sessions b
  ON a.user_id = b.user_id
 AND a.session_start < b.session_end
 AND b.session_start < a.session_end
 AND a.session_id <> b.session_id;
```

Overlap joins use inequalities on start/end—common for session collision, scheduling, and range events.

**As-of join:** for each event, attach the reference row that was true at that moment—usually **the latest update on or before the event time** (e.g. FX rate at trade time when rates change only a few times per day, not at every trade timestamp).

```sql
-- As-of join pattern (nearest prior event)—often clearer with window functions
SELECT *
FROM staging.trades t
JOIN staging.fx_rates r
  ON r.currency = t.currency
 AND r.rate_ts = (
   SELECT MAX(r2.rate_ts)
   FROM staging.fx_rates r2
   WHERE r2.currency = t.currency AND r2.rate_ts <= t.trade_ts
 );
```

The scalar subquery computes `MAX(rate_ts)` where `rate_ts <= trade_ts`, then joins on that timestamp—same rule as “last rate tick still in effect when the trade happened.” See [window functions](06-window-functions.md) for `ROW_NUMBER` / `LATERAL` versions that scale better on large data.

---

## Pitfalls

### Join fan-out

Joining on a **non-unique** key multiplies rows (one fact row × many dim rows), so `SUM(revenue)` inflates. Common with fact-to-fact joins on `user_id` / `order_id` without line-level keys, or duplicate keys on a dimension. Check dims with `HAVING COUNT(*) > 1`; join at the right grain or dedupe staging; reconcile row counts before vs after join. `LEFT JOIN` does not prevent fan-out.

```sql
SELECT customer_key, COUNT(*) FROM analytics.dim_customer
GROUP BY customer_key HAVING COUNT(*) > 1;
```

### Filtering outer joins

On `LEFT JOIN`, filters on the **optional** (right) table in `WHERE` drop preserved rows when the right side is NULL—often acting like an inner join. Put optional-side rules in `ON` (`AND c.segment = 'VIP'`) or join a pre-filtered subquery; use `WHERE` for the **preserved** table (e.g. `o.order_dt`).

```sql
FROM orders o
LEFT JOIN (SELECT * FROM customers WHERE segment = 'VIP') c
  ON c.customer_id = o.customer_id;
```

### NULL join keys

`NULL = NULL` is not true, so rows with missing join keys never match. Before trusting joins, count bad keys in staging; fix in ETL (unknown member, quarantine), use `LEFT JOIN` when facts may lack keys, or null-safe compare only when deliberate (`IS NOT DISTINCT FROM` in PostgreSQL).

**One-line summary:** `=` never matches NULL—profile missing keys, fix data or join logic; don’t expect NULL facts to pair with NULL dims.

```sql
SELECT COUNT(*) FROM staging.orders WHERE customer_id IS NULL;
```

---

## Interview & trick questions (data engineering)

### Interview questions

**1. What is join fan-out and how do you prevent it in ETL?**  
**Answer:** Joining on non-unique keys multiplies rows (cartesian within the key). Validate uniqueness on dimensions before fact joins; use aggregate or `DISTINCT` staging when grain is one row per key; add row-count reconciliation (before/after join).

**Explain:** One left row matches **many** right rows on the same key (e.g. two clicks × two purchases for one `user_id` → 4 rows), so `SUM(amount)` double-counts. Not a full table cartesian—only **within each key**. See [Join fan-out](#join-fan-out). **Prevent:** `HAVING COUNT(*) > 1` on dim keys; join facts at line-level keys (`order_line_id`), not loose `order_id`; `GROUP BY` staging to one row per key before join; compare `COUNT(*)` (or `COUNT(DISTINCT id)`) before vs after join.

**2. When do you use** `FULL OUTER JOIN` **in data engineering?**  
**Answer:** Reconciliation: compare two systems on a key (`system_a` vs `system_b`), find keys only on one side or value mismatches. Not for routine enrichment—use inner/left for prod marts.

**Explain:** `FULL OUTER` keeps **all** keys from **both** sides—matched pairs, keys **only in A**, keys **only in B** (NULL on the missing side). Use for billing vs warehouse, migration cutover, or DQ diffs ([example above](#full-outer-join)). Classify rows with `CASE` / `IS DISTINCT FROM` (only A / only B / mismatch / ok). **Marts** need a single grain and fact→dim enrichment—**INNER** or **LEFT**; full outer would load orphans both ways into KPI tables on purpose.

**3. Why filter optional tables in** `ON` **vs** `WHERE` **on a** `LEFT JOIN`**?**  
**Answer:** Predicates on the optional table in `WHERE` turn the join into a filter on the preserved side (drops non-matching left rows). Put optional filters in `ON` to keep all left rows and NULL-out failed matches.

**Explain:** `LEFT JOIN` **preserves** every left row; unmatched right columns are NULL. `WHERE` runs **after** the join—so `WHERE c.segment = 'VIP'` drops rows where `c.segment` is NULL or not VIP, including orders with **no** customer row → behaves like **inner join to VIP only**. Put optional-side rules on the match: `ON ... AND c.segment = 'VIP'` → still **all orders**; VIP attributes only when the customer exists and is VIP, else NULL on `c.*`. Filter the **preserved** table in `WHERE` (e.g. `o.order_dt = ...`); optional (right) match rules belong in **`ON`**. Exception: `WHERE c.id IS NULL` after a left join is a deliberate **anti-join** (“no match”), not the same as filtering segment in `WHERE`.

**4. Explain a semi-join vs anti-join pattern.**  
**Answer:** Semi-join: keep left rows that have at least one match (`EXISTS` / `IN`). Anti-join: keep left rows with no match (`NOT EXISTS`). Used for “customers with orders” vs “orphan staging rows.”

### Trick questions

**1. “We LEFT JOIN dimensions, so revenue can’t double.”**  
**Answer:** If the dimension has duplicate keys, you still fan out. FK + unique constraints on dims, or dedupe staging first.

**Explain:** `LEFT JOIN` keeps **every fact row**; it does not cap matches on the dimension to one. Two dim rows with the same `product_id` → one fact row joins to **both** → two output rows with the same `revenue`; `SUM(revenue)` doubles. `LEFT` only adds NULLs when there is **no** match—not when there are **too many** matches. See [Join fan-out](#join-fan-out).

**How to enforce one row per dim key (pick what fits your layer):**

| Approach | What to do |
|----------|------------|
| **UNIQUE / PRIMARY KEY on dim** | One row per business or surrogate key in the curated table—join facts to `customer_key` / `product_id` that is unique. See [constraints](09-constraints.md). |
| **Surrogate key + SCD2** | Facts store `customer_key` (unique per dim row); never join on natural id alone if multiple SCD rows exist—join on `customer_key` or use as-of / `is_current` in `ON`. |
| **FK on fact** | Ensures the key **exists** on dim; does **not** replace **UNIQUE** on the dim join column. |
| **Dedupe before join (staging)** | When loads can duplicate: keep one row per key in a cleaned view/table used for the join. |

**Detect duplicates before the mart join:**

```sql
SELECT product_id, COUNT(*) AS n
FROM staging.dim_product
GROUP BY product_id
HAVING COUNT(*) > 1;
```

**Dedupe staging—keep one row per key (example: latest load wins):**

```sql
WITH ranked AS (
  SELECT
    p.*,
    ROW_NUMBER() OVER (
      PARTITION BY product_id
      ORDER BY updated_at DESC NULLS LAST, product_id
    ) AS rn
  FROM staging.dim_product p
)
SELECT * FROM ranked WHERE rn = 1;
```

**One-line summary:** Keep the **latest row per `product_id`** and drop duplicate dimension keys before joining facts.

Use that CTE (or a materialized `staging.dim_product_deduped`) in the join instead of raw staging.

**Dedupe—collapse identical duplicates (arbitrary survivor):**

```sql
SELECT DISTINCT ON (product_id) *
FROM staging.dim_product
ORDER BY product_id, updated_at DESC;
```

(PostgreSQL `DISTINCT ON`; elsewhere use `ROW_NUMBER() ... WHERE rn = 1`.)

**After join QA:** `COUNT(*)` and `SUM(revenue)` on facts before join should match the same metrics on the enriched result when grain is one fact row per line—if sums grow, fan-out.

**2. “**`JOIN` **on** `a.id = b.id` **missed rows; both columns look like 123.”**  
**Answer:** Type mismatch (`123` text vs bigint), trailing spaces, or NULL keys—none match with `=`. Profile join keys and use explicit casts/trim rules.
