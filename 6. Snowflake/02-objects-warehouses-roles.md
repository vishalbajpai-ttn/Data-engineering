## Table of Contents

- [Object hierarchy](#object-hierarchy)
- [RBAC](#rbac)
- [Warehouses and resource monitors](#warehouses-and-resource-monitors)
- [Interview Q&A](#interview-qa)

# Objects, warehouses, RBAC

---

## Object hierarchy

`Organization` → `Account` → `Database` → `Schema` → `Table / View / Stage / File Format / Pipe / Stream / Task`

**Stages:** internal or external (`@my_stage`) pointing to S3/Azure for **COPY**.

---

## RBAC

- **Users / service users** (people vs automation)
- **Roles** granted privileges (`USAGE`, `SELECT`, `CREATE TABLE`)
- **Role hierarchy** — `SYSADMIN`, custom `DE_ROLE`, `ANALYST`
- **`OWNERSHIP`** on objects

**Least privilege:** separate **loader** vs **transform** vs **analyst** roles.

---

## Warehouses and resource monitors

- **Dedicated WH** per workload (ETL vs BI) isolates **noisy neighbor**
- **Resource monitor** caps credits → suspend WH

---

## Interview Q&A

**1. Difference database and schema?**  
**Answer:** Database is top namespace; schema groups tables (like Postgres schema).

**2. How grant read-only analyst access?**  
**Answer:** `GRANT USAGE ON DATABASE/SCHEMA`; `GRANT SELECT ON ALL TABLES IN SCHEMA`; future grants.

### Trick questions

**1. “Share SYSADMIN with everyone.”**  
**Answer:** Breaks audit and blast radius—use role hierarchy.