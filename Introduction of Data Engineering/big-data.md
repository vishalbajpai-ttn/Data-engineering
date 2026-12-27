# Big Data

Connected devices and daily digital activity create huge trails of data — **big data**.

**Ernst & Young (condensed):** Dynamic, large, **disparate** volumes from people, tools, and machines; needs **scalable** technology to collect, host, and analyze for **real-time insights** (customers, risk, profit, performance, productivity, shareholder value, etc.).

No single definition; most agree on the **5 V’s**:

| V | What it means | Notes |
|---|---|---|
| **Velocity** | How fast data **accumulates** (often non-stop) | Near/real-time streaming and cloud/local processing (e.g. video uploads per minute) |
| **Volume** | **Scale** of data stored | More sources, higher-resolution sensors, scalable infra (devices worldwide → enormous daily bytes) |
| **Variety** | **Diversity** of types and sources | **Structured** (tables) vs **unstructured** (posts, images, video); machines, people, processes — mobile, social, wearables, geo, **IoT** |
| **Veracity** | **Quality**, origin, truthfulness | Consistency, completeness, integrity; much data is unstructured — accuracy and trust matter |
| **Value** | Turning data into **benefit** | Not only profit — medical, social, customer/employee satisfaction; main reason to invest in big data |

At this **scale**, usual analysis tools on one machine are often **not enough**. **Processing technologies** work across structured, semi-structured, and unstructured data to derive value (alongside **NoSQL** and **data lakes**).

---

## Hadoop, Hive, Spark

| Technology | Role |
|---|---|
| **Apache Hadoop** | Open-source (**Java**) toolkit — **distributed storage and processing** on clusters |
| **Apache Hive** | **Data warehouse** for query and analysis **built on Hadoop** |
| **Apache Spark** | **Distributed analytics** engine — complex analysis, emphasis on **real-time** |

### Hadoop

- **Node** = one computer; **cluster** = many nodes. Scale from one machine to thousands; each node has local storage and compute.
- **Reliable**, **scalable**, **cost-effective** storage with **no fixed format** requirement.
- **Typical uses:** mix streaming/social/clickstream with structured/semi/unstructured data; self-service access; move infrequently used **“cold”** warehouse data to Hadoop.

#### HDFS (Hadoop Distributed File System)

Core storage layer on **commodity hardware** over a network.

- **Splits** large files across nodes → **parallel** read/compute on each data node.
- **Replicates** blocks (default: extra copies on other nodes) → **fault tolerance** and availability if a server fails.
- **Data locality:** run jobs on the node that holds the data → less network traffic, higher throughput.
- Also: automatic recovery from hardware faults, high throughput for streaming reads, clusters of **hundreds of nodes**, portable across hardware and OS.

*Example:* A huge “phone book” file can be sharded across the cluster (e.g. by name range); rebuilding the full dataset needs blocks from all servers; replicas keep it available.

### Hive

- Manages large datasets in **HDFS** or **HBase**.
- Built for Hadoop’s **long sequential scans** → queries have **high latency** (not for apps needing very fast responses).
- **Read-oriented** — poor fit for transactional workloads heavy on **writes**.
- **Good for:** **ETL**, reporting, analysis; **SQL**-style access to data.

### Spark

- General-purpose engine for interactive analytics, **streaming**, **ML**, data integration, and **ETL**.
- **In-memory** processing for speed; spills to disk when memory is full.
- Languages: **Java**, **Scala**, **Python**, **R**, **SQL**. Runs standalone or **on Hadoop**; reads **HDFS**, **Hive**, and many other sources.
- **Key strength:** fast **stream** processing and **real-time** complex analytics.

---

## Big data stores

**Distributed storage and compute** to **store**, **scale**, and **process** these datasets — a repository category alongside databases and warehouses. See `data-repositories.md` for how stores fit the wider repo landscape.