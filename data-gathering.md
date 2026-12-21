# Gathering & Importing Data

Methods for pulling data from sources, and how to load it into a repository. Source details are in `data-engineering-specializations.md` (Common data sources).

---

## Gathering methods

| Source | Method | Notes |
|---|---|---|
| **Relational databases** | **SQL** | Standard query language for relational DBs |
| **Non-relational databases** | SQL-like tools, or native tools | e.g. **CQL** (Cassandra), **Cypher** or **GraphQL** (Neo4j) |
| **Web services, databases, data marketplaces** | **APIs** | Apps call an endpoint to get data. Also used for **validation**, e.g. checking postal codes and addresses |
| **Web pages** | **Web scraping** (screen scraping, web harvesting) | Pulls text, contacts, images, video, podcasts, products by defined rules |
| **Online forums, news sites** | **RSS feeds** | Content refreshed on an ongoing basis |
| **Instruments, IoT, apps, car GPS, social platforms** | **Data streams** | Constant flow of data |
| **Partners and providers** | **Data exchange platforms** | Standard formats and protocols; built-in security and governance |
| **Research and advisory firms** | Licensed reports and datasets | e.g. Forrester, Business Insider (marketing, ad spend); Gartner (strategy). Also user behavior, web/mobile usage, market surveys, demographics |

### SQL essentials

- Select what to retrieve and from which table
- Group records with matching values
- Set the order of results
- Limit the number of rows returned

### Data exchanges

- Connect data providers and consumers
- Provide licensing workflows, de-identification of personal data, legal frameworks, and a quarantined analytics environment
- Examples: AWS Data Exchange, Crunchbase, Lotame, Snowflake

---

## Importing into a repository

Importing combines data from several sources so it can be queried and changed through one interface. The tools and methods depend on the **data type**, the **volume**, and the **destination**.

| Data type | Examples | Suitable destination |
|---|---|---|
| **Structured** | OLTP data, spreadsheets, online forms, sensors, network and web logs | Relational DB. NoSQL also works |
| **Semi-structured** | Email, XML, zip files, binaries, TCP/IP data | NoSQL clusters. XML and JSON are common for storing and exchanging. JSON is preferred for web services |
| **Unstructured** | Web pages, social feeds, images, video, documents, media logs, surveys | NoSQL or a data lake. A data lake accepts any data type and schema |

**Automation:** ETL tools and data pipelines (see `data-repositories.md`).

**Tools:** Talend, Informatica, and Python or R with their libraries.
