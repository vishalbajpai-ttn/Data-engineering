## Table of Contents

- [PostgreSQL procedure (SQL, PL/pgSQL)](#postgresql-procedure-sql-plpgsql)
- [Parameterized batch with exception handling](#parameterized-batch-with-exception-handling)
- [Snowflake stored procedure (JavaScript sketch)](#snowflake-stored-procedure-javascript-sketch)
- [When DE teams use procedures](#when-de-teams-use-procedures)
- [Pitfalls](#pitfalls)
- [Interview & trick questions (data engineering)](#interview--trick-questions-data-engineering)

# Stored procedures

Procedures bundle **multi-step SQL** on the server. Data engineering teams use them sparingly—prefer orchestration (Airflow, dbt)—but they appear in legacy warehouses and operational databases.

**See also:** [functions](12-functions.md), [transactions](08-transactions.md).

---

## PostgreSQL procedure (SQL, PL/pgSQL)

```sql
CREATE OR REPLACE PROCEDURE analytics.refresh_daily_kpis(p_date DATE)
LANGUAGE plpgsql
AS $$
BEGIN
  DELETE FROM analytics.daily_kpis WHERE kpi_date = p_date;

  INSERT INTO analytics.daily_kpis (kpi_date, metric_name, metric_value)
  SELECT p_date, 'order_count', COUNT(*)
  FROM staging.orders
  WHERE DATE(order_ts) = p_date;

  COMMIT;  -- procedures can commit (PostgreSQL 11+)
END;
$$;
```

Procedure wraps delete-and-reload for one KPI date—callable from a scheduler without shipping multiple statements from the client.

```sql
CALL analytics.refresh_daily_kpis(DATE '2026-01-15');
```

`CALL` runs the packaged logic with a parameter—same entry point for manual replays and jobs.

---

## Parameterized batch with exception handling

```sql
CREATE OR REPLACE PROCEDURE staging.load_batch(p_batch_id TEXT)
LANGUAGE plpgsql
AS $$
BEGIN
  INSERT INTO staging.events
  SELECT * FROM raw.events WHERE batch_id = p_batch_id;

  UPDATE staging.batch_control
  SET status = 'loaded', loaded_at = NOW()
  WHERE batch_id = p_batch_id;
EXCEPTION
  WHEN OTHERS THEN
    UPDATE staging.batch_control SET status = 'failed' WHERE batch_id = p_batch_id;
    RAISE;
END;
$$;
```

Exception block marks the batch failed but still re-raises so the orchestrator sees the error.

---

## Snowflake stored procedure (JavaScript sketch)

```sql
CREATE OR REPLACE PROCEDURE analytics.run_incremental_load()
RETURNS STRING
LANGUAGE JAVASCRIPT
AS
$$
  snowflake.execute({ sqlText: `DELETE FROM analytics.fact WHERE load_date = CURRENT_DATE()` });
  snowflake.execute({ sqlText: `INSERT INTO analytics.fact SELECT * FROM staging.delta` });
  return 'OK';
$$;
```

Snowflake procedures often chain SQL via `snowflake.execute`—transaction boundaries follow Snowflake rules, not Postgres.

Syntax and transaction rules differ—read Snowflake docs before mixing procedures and tasks.

---

## When DE teams use procedures

| Use | Prefer instead |
|-----|----------------|
| Atomic refresh in legacy DB | dbt incremental model + orchestrator |
| Reusable DBA maintenance | Migration scripts in repo |
| Vendor-packaged ETL in DB | Modern warehouse SQL + scheduler |

---

## Pitfalls

- **Hidden logic** not in git-reviewed SQL files—mirror definitions in version control.
- **Testing** stored procedures is harder than plain SQL modules—keep bodies thin.
- **Engine lock-in:** procedures rarely port across Postgres, Snowflake, SQL Server without rewrite.

---

## Interview & trick questions (data engineering)

### Interview questions

**1. Why do many modern DE teams prefer dbt + Airflow over stored procedures?**  
**Answer:** Version control, code review, testing, lineage, and engine-portable SQL in git; orchestration handles retries/dependencies. Procedures hide logic in the DB and are harder to CI.

**2. When might a procedure still make sense?**  
**Answer:** Legacy ops DB, tight transactional batch (load raw batch + update watermark + commit), or DBA maintenance tasks—keep bodies thin and mirror definitions in repo.

**3. How do procedures differ from functions in PostgreSQL?**  
**Answer:** Procedures can `COMMIT`/`ROLLBACK` inside (transaction control); functions run in caller’s transaction and return values—functions for expressions, procedures for multi-step jobs.

**4. How do you test a batch-load procedure safely?**  
**Answer:** Dev database, fixture data, assert row counts and watermarks; avoid prod-only paths; wrap idempotent design (batch_id already loaded → skip).

### Trick questions

**1. “Moving our Python ETL into a stored procedure improved observability.”**  
**Answer:** Often the opposite—logs live in DB, not your pipeline monitoring. Centralize metrics in the orchestrator unless you instrument the procedure heavily.

**2. “Procedures are faster because they run on the server.”**  
**Answer:** Network round-trips drop, but work is the same SQL—bad plans in a procedure are still bad. Set-based SQL + right warehouse size beats procedural row loops.
