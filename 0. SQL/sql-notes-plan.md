# SQL crash-course notes — structure plan

This document defines the proposed layout and content style for SQL reference notes under `0. SQL/`. **Plan only:** do not create subfolders or note files until the structure is confirmed and screenshot-aligned topics are finalized.

---

## Folder and file naming

Each SQL category gets one **numbered kebab-case folder** and **one markdown file** inside it, named after the category topic (not the folder number).

| Folder | Note file | Primary focus |
|--------|-----------|---------------|
| `01-ddl/` | `ddl.md` | Data definition: schemas, tables, types, `CREATE` / `ALTER` / `DROP` |
| `02-dml/` | `dml.md` | Data manipulation: `INSERT`, `UPDATE`, `DELETE`, `MERGE` / upsert patterns |
| `03-dql/` | `dql.md` | Querying: `SELECT`, filters, sorting, aggregation, set operations |
| `04-joins/` | `joins.md` | Join types, join conditions, semi/anti patterns for pipelines |
| `05-subqueries/` | `subqueries.md` | Subqueries, correlated subqueries, `EXISTS`, `IN` |
| `06-window-functions/` | `window-functions.md` | `OVER`, partitions, ranking, offsets, aggregates as windows |
| `07-indexes/` | `indexes.md` | Index types, when to index, tradeoffs for ETL and serving |
| `08-transactions/` | `transactions.md` | ACID, isolation, `BEGIN` / `COMMIT` / `ROLLBACK`, locks |
| `09-constraints/` | `constraints.md` | PK, FK, unique, check, not null, deferrable constraints |
| `10-views/` | `views.md` | Views, materialized views, security and abstraction |
| `11-stored-procedures/` | `stored-procedures.md` | Procedures, control flow, when DE teams use them |
| `12-functions/` | `functions.md` | Scalar and table functions, UDFs in warehouses |
| `13-performance-tuning/` | `performance-tuning.md` | Plans, stats, pushdown, common anti-patterns |

Example path: `0. SQL/03-dql/dql.md`.

Optional later (only if confirmed): a short `README.md` in `0. SQL/` linking to categories—**not** part of this plan’s first cut.

---

## What each note file should contain

Audience: someone who **already knows SQL** and wants **handy reference notes** for data engineering (warehouses, pipelines, analysis SQL).

Per file, aim for:

1. **Short scope blurb** — what this category covers in DE work (one paragraph).
2. **Annotated query examples** — real patterns with **inline `--` comments** explaining intent, not syntax tutorials from scratch.
3. **Dialect notes where it matters** — e.g. PostgreSQL vs Snowflake vs Spark SQL when behavior diverges (brief callouts, not a full comparison doc).
4. **Pitfalls / gotchas** — a small bullet list (NULLs in joins, `GROUP BY` rules, lock behavior, etc.).
5. **Cross-links** — markdown links to sibling category files when a topic spans folders (e.g. CTEs in `03-dql`, heavy join patterns in `04-joins`).

Style should match intro notes in this repo: headings, occasional tables, fenced `sql` blocks with comments (see `0. Introduction of Data Engineering/data-querying.md`).

Example fragment (illustrative style only):

```sql
-- Daily grain: dedupe events before load to staging
SELECT DISTINCT ON (user_id, event_date)
  user_id,
  event_date,
  event_type
FROM raw.events
ORDER BY user_id, event_date, ingested_at DESC;  -- keep latest row per key
```

---

## Full topic coverage (screenshots + data engineering)

The eventual notes must cover **everything from the course screenshots** below, **mapped into the folders above** (some topics span multiple files), **plus** additional DE-relevant SQL topics beyond the screenshots.

### Screenshot 1 — foundations and `SELECT` basics

- Data & Database
- SQL
- DBMS
- Introduction to PostgreSQL
- SQL Statement Fundamentals
- SELECT Statement
- SELECT DISTINCT Statement
- COUNT Function
- SELECT WHERE — Part One
- SELECT WHERE — Part Two
- LIMIT Clause

*Mapping:* mostly `03-dql/`; PostgreSQL intro as a short dialect section in relevant files or a future optional `00-foundations/` only if we add it after confirmation.

### Screenshot 2 — filtering, grouping, joins, sets, CTEs

- ORDER BY
- BETWEEN
- IN
- LIKE and ILIKE
- GROUP BY AND HAVING
- Introduction to JOINs
- Full Outer Joins
- Left Outer Join
- Right Outer Joins
- UNION vs Union All
- CTE
- Subqueries

*Mapping:* `03-dql/` (ORDER BY, BETWEEN, IN, LIKE/ILIKE, GROUP BY/HAVING, UNION, CTEs); `04-joins/` (all join types); `05-subqueries/` (subqueries and correlated patterns).

### Additional SQL topics (data engineering, beyond screenshots)

Non-exhaustive list to fold into the numbered categories as we build:

- Common aggregations (`SUM`, `AVG`, `MIN`, `MAX`, `STDDEV`, percentiles where supported)
- `CASE` / conditional expressions
- Date/time functions and timezone pitfalls
- `NULL` handling (`COALESCE`, `NULLIF`, three-valued logic)
- Pivots / unpivot (`CASE` pivot, `UNPIVOT` / `LATERAL` where available)
- Incremental patterns (`MERGE`, `INSERT ... ON CONFLICT`, `DELETE` + `INSERT`)
- Temp tables, CTAS, and staging schemas
- `EXPLAIN` / query plans (tie to `13-performance-tuning/`)
- Permissions and roles (`GRANT` / `REVOKE`) — light DE coverage in `01-ddl/` or `10-views/`
- Sampling, `QUALIFY` (warehouse-specific), and partition pruning awareness

Exact placement will be decided when implementing each file so sections stay scannable.

---

## Scope guardrails

- **Do not create** the `01-ddl/` … `13-performance-tuning/` folders or their `.md` note files yet.
- **Do not modify** other repo files for this effort until the user confirms this plan.
- **Next step:** user confirms structure (and shares or re-attaches screenshots if needed); then create folders and fill notes category by category.