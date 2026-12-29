## Table of Contents

- [Tool landscape](#tool-landscape)
- [Power BI](#power-bi)
- [Tableau](#tableau)
- [Looker / LookML](#looker--lookml)
- [Interview Q&A](#interview-qa)

# BI tools (overview)

---

## Tool landscape

| Tool | Strength |
|------|----------|
| **Power BI** | Microsoft stack, DAX, broad adoption |
| **Tableau** | Visualization flexibility, LOD |
| **Looker** | **Git-based LookML**, governed semantic layer |
| **Qlik** | Associative engine |
| **ThoughtSpot** | Search-driven |

DE interviews: know **connection modes** and **where SQL should live**.

---

## Power BI

- **Import** vs **DirectQuery** vs **Composite**
- **DAX** for time intelligence (`TOTALYTD`)
- **Incremental refresh** for large imports
- **Dataflows** (Power Query in service)

**DE touchpoint:** supply **star** tables or views optimized for DirectQuery partition filters.

---

## Tableau

- **Live** vs **Hyper extract**
- **LOD expressions** (FIXED, INCLUDE, EXCLUDE)
- **Data source filters** vs context filters

---

## Looker / LookML

- **LookML** defines dimensions/measures in repo
- **PDT** (persistent derived tables) built in warehouse
- Strong **single source of truth** for metrics

---

## Interview Q&A

**1. DirectQuery vs import?**  
**Answer:** **DirectQuery** queries warehouse live—fresh, load on DB. **Import** in-memory—fast visuals, stale until refresh.

**2. Where to put business logic?**  
**Answer:** **dbt/gold SQL** or **semantic layer** (LookML, metrics layer)—not duplicated in every report.

### Trick questions

**1. “DAX is same as SQL.”**  
**Answer:** Different evaluation **context** and filter semantics—metrics need DAX-aware owners.