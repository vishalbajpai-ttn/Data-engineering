## Table of Contents

- [Simple view](#simple-view)
- [Security barrier (hide rows/columns)](#security-barrier-hide-rowscolumns)
- [Materialized view (PostgreSQL)](#materialized-view-postgresql)
- [Updatable views (limited)](#updatable-views-limited)
- [Warehouse “views” as semantic layer](#warehouse-views-as-semantic-layer)
- [Pitfalls](#pitfalls)

# Views and materialized views

Views expose a **stable contract** to BI and downstream jobs without copying storage. Materialized views trade freshness for **precomputed** read performance.

**See also:** [DDL](01-ddl.md), [permissions in DDL](01-ddl.md), [performance](13-performance-tuning.md).

---

## Simple view

```sql
CREATE OR REPLACE VIEW analytics.v_orders_enriched AS
SELECT
  o.order_id,
  o.order_ts,
  o.amount,
  c.email,
  c.region
FROM analytics.fact_orders o
JOIN analytics.dim_customer c ON c.customer_id = o.customer_id;
```

Views hide join complexity—BI tools query one object while facts and dimensions stay normalized underneath.

```sql
GRANT SELECT ON analytics.v_orders_enriched TO role_bi_read;
```

Grant on the view limits exposure to the curated column set without wider table access.

---

## Security barrier (hide rows/columns)

```sql
CREATE VIEW analytics.v_orders_public
WITH (security_barrier = true) AS
SELECT order_id, order_ts, amount, region  -- omit email
FROM analytics.v_orders_enriched
WHERE region <> 'INTERNAL';
```

Security barrier and column omission reduce leakage when analysts query through the view, not base tables.

---

## Materialized view (PostgreSQL)

```sql
CREATE MATERIALIZED VIEW analytics.mv_daily_revenue AS
SELECT
  DATE_TRUNC('day', order_ts) AS revenue_date,
  region,
  SUM(amount) AS revenue
FROM analytics.v_orders_enriched
GROUP BY 1, 2;

CREATE UNIQUE INDEX idx_mv_daily_revenue
ON analytics.mv_daily_revenue (revenue_date, region);
```

Materialized view stores pre-aggregated revenue; unique index on grain supports concurrent refresh.

```sql
-- Refresh after nightly load (blocks reads unless CONCURRENTLY + unique index)
REFRESH MATERIALIZED VIEW CONCURRENTLY analytics.mv_daily_revenue;
```

Refresh after the pipeline succeeds so dashboards read consistent post-load aggregates.

---

## Updatable views (limited)

Simple single-table views without aggregates may allow `INSERT`/`UPDATE`—prefer explicit ETL into base tables for DE pipelines.

---

## Warehouse “views” as semantic layer

Snowflake secure views, BigQuery authorized views, and dbt models serve similar purposes—logic in SQL repo, physical table underneath optional.

---

## Pitfalls

- **Views on views** stack complexity—document lineage.
- **`SELECT *` in view definitions** breaks consumers when columns change—list columns explicitly.
- **Stale MVs:** schedule refresh aligned to SLAs; document `REFRESH` cost.
