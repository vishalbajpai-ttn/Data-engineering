## Table of Contents

- [Kimball vs Inmon](#kimball-vs-inmon)
- [Data Vault](#data-vault)
- [Data mart vs enterprise DW](#data-mart-vs-enterprise-dw)
- [Lake vs warehouse vs lakehouse](#lake-vs-warehouse-vs-lakehouse)
- [Interview Q&A](#interview-qa)

# Kimball, Inmon, vault, lake

---

## Kimball vs Inmon

| | **Kimball** | **Inmon** |
|--|-------------|-----------|
| **Approach** | **Dimensional** marts first | **3NF enterprise warehouse** then marts |
| **Delivery** | Bus architecture, conformed dims | Central EDW feeds subject marts |
| **Agility** | Faster per subject area | More upfront modeling |
| **Typical buyer** | Line-of-business analytics | Large enterprise IT |

**Interview:** Many teams are **Kimball at the mart** with **Inmon-like staging** in bronze/silver.

---

## Data Vault

**Hub** (business keys), **Link** (relationships), **Satellite** (descriptive history, source-tagged).

- **Auditability** and agile source onboarding
- **More tables**; consumption often via **mart views** (PIT, bridge)

Asked in enterprise DE roles; less in startup SQL-only rounds.

---

## Data mart vs enterprise DW

| **Enterprise DW** | **Data mart** |
|-------------------|---------------|
| Cross-functional, integrated | Department-focused (sales mart) |
| Stricter governance | Faster iteration |

---

## Lake vs warehouse vs lakehouse

| | **Data lake** | **Warehouse** | **Lakehouse** |
|--|---------------|---------------|---------------|
| **Storage** | Cheap objects (S3/ADLS) | Managed columnar + metadata | Objects + **table layer** |
| **Schema** | Schema-on-read | Schema-on-write | **ACID tables** on lake |
| **Users** | DE, DS raw exploration | BI, SQL analysts | Both |
| **Examples** | Raw JSON on S3 | Snowflake, Redshift | **Delta**, Iceberg on Databricks/Snowflake external |

---

## Interview Q&A

**1. When choose lake over warehouse?**  
**Answer:** Diverse raw formats, ML on raw files, **cost** at huge volume; add warehouse/lakehouse gold for governed SQL.

**2. What is conformed bus matrix?**  
**Answer:** Kimball grid: **processes** (facts) vs **dimensions** showing reuse across marts.

**3. Data vault vs star?**  
**Answer:** Vault optimizes **ingest and history from many sources**; stars optimize **query and BI**.

### Trick questions

**1. “Lake replaces warehouse.”**  
**Answer:** Lakes without governance become **data swamps**—gold layer or warehouse still needed for trusted KPIs.

**2. “3NF in warehouse means no star.”**  
**Answer:** **Inmon EDW** may be 3NF; **marts** presented to users are still often **dimensional**.