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
SELECT * FROM staging.jobs
WHERE status = 'ready'
ORDER BY created_at
FOR UPDATE SKIP LOCKED
LIMIT 1;
```

`SKIP LOCKED` lets multiple workers grab different jobs without blocking on each other’s locks.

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

---

## Pitfalls

- **Long transactions** bloat WAL/undo and block vacuum—batch work outside one giant txn when possible.
- **Deadlocks:** access tables in a consistent order; retry on `40P01` in apps.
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
**Answer:** Most DDL commits the surrounding transaction (implicit commit). Don’t mix schema deploy and data load in one logical “transaction” without planning.

### Trick questions

**1. “We wrapped 50M row INSERT in one transaction for atomicity.”**  
**Answer:** Atomicity is good, but one huge txn can fill disk and block maintenance. Often stage uncommitted to temp, then short transaction for metadata swap or partition exchange.

**2. “Read committed means no dirty reads, so our dashboard never sees partial loads.”**  
**Answer:** Readers can still see committed intermediate states between transactions. For a single coherent snapshot you need one transaction boundaries for publish or versioned tables.
