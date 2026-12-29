## Table of Contents

- [Rapid-fire](#rapid-fire)
- [Scenarios](#scenarios)
- [Trick questions](#trick-questions)

# BI — interview Q&A

---

## Rapid-fire

**Self-service BI?** Governed datasets + training; not raw lake for all.

**Drill-down?** Navigate dim hierarchy date → month → day.

**Cross-filter?** Visual interactions in tool.

**Sparkline?** Small trend in table cell.

**Degenerate dim in BI?** Order number on fact—drag as attribute.

**Live connection latency?** Depends warehouse + query—not BI magic.

**Embedded vs internal BI?** Product analytics vs corp dashboards.

---

## Scenarios

**1. CEO numbers don’t match finance Excel.**  
**Answer:** Align **grain**, filters, net vs gross, FX; single certified metric; reconciliation query.

**2. Dashboard slow in DirectQuery.**  
**Answer:** Aggregate mart, clustering, reduce cardinality dims, precompute KPI table.

---

## Trick questions

**1. “More charts = better dashboard.”**  
**Answer:** Clarity and **one action** per view—clutter hides signal.