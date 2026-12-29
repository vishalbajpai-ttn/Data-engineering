## Table of Contents

- [Rapid-fire Q&A](#rapid-fire-qa)
- [Scenario questions](#scenario-questions)
- [Comparisons](#comparisons)
- [Trick questions](#trick-questions)
- [Behavioral hooks](#behavioral-hooks)

# Data warehousing — interview Q&A and scenarios

---

## Rapid-fire Q&A

**What is a data warehouse?** Integrated, subject-oriented, time-variant, non-volatile data for **analysis** (Inmon-style definition—still asked).

**OLAP operations?** **Slice**, **dice**, **drill down/up**, **pivot**.

**3-tier DW architecture?** Bottom: source DBs · Middle: **OLAP** / integration · Top: **BI** tools.

**What is a data mart?** Subject-specific subset (often star schema) for one department.

**Fact table grain example?** “One row per order line shipped.”

**Conformed dimension?** Shared dim (`dim_date`) across multiple fact tables.

**Type 2 SCD?** New row when attribute changes; track `valid_from` / `valid_to`.

**Degenerate dimension?** Order ID in fact—no separate dim table.

**Bus matrix?** Kimball: facts vs conformed dimensions across business processes.

**ELT vs ETL?** Transform in warehouse vs before load.

**Why denormalize in marts?** Fewer joins at query time for BI.

**MPP warehouse?** Massively parallel processing—many nodes scan partitions in parallel (Snowflake, Redshift).

**Columnar storage?** Read only needed columns—fast aggregates on warehouses.

**Partitioning in DW?** Prune by `date` / region on large facts.

**Clustering / sorting keys?** Co-locate related rows for range filters (vendor-specific).

**Late-arriving dimension?** Fact loads before dim—use **unknown** member or late dim update.

**Surrogate vs natural key?** Surrogate is warehouse-generated stable join key.

**Junk dimension?** Bundle low-cardinality flags into one dim.

**Bridge table?** Many-to-many between facts and dims without fan-out.

**Data swamp?** Lake with no catalog, quality, or ownership.

**Lakehouse?** ACID tables on object storage (Delta/Iceberg) + lake economics.

---

## Scenario questions

**1. Design sales star schema for e-commerce.**  
**Answer:** `fact_order_line` grain = line item; dims: `date`, `customer`, `product`, `warehouse`, degenerate `order_id`; measures: qty, revenue, discount, cost; conformed `dim_product` if also used in inventory facts.

**2. Customer segment changed retroactively—how report last year’s revenue by **current** vs **historical** segment?**  
**Answer:** **Current:** join fact to dim where `is_current`. **Historical:** join on `order_date` between SCD2 `valid_from`/`valid_to` or store `customer_key` at fact load time.

**3. Daily sales job double-counted yesterday after rerun.**  
**Answer:** Missing **idempotency**—use `MERGE` on `(order_line_id)` or overwrite partition `dt=yesterday` only; audit staging vs prod row counts.

**4. CFO wants same KPI definition in Tableau and Snowflake.**  
**Answer:** **Semantic layer** or dbt metrics; conformed facts; document grain; avoid duplicate Excel logic.

**5. Migrate from on-prem Kimball mart to cloud.**  
**Answer:** Land bronze, replicate dims/facts in silver/gold, validate **row counts and sums**, parallel run, cut BI connections, retire old ETL.

---

## Comparisons

| Topic | A | B |
|-------|---|---|
| Star | Few denormalized dims | Snowflake normalized dims |
| Kimball | Dimensional first | Inmon 3NF EDW first |
| Warehouse | Governed SQL analytics | Lake raw + schema-on-read |
| Batch DW | Daily partitions | Streaming + **lambda** gold merge |

---

## Trick questions

**1. “We normalized the fact table to 3NF.”**  
**Answer:** Facts are usually **narrow measures + keys**; over-normalizing facts hurts scan performance—normalize **dimensions** (snowflake) instead.

**2. “Bigger warehouse always faster queries.”**  
**Answer:** Wrong **cluster keys**, no partition prune, cartesian joins, or wide SELECT * still slow—modeling and SQL matter.

---

## Behavioral hooks

**STAR:** Built conformed `dim_customer` from 3 CRMs with **surrogate keys** and SCD2 on segment; reduced conflicting revenue reports; documented grain in dbt docs + **data catalog**.