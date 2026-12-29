# CAP Theorem

**CAP** = **Consistency**, **Availability**, **Partition tolerance**.

A **distributed system** stores data on **many machines** linked by a **network**. The CAP theorem says you cannot fully guarantee all three when the **network breaks** between machines. You get **at most two** in that moment—and real clusters almost always need **P**.

Reference: [The Distributed Systems Dilemma: Consistency vs. Availability](https://medium.com/@amitkumartiwari_24120/the-great-dilemma-between-consistency-and-availability-40dbffc22a42)

---

## The three properties

### Consistency (C)

- Every read gets the **latest write** or an **error**.
- All nodes show the **same** data at the same time.
- **Example:** Balance updates to ₹5,000 → every node returns ₹5,000 (or refuses until they agree).

### Availability (A)

- Every request gets a **response**, even if some nodes fail.
- The answer may **not** be the newest data.
- **Example:** A shopping site keeps working when one server is down.

### Partition tolerance (P)

- The system **keeps running** when nodes **cannot talk** to each other (network split).
- **Example:** Two DB servers lose network contact, but both stay up—the cluster still has to cope.

---

## What happens during a partition

When the network **splits**, you must choose between **C** and **A** (you still live with **P**):

| Type | Behavior |
|---|---|
| **CP** (Consistency + Partition tolerance) | Data stays **correct**, but some requests may **fail or wait**. |
| **AP** (Availability + Partition tolerance) | Keeps **responding**, but data may be **out of date** for a while. |
| **CA** (Consistency + Availability) | Works when there is **no** network split—e.g. **one** database server, not a typical multi-node cluster. |

---

## Real-world examples

| Type | Examples |
|---|---|
| **CP** | HBase, ZooKeeper |
| **AP** | Cassandra, Amazon Dynamo–style databases |
| **CA** | Traditional single-node relational DBs (when partitions are not in play) |

---

## Why it matters for data engineering

- Helps **design** distributed databases and pick **architectures**.
- Clarifies the trade-off: under failure, **block or error** (more consistent) vs **keep serving possibly stale data** (more available).

---

## Exam answer (one paragraph)

The CAP theorem says a distributed system **cannot** fully guarantee **Consistency**, **Availability**, and **Partition tolerance** **at the same time** during a **network partition**. It must choose between **consistency** and **availability** while still tolerating the partition.

**Remember:** **C + A + P** — at most **two** full guarantees when the network breaks; then you choose **C or A**.