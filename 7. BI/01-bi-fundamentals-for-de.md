## Table of Contents

- [What BI is](#what-bi-is)
- [DE vs BI developer vs analyst](#de-vs-bi-developer-vs-analyst)
- [From warehouse to dashboard](#from-warehouse-to-dashboard)
- [Report types](#report-types)
- [Interview Q&A](#interview-qa)

# BI fundamentals (data engineering lens)

---

## What BI is

**Business intelligence** turns modeled data into **decisions**: dashboards, ad hoc analysis, scheduled reports, embedded analytics.

DE owns **trusted data**; BI owns **presentation and semantics**—overlap at **metrics definitions**.

---

## DE vs BI developer vs analyst

| Role | Focus |
|------|-------|
| **Data engineer** | Pipelines, tables, performance, access patterns |
| **BI developer** | Data models in tool, dashboards, DAX/LOD |
| **Analyst** | Questions, insights, self-service |

**Interview:** DE should explain **grain**, **slowly changing dims**, and **why** a mart supports a KPI.

---

## From warehouse to dashboard

```mermaid
flowchart LR
  Sources --> ETL[ETL/ELT]
  ETL --> Mart[Gold / star schema]
  Mart --> Semantic[Semantic layer / dataset]
  Semantic --> Dash[Dashboards]
```

**Anti-pattern:** BI tool queries **raw bronze** directly for executive KPIs.

---

## Report types

| Type | Example |
|------|---------|
| **Operational** | Live ops dashboard |
| **Analytical** | Trend, cohort, YoY |
| **Strategic** | Executive scorecard |

**Refresh:** live connection vs **import** vs **incremental refresh** (Power BI) vs **extract** (Tableau).

---

## Interview Q&A

**1. Why star schema helps BI?**  
**Answer:** Predictable joins, fast filters on dimensions, matches tool **star join** optimization.

**2. DE responsibility for wrong revenue on dashboard?**  
**Answer:** Trace **grain**, double-count joins, filter context, and source mart—collaborate with BI on metric definition.

### Trick questions

**1. “BI tool replaces warehouse.”**  
**Answer:** Import mode duplicates data; enterprise needs **governed** warehouse/lakehouse gold.