# Data warehousing — one-page cheat sheet

## OLTP vs OLAP
OLTP = transactions · OLAP = aggregates + history

## Star
**Fact** (measures) + **dims** (context); grain documented

## Facts
Transaction · periodic snapshot · accumulating snapshot · factless

## Additivity
Full · semi (balance) · non (ratios—compute from sums)

## SCD
1 overwrite · **2 history rows** · 3 one prior column

## Layers
Bronze raw · Silver clean · Gold star/KPI

## ETL vs ELT
Transform before load vs **SQL in warehouse**

## Kimball vs Inmon
Dimensional marts vs **3NF EDW** → marts

## Lake / warehouse / lakehouse
Cheap files · governed SQL · **ACID on lake**

## Must say in interviews
**Grain** · **conformed dims** · **idempotent loads** · **SCD choice**

Deep dive: [01](01-olap-dimensional-modeling.md)–[05](05-interview-qa-scenarios.md)