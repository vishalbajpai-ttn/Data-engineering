## Table of Contents

- [OLTP vs OLAP](#oltp-vs-olap)
- [Warehouse purpose](#warehouse-purpose)
- [Dimensional modeling basics](#dimensional-modeling-basics)
- [Star vs snowflake](#star-vs-snowflake)
- [Fact tables](#fact-tables)
- [Dimension tables](#dimension-tables)
- [Grain](#grain)
- [Interview Q&A](#interview-qa)

# OLAP and dimensional modeling

---

## OLTP vs OLAP

| | **OLTP** | **OLAP** |
|--|----------|----------|
| **Use** | Run the business (orders, payments) | Analyze the business (trends, KPIs) |
| **Queries** | Short, indexed, many concurrent | Heavy scans, aggregations, fewer users |
| **Schema** | Normalized (3NF), many joins | Denormalized **star** for read speed |
| **Data** | Current state + short history | **Historical** snapshots, conformed dims |
| **Examples** | Postgres app DB, core banking | Snowflake mart, BigQuery analytics |

**Interview line:** OLTP optimized for **writes and row lookups**; warehouse optimized for **read aggregations** and **stable definitions**.

---

## Warehouse purpose

- **Integrate** sources into one **version of truth**
- **Historical** tracking (yesterday’s dimension attributes matter)
- **Subject-oriented** (sales, finance, marketing)
- **Non-volatile** — loads append/merge; users don’t edit facts in place like OLTP

---

## Dimensional modeling basics

**Kimball-style** (most common in DE interviews):

- **Fact** = measurements (sales amount, quantity) at a **grain**
- **Dimension** = who/what/where/when context (customer, product, date)

```mermaid
flowchart TB
  F[fact_sales]
  D1[dim_date]
  D2[dim_customer]
  D3[dim_product]
  D1 --> F
  D2 --> F
  D3 --> F
```

---

## Star vs snowflake

| | **Star** | **Snowflake** |
|--|----------|---------------|
| **Dims** | Denormalized (wide) | Normalized dim hierarchies (region → country) |
| **Joins** | Fewer | More |
| **ETL** | Simpler | More tables to maintain |
| **BI** | Easier for analysts | More complex |
| **When** | Default for marts | Rare hierarchies with storage pressure |

---

## Fact tables

| Type | Content | Example |
|------|---------|---------|
| **Transaction** | One row per event | Order line |
| **Periodic snapshot** | Regular interval state | Daily account balance |
| **Accumulating snapshot** | Pipeline milestones | Order: placed → shipped → delivered |
| **Factless** | Events without measure | Attendance (presence only) |

**Additive facts:** sum across all dims (revenue). **Semi-additive:** sum across some dims (balance—not across time). **Non-additive:** ratios (margin %)—aggregate components first.

---

## Dimension tables

- **Surrogate keys** (`customer_key`) decouple from volatile natural IDs
- **Attributes** for filtering and grouping (segment, city, brand)
- **Slowly changing** handled via SCD (see [02](02-scd-degenerates-junk.md))

---

## Grain

**Grain** = what one fact row **means**.

- Wrong grain → double-counting or impossible metrics
- State grain in documentation: “one row per **order line per day**”

**Interview:** Always ask **“what is one row?”** before designing a fact table.

---

## Interview Q&A

**1. Star schema vs normalized warehouse?**  
**Answer:** Star **denormalizes dimensions** around facts for **faster BI joins** and simpler SQL. 3NF hub fits **Inmon enterprise warehouse** layers; marts often still **star**.

**2. What is a conformed dimension?**  
**Answer:** Same dimension definition (**keys and attributes**) reused across **multiple facts** (shared `dim_date`, `dim_customer`) so metrics drill consistently.

**3. Why surrogate keys?**  
**Answer:** Natural keys change or collide across sources; surrogates stabilize joins and SCD history.

**4. Additive vs semi-additive?**  
**Answer:** Revenue sums over date and region; **inventory** does not sum over **time**—use **end-of-period** snapshot or average.

### Trick questions

**1. “Put everything in one wide table—no facts/dims.”**  
**Answer:** Works for one report; breaks with **many metrics**, **different grains**, and **SCD**—dimensions and facts separate concerns.

**2. “Warehouse replaces OLTP.”**  
**Answer:** **Feeds from** OLTP via pipelines; still need operational systems for transactions.