# Data Repositories

A **data repository** is **collected**, **organized**, and **isolated** data for **reporting**, **analytics**, and **archival**.

It can be small or large — one or more **databases** (and related stores) that manage datasets.

**Mining repos** (warehouse, mart, lake) share a goal: data for **reporting**, **analysis**, and **insights** — but differ in **purpose**, **data stored**, and **how it’s accessed**.

**Why it matters:** Repositories **isolate** data so reporting and analytics are more **efficient** and **credible**, and they act as a **data archive**.

---

## Databases

**Database** — Data designed for **input**, **storage**, **search/retrieval**, and **modification**.

**DBMS** (Database Management System) — Programs that **create and maintain** the database. You **store**, **modify**, and pull data out with **querying**.

**Example:** Find customers inactive for **6+ months** — the DBMS runs the query and returns those records.

**Note:** “Database” and “DBMS” differ, but people often use the terms interchangeably.

### Choosing a database

**Data type and structure**, **how you query**, **latency**, **transaction speed**, and **intended use** all affect the choice.

### Relational vs non-relational

| | **Relational (RDBMS)** | **Non-relational (NoSQL)** |
|---|---|---|
| **Idea** | Like flat files, but **rows/columns**, strict **schema**, built for **many tables** and **larger** volumes | **Schema-less** or free-form; built for **speed**, **flexibility**, **scale** |
| **Query** | **SQL** (standard for relational DBs) | Varies; common for **big data** processing |
| **Context** | Classic enterprise data | More **volume, variety, speed** — cloud, **IoT**, **social media** |
| **Tradeoffs** | Rigid **schema**, **ACID**, mature | Flexible/schema-agnostic, **scale-out** on commodity hardware; mission-critical use is growing |

NoSQL = “**not only SQL**” (not the word “no”). Flexible schemas; structured, semi-structured, or unstructured data. Chosen for **scale**, **performance**, **ease of use** — often no fixed tables or SQL (some SQL-like APIs).

| NoSQL type | Idea | Examples | Fit |
|---|---|---|---|
| **Key-value** | Unique **key** → value | Redis, DynamoDB | Sessions, cache, ads, recommendations |
| **Document** | One **document** per record | MongoDB, CouchDB | eCommerce, CRM, medical records |
| **Column** | **Column families** (columns read together) | Cassandra, HBase | Heavy writes, time-series, **IoT** |
| **Graph** | **Nodes** + relationship **edges** | Neo4j, Cosmos DB | Social, fraud, access, connected data |

---

## Data warehouse

**Integrated** data from many sources — **single source of truth** with **current and historical** data that is **cleansed**, **conformed**, and **categorized**. On load, data is **modeled and structured for a purpose** → **analysis-ready**.

**Sources:** Traditionally relational data from **transactional / operational** systems (**CRM**, **ERP**, **HR**, **Finance**). **NoSQL** and new sources are used in warehousing too.

Data lands via **ETL** / **ELT** / **pipelines** — see **Data movement** below.

**3-tier architecture**

| Tier | Role |
|---|---|
| **Bottom** | Database servers (relational, non-relational, or both) pulling from sources |
| **Middle** | **OLAP** server — analyze data from those servers |
| **Top** | Client tools — query, report, analyze |

**When to use:** Large volumes from operational systems must be **ready for reporting and analysis**.

**Cloud** (vs on-prem): lower cost, elastic **storage/compute**, **pay-as-you-go** scale, faster **disaster recovery** (e.g. **Snowflake**, **Redshift**, **BigQuery**, Teradata, Db2).

---

## Data mart

A **slice** of the warehouse (or related sources) for one **business function**, **purpose**, or **user group** (e.g. sales or finance quarterly reporting).

| Type | Data from | Transform |
|---|---|---|
| **Dependent** | Enterprise data warehouse | Already cleaned in the EDW |
| **Independent** | Ops systems, external sources — not the EDW | Transform on the mart |
| **Hybrid** | Warehouse + ops + external | Mixed pipelines |

**Goals:** Right data when users need it; faster processes and queries; efficient, **secure** decisions.

---

## Data lake

Stores **large** amounts of **structured**, **semi-structured**, and **unstructured** data in **native format**.

| | **Warehouse** | **Lake** |
|---|---|---|
| **Before load** | Cleaned, transformed for a known need | **No fixed schema** required; use cases can be unknown upfront |
| **Content** | Analysis-ready | **Raw** from source; **transform per use case** |
| **Governance** | Structured pipeline | Still **classified**, **protected**, **governed** — not an ungoverned dump |

**Architecture:** Technology-agnostic **reference architecture** (object storage e.g. **S3**, **Hadoop**, large **RDBMS** / **NoSQL**) for agile exploration by analysts and data scientists.

**Benefits:** All data types (docs, email, PDF, JSON, XML, logs, relational exports); scale **TB → PB**; less upfront schema work; **repurpose** data for future use cases.

---

## Data movement (ETL, ELT, pipelines)

How data goes **source → destination** (repos, apps, viz tools). Turning **raw** data into **analysis-ready** data is central to getting value from it.

### ETL — Extract, Transform, Load

**Automated flow:** pull from sources → **transform** for your org’s reporting/analysis needs → **load** into a repository. Jobs differ widely in size and complexity. Historically **batch** at scale; **streaming ETL** handles real-time events too.

| Step | What happens |
|---|---|
| **Extract** | Collect from sources. **Batch** — large chunks on a schedule (e.g. Stitch, Blendo). **Stream** — real-time pull; transform **in transit** before load (e.g. Kafka, Storm, Samza). |
| **Transform** | Rules/functions: consistent dates/units, **dedupe**, filter, **enrich** (e.g. split names), keys across tables, **business rules** and validation. |
| **Load** | Send to the target. **Initial** (full populate), **incremental** (ongoing updates), or **full refresh** (truncate + reload). **Verify:** nulls, performance, **failures** and **recovery**. |

Examples: IBM InfoSphere, **AWS Glue**, Informatica PowerCenter, HEVO, Skyvia.

### ELT — Extract, Load, Transform

**Load raw into the target first**; **transform inside** the target (often a **data lake**, sometimes a warehouse). **Cloud-era** pattern.

| Why ELT | |
|---|---|
| **Fit** | Large **unstructured** / non-relational sets; transform **after** raw lands in the lake |
| **Speed** | Raw to destination without a separate staging layer → shorter extract-to-delivery |
| **Ingest** | Load volumes of raw data as soon as it’s available |
| **Analytics** | Analysts/scientists explore freely; transform **only what each use case needs** (ETL may force **warehouse remodel** for new questions) |
| **Scale** | Suited to **big data** |

### Data pipelines

**Broader term** for the full **source → destination** journey; **ETL** and **ELT** are common patterns inside a pipeline. Often used interchangeably in conversation, but pipelines are the wider idea.

| | |
|---|---|
| **Modes** | **Batch**, **streaming**, or **both**. Streaming = continuous processing (e.g. traffic sensors). |
| **Behavior** | High throughput; supports long **batch** jobs and smaller **interactive** queries |
| **Targets** | Often a **lake**; also other apps or **visualization** tools |

Examples: **Apache Beam**, **Airflow**, **Dataflow**.

| | **ETL** | **ELT** |
|---|---|---|
| **Transform where** | Before load (staging/transform tier) | In the **destination** |
| **Typical target** | Warehouse (analysis-ready on load) | Lake (raw first) |
| **New use case** | May need heavy warehouse changes | Re-transform subsets of raw data |

### Data integration

**Gartner:** A **discipline** — practices, architecture, and tools to **ingest**, **transform**, **combine**, and **provision** data across types.

| Scenarios | In analytics / data science |
|---|---|
| Consistency across applications | Access, queue, or **extract** from operational systems |
| **Master data management (MDM)** | **Transform** and **merge** (logical or physical) |
| Enterprise **data sharing** | **Quality** and **governance** |
| **Migration** and consolidation | **Deliver** via an integrated path for analytics |

**Example:** Pull customer data from **sales**, **marketing**, and **finance** → **unified view** → users query from **one interface** for stats, analytics, and viz.

**How it fits together**

```text
Data integration  →  unified view of combined data
Data pipeline     →  full source → destination journey (pipelines *do* integration)
ETL               →  one process *within* data integration
```

**Modern integration platforms** (no single approach) often offer:

| Capability | |
|---|---|
| **Connectors** | DBs, flat files, social, **APIs**, **CRM** / **ERP** |
| **Architecture** | Open / flexible designs (less vendor lock-in) |
| **Processing** | Large **batch**, **streaming**, or both |
| **Big data** | Native big-data sources — a major selection driver |
| **Trust** | Quality, governance, **compliance**, **security** |
| **Portability** | Run on **single-cloud**, **multi-cloud**, or **hybrid** |

**Market:** Commercial suites (e.g. IBM InfoSphere / DataStage, **Talend**, Informatica, SAP, Oracle, Microsoft) and **iPaaS** — integration **platform as a service** hosted in VPC or hybrid cloud (e.g. Informatica Cloud, IBM Application Integration Suite on Cloud).

---

## Big data stores

**Distributed storage and compute** to store, scale, and process very large datasets — alongside databases and warehouses. Concepts (5 V’s, Hadoop, Spark): `big-data.md`.

---

## Designing a data store

Design choices: **data type**, **volume**, **intended use**, **storage**, and **privacy / security / governance**. A good design keeps the system **scalable** under heavy load. Build privacy and governance in from the start — adding them later leads to a **patchwork**.

### By data type

- **Relational (RDBMS):** structured data with a fixed schema, in tables.
- **Non-relational (NoSQL):** semi- and unstructured, schema-less. Pick the type by data shape and query needs (see the NoSQL table above).
  - **Document** — weak for complex search and multi-operation transactions.
  - **Graph** — weak for high-volume transactions and large analytics queries.

### By volume

- **Data lake:** raw data in native format, at scale, with no schema needed upfront.
- **Big data store:** high volume, high velocity, mixed types, and distributed processing for fast analytics. Files are split across nodes; each node computes on its own data in parallel.

### By intended use

| | **Transactional (OLTP)** | **Analytical (OLAP)** |
|---|---|---|
| **Needs** | High-speed read, write, and update | Complex queries over large historical data |
| **Response** | Fast writes at high volume | Fast answers to complex queries |

- Also plan for transaction count, update frequency, operation types, response time, and backup/recovery.
- **Schema design, indexing, and partitioning** drive performance based on how the data is used.
- **Scalability** = handling growth in data, workloads, and users.
- **Normalization** organizes data to save space, ease maintenance, and speed access. It suits transactional systems. For analytics it can slow queries, so denormalize (see `data-platform-layers.md`).

### Storage

| Factor | Meaning |
|---|---|
| **Performance** | **Throughput** (read/write rate) and **latency** (time to reach a location) |
| **Availability** | Data is reachable when needed; no downtime |
| **Integrity** | Protected from corruption, loss, and outside attack |
| **Recoverability** | Recover from failures and natural disasters |

### Privacy, security, and governance

- **Regulations** such as **GDPR**, **CCPA**, and **HIPAA** limit who can own, use, and manage personal and sensitive data.
- Use a **layered** security approach: access control, multizone encryption, data management, and monitoring.
- Control data flow, and apply several protection techniques.

---

## At a glance

```text
Sources → [ETL] transform → load → Warehouse (SSOT) → Marts → BI
       → [ELT] load raw → transform in lake/warehouse → exploration / ML
       → pipelines (batch · streaming · hybrid) → lake · apps · viz · big data stores
```

Pick warehouse, mart, or lake by **use case** and **infrastructure** — same insight goal, different shape of data and access.