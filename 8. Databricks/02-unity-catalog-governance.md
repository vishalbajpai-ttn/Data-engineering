## Table of Contents

- [Unity Catalog](#unity-catalog)
- [Metastore hierarchy](#metastore-hierarchy)
- [Security](#security)
- [Lineage and discovery](#lineage-and-discovery)
- [Interview Q&A](#interview-qa)

# Unity Catalog

---

## Unity Catalog

**Unified governance** for tables, views, volumes, models across workspaces (cloud account level **metastore**).

Replaces legacy **Hive metastore** + table ACLs patchwork on Databricks.

---

## Metastore hierarchy

`Metastore` → `Catalog` → `Schema` → `Table / View / Volume / Function`

**External locations** register cloud paths; **managed** tables under UC storage roots.

**Volumes:** non-tabular files (landing raw docs).

---

## Security

- **GRANT** privileges on securables
- **Groups** from IdP (SCIM)
- **Row filters** and **column masks** (dynamic data masking)
- **Audit logs** to storage/SIEM

---

## Lineage and discovery

UC captures **column lineage** from Spark SQL notebooks/jobs where supported—catalog search, tags, comments.

---

## Interview Q&A

**1. UC vs Hive metastore?**  
**Answer:** UC is **central governance** with consistent RBAC across workspaces; Hive metastore is legacy per-workspace pattern.

**2. Three-level namespace?**  
**Answer:** `catalog.schema.table` in SQL.

### Trick questions

**1. “Everyone USE CATALOG prod.”**  
**Answer:** Use **separate catalogs** for prod/dev and grants—same as Snowflake role discipline.