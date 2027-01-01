## Table of Contents

- [BEGIN / COMMIT / ROLLBACK](#begin-commit-rollback)
- [Savepoints](#savepoints)
- [Isolation (conceptual levels)](#isolation-conceptual-levels)
- [Row-level locking (PostgreSQL)](#row-level-locking-postgresql)
- [Idempotent job pattern](#idempotent-job-pattern)
- [DDL and transactions](#ddl-and-transactions)
- [Pitfalls](#pitfalls)
- [Interview & trick questions (data engineering)](#interview--trick-questions-data-engineering)

# Transactions

Transactions group writes into **atomic** units (ACID). Pipeline jobs use them for **exactly-once-ish** loads: delete a partition and reload in one commit.

**See also:** [DML](02-dml.md), [performance](13-performance-tuning.md).

---

## BEGIN / COMMIT / ROLLBACK

```sql
BEGIN;

UPDATE analytics.load_watermark
SET last_success_ts = NOW()
WHERE pipeline_name = 'orders_daily';

INSERT INTO analytics.fact_orders
SELECT * FROM staging.orders_delta;

COMMIT;
```

Watermark and fact load commit together—if insert fails, rollback avoids marking the pipeline successful without data.

```sql
BEGIN;
DELETE FROM staging.bad_batch WHERE batch_id = '20260101-a';
-- validation fails:
ROLLBACK;  -- undo delete and any other changes in this transaction
```

`ROLLBACK` restores the prior state when validation fails after a destructive step.

---

## Savepoints

```sql
BEGIN;
INSERT INTO staging.events SELECT * FROM raw.events_batch_1;
SAVEPOINT after_batch_1;

INSERT INTO staging.events SELECT * FROM raw.events_batch_2;
-- batch 2 invalid:
ROLLBACK TO SAVEPOINT after_batch_1;
COMMIT;  -- keeps batch 1 only
```

Savepoints isolate failure to one batch without losing earlier work in the same transaction.

---

## Isolation (conceptual levels)

| Level | Typical behavior |
|-------|------------------|
| Read committed | Sees committed rows; non-repeatable reads possible |
| Repeatable read | Stable snapshot for transaction (PostgreSQL default for RR) |
| Serializable | Strongest; may get serialization failures to retry |

```sql
BEGIN TRANSACTION ISOLATION LEVEL READ COMMITTED;
-- long-running ETL read while writers commit
SELECT COUNT(*) FROM staging.orders;
COMMIT;
```

Lowering isolation can be acceptable for approximate monitoring reads that tolerate concurrent writes.

DE jobs: keep transactions **short**; avoid holding locks while calling external APIs.

---

## Row-level locking (PostgreSQL)

```sql
BEGIN;
SELECT * FROM staging.inventory
WHERE sku = 'ABC'
FOR UPDATE;  -- block concurrent updates to these rows

UPDATE staging.inventory SET qty = qty - 1 WHERE sku = 'ABC';
COMMIT;
```

`FOR UPDATE` serializes competing decrements on the same SKU—prevents lost updates under concurrency.

```sql
-- Skip locked rows instead of waiting (queue workers)
BEGIN;  -- claim + update are one atomic unit

SELECT job_id
FROM staging.jobs
WHERE status = 'ready'              -- only jobs not yet claimed
ORDER BY created_at                   -- oldest first (FIFO)
FOR UPDATE SKIP LOCKED                -- lock row; skip rows locked by other workers
LIMIT 1;                              -- one job per worker this round

UPDATE staging.jobs
SET status = 'running',               -- others no longer see this job as 'ready'
    worker_id = :me,
    started_at = NOW()
WHERE job_id = :job_id;               -- bind from SELECT result (app/PLpgSQL)

COMMIT;  -- persist claim; row lock released
```

- **`FOR UPDATE`** — Row lock on the returned row until the transaction ends.
- **`SKIP LOCKED`** — If another worker already locked a row, don’t wait—skip it and try the next match.

---

## Idempotent job pattern

**Idempotent** (an operation produces the same result whether you run it once or multiple times).

```sql
BEGIN;

DELETE FROM analytics.daily_kpis
WHERE kpi_date = CURRENT_DATE - 1;

INSERT INTO analytics.daily_kpis
SELECT CURRENT_DATE - 1, metric_name, metric_value
FROM staging.kpi_calc;

COMMIT;
```

Same replace-one-day pattern as daily revenue: safe to retry the job after a failure.

On failure, rerun the whole transaction—no partial day published.

---

## DDL and transactions

In PostgreSQL, most **DDL commits** the current transaction. Treat schema changes as separate deployment steps from data loads.

**Why DE cares** — bad assumption: one Airflow task does:

1. `BEGIN`
2. Bulk `INSERT` into staging
3. `CREATE INDEX` on staging
4. On failure → `ROLLBACK` “whole task”

**Reality:** step 3 may **commit** step 2. `ROLLBACK` no longer undoes the insert. You get **partial state** (data loaded; index half-built if `CONCURRENTLY`, etc.). Run **migrations/deploy** (DDL) separately from **pipeline** loads (DML).

---

## Pitfalls

- **Long transactions** bloat WAL/undo and block vacuum—batch work outside one giant txn when possible.
- **Deadlocks (lock order):** two transactions lock the **same rows in opposite order** (Txn1: A then B, Txn2: B then A)—each holds one row and waits for the other. PostgreSQL aborts one victim with **`40P01` deadlock detected**; that transaction must roll back.  
  **Prevent:** always lock in a **consistent order** (e.g. primary key ascending, or fixed table order: watermark then facts). **Handle:** catch `40P01`, rollback, retry with small backoff. Shorter transactions and less overlapping `FOR UPDATE` reduce how often this happens.
- **Autocommit surprises** in SQL clients—explicit `BEGIN` for multi-statement loads.

---

## Interview & trick questions (data engineering)

### Interview questions

**1. How do transactions support idempotent daily loads?**  
**Answer:** `BEGIN; DELETE FROM mart WHERE day = :d; INSERT … SELECT … WHERE day = :d; COMMIT;` Readers see all-or-nothing for that publish. Retry after failure doesn’t double-count.

**2. What does `SELECT … FOR UPDATE` do in an inventory/job queue pattern?**  
**Answer:** Locks selected rows so another worker can’t claim them. Pair with `SKIP LOCKED` for concurrent consumers without blocking on each other’s locks.

**3. Why are long-running ETL transactions risky on Postgres?**  
**Answer:** They hold back xmin, block vacuum, inflate bloat/WAL, and increase deadlock risk. Batch commits or stage then swap.

**4. How does DDL interact with transactions in PostgreSQL?**  
**Answer:** Most DDL commits the surrounding transaction (implicit commit). Don’t mix schema deploy and data load in one logical “transaction” without planning. See [DDL and transactions](#ddl-and-transactions) (why `BEGIN` → bulk `INSERT` → `CREATE INDEX` → `ROLLBACK` does not undo the load).

### Trick questions

**1. “We wrapped 50M row INSERT in one transaction for atomicity.”**  
**Answer:** Atomicity is good, but one huge txn can fill disk and block maintenance. Load and validate in staging (chunked if needed), then **publish** in a short transaction.

| Issue | Effect |
|-------|--------|
| WAL | Huge log; disk pressure, replica lag |
| Long visibility horizon | Blocks vacuum → bloat |
| Long duration | More lock overlap, deadlock risk |
| Failure | Rollback of 50M rows is slow and IO-heavy |

| Publish technique | Idea |
|-------------------|------|
| Partition swap / attach | Build new partition with data; short txn: detach old / attach new |
| Idempotent day replace | `BEGIN; DELETE FROM mart WHERE day = :d; INSERT … FROM staging; COMMIT;` |
| Table / metadata swap | Load `mart_new`; short txn rename or point view |

**2. “Read committed means no dirty reads, so our dashboard never sees partial loads.”**  
**Answer:** Readers can still see committed intermediate states between transactions. For a single coherent snapshot you need one transaction boundaries for publish or versioned tables.  
**One-liner:** `READ COMMITTED` = only see committed rows, evaluated fresh for each statement—not one fixed snapshot for the whole transaction, and not “all steps of the load at once.”
