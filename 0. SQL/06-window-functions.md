## Table of Contents

- [Syntax](#syntax)
- [Ranking](#ranking)
- [LEAD / LAG](#lead-lag)
- [Aggregate windows](#aggregate-windows)
- [NTILE and distribution](#ntile-and-distribution)
- [FIRST_VALUE / LAST_VALUE](#first_value-last_value)
- [QUALIFY (Snowflake, BigQuery)](#qualify-snowflake-bigquery)
- [Frame clauses](#frame-clauses)
- [Pitfalls](#pitfalls)
- [Interview & trick questions (data engineering)](#interview--trick-questions-data-engineering)

# Window functions

Windows compute **per-row metrics over a partition** without collapsing result sets—essential for deduplication, running totals, and sessionization in SQL transforms.

**See also:** [subqueries](05-subqueries.md), [DQL](03-dql.md), [performance](13-performance-tuning.md).

---

## Syntax

```sql
SELECT
  order_id,
  customer_id,
  amount,
  SUM(amount) OVER (
    PARTITION BY customer_id
    ORDER BY order_ts
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
  ) AS running_spend
FROM staging.orders;
```

Running sum ordered by time shows cumulative customer spend on every order row—no self-join or subquery.

---

## Ranking

```sql
SELECT
  order_id,
  customer_id,
  amount,
  ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_ts DESC) AS recency_rank,
  RANK()       OVER (PARTITION BY customer_id ORDER BY amount DESC) AS amount_rank,
  DENSE_RANK() OVER (PARTITION BY customer_id ORDER BY amount DESC) AS dense_amount_rank
FROM staging.orders;
```

`ROW_NUMBER` is unique per partition; `RANK` leaves gaps after ties; `DENSE_RANK` does not—pick based on tie semantics.

```sql
-- Dedupe: keep latest row per natural key
WITH ranked AS (
  SELECT
    *,
    ROW_NUMBER() OVER (PARTITION BY event_id ORDER BY ingested_at DESC) AS rn
  FROM raw.events
)
SELECT * FROM ranked WHERE rn = 1;
```

`rn = 1` after `ROW_NUMBER` is the standard idempotent dedupe for duplicate event IDs in raw.

---

## LEAD / LAG

```sql
SELECT
  user_id,
  event_ts,
  LAG(event_ts) OVER (PARTITION BY user_id ORDER BY event_ts) AS prev_ts,
  event_ts - LAG(event_ts) OVER (PARTITION BY user_id ORDER BY event_ts) AS gap
FROM staging.events;
```

`LAG` compares each event to the prior one—gaps support session timeout and funnel timing analysis.

```sql
-- Next order date per customer
SELECT
  order_id,
  LEAD(order_ts) OVER (PARTITION BY customer_id ORDER BY order_ts) AS next_order_ts
FROM staging.orders;
```

`LEAD` looks forward for repurchase interval features without joining the table to itself.

---

## Aggregate windows

```sql
SELECT
  DATE_TRUNC('day', order_ts) AS day,
  region,
  SUM(amount) AS day_region_revenue,
  SUM(SUM(amount)) OVER (PARTITION BY DATE_TRUNC('day', order_ts)) AS day_total
FROM staging.orders o
JOIN staging.customers c USING (customer_id)
GROUP BY 1, 2;
```

Inner `SUM` groups by day and region; outer window sums regions into a daily total on each grouped row.

```sql
SELECT
  order_id,
  amount,
  AVG(amount) OVER (
    PARTITION BY customer_id
    ORDER BY order_ts
    ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
  ) AS trailing_7_order_avg
FROM staging.orders;
```

A fixed frame trailing average smooths recent order behavior per customer for features or monitoring.

---

## NTILE and distribution

```sql
SELECT
  customer_id,
  total_spend,
  NTILE(4) OVER (ORDER BY total_spend DESC) AS spend_quartile
FROM (
  SELECT customer_id, SUM(amount) AS total_spend
  FROM staging.orders
  GROUP BY customer_id
) s;
```

`NTILE` buckets customers into quartiles for segmentation and stratified sampling.

---

## FIRST_VALUE / LAST_VALUE

```sql
SELECT
  order_id,
  customer_id,
  amount,
  FIRST_VALUE(amount) OVER (
    PARTITION BY customer_id
    ORDER BY order_ts
  ) AS first_order_amount
FROM staging.orders;
```

First order amount on every row supports cohort comparisons without a separate first-order subquery.

---

## QUALIFY (Snowflake, BigQuery)

```sql
-- Filter on window result without wrapping subquery
SELECT
  order_id,
  customer_id,
  amount,
  ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_ts DESC) AS rn
FROM staging.orders
QUALIFY rn = 1;
```

`QUALIFY` filters on window output in the same query—same dedupe idea as the CTE with less nesting.

PostgreSQL: use subquery/CTE `WHERE rn = 1` instead.

---

## Frame clauses

| Frame | Meaning |
|-------|---------|
| `ROWS BETWEEN 1 PRECEDING AND CURRENT ROW` | Physical row neighbors |
| `RANGE BETWEEN INTERVAL '7 days' PRECEDING AND CURRENT ROW` | Time-based (needs ORDER BY on time) |
| `UNBOUNDED PRECEDING` | Start of partition |

Mixing **default frame** with `ORDER BY` in aggregates uses `RANGE UNBOUNDED PRECEDING` in standard SQL—know your engine defaults.

---

## Pitfalls

- **Duplicate `ORDER BY` keys** make `ROW_NUMBER` non-deterministic—add a unique tie-breaker (`order_id`).
- **Window after DISTINCT** may not do what you expect—dedupe in a CTE first.
- **Huge partitions** (e.g. `PARTITION BY country` on billions of rows)—combine with filters or pre-aggregate.

---

## Interview & trick questions (data engineering)

### Interview questions

**1. How do you dedupe raw events with SQL windows?**  
**Answer:** `ROW_NUMBER() OVER (PARTITION BY business_key ORDER BY ingested_at DESC) AS rn` then filter `rn = 1`, or PostgreSQL `DISTINCT ON (key) … ORDER BY key, ingested_at DESC`. Tie-break with a unique column so results are deterministic.

**2. `ROW_NUMBER` vs `RANK` vs `DENSE_RANK`—when does it matter in pipelines?**  
**Answer:** `ROW_NUMBER`: exactly one winner per partition (dedupe, pick latest). `RANK`/`DENSE_RANK`: ties get same rank—use for leaderboard/reporting, not unique row selection.

**3. What does `LAG`/`LEAD` enable without self-joins?**  
**Answer:** Session gaps, event sequences, time-between-events, comparing to previous row in partition—common for funnel and SLA metrics.

**4. What is the default window frame for `ORDER BY` in aggregates?**  
**Answer:** In SQL standard, ordered window aggregates often use `RANGE UNBOUNDED PRECEDING` to current row—running sums behave differently than `ROWS` frames. Know your engine; test edge rows.

### Trick questions

**1. “`ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY event_ts)` always picks the latest event.”**  
**Answer:** Only if `ORDER BY` is unique—ties get arbitrary row numbers. Add `event_id` as tie-breaker.

**2. “We can `DISTINCT` after a window to clean up duplicates.”**  
**Answer:** Windows run on the input rowset; deduping after may still leave multiple rows per key if different non-partition columns differ. Dedupe on the grain you need in a CTE first.
