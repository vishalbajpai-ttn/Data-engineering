## Table of Contents

- [Rapid-fire](#rapid-fire)
- [Scenarios](#scenarios)
- [Databricks vs Snowflake](#databricks-vs-snowflake)
- [Trick questions](#trick-questions)

# Databricks — interview Q&A

---

## Rapid-fire

**dbutils?** FS, secrets, widgets utilities on Databricks.

**MLflow?** Experiment tracking, model registry on UC.

**Feature Store?** Offline/online features (ML platform).

**DLT expectations?** Data quality constraints in pipelines (`EXPECT`).

**Delta Sharing?** Open protocol share tables across orgs.

**Init scripts?** Cluster bootstrap (careful in UC era).

**VPC / VNet injection?** Customer-managed network for compliance.

**Lakeflow?** Databricks branding for next-gen orchestration/ingestion (know name in 2025+ interviews).

---

## Scenarios

**1. Bronze JSON to gold star schema daily.**  
**Answer:** Autoloader (`cloudFiles`) → Delta bronze → Spark SQL silver dedupe → gold merge; job workflow; UC grants.

**2. Concurrent writers to same Delta table.**  
**Answer:** Delta **serializes** transactions via log; use **MERGE** not blind append for upserts.

**3. Table slow after months streaming micro-batches.**  
**Answer:** Many small files—**OPTIMIZE**, enable auto compaction, tune batch size.

---

## Databricks vs Snowflake

| | Databricks | Snowflake |
|--|------------|-----------|
| **Core** | Spark lakehouse platform | Cloud warehouse |
| **Strength** | Unified ETL + ML + Delta | SQL analytics, sharing, simplicity |
| **Many enterprises** | Both—Snowflake BI + Databricks ETL |

---

## Trick questions

**1. “Delta is Databricks-only.”**  
**Answer:** **Open source** Delta Lake; Databricks adds platform integration and some enterprise features.

**2. “Notebooks are prod best practice alone.”**  
**Answer:** Package **jobs + CI**; notebooks for dev.