# Data Platform Layers

A **layer** is a functional part of the platform with a specific job. The **Data Pipeline** layer runs across the other layers.

| Layer | Job |
|---|---|
| **Ingestion / Collection** | Connect to sources, bring data in (batch, stream, or both) |
| **Storage & Integration** | Store data, merge/transform it, serve batch and stream |
| **Processing** | Validate, transform, apply business logic |
| **Analysis & UI** | Deliver data to BI, data science, and apps |
| **Data Pipeline** (overlay) | Keep the flow from source to destination running continuously |

---

## 1. Ingestion (Collection) layer

- Connect to source systems.
- Move data in **streaming**, **batch**, or **both**.
- Record metadata in a **metadata repository** (e.g. how much was ingested per batch, per source).

**Tools:** Google Cloud Dataflow, IBM Streams, IBM Streaming Analytics on Cloud, Amazon Kinesis, Apache Kafka.

---

## 2. Storage & Integration layer

**Must:** store for processing and long-term use · transform and merge data (logically or physically) · serve both streaming and batch · be reliable, scalable, high-performing, and cost-efficient.

| Option | Examples |
|---|---|
| **Relational** | IBM Db2, SQL Server, MySQL, Oracle, PostgreSQL |
| **Cloud relational (DBaaS)** | Db2 on Cloud, Amazon RDS, Google Cloud SQL, Azure SQL |
| **Cloud NoSQL** | Cloudant, Redis, MongoDB, Cassandra, Neo4j |
| **Integration tools** | IBM Cloud Pak for Data / Integration, Talend Data Fabric / Open Studio, Dell Boomi, SnapLogic |
| **iPaaS** (cloud integration) | Adeptia, IBM Application Integration Suite, Informatica Integration Cloud |

---

## 3. Processing layer

**Does:** data validation, transformation, and business logic.

**Must:** read batch or streaming data from storage · support common query tools and languages · scale with data growth.

| Transformation | Meaning |
|---|---|
| **Structuring** | Change form/schema — reorder fields, or combine with **joins** and **unions** |
| **Normalization** | Remove unused data; cut redundancy and inconsistency |
| **Denormalization** | Merge tables into one for faster reporting queries |
| **Data cleaning** | Fix irregularities so downstream data is credible |

**Tools:** Spreadsheets, OpenRefine, Google DataPrep, Watson Studio Refinery, Trifacta Wrangler; Python and R libraries. Pick by data size, structure, and tool capability.

**Layer boundaries can blur:**
- **Relational DBs:** storage and processing can happen in one place.
- **Big data:** store in **HDFS**, then process in **Spark** (see `big-data.md`).
- **ETL-style:** processing can run **before** load (transform, then store).

---

## 4. Analysis & User Interface layer

**Consumers:**
- BI analysts and business stakeholders — dashboards and reports
- Data scientists and analysts — further processing for specific use cases
- Other apps and services — data as input

**Must support:**
- **Query:** SQL for relational; SQL-like for NoSQL (e.g. **CQL** for Cassandra)
- **Languages:** Python, R, Java
- **APIs:** batch/offline reports and real-time data for other apps

**Tools:** IBM Cognos Analytics, Tableau, Jupyter Notebooks, Python/R libraries, Microsoft Power BI.

---

## Data Pipeline layer (overlay)

- Spans **ingestion**, **storage & integration**, and **processing**.
- Implements and maintains a **continuously flowing** pipeline using **ETL**-type tools (see `data-repositories.md` for ETL, ELT, and pipelines).
- Popular pipeline tools: **Apache Airflow**, **Dataflow**.

---

**Note:** This is a simplified view. Real platforms are more complex.
