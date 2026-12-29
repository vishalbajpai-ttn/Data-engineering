## Table of Contents

- [Semantic layer](#semantic-layer)
- [Row-level security](#row-level-security)
- [Certification and lineage](#certification-and-lineage)
- [Embedded analytics](#embedded-analytics)
- [Interview Q&A](#interview-qa)

# Semantic layer and governance

---

## Semantic layer

Maps physical columns → **business terms** (Revenue, Customer Count).

Examples: LookML, dbt **metrics**, Cube, AtScale, Power BI **dataset**.

**Benefit:** one definition; BI tools consume same logic.

---

## Row-level security

Filter rows by user attribute (`region = USERPRINCIPALNAME()` mapping).

**Warehouse RLS** (Snowflake row access policies) vs **BI-enforced**—defense in depth for sensitive data.

---

## Certification and lineage

- **Certified datasets** in catalog (Alation, Purview, Collibra)
- **Lineage:** pipeline → mart → dashboard field

DE supports **column descriptions**, **owners**, **SLAs**.

---

## Embedded analytics

Product exposes dashboards via SDK (customer-facing)—multi-tenant isolation critical.

---

## Interview Q&A

**1. Why semantic layer if we have dbt?**  
**Answer:** dbt builds tables; semantic layer maps **metrics for BI** with tool integration—can coexist.

**2. How prevent metric drift across 50 reports?**  
**Answer:** Central dataset, deprecate shadow spreadsheets, PR review on LookML/dbt metrics.

### Trick questions

**1. “Analyst SQL on production mart is free.”**  
**Answer:** Full scans cost $$$ and hurt ETL—**read replicas**, **BI WH**, or aggregates.