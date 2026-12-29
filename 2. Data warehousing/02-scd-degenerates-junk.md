## Table of Contents

- [SCD types](#scd-types)
- [Implementation notes](#implementation-notes)
- [Role-playing dimensions](#role-playing-dimensions)
- [Junk and degenerate dimensions](#junk-and-degenerate-dimensions)
- [Bridge tables](#bridge-tables)
- [Interview Q&A](#interview-qa)

# SCDs, role-playing, junk, bridge

---

## SCD types

| Type | Behavior | Use when |
|------|----------|----------|
| **SCD 1** | Overwrite attribute | Corrections only; history not needed |
| **SCD 2** | New row + `effective_from` / `effective_to`, current flag | **Track history** (address, segment) |
| **SCD 3** | Limited previous value column | Only **one** prior value needed |
| **SCD 0** | Fixed; never changes | Immutable attributes |

**SCD 2 columns (typical):** `surrogate_key`, `natural_key`, attributes, `valid_from`, `valid_to`, `is_current`.

---

## Implementation notes

- **Merge** on load: match natural key + `is_current`; close old row; insert new
- **Facts** point to **surrogate key valid at transaction time** (not always “current” dim row)
- **Late-arriving dimensions:** fact may need update or unknown member until dim arrives

---

## Role-playing dimensions

Same physical `dim_date` joined multiple times with **aliases**: order_date, ship_date, promo_start.

**Interview:** One dim table, multiple **roles** in SQL (`JOIN dim_date dd_ship ON ...`).

---

## Junk and degenerate dimensions

| Concept | Meaning |
|---------|---------|
| **Degenerate** | Transaction identifier stored **in fact** (`order_number`)—no own dim table |
| **Junk** | Low-cardinality flags bundled into one **junk dimension** (payment_type + channel + yes/no flags) to avoid fact wide explosion |

---

## Bridge tables

Resolves **many-to-many** (customer ↔ account) for accurate allocation without fan-out double-count:

- Bridge lists group members with **weight** or equal split
- Facts join through bridge carefully in BI with **allocation rules**

---

## Interview Q&A

**1. SCD 1 vs 2?**  
**Answer:** **1** overwrites; **2** preserves history with new surrogate rows. Pick based on whether reports must reflect **past** labels.

**2. How do facts join SCD2 dims?**  
**Answer:** Join on `natural_key` **and** `event_date BETWEEN valid_from AND valid_to` (or use key stored at load time).

**3. What is late-arriving fact?**  
**Answer:** Transaction for a date already **closed** in reports—reload partition, adjust aggregates, or use **adjustment** fact rows.

### Trick questions

**1. “SCD2 on every column.”**  
**Answer:** Explodes rows and ETL cost—only **attributes that matter historically**.

**2. “Bridge fixes double-count automatically.”**  
**Answer:** Analysts must use **weighted** metrics; naive sum still wrong.