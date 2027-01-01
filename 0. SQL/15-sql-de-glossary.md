## Table of Contents

- [How to use](#how-to-use)
- [Relational & query language](#relational--query-language)
- [Joins & set operations](#joins--set-operations)
- [Keys & identifiers](#keys--identifiers)
- [Dimensional modeling & marts](#dimensional-modeling--marts)
- [Metrics & aggregation](#metrics--aggregation)
- [Windows & advanced SQL](#windows--advanced-sql)
- [Physical design & performance](#physical-design--performance)
- [Pipeline, ETL & quality](#pipeline-etl--quality)
- [Transactions & concurrency](#transactions--concurrency)
- [Time & timestamps](#time--timestamps)
- [NULL & logic](#null--logic)
- [Warehouse & dialect jargon](#warehouse--dialect-jargon)

# SQL & data engineering glossary

Short definitions for **keywords and jargon** you hear in DE interviews and in pipeline SQL—not a syntax tutorial. For examples and depth, follow links to topic notes (`01`–`14`).

---

## How to use

| If you hear… | Look under… |
|--------------|-------------|
| “Fix the grain” | [Dimensional modeling](#dimensional-modeling--marts) |
| “Push predicates” | [Relational](#relational--query-language), [Physical design](#physical-design--performance) |
| “Fan-out on the join” | [Joins](#joins--set-operations) |

Terms are **grouped by theme**; some appear in multiple buckets in conversation (e.g. **cardinality**).

---

## Relational & query language

**Relation** — Table/view as a set of rows (mathematical “relation”); columns are attributes.

**Tuple / row** — One record in a table.

**Attribute / column** — Named field on a relation.

**Degree** — Number of **columns** in a relation (e.g. `SELECT a, b, c` has degree 3). Not the same as row count.

**Arity** — Often used like degree (number of attributes); in functions, number of arguments.

**Cardinality (column)** — How many **distinct values** a column has (low vs high cardinality)—affects indexes, `PARTITION BY`, and skew.

**Cardinality (join result)** — Number of rows **after** a join; can explode vs input row counts (see **fan-out**).

**Predicate** — Boolean condition in `WHERE`, `ON`, or `HAVING` (e.g. `status = 'paid' AND order_ts >= :start`). “Selective predicate” = filters out most rows.

**Projection** — Choosing which **columns** appear (`SELECT col1, col2`).

**Selection** — Filtering **rows** (`WHERE`).

**Query plan** — How the engine executes SQL (logical vs physical plan); inspect with `EXPLAIN` ([performance](13-performance-tuning.md)).

**Optimizer** — Chooses joins, indexes, and join order from stats and cost model.

**Sargable** — Predicate shape that can use an index (e.g. `col >= :x`); wrapping `col` in a function often is **not** sargable.

**CTE (common table expression)** — Named subquery in `WITH … AS (…)` for readable multi-step SQL ([subqueries](05-subqueries.md)).

**Subquery** — Query nested inside another (`IN`, `EXISTS`, `FROM`, scalar in `SELECT`).

**Correlated subquery** — Inner query references outer row; may run per outer row ([subqueries](05-subqueries.md)).

**Set-based** — Logic expressed over whole tables (SQL preferred) vs row-by-row loops in procedural code.

---

## Joins & set operations

**Equi-join** — Join condition uses equality (`a.id = b.id`).

**Theta join** — Join on non-equality comparisons (`<`, `BETWEEN`, etc.).

**Cartesian product** — Every row of A paired with every row of B; `CROSS JOIN` or missing join condition. Usually accidental on facts.

**Fan-out (join fan-out)** — Row count **multiplies** when a key matches multiple rows on the other side (non-unique dimension key). Inflates `SUM()` ([joins](04-joins.md)).

**Semi-join** — “Rows in A that **have** a match in B” without duplicating A (`EXISTS`, `IN`).

**Anti-join** — “Rows in A with **no** match in B” (`NOT EXISTS`, `NOT IN` with NULL caution).

**As-of join** — Point-in-time match: attach dimension/rate valid **at event time** (`BETWEEN valid_from AND valid_to` or last tick ≤ event) ([joins](04-joins.md)).

**Preserved side** — In outer joins, the table that keeps all rows (`LEFT` → left preserved).

**Driving table** — Table the planner reads first to drive nested loops (concept in plan tuning).

**INTERSECT / EXCEPT** — Set overlap / set difference on query results ([interview bank](14-interview-qa-bank.md)).

---

## Keys & identifiers

**Primary key (PK)** — Unique, not null identifier for a table’s grain ([constraints](09-constraints.md)).

**Foreign key (FK)** — Child column(s) referencing parent PK; enforces referential integrity where enabled.

**Natural key** — Business identifier (`customer_id`, `order_number` from source).

**Surrogate key** — System-generated stable key (`customer_key` serial/UUID), especially for **SCD2** and facts.

**Business key** — Stable id from source used for dedupe and merge idempotency (may differ from PK in staging).

**Mart key** — Informal term: the **key you use in the mart** for merge/dedupe—often **surrogate** on dims, or composite `(business_date, entity_id)` on facts. Clarify in design docs which key is “the” mart key.

**Composite key** — Key made of multiple columns (`order_id`, `line_no`).

**Candidate key** — Any column set that could uniquely identify a row; one becomes PK.

**Unique constraint / unique index** — Enforces uniqueness; can support `ON CONFLICT` ([constraints](09-constraints.md)).

**Watermark key** — Column (often `updated_at`) used for incremental extracts (`WHERE updated_at > :last_run`).

---

## Dimensional modeling & marts

**Grain** — What **one row represents** (“one order line”, “one user per day”). Wrong grain → double-counting ([interview bank](14-interview-qa-bank.md)).

**Fact table** — Measurable events/transaction at a defined grain (`fact_order_lines`, `fact_events`).

**Dimension table** — Descriptive context (`dim_customer`, `dim_product`, `dim_date`).

**Measure / metric** — Numeric fact column to aggregate (`amount`, `quantity`).

**Data mart / mart** — Subject-area analytic tables (often `analytics` schema) built from staging.

**Star schema** — Facts at center, dimensions denormalized around them (few joins in BI SQL).

**Snowflake schema** — Normalized dimensions (hierarchies split to child tables); more joins.

**Degenerate dimension** — High-cardinality id stored on fact without its own dim (`order_number`).

**Bridge table** — Many-to-many link (`account_user_bridge`) between facts and dims.

**Conformed dimension** — Shared dim reused across multiple facts for comparable metrics.

**Role-playing dimension** — Same dim table joined multiple times with aliases (`order_date`, `ship_date`).

**SCD (slowly changing dimension)** — History for changing dim attributes; **Type 1** overwrite, **Type 2** new row per version, **Type 3** limited “previous value” column ([constraints](09-constraints.md), [interview bank](14-interview-qa-bank.md)).

**Medallion / zone** — **Raw → staging → analytics** (bronze/silver/gold naming) ([DDL](01-ddl.md)).

**Staging** — Landed, lightly cleaned data before business rules and marts.

**Snapshot fact** — Periodic image (inventory balance); not one row per transaction.

**Transaction fact** — One row per business event at event grain.

---

## Metrics & aggregation

**Additive measure** — Can `SUM` across all dimensions (revenue, quantity).

**Semi-additive measure** — Summable across some dims, not others (balance: sum accounts, don’t sum across days).

**Non-additive measure** — Ratios/percentages; don’t sum—recompute from components.

**Rollup** — Aggregate to coarser grain (`GROUP BY` day instead of event).

**Drill-down** — Finer grain (day → order line).

**GROUP BY** — Collapse rows sharing key values into one row per group.

**HAVING** — Filter **after** aggregation (on groups); `WHERE` filters before ([DQL](03-dql.md)).

**Pivot / unpivot** — Wide ↔ tall layouts (`CASE` aggregates or `PIVOT`/`UNPIVOT`) ([DQL](03-dql.md)).

**Control total** — Reconciliation sum compared source vs target (`SUM(amount)` match).

---

## Windows & advanced SQL

**Window function / analytic function** — Per-row calc over a **partition** without collapsing rows (`OVER (...)`).

**Partition (window)** — Group of rows window runs within (`PARTITION BY customer_id`)—not table partitioning.

**Frame** — Which rows in the partition count for this row (`ROWS BETWEEN …`).

**Ranking functions** — `ROW_NUMBER`, `RANK`, `DENSE_RANK`, `NTILE` ([window functions](06-window-functions.md)).

**Offset functions** — `LAG`, `LEAD` (prior/next row in order).

**QUALIFY** — Filter on window results (Snowflake, BigQuery) without wrapping in CTE ([window functions](06-window-functions.md)).

**Gaps and islands** — Grouping consecutive rows into segments (sessions, streaks).

**Idempotent dedupe** — `ROW_NUMBER … WHERE rn = 1` with stable tie-breaker.

---

## Physical design & performance

**Index** — Auxiliary structure to find rows by key/range faster ([indexes](07-indexes.md)).

**B-tree** — Default PostgreSQL index; good for equality and range on scalar columns.

**GIN** — Index type for composite values like `JSONB` containment.

**Covering index / INCLUDE** — Index carries extra columns to enable **index-only scan**.

**Index-only scan** — Query answered from index without heap fetch (when visible).

**Sequential scan (seq scan)** — Read whole table (or large slice); OK when most rows needed.

**Partition (table)** — Split one logical table into child partitions (often by date) for prune and drop.

**Partition pruning** — Skip partitions that cannot contain matching rows.

**Clustering / cluster key** — Co-locate related rows in warehouse storage (Snowflake, BigQuery) ([indexes](07-indexes.md)).

**Micro-partition** — Snowflake storage unit; pruning by min/max metadata.

**Predicate pushdown** — Apply filters as early as possible (source, partition, index) ([performance](13-performance-tuning.md)).

**Spill** — Sort/hash exceeds memory; writes to disk (slow).

**Skew** — Uneven data per key causing one task/partition to dominate (hot `country`, `NULL`).

**ANALYZE** — Refresh table statistics for the planner.

**VACUUM** — Reclaim dead row space and update visibility (PostgreSQL).

**Leftmost prefix** — Composite B-tree `(a, b)` usable for predicates on leading column `a`; affects **redundant index** audits ([indexes](07-indexes.md)).

---

## Pipeline, ETL & quality

**ETL / ELT** — Extract–transform–load vs extract–load–transform (transform in warehouse SQL).

**Idempotent (job)** — Running twice with same input leaves the same result (delete+insert day, `MERGE` on key).

**Incremental load** — Only new/changed rows since **watermark**.

**Full refresh** — Rebuild entire table from scratch each run.

**Backfill** — Reload historical range after fix or new column.

**CDC (change data capture)** — Stream of inserts/updates/deletes from source (`op` column in merge).

**MERGE / upsert** — `MERGE` or `INSERT … ON CONFLICT` match and update/insert ([DML](02-dml.md)).

**Soft delete** — Row kept with `is_deleted` / `deleted_at`; filter in marts.

**Hard delete** — Row physically removed.

**Reconciliation** — Compare counts/sums between systems at same grain.

**Orphan row** — Fact or child referencing missing parent dim key.

**Late-arriving data** — Facts or dims show up after dependent loads; needs lookback or restatement.

**Lookback window** — Re-process last N days of incremental for corrections.

**Lineage** — Where data came from and which transforms ran (often outside pure SQL).

**DQ (data quality)** — Checks (uniqueness, null rate, FK orphans) in SQL or tools.

**SLA** — Freshness/latency target for a table or pipeline.

**OLTP** — Transactional source DB (row-oriented, many small writes).

**OLAP** — Analytic workloads (large scans, aggregations; warehouse).

---

## Transactions & concurrency

**ACID** — Atomicity, consistency, isolation, durability ([transactions](08-transactions.md)).

**Transaction** — Group of statements commit or rollback together.

**Isolation level** — How much one session sees another’s in-flight changes (`READ COMMITTED`, etc.).

**Dirty read / non-repeatable read / phantom read** — Concurrency anomalies by isolation level.

**Lock** — Row/table lock from `UPDATE` or `SELECT … FOR UPDATE`.

**SKIP LOCKED** — Workers skip rows locked by others (job queue pattern).

**WAL (write-ahead log)** — PostgreSQL durability log; large transactions inflate WAL.

**Advisory lock** — App-defined mutex in PostgreSQL (`pg_advisory_lock`).

---

## Time & timestamps

**TIMESTAMPTZ** — Instant stored with timezone awareness; preferred for event times ([DDL](01-ddl.md)).

**Business date / reporting date** — Calendar day in business TZ (e.g. IST), derived for daily marts.

**Business timezone** — TZ used to truncate “which day” an event belongs to.

**UTC** — Canonical storage timezone for global pipelines.

**Truncation** — `DATE_TRUNC('day', ts)` or cast to `DATE` for daily grain.

**Date spine / calendar table** — Dense date dimension for zero-fill reporting.

**Sessionization** — Group events into sessions by gap threshold ([window functions](06-window-functions.md)).

---

## NULL & logic

**NULL** — Missing/unknown; not equal to anything including NULL.

**Three-valued logic** — `TRUE`, `FALSE`, `UNKNOWN` (NULL in predicates).

**IS NULL / IS NOT NULL** — Correct null tests (not `= NULL`).

**COALESCE** — First non-NULL argument; standard null-handling.

**Unknown member** — Dim row (`customer_key = -1`) for unresolved FKs in facts.

---

## Warehouse & dialect jargon

**Variant / JSONB** — Semi-structured column type (Snowflake VARIANT, Postgres JSONB).

**Shredding** — Extract JSON fields into typed relational columns.

**External table** — Metadata pointing at files in object storage; SQL reads files directly.

**Slot (BigQuery)** — Query compute unit; bytes scanned drives cost.

**Warehouse (Snowflake)** — Compute cluster for running SQL (size, scale).

**Time travel** — Query historical table versions (Snowflake) for recovery/audit.

**Zero-copy clone** — Cheap copy of table metadata for dev/test (Snowflake).

**External function / UDF** — User-defined function in SQL ([functions](12-functions.md)).

**VOLATILE / STABLE / IMMUTABLE** — PostgreSQL function purity; affects optimization ([functions](12-functions.md)).

**dbt** — SQL transform framework (models, tests, refs)—often replaces heavy stored procedures ([stored procedures](11-stored-procedures.md)).

---

## Cross-links

| File | Focus |
|------|--------|
| [01-ddl.md](01-ddl.md) – [13-performance-tuning.md](13-performance-tuning.md) | Topic notes |
| [14-interview-qa-bank.md](14-interview-qa-bank.md) | Extra interview Q&A |
| [de-notes-test-database-reference.md](de-notes-test-database-reference.md) | Practice schema names |