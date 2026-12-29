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

Scalar subquery picks the latest rate on or before each trade—the “as-of” point-in-time enrichment pattern.

---

## Pitfalls

- **Fan-out:** joining facts to facts on non-unique keys multiplies rows—validate key uniqueness first.
- **Filtering outer joins:** put optional filters on the **preserved** table in `WHERE` carefully; use predicates on the optional table in `ON` or use a subquery.
- `NULL` **join keys** never match with `=`—treat missing keys explicitly in QA queries.

---

## Interview & trick questions (data engineering)

### Interview questions

**1. What is join fan-out and how do you prevent it in ETL?**  
**Answer:** Joining on non-unique keys multiplies rows (cartesian within the key). Validate uniqueness on dimensions before fact joins; use aggregate or `DISTINCT` staging when grain is one row per key; add row-count reconciliation (before/after join).

**2. When do you use** `FULL OUTER JOIN` **in data engineering?**  
**Answer:** Reconciliation: compare two systems on a key (`system_a` vs `system_b`), find keys only on one side or value mismatches. Not for routine enrichment—use inner/left for prod marts.

**3. Why filter optional tables in** `ON` **vs** `WHERE` **on a** `LEFT JOIN`**?**  
**Answer:** Predicates on the optional table in `WHERE` turn the join into a filter on the preserved side (drops non-matching left rows). Put optional filters in `ON` to keep all left rows and NULL-out failed matches.

**4. Explain a semi-join vs anti-join pattern.**  
**Answer:** Semi-join: keep left rows that have at least one match (`EXISTS` / `IN`). Anti-join: keep left rows with no match (`NOT EXISTS`). Used for “customers with orders” vs “orphan staging rows.”

### Trick questions

**1. “We LEFT JOIN dimensions, so revenue can’t double.”**  
**Answer:** If the dimension has duplicate keys, you still fan out. FK + unique constraints on dims, or dedupe staging first.

**2. “**`JOIN` **on** `a.id = b.id` **missed rows; both columns look like 123.”**  
**Answer:** Type mismatch (`123` text vs bigint), trailing spaces, or NULL keys—none match with `=`. Profile join keys and use explicit casts/trim rules.
