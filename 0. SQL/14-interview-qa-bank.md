## Table of Contents

- [How to use this file](#how-to-use-this-file)
- [Data modeling & grain](#data-modeling--grain)
- [SCD & historical dimensions](#scd--historical-dimensions)
- [Joins & set logic (extra)](#joins--set-logic-extra)
- [Aggregations & reporting shapes](#aggregations--reporting-shapes)
- [Time, time zones & sessionization](#time-time-zones--sessionization)
- [Incremental loads & CDC patterns](#incremental-loads--cdc-patterns)
- [Data quality & reconciliation](#data-quality--reconciliation)
- [JSON, arrays & semi-structured](#json-arrays--semi-structured)
- [Partitioning, physical design & plans](#partitioning-physical-design--plans)
- [Isolation, locking & job patterns](#isolation-locking--job-patterns)
- [Scenario design questions](#scenario-design-questions)
- [Trick & rapid-fire questions](#trick--rapid-fire-questions)

# SQL interview Q&A bank (data engineering)

Extra interview questions **not** duplicated in `01-ddl.md`–`13-performance-tuning.md` topic sections. For depth on DDL, DML, joins, windows, indexes, etc., read those files first; use this bank for breadth, scenarios, and modeling.

**Practice DB:** [`de-notes-test-database-reference.md`](de-notes-test-database-reference.md) · [`local-setup.sql`](local-setup.sql)

---

## How to use this file

| Goal | Approach |
|------|----------|
| Topic deep dive | `04-joins.md`, `06-window-functions.md`, … |
| Mock interview | Pick a section; answer out loud in 60–90 seconds |
| Whiteboard | Scenario questions at the end—sketch tables + SQL grain |

---

## Data modeling & grain

**1. What is fact table grain?**  
**Answer:** The **one row means one ___** rule (e.g. one order line, one event, one order per day per customer). Every metric on that fact must be additive (or semi-additive) at that grain. Wrong grain → double-counting when you join or roll up.

**2. Star schema vs snowflake schema in SQL marts—tradeoff?**  
**Answer:** **Star:** denormalized dims (fewer joins, simpler BI SQL). **Snowflake:** normalized dims (less redundancy, more joins). Warehouses often favor **star** for query simplicity; snowflake when shared dim hierarchies are huge and maintained centrally.

**3. Surrogate key vs natural key on facts?**  
**Answer:** Facts store **surrogate dim keys** (`customer_key`) when SCD2 or multiple versions exist; natural ids (`customer_id`) alone can join to the wrong dim row. Surrogates stabilize joins; natural ids stay as degenerate attributes for traceability.

**4. What is a bridge table and when do you need it?**  
**Answer:** Resolves **many-to-many** (account ↔ user, order ↔ promotion). Fact joins to bridge, bridge to dim—avoids fan-out from joining fact directly to a multi-valued dim.

**5. Degenerate dimension—example?**  
**Answer:** Dimension attributes stored **on the fact** without a dim table—e.g. `order_number`, `ticket_id` on `fact_order_lines`. High cardinality, still at fact grain.

**6. Conformed dimension in one sentence?**  
**Answer:** Same dim definition (keys, attributes) reused across **multiple facts** so metrics are comparable (shared `dim_date`, `dim_product`).

**7. Role-playing dimension?**  
**Answer:** One physical `dim_date` joined **multiple times** with aliases: `order_date_key`, `ship_date_key`, `cancel_date_key`—same table, different roles in SQL.

---

## SCD & historical dimensions

**8. SCD Type 1 vs 2 vs 3—when in pipelines?**  
**Answer:** **Type 1:** overwrite (no history). **Type 2:** new row per version (`valid_from`/`valid_to`, `is_current`)—most common in DE. **Type 3:** keep **previous** value in extra column—limited history, rare.

**9. SQL outline for Type 2 dimension merge (nightly)?**  
**Answer:** Stage changed rows → `UPDATE` prior current row set `valid_to`, `is_current = false` → `INSERT` new current version with new surrogate key → facts for **new** events use new key; reporting “as of order date” uses as-of join, not `is_current` alone.

**10. Join to SCD2: `is_current = true` vs as-of?**  
**Answer:** **`is_current`:** today’s truth for operational dashboards. **As-of:** `order_ts BETWEEN valid_from AND valid_to` (or last rate tick ≤ trade)—required for **historical** revenue or attribute-at-time metrics.

**11. Late-arriving dimension row—what breaks in SQL?**  
**Answer:** Facts already loaded with **unknown** or default dim key; late dim arrival needs **backfill UPDATE** on facts or default `-1` unknown member plus reconcile job. Plan unknown keys in the model.

---

## Joins & set logic (extra)

**12. Three-valued logic: how does `NULL` behave in `WHERE`?**  
**Answer:** Comparisons with `NULL` yield **UNKNOWN**; row is filtered out. `WHERE col = NULL` never matches—use `IS NULL`. `AND`/`OR` with UNKNOWN follows SQL truth tables.

**13. `EXISTS` vs `IN` for semi-joins (positive filter)?**  
**Answer:** Prefer **`EXISTS`** for correlated “has related row” checks—often short-circuits, handles duplicates, and avoids `IN` list size issues. `IN (subquery)` is fine when subquery is small and unique; see `NOT IN` NULL pitfalls in [subqueries](05-subqueries.md).

**14. `INTERSECT` vs inner join for overlap audit?**  
**Answer:** **`INTERSECT`** returns distinct rows in both sets without pairing columns (set match on full row shape). **Inner join** matches on keys and can **multiply** if either side duplicates—use join when you need paired columns, intersect for “same keys exist in A and B.”

**15. `EXCEPT` / `MINUS` in data engineering?**  
**Answer:** Set difference: rows in A not in B—**reconciliation** (source minus target), finding records only in legacy system, anti-pattern detection. Define compared **grain** explicitly.

**16. Why build a **date spine** with `CROSS JOIN` or `GENERATE_SERIES`?**  
**Answer:** Dense calendar for **zero-fill** reporting (days with no orders still show 0). Left join facts to spine on date—avoid gaps in time-series charts.

**17. `CROSS JOIN`—legitimate DE use beyond calendars?**  
**Answer:** Enumerate combinations (all stores × all products for planning), expand array elements (with unnest), or test cartesian only at **small** controlled cardinality—never accidental cross join on facts.

---

## Aggregations & reporting shapes

**18. `ROLLUP` / `CUBE` / `GROUPING SETS`—why not only `GROUP BY`?**  
**Answer:** One query returns **multiple aggregation levels** (detail + subtotals + grand total). `GROUPING()` identifies subtotal rows. Handy for BI-style subtotal exports without unioning many queries.

**19. `FILTER` clause vs `SUM(CASE WHEN …)`?**  
**Answer:** Same idea—conditional aggregates. `SUM(amount) FILTER (WHERE status = 'paid')` is readable and avoids nested `CASE` in some engines (PostgreSQL, Snowflake).

**20. Semi-additive facts—example and SQL caution?**  
**Answer:** **Semi-additive:** additive across some dims, not others—e.g. **account balance** (sum across accounts OK, not across days). Use **latest snapshot** or **avg** for time rollups, not `SUM(balance)` across dates.

**21. `COUNT(*)` vs `COUNT(1)` vs `COUNT(column)` in pipelines?**  
**Answer:** `COUNT(*)` and `COUNT(1)` count rows (engine treats similarly). `COUNT(col)` counts **non-NULL** `col`—use intentionally for “how many rows have X populated.”

**22. Conditional pivot without `PIVOT` syntax?**  
**Answer:** `SUM(CASE WHEN channel = 'web' THEN amount END) AS web_amt` per group—portable. Native `PIVOT` is sugar when dialect supports it ([DQL examples](03-dql.md)).

**23. Unpivot pattern—why?**  
**Answer:** Turn wide staging (month columns) into **tall** `(metric, month, value)` for normalized marts and union-friendly loads—`UNION ALL` of per-column selects or `UNPIVOT` where available.

---

## Time, time zones & sessionization

**24. Store `TIMESTAMPTZ` in UTC; where convert for reporting?**  
**Answer:** Persist **UTC** (or one canonical TZ); convert at **query or mart** layer to business TZ for daily buckets. Never mix bare `TIMESTAMP WITHOUT TIME ZONE` assumptions across regions ([DDL notes](01-ddl.md)).

**25. Sessionization (gap-based) in SQL—outline?**  
**Answer:** Per user, `ORDER BY event_ts`; `LAG(event_ts)`; flag new session when gap > threshold; **running sum of flags** as `session_id` (gaps-and-islands). Then aggregate per `session_id`.

**26. “Gaps and islands” problem—one-line?**  
**Answer:** Group consecutive rows sharing a condition into islands—classic pattern: mark island starts, `SUM(start_flag) OVER (ORDER BY …)` as group id.

**27. Business date vs `DATE_TRUNC` on UTC—what can go wrong?**  
**Answer:** Events near midnight UTC fall on different **calendar days** in NY vs London. Truncate in **business TZ** before deriving `order_date`, or store `order_date` computed once in ETL.

---

## Incremental loads & CDC patterns

**28. Full refresh vs incremental—SQL-level decision?**  
**Answer:** **Full:** small tables, cheap recompute, schema drift reset. **Incremental:** large facts, `WHERE updated_at > :watermark` (or micro-batch keys), merge into target. Always define **idempotent** key for merges.

**29. Watermark column requirements?**  
**Answer:** Monotonic **per row** for changes (`updated_at`, `ingested_at`), indexed on source if possible; handle **late updates** (overlap window or lookback `updated_at >= watermark - interval '1 day'`).

**30. Soft delete in SQL marts—pattern?**  
**Answer:** `is_deleted` / `deleted_at` on source; incremental job pulls deletes or full snapshot diff; mart applies `WHERE NOT is_deleted` or Type 2 close-out—hard `DELETE` in mart only when aligned with partition strategy.

**31. `MERGE` handling deletes from CDC?**  
**Answer:** CDC `op = 'D'` → `DELETE` or soft-delete update in `MERGE` `WHEN MATCHED AND … THEN DELETE/UPDATE`. Without delete branch, mart drifts from source.

**32. Hash / checksum column for change detection?**  
**Answer:** `MD5` or `HASH` of normalized column set compared to staging vs target—detect changes when `updated_at` is unreliable; expensive on wide rows, use on bounded column list.

---

## Data quality & reconciliation

**33. Orphan fact rows—SQL check?**  
**Answer:** `SELECT f.* FROM fact f LEFT JOIN dim d ON f.dim_key = d.key WHERE d.key IS NULL` (and exclude intentional unknown keys). Run in DQ suite after loads.

**34. Row count reconciliation—minimal pattern?**  
**Answer:** Same filter on source and target: `COUNT(*)`, `COUNT(DISTINCT id)`, `SUM(amount)` within tolerance; log variances by `load_id` / `business_date`.

**35. Duplicate business key detection?**  
**Answer:** `GROUP BY business_key HAVING COUNT(*) > 1` on staging before promoting to prod tables.

**36. NULL rate monitor?**  
**Answer:** `AVG(CASE WHEN col IS NULL THEN 1.0 ELSE 0 END)` per column per load batch—alert on spikes vs historical baseline.

**37. Balance / control total SQL?**  
**Answer:** Compare `SUM(debit)`, `SUM(credit)` per batch; or source `SUM(amount)` vs landed staging vs mart for same `WHERE` predicate.

---

## JSON, arrays & semi-structured

**38. When to shred JSON in SQL vs keep VARIANT/JSONB?**  
**Answer:** **Shred** hot fields used in filters/joins into typed columns. Keep blob for rare attributes. Pipeline: `payload->>'event_type'` in staging, promote to column in mart for performance.

**39. `jsonb_path_ops` vs default GIN ops—interview angle?**  
**Answer:** `path_ops` smaller/faster for `@>` containment; fewer operators supported. Match index opclass to query pattern ([indexes](07-indexes.md)).

**40. `ARRAY_AGG` / `STRING_AGG` in ETL—use case?**  
**Answer:** Denormalize for export (list of tags per user), debug samples, or nested JSON in warehouses—avoid as **mart grain** if it breaks one-row-per-entity rules.

---

## Partitioning, physical design & plans

**41. Table partitioning (PostgreSQL declarative)—when worth it?**  
**Answer:** Very large tables with **partition-prunable** filters (`WHERE order_date = …` or range on month). Drop old data via `DETACH`/drop partition vs `DELETE` millions of rows.

**42. Partition key choice—common mistake?**  
**Answer:** Low-cardinality only partition (e.g. `country`) → few huge partitions. Prefer **time** (day/month) plus optional subpartition; align with query filters.

**43. Clustering key column order (Snowflake / BigQuery)?**  
**Answer:** Put **most selective / common filter** columns first in cluster definition—but engine-specific; co-locate rows read together to reduce scan bytes.

**44. Reading `EXPLAIN (ANALYZE)`—three things you always check?**  
**Answer:** Seq scan vs index scan on large tables; **estimated vs actual rows** (bad stats); highest **time** node (sort, hash join, nested loop). Tie to [performance](13-performance-tuning.md) but this is the rapid checklist.

**45. `ANALYZE` vs `VACUUM` after bulk load—difference?**  
**Answer:** **`ANALYZE`:** planner statistics. **`VACUUM`:** reclaim dead tuples, visibility—both matter after large `UPDATE`/`DELETE`; load jobs often `ANALYZE` after insert swap.

---

## Isolation, locking & job patterns

**46. Phantom read vs non-repeatable read—simple distinction?**  
**Answer:** **Non-repeatable:** same row read twice, value changed. **Phantom:** second read returns **new rows** matching predicate (another txn inserted). Isolation level determines whether these can happen.

**47. `SKIP LOCKED` use case in DE?**  
**Answer:** Worker pool claims rows from a job queue: `SELECT … FOR UPDATE SKIP LOCKED LIMIT n`—parallel consumers without blocking on each other’s locks.

**48. Advisory locks in PostgreSQL pipelines?**  
**Answer:** Application-level mutex (`pg_advisory_lock`) so only one nightly job runs per dataset—lighter than locking whole tables when coordinated in SQL.

**49. Why avoid **hours-long** open transaction on a hot OLTP table during ETL?**  
**Answer:** Blocks vacuum, holds row versions, risks bloat and replication lag—extract to staging with short txn or snapshot export, transform outside ([transactions](08-transactions.md)).

---

## Scenario design questions

**50. Design SQL grain + tables for daily active users (DAU).**  
**Answer:** Grain: `(user_id, activity_date)` one row per user per day with any activity (dedupe events that day). Fact or bridge from events: `COUNT(DISTINCT user_id)` per day = DAU. Define “active” event list and TZ for `activity_date`.

**51. Funnel: visit → add_to_cart → purchase—SQL approach?**  
**Answer:** Per `user_id` (or session), ordered events; flag max stage reached; or self-join / window to check later stage exists after earlier timestamp within session window.

**52. Cohort retention (week 0 signup, week N active)—outline?**  
**Answer:** Cohort = users by `signup_week`. Activity weeks from events. Join cohort to activity on `user_id`, compute `week_number` since signup, `% active` per cohort per offset.

**53. Month-over-month revenue growth in SQL?**  
**Answer:** Aggregate `revenue` by month → `LAG(revenue) OVER (ORDER BY month)` → `(revenue - prev) / prev`. Watch complete months only and consistent refund rules.

**54. Identify customers with no orders in 90 days (churn signal).**  
**Answer:** `dim_customer` left join `MAX(order_ts)` per customer; `WHERE max_order < current_date - 90` or anti-join customers not in recent orders set.

---

## Trick & rapid-fire questions

**1. “`SELECT * FROM a, b` is our standard join syntax.”**  
**Answer:** Implicit **comma join** = `CROSS JOIN`. Fine only when cardinality is intentional; use explicit `JOIN … ON` for facts and dims to avoid accidental cartesian products.

**2. “We used `OR` across two date months; pruning still works.”**  
**Answer:** `(month = '2025-01' OR month = '2025-02')` may prune; `(created_at BETWEEN … OR updated_at BETWEEN …)` often **cannot** prune partitions—split into `UNION ALL` of two prunable queries when needed.

**3. “`DISTINCT` fixed duplicate revenue in the mart.”**  
**Answer:** `DISTINCT` hides **symptoms**; fan-out or wrong grain remains. Fix join keys or aggregate to correct grain first.

**4. “`HAVING COUNT(*) > 0` filters empty groups early.”**  
**Answer:** Groups with zero rows do not exist in `GROUP BY` output—`HAVING COUNT(*) > 0` is redundant; use `WHERE` before group for row filters.

**5. “`UNION` removed duplicates so our counts are correct.”**  
**Answer:** `UNION` dedupes **full rows**, not business keys—two rows differing in one column both stay. Use `UNION ALL` plus explicit dedupe on key if needed ([DQL](03-dql.md)).

**6. “`NVL` and `COALESCE` are always interchangeable.”**  
**Answer:** Similar null-replacement; `COALESCE` is standard SQL (variadic). Know dialect (`IFNULL`, `NVL`) in interviews; watch type coercion differences.

**7. “We join facts from two systems on email address.”**  
**Answer:** Email is **not stable unique** (shared, changed, case variants). Use surrogate match keys or hashed normalized email plus DQ on collisions.

**8. “Snapshot fact is the same as transaction fact.”**  
**Answer:** **Transaction fact:** one row per event. **Snapshot fact:** periodic image (e.g. daily inventory)—semi-additive; different SQL rollups.

**9. “`GROUP BY 1, 2` is unprofessional—never use it.”**  
**Answer:** Positional `GROUP BY` is valid in PostgreSQL for ad hoc SQL; in production pipelines prefer **named columns** for reviewability and stable refactors.

**10. “Reading from a replica is always safe for analytics.”**  
**Answer:** Replicas lag; long analytics queries can lag further. Use **replica** for reporting with lag SLA, or warehouse copy for heavy SQL.

---

## Cross-reference index

| Topic file | Already covers (do not duplicate here) |
|------------|----------------------------------------|
| [01-ddl.md](01-ddl.md) | Schemas, CTAS, `UNLOGGED`, migrations |
| [02-dml.md](02-dml.md) | Idempotent loads, `ON CONFLICT`, `TRUNCATE`, wide `UPDATE` |
| [03-dql.md](03-dql.md) | `WHERE`/`HAVING`, `UNION ALL`, NULL aggregates, pagination |
| [04-joins.md](04-joins.md) | Fan-out, `FULL OUTER`, `ON` vs `WHERE`, semi/anti-join |
| [05-subqueries.md](05-subqueries.md) | `NOT EXISTS`, CTEs, recursive CTE, `LATERAL` |
| [06-window-functions.md](06-window-functions.md) | Dedupe, ranks, `LAG`/`LEAD`, frames, pitfalls |
| [07-indexes.md](07-indexes.md) | B-tree, GIN, partial, `DROP INDEX CONCURRENTLY` |
| [08-transactions.md](08-transactions.md) | Atomic loads, `FOR UPDATE`, DDL in txn |
| [09-constraints.md](09-constraints.md) | FK placement, SCD2 `UNIQUE`, deferrable |
| [10-views.md](10-views.md) | View vs MV, `REFRESH CONCURRENTLY` |
| [11-stored-procedures.md](11-stored-procedures.md) | dbt vs procedures |
| [12-functions.md](12-functions.md) | Volatility, UDF vs set-based |
| [13-performance-tuning.md](13-performance-tuning.md) | `EXPLAIN`, pushdown, keyset pagination |