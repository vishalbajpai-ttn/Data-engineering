# Basic Querying for Analysis

Query languages let you access data so you can understand it. The techniques below use **SQL** for RDBMSes. The same ideas apply to other query languages, such as **CQL** (Cassandra) and **Cypher** (Neo4j), and to **APIs**.

---

## Techniques

| Technique | SQL | Use |
|---|---|---|
| **Count rows** | `COUNT(*)` | How much data you have |
| **Count unique values** | `COUNT(DISTINCT col)` | Number of distinct values, e.g. unique dealers |
| **Sum** | `SUM(col)` | Total of a numeric column |
| **Average** | `AVG(col)` | Typical value |
| **Spread** | `STDDEV(col)` | How spread out values are. A large value means a wide spread, which the average alone can hide |
| **Extreme values** | `MAX(col)`, `MIN(col)` | Highest and lowest values |
| **Slice (filter by condition)** | `WHERE` | Rows that match one or more conditions. Use `BETWEEN` for ranges and `AND` / `OR` to combine conditions |
| **Sort** | `ORDER BY col ASC \| DESC` | Arrange rows, e.g. sales by purchase date to spot seasonal spikes |
| **Pattern match** | `LIKE 'pattern'` | Partial match. `%` matches any characters; `_` matches one character |
| **Group** | `GROUP BY col` | Aggregate per group, e.g. total spend per pincode |

**Note:** The lesson calls the condition-based technique `SLICE()`. In SQL, use `WHERE`.

---

## Examples

Table and column names are illustrative.

```sql
SELECT COUNT(*) FROM purchases;                              -- total records
SELECT COUNT(DISTINCT dealer) FROM purchases;                -- unique dealers
SELECT AVG(cost), STDDEV(cost) FROM purchases;               -- typical cost and spread
SELECT MAX(amount), MIN(amount) FROM purchases;              -- extremes
SELECT * FROM purchases WHERE cost BETWEEN 1000 AND 2000;    -- slice by range
SELECT * FROM purchases ORDER BY purchase_date ASC;          -- sort by date
SELECT * FROM purchases WHERE pincode LIKE '123__';          -- first 3 digits fixed, last 2 wildcards
SELECT pincode, SUM(amount) FROM purchases GROUP BY pincode; -- total spend per pincode
```

---

## Reading the results

- **Average + spread together:** An average near $6,000 can hide many low-cost rows and a few very expensive ones. A large standard deviation shows that.
- **Extremes:** MIN and MAX quickly show whether a value is plausible (useful before cleaning; see `data-wrangling.md`).

---

**See also:** `data-gathering.md` (sources and query tools), `data-wrangling.md` (cleaning before analysis).
