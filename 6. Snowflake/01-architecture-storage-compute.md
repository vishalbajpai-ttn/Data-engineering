## Table of Contents

- [Three layers](#three-layers)
- [Micro-partitions](#micro-partitions)
- [Virtual warehouses](#virtual-warehouses)
- [Caching](#caching)
- [Interview Q&A](#interview-qa)

# Snowflake architecture

---

## Three layers

```mermaid
flowchart TB
  S[Services layer - auth, optimizer, metadata]
  C[Compute - virtual warehouses]
  D[Storage - cloud object layer]
  S --> C --> D
```

| Layer | Role |
|-------|------|
| **Storage** | Compressed **columnar** micro-partitions on S3/Azure/GCS (managed) |
| **Compute** | **Virtual warehouses** — independent MPP clusters |
| **Services** | Auth, transactions, optimizer, **cloud services** credit usage |

**Separation:** scale storage and compute **independently**; pay for WH uptime + storage.

---

## Micro-partitions

- Automatic **~50–500 MB** columnar chunks per table
- **Metadata** min/max per partition → **partition pruning**
- No manual index maintenance like B-trees

---

## Virtual warehouses

- **T-shirt sizes** (X-Small → 6X-Large) — more nodes for parallelism
- **Multi-cluster** WH auto-scales **queues** (Enterprise+)
- **Suspend** when idle — saves credits

---

## Caching

| Cache | What |
|-------|------|
| **Result cache** | Same query, no change → instant (24h) |
| **Warehouse local** | Scanned micro-partitions cached on WH nodes |
| **Metadata** | Table stats in cloud services |

**Interview:** `CURRENT_VERSION()` change or table DML invalidates result cache for that query.

---

## Interview Q&A

**1. Snowflake vs Redshift architecture?**  
**Answer:** Snowflake **separates** storage/compute and multi-cluster elasticity; storage is vendor-managed micro-partitions across clouds.

**2. Why no indexes?**  
**Answer:** **Pruning** on micro-partition metadata + **clustering** for co-location.

### Trick questions

**1. “Bigger warehouse always cheaper per query.”**  
**Answer:** Faster wall time but **higher rate**—total credits may be similar; tune for **queue SLA**.