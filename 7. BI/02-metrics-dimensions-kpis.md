## Table of Contents

- [Metric vs measure vs dimension](#metric-vs-measure-vs-dimension)
- [Additive metrics](#additive-metrics)
- [Common KPI pitfalls](#common-kpi-pitfalls)
- [Interview Q&A](#interview-qa)

# Metrics, dimensions, KPIs

---

## Metric vs measure vs dimension

| Term | Meaning |
|------|---------|
| **Dimension** | Filter/group attribute (region, product) |
| **Measure** | Raw numeric field (amount, quantity) |
| **Metric / KPI** | Business definition + aggregation rule (Revenue net of returns) |

Document **formula**, **grain**, **filters**, **owner**.

---

## Additive metrics

| Type | Example |
|------|---------|
| **Fully additive** | Sum revenue across date and store |
| **Semi-additive** | Inventory—snapshot at period end |
| **Non-additive** | Conversion rate—compute from components |

**BI tools** may **re-aggregate** wrong if grain mismatched (average of averages).

---

## Common KPI pitfalls

- **Fan-out join** inflates sums when bridge table wrong
- **MTD vs rolling 28d** inconsistent
- **Currency** not converted at consistent FX rate
- **Survivor bias** in cohort metrics
- **Distinct count** not additive across regions (set union issue)

---

## Interview Q&A

**1. How define “Active user”?**  
**Answer:** Explicit rule: logged in ≥1 in 28d; **grain** = user-day; storage in fact table or snapshot.

**2. Average order value vs total revenue / orders?**  
**Answer:** AOV should be **ratio of sums**, not average of daily AOV unless documented.

### Trick questions

**1. “Dashboard matches SQL sum always.”**  
**Answer:** **Filter context**, visual-level filters, blended data—validate with **audit query** at same grain.