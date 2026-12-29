## Table of Contents

- [Time Travel](#time-travel)
- [Fail-safe](#fail-safe)
- [Zero-copy clone](#zero-copy-clone)
- [Data sharing](#data-sharing)
- [Interview Q&A](#interview-qa)

# Time Travel, clone, sharing

---

## Time Travel

Query historical data: `AT (TIMESTAMP => ...)` or `BEFORE (STATEMENT => ...)`

**Retention:** 1 day default; up to 90 days (edition/account).

**Use:** recover from bad `DELETE`/`UPDATE`, audit.

---

## Fail-safe

**7-day** disaster recovery after Time Travel expires—Snowflake support restore, not user SQL.

---

## Zero-copy clone

```sql
CREATE TABLE dev.sales CLONE prod.sales;
```

**Metadata pointer**—no duplicate storage immediately; **copy-on-write** when changed.

**Dev/test** environments cheaply.

---

## Data sharing

**Secure views** + **share** to reader accounts without copying data.

**Data Exchange / Marketplace** — commercial datasets.

---

## Interview Q&A

**1. Clone vs copy?**  
**Answer:** **Clone** metadata-level; **CTAS** physical copy.

**2. Time Travel storage cost?**  
**Answer:** Historical versions billed as storage until retention drops.

### Trick questions

**1. “Time Travel undo automatically.”**  
**Answer:** Must run **`CREATE TABLE AS SELECT` at timestamp** or clone/restore workflow.