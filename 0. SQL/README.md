# SQL crash-course notes (`0. SQL/`)

PostgreSQL reference notes (`01-ddl.md`–`13-performance-tuning.md`) plus a local practice database for running the examples.

## Contents

| File | Purpose |
|------|---------|
| `01-ddl.md` … `13-performance-tuning.md` | Topic notes with SQL examples and in-page TOCs |
| [`14-interview-qa-bank.md`](14-interview-qa-bank.md) | Extra DE SQL interview Q&A (no duplicate of per-topic interview sections) |
| [`15-sql-de-glossary.md`](15-sql-de-glossary.md) | SQL & DE jargon glossary (grain, predicate, degree, mart key, …) |
| `sql-notes-plan.md` | Original structure plan (not the live layout) |
| [`local-setup.sql`](local-setup.sql) | Creates schemas, tables, sample data, views, indexes for `de_notes_test` |
| [`local-teardown.sql`](local-teardown.sql) | Drops database `de_notes_test` (terminates connections first) |
| [`de-notes-test-database-reference.md`](de-notes-test-database-reference.md) | Schema/table/view/FK/index reference aligned to `local-setup.sql` |

## Local database workflow

PostgreSQL **14+** on `localhost`. Use the `postgres` role if your OS user is not a DB role.

**1. Create and load** (first time or after teardown):

```bash
export PGHOST=localhost PGUSER=postgres
createdb de_notes_test
psql -d de_notes_test -v ON_ERROR_STOP=1 -f "0. SQL/local-setup.sql"
```

`local-setup.sql` is re-runnable: it drops prior `raw` / `staging` / `analytics` objects it owns, then rebuilds.

**2. Practice**

```bash
psql -h localhost -U postgres -d de_notes_test
```

See [`de-notes-test-database-reference.md`](de-notes-test-database-reference.md) for schemas (`raw`, `staging`, `analytics`, `public`), tables, and relationships.

**3. Reset**

```bash
psql -h localhost -U postgres -d postgres -v ON_ERROR_STOP=1 -f "0. SQL/local-teardown.sql"
```

Then repeat step 1.

## Note

`local-setup.sql` comments mention `de_notes` as an example name; this repo’s teardown and reference use **`de_notes_test`**.