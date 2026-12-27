## Table of Contents

- [Built-in scalars (portable patterns)](#built-in-scalars-portable-patterns)
- [Conditional and text](#conditional-and-text)
- [Aggregate functions](#aggregate-functions)
- [PostgreSQL SQL function (immutable marker when safe)](#postgresql-sql-function-immutable-marker-when-safe)
- [Table-valued function](#table-valued-function)
- [Window-related helpers](#window-related-helpers)
- [Warehouse UDFs (caution)](#warehouse-udfs-caution)
- [Pitfalls](#pitfalls)
- [Interview & trick questions (data engineering)](#interview--trick-questions-data-engineering)

# Functions (scalar and table)

SQL and user-defined functions encapsulate **reusable expressions**. In analytics warehouses, prefer **built-ins** and dbt macros over heavy UDFs unless privacy or reuse demands server-side code.

**See also:** [DQL](03-dql.md), [stored procedures](11-stored-procedures.md).

---

## Built-in scalars (portable patterns)

```sql
SELECT
  UPPER(TRIM(email)) AS email_norm,
  LENGTH(description) AS desc_len,
  ROUND(amount::NUMERIC, 2) AS amount_2dp,
  COALESCE(nickname, SPLIT_PART(email, '@', 1)) AS display_name
FROM staging.customers;
```

Normalization in SELECT is the first cleaning pass—consistent casing and trimming before joins and dedupe.

```sql
SELECT
  DATE_TRUNC('hour', event_ts) AS hour_bucket,
  EXTRACT(EPOCH FROM (end_ts - start_ts)) AS duration_sec
FROM staging.sessions;
```

Truncation to hour buckets sessions for hourly metrics; epoch extract gives numeric duration for aggregation.

---

## Conditional and text

```sql
SELECT
  CASE WHEN revenue > 0 THEN LN(revenue) ELSE NULL END AS log_revenue,
  REGEXP_REPLACE(phone, '[^0-9]', '', 'g') AS phone_digits
FROM staging.store_metrics;
```

Log transform stabilizes skewed revenue; regex strip yields comparable phone digits for matching.

---

## Aggregate functions

```sql
SELECT
  customer_id,
  ARRAY_AGG(DISTINCT product_id ORDER BY product_id) AS products_bought
FROM staging.order_lines
GROUP BY customer_id;
```

`ARRAY_AGG` collects distinct products per customer in one row—handy for feature vectors or nested exports.

PostgreSQL: `STRING_AGG(col, ',')`; Snowflake: `LISTAGG`; Spark: `collect_list` / `concat_ws`.

---

## PostgreSQL SQL function (immutable marker when safe)

```sql
CREATE OR REPLACE FUNCTION analytics.cents_to_dollars(cents BIGINT)
RETURNS NUMERIC
LANGUAGE sql
IMMUTABLE
RETURNS NULL ON NULL INPUT
AS $$
  SELECT cents / 100.0;
$$;

SELECT order_id, analytics.cents_to_dollars(amount_cents) AS amount_usd
FROM staging.orders;
```

Centralize unit conversion so loaders and reports share one definition of “cents to dollars.”

`IMMUTABLE`/`STABLE` hints help indexing and optimization—only mark truly pure functions immutable.

---

## Table-valued function

```sql
CREATE OR REPLACE FUNCTION staging.orders_for_day(p_day DATE)
RETURNS TABLE (order_id BIGINT, amount NUMERIC)
LANGUAGE sql
STABLE
AS $$
  SELECT order_id, amount
  FROM staging.orders
  WHERE DATE(order_ts) = p_day;
$$;

SELECT * FROM staging.orders_for_day(DATE '2026-01-10');
```

Table functions parameterize a reusable slice—like a view with an argument for daily replays.

---

## Window-related helpers

Prefer inline windows; use functions for repeated business rules:

```sql
-- Illustrative: map status code to label in one place
CREATE OR REPLACE FUNCTION analytics.order_status_label(code TEXT)
RETURNS TEXT
LANGUAGE sql IMMUTABLE AS $$
  SELECT CASE code
    WHEN 'P' THEN 'paid'
    WHEN 'S' THEN 'shipped'
    WHEN 'C' THEN 'cancelled'
    ELSE 'unknown'
  END;
$$;
```

Lookup functions keep cryptic codes out of every report—change labels once in the function body.

---

## Warehouse UDFs (caution)

Snowflake Python/SQL UDFs and BigQuery JS UDFs add **cold start and cost**—use for row-level transforms that cannot live in SQL.

---

## Pitfalls

- **UDFs in predicates** on billions of rows—push logic into set-based SQL when possible.
- **Volatility:** marking functions `IMMUTABLE` incorrectly can corrupt query results.
- **Portability:** custom functions block engine migrations—document dependencies.

---

## Interview & trick questions (data engineering)

### Interview questions

**1. `IMMUTABLE` vs `STABLE` vs `VOLATILE` in PostgreSQL functions—why care?**  
**Answer:** Planner can inline/cache `IMMUTABLE` (pure, same output for same input). Wrong label → stale results or unsafe optimizations. `VOLATILE` default for functions that touch data or time.

**2. When should DE logic stay set-based SQL instead of a UDF?**  
**Answer:** Large fact scans: UDF per row prevents vectorization, adds invocation cost. Use SQL expressions, `CASE`, joins, or warehouse-native builtins.

**3. What’s a table-valued function use case?**  
**Answer:** Parameterized lookup sets (e.g. pass region, return config rows) composable in `FROM`—alternative to temp tables for small parameterized slices.

**4. Why are warehouse Python/JS UDFs risky at scale?**  
**Answer:** Cold start, per-row overhead, harder to debug cost—reserve for transforms impossible in SQL; measure bytes processed.

### Trick questions

**1. “We marked our `now()` wrapper IMMUTABLE for performance.”**  
**Answer:** Incorrect volatility—results change over time; can corrupt indexes or cached plans. Use `STABLE` or don’t wrap `now()` in immutables.

**2. “`REGEXP_REPLACE` in the WHERE clause on 1B rows is fine—we have an index.”**  
**Answer:** Function on column generally defeats index unless expression index matches exactly—expect full scan unless partitioned/filtered heavily.
