## Table of Contents

- [PRIMARY KEY](#primary-key)
- [FOREIGN KEY](#foreign-key)
- [UNIQUE](#unique)
- [NOT NULL](#not-null)
- [CHECK](#check)
- [DEFAULT](#default)
- [Deferrable constraints (batch loads)](#deferrable-constraints-batch-loads)
- [Naming convention](#naming-convention)
- [Pitfalls](#pitfalls)
- [Interview & trick questions (data engineering)](#interview--trick-questions-data-engineering)

# Constraints

Constraints document and enforce **data rules** at load time—cheaper than fixing bad facts downstream. Use them on curated layers; staging may stay loose with checks in SQL transforms.

**See also:** [DDL](01-ddl.md), [indexes](07-indexes.md).

---

## PRIMARY KEY

```sql
ALTER TABLE analytics.dim_customer
ADD CONSTRAINT pk_dim_customer PRIMARY KEY (customer_id);
```

Primary key declares the stable grain of the dimension—every downstream join assumes one row per `customer_id`.

```sql
-- Composite key (line items)
ALTER TABLE analytics.fact_order_lines
ADD CONSTRAINT pk_order_lines PRIMARY KEY (order_id, line_number);
```

Composite PKs model natural grains like order line—both columns together must be unique.

---

## FOREIGN KEY

```sql
ALTER TABLE analytics.fact_orders
ADD CONSTRAINT fk_fact_orders_customer
FOREIGN KEY (customer_id)
REFERENCES analytics.dim_customer (customer_id);
```

FK enforces referential integrity at load time so facts cannot point at missing dimension members.

```sql
-- Soft enforcement in pipelines: validate before load
SELECT o.order_id
FROM staging.orders o
LEFT JOIN staging.customers c ON c.customer_id = o.customer_id
WHERE c.customer_id IS NULL;
```

Same orphan check as joins QA—run in SQL transforms when staging skips hard FKs for speed.

`ON DELETE CASCADE` / `RESTRICT` / `SET NULL` define behavior when parent rows change—pick explicitly for SCD tables.

---

## UNIQUE

```sql
ALTER TABLE analytics.dim_product
ADD CONSTRAINT uq_product_sku UNIQUE (sku);
```

Unique on business key (`sku`) prevents duplicate products even if surrogate keys differ.

```sql
-- Natural key + effective dating (Type 2) often uses unique on (business_key, valid_from)
ALTER TABLE analytics.dim_customer_scd
ADD CONSTRAINT uq_customer_version UNIQUE (customer_id, valid_from);
```

Version uniqueness stops two active rows for the same customer starting on the same date.

---

## NOT NULL

```sql
ALTER TABLE analytics.fact_orders
ALTER COLUMN order_ts SET NOT NULL;
```

NOT NULL on facts forces complete event times—fail fast at insert instead of silent NULL timestamps in BI.

Combine with `CHECK` in ETL: reject loads where required fields are null.

---

## CHECK

```sql
ALTER TABLE analytics.fact_orders
ADD CONSTRAINT chk_amount_positive CHECK (amount >= 0);
```

CHECK encodes simple domain rules the database rejects automatically—refunds may need negative amounts elsewhere by design.

```sql
ALTER TABLE staging.events
ADD CONSTRAINT chk_event_type CHECK (event_type IN ('login', 'purchase', 'logout'));
```

Allowlists in CHECK catch typos in enum-like columns before they pollute metrics.

---

## DEFAULT

```sql
ALTER TABLE staging.orders
ALTER COLUMN created_at SET DEFAULT NOW();
```

Defaults fill omitted columns on insert—useful for audit timestamps without repeating `NOW()` in every loader.

Defaults apply on **INSERT** when column omitted—not a substitute for backfill logic.

---

## Deferrable constraints (batch loads)

```sql
ALTER TABLE analytics.fact_orders
ADD CONSTRAINT fk_fact_orders_customer
FOREIGN KEY (customer_id) REFERENCES analytics.dim_customer (customer_id)
DEFERRABLE INITIALLY DEFERRED;

BEGIN;
SET CONSTRAINTS fk_fact_orders_customer DEFERRED;
INSERT INTO analytics.dim_customer (customer_id, email) VALUES (999, 'x@y.com');
INSERT INTO analytics.fact_orders (order_id, customer_id, amount) VALUES (1, 999, 10);
COMMIT;
```

Deferred FK checks run at commit so you can insert parent and child in either order within one transaction.

---

## Naming convention

```sql
-- pk_<table>, fk_<child>_<parent>, uq_<table>_<cols>, chk_<table>_<rule>
```

Consistent names make migration logs and error messages scannable in large repos.

---

## Pitfalls

- **FK on huge staging tables** slows parallel loads—validate in SQL, enforce on mart tables.
- **CHECK with mutable rules** (promo codes) may belong in application logic, not DB.
- **Adding constraints without validating existing data** fails—run audit queries first.

---

## Interview & trick questions (data engineering)

### Interview questions

**1. Where do you enforce FKs in a medallion architecture?**  
**Answer:** Often enforce on **analytics** marts for BI integrity; **staging** may omit FKs (orphan keys for QA, parallel loads) and validate with SQL checks. Raw usually has no FKs.

**2. `UNIQUE` on `(customer_id, valid_from)` for SCD2—what does it guarantee?**  
**Answer:** At most one dimension version per customer per effective date—prevents overlapping type-2 rows for the same start date.

**3. When is `CHECK` appropriate vs app validation?**  
**Answer:** `CHECK` for stable invariants (`amount >= 0`, enum-like sets). Avoid volatile business rules that change weekly—migrations hurt. Audit before `ADD CONSTRAINT` on legacy data.

**4. What is deferrable constraint used for?**  
**Answer:** Batch loads that insert parent and child in one transaction can defer FK check to `COMMIT`—rare in modern ETL but useful for circular references in one txn.

### Trick questions

**1. “We skipped FK on staging.orders → customers so joins are faster.”**  
**Answer:** FKs cost on insert; skipping is a valid staging choice—but then **you** must run orphan detection before publishing facts.

**2. “PRIMARY KEY and UNIQUE are the same thing.”**  
**Answer:** PK implies NOT NULL and is the main row identifier (one per table). Multiple UNIQUE constraints allowed; NULL behavior differs by engine for UNIQUE columns.
