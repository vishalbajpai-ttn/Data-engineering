# Data Engineering Ecosystem

## Key Players in the Data Ecosystem

> Data Engineer makes data usable → Analyst finds insights → Scientist predicts → Business/BI Analyst decides.

**Ecosystem:** Interconnected, evolving — **data** (formats, structures, sources), **enterprise data environment** (stage raw data; organize, clean, optimize for use), **end-users** (stakeholders, analysts, programmers); cloud, ML, and Big Data keep expanding what’s possible.

| Role | Job | Example |
|---|---|---|
| **Data Engineer** | Extract, clean, store, deliver data from many sources | Transaction, clickstream, and social data in one warehouse |
| **Data Analyst** | Clean, analyze, visualize; answer in plain language | Is search good? Rebrand sentiment? Product sales correlation? |
| **Data Scientist** | Build ML/DL models to predict from past data | Next-month followers, churn %, unusual transaction |
| **Business Analyst** | Turn analyst/scientist output into internal actions | Retention offer, backlog priorities, bundle pricing |
| **BI Analyst** | Same, with market/external focus; monitor KPIs | BI dashboards vs competitors, market trends, performance |

**Chain:** Raw data → Usable data → Insights → Predictions → Business decisions.
**Note:** People often move between these roles by adding skills.

**Order:** Engineering finishes first (extract, transform, store in tables) → analysts/scientists work on that prepared data. Engineers enable their projects (tools, pipelines, access) and collaborate so data fits their needs.

---

## How Practitioners Define DE vs Analytics vs Science

> Build and run the infrastructure → others analyze and model on top of it.

| Role | Practitioner definition | Where time goes |
|---|---|---|
| **Data Engineer** | Design, build, maintain data infrastructure & platforms — databases, big-data repos, pipelines that transform and move data between systems; optimize systems so data is ready for analysis | Availability, consistency, security, recoverability — less exploring or analyzing the data itself |
| **Data Analyst** | Analyze data already in those systems; report findings and derive insights | Insight and reporting on engineered data |
| **Data Scientist** | Deeper analysis plus predictive models for harder problems | Modeling and advanced analytics on engineered data |

**Plumber analogy:** Engineers keep the data flowing and trustworthy; analytics and science mostly consume what engineering stores.

**Enterprise bar:** Pick the right databases, storage, and cloud stack so internal data flow is seamless — deliver to the right people fast, with little friction.

**Ideal state:** Any authorized user can reach any data they’re allowed to see in seconds.

---

## Specializations in the Data Engineering Ecosystem

> Architect designs → Warehouse Engineer builds → DBA runs → Data Manager governs — together: efficient, accessible, secure data.

| Role | Focus / Job | Key deliverables · Tools | Hospital example |
|---|---|---|---|
| **Data Warehouse Engineer** | Design, build, maintain warehouses (now also data lakes) for BI/reporting; ETL pipelines | ETL pipelines, transformations · Kafka, Spark, cloud DW | ETL from EHR + lab systems → structured patient data for analytics |
| **Data Architect** | Overall architecture: warehouse + big data + analytics; integration, governance, security, scalability | Schemas, indexing, partitioning, **HA/DR** (High Availability / Disaster Recovery) design · **ERD** (Entity-Relationship Diagram) tools, MySQL, MongoDB, cloud platforms | Scalable store for millions of records; fast search of history/prescriptions |
| **Data Manager** | Data governance & strategy; quality, compliance, access policies; data literacy | Policies, standards, compliance frameworks · Governance platforms | Enforce healthcare regulations; access + quality, with researchers/clinicians |
| **Database Administrator (DBA)** | Run databases reliably: security, availability, performance | Backups, patches, monitoring, encryption, audit logs · SQL, DB monitoring | Keep EHR running; backups, fix bottlenecks, disaster recovery, protect patient data |

**Collaborate:** Architect ↔ Engineer (bring designs to life), Engineer ↔ Manager (pipelines meet governance), DBA ↔ Architect/Manager (design + compliance).

---

## Scope of Data Engineering (Modern Ecosystem)

> Flow and access of data — goal: quality data for fact-finding and data-driven decisions.

| Phase | Covers | You need |
|---|---|---|
| **Collect** | Extract, integrate, organize source data from many sources/types | Tools, workflows, processes to acquire data; scalable architecture (DB, warehouse, lake) |
| **Process** | Clean, transform, prepare usable data | Distributed large-scale processing; ETL pipelines; validate quality, privacy, security; optimize reliability/scalability; meet compliance |
| **Store** | Keep processed data reliably available | Data-store design; scale for evolving data/business; privacy, security, compliance, monitoring, backup, recovery |
| **Make available** | Deliver data to users securely | APIs/services with defined parameters; dashboards/UI for insights; rights-based access and security controls |

**Context:** Single-DB era → disparate sources, structures, and types; engineering scope grew with data volume and variety.

**Reality:** Team sport — architect, database, programming, and distributed-systems skills rarely live in one person. Not every org needs end-to-end practice; evaluate on-prem and cloud tools for specific needs.

**Balance:** Heaviest on tools/tech for data manipulation — plus understanding data complexity and how it feeds fact-finding and decisions.

---

## Evolution of Data Engineering (~2 Decades)

> Landscape almost unrecognizable — more data, more stacks, faster delivery, heavier automation.

| ~20 years ago | Today |
|---|---|
| Data volume and format variety hard to imagine at today's scale | IoT/sensors, API feeds (e.g. social, weather), interconnected sources |
| Relational DBs + warehouses; Big Data and NoSQL not mainstream | Big Data normal; many NoSQL/repo types (column, wide-column, key-value, document, Hadoop-era systems) |
| Turnaround: days acceptable | Hours expected |
| Heavy hands-on setup and platform caretaking | Cloud infra **as a service** — less from scratch, more time on data problems that matter |
| Top-down: enterprise/data architects picked 2–3 approved platforms | Often **developer-led** storage choices; engineers partner to align with long-term ops, security, reliability |

**Automation:** Full DE service is hard without automation tools for delivery and operations.

**Breadth:** Specializations still exist, but engineers need wider familiarity with tools/systems for different problem types.

**Demand:** Role was quieter (e.g. from DBA paths) → hot hire as source diversity and stacks grew.

**Skill shift (recent years):** Core DB + ETL (+ historically more viz involvement) → growing expectation for **distributed computing**, **DevOps**, and **implementing/serving ML** pipelines — alongside traditional pipeline work.

---

## Data Engineer — Responsibilities & Skillsets

> Core job: deliver **analytics-ready** data to consumers.

**Analytics-ready:** Accurate, reliable, meets governance/regulations, accessible when consumers need it.

| Responsibility | Covers |
|---|---|
| **Integrate** | Extract, organize, integrate data from disparate sources |
| **Prepare** | Transform and cleanse for analysis and reporting |
| **Pipelines** | Design and manage data flows source → destination |
| **Infrastructure** | Run ingestion, processing, storage — platforms, aggregation stores, distributed processing, repos for analysis-ready data |

**Lens:** Software engineering × data science — daily tools plus how analysts, scientists, and business users use the data you ship.

| Technical | Functional | Soft |
|---|---|---|
| **OS:** Linux/UNIX/Windows, admin utilities, shell | Business needs → technical specs | Teamwork with consumers (analysts, scientists, business, other tech teams) |
| **Infra & cloud:** VMs, networking, load balancing, APM; major cloud providers | Full SDLC — ideation → architecture → design → prototype → test → deploy → monitor | Communicate clearly with technical and non-technical stakeholders |
| **Stores:** RDBMS (e.g. PostgreSQL, MySQL, Oracle, DB2); NoSQL (e.g. MongoDB, Redis, Cassandra, Neo4j); warehouses (e.g. Redshift, Netezza, Db2 Warehouse) | Data’s business use cases; risks of weak management (quality, privacy, security, compliance) | |
| **Pipelines & ETL:** e.g. Airflow, Beam, Dataflow; Glue and comparable ETL stacks | | |
| **Languages:** SQL (+ NoSQL query styles); Python, Java, R; Shell, PowerShell | | |
| **Big Data:** e.g. Hadoop, Hive, Spark | | |
| **Tool literacy:** Know alternatives well enough to compare trade-offs and recommend stacks | | |

**Career shape:** Broad field — specialize in one or more areas, stay conversant in all; depth grows with experience, focus, and upskilling.

---

## Data Engineer's Ecosystem (Components)

> Infrastructure, tools, frameworks, and processes that move data from sources to analytics-ready stores and users.

| Pillar | What you architect / run |
|---|---|
| **Extract** | Data from disparate sources |
| **Pipelines** | Transform, integrate, store — full source → destination journey |
| **Repositories** | Where collated and processed data lives |
| **Automation** | Workflows and data flow between systems (optimize + repeat) |
| **Applications** | Software built along the DE workflow |

### Data by structure

> **Data:** unorganized information, processed to be meaningful — facts, observations, perceptions, numbers, characters, symbols, images.

| Type | Traits | Common sources | Store / analyze |
|---|---|---|---|
| **Structured** | Defined schema/model; tabular rows & columns; objective facts & numbers | SQL DBs, **OLTP** (transaction systems), Excel/Sheets, online forms, **GPS** (Global Positioning System) / **RFID** (Radio Frequency Identification), network & web server logs | Relational/SQL databases; standard analysis methods & tools |
| **Semi-structured** | Organizational hints but no fixed schema; tags, elements, **metadata** for grouping/hierarchy — not plain row-column tables | Email, XML & markup, **JSON**, binaries, TCP/IP packets, zip files, merged data from multiple sources | Hierarchical tags/attributes (XML, JSON widely used to store & exchange) |
| **Unstructured** | No easy structure; no fixed format, sequence, or rules — not mainstream relational rows/columns; diverse BI/analytics uses | Web pages, social feeds, images (JPEG, GIF, PNG), audio/video, PDFs & Office docs (e.g. Word, PowerPoint), media logs, surveys | Files/documents (manual analysis) or **NoSQL** with built-in analysis tooling |

**Summary:** Structured → DB-ready, standard tooling · Semi-structured → partial order via meta tags · Unstructured → outside conventional tabular relational layout.

**Structure → stack:** Data type shapes which repositories fit and which tools query or process it. **Sources (breadth):** Relational/non-relational DBs, APIs, web services, streams, social platforms, sensors; many file formats.

### Standard file formats

> Structure, benefits, and limits drive format choice for data and performance.

| Format | Structure | Strengths / typical use |
|---|---|---|
| **Delimited text** | One line = one **record**; fields split by a **delimiter** (comma, tab, colon, pipe, space, …); first row often = column headers with per-column types (date, string, int, …) | Simple schema; any field length; nearly universal app support; delimiters bound values in file/stream data |
| **CSV** — Comma-Separated Values | Comma delimiter | Most common delimited export/import |
| **TSV** — Tab-Separated Values | Tab delimiter | Use when text contains commas (tabs rare in prose) |
| **XLSX** — Microsoft Excel Open XML Spreadsheet | XML-based **workbook** → worksheets of rows × columns → **cells** | Open format; interoperable; full Excel features; standard XLSX does not carry macro malware |
| **XML** — Extensible Markup Language | Encoded markup; self-describing custom tags (not HTML’s fixed tag set) | Human- and machine-readable; internet transfer; platform- and language-neutral sharing |
| **PDF** — Portable Document Format | Fixed presentation layout (Adobe) | Same look on any OS/device; legal/finance docs; forms |
| **JSON** — JavaScript Object Notation | Text structured data; language-independent | Web/API exchange; browser-friendly; common API & web service response format |

### Common data sources

> Sources are highly dynamic and diverse — ops systems, files, APIs, the web, and live streams.

| Source | Summary | Examples / tooling |
|---|---|---|
| **Relational databases** | Internal apps (transactions, HR, workflows) use structured stores; DBs & warehouses are analytics inputs | SQL Server, Oracle, MySQL, DB2 · regional retail sales, CRM projections |
| **External datasets** | Public releases (e.g. gov demographic/economic) or commercial feeds (POS, finance, weather) | Usually flat files, spreadsheets, or XML |
| **Flat files** | Plain text; one record per line; delimited fields map to a **single table** | CSV; commas, semicolons, or tabs as delimiters |
| **Spreadsheets** | Tabular like flat files but **multiple worksheets** (each can map to a table); rich formats, formulas | Excel (.XLS/.XLSX), Google Sheets, Apple Numbers, LibreOffice |
| **XML datasets** | Values in tags; supports **hierarchical** structure (not only one flat table) | Online surveys, bank statements |
| **APIs & web services** | **API** — Application Programming Interface; request in, data out for apps or users | Payloads: plain text, XML, HTML, JSON, media · social APIs (sentiment), stock/history APIs, zip→city validation, DB-backed APIs |
| **Web scraping** | Screen scraping / web harvesting — extract page data by rules (text, contacts, media, products, …) | Price compare, leads, forums, ML datasets · BeautifulSoup, Scrapy, Pandas, Selenium |
| **Data streams** | Continuous, often **timestamped** and **geo-tagged** flows | IoT, GPS, apps, web, social · trading tickers, retail demand, surveillance, sentiment, sensors, click streams, flight ops · Kafka, Spark Streaming, Storm |
| **RSS feeds** | **RSS** — Really Simple Syndication; ongoing updates from news/forums | Feed reader converts RSS text into a stream of fresh items |

### Repositories: OLTP vs OLAP

| Kind | Acronym (full name) | Optimized for | Typical forms · Examples |
|---|---|---|---|
| **Transactional** | **OLTP** — Online Transaction Processing | High-volume day-to-day operations | Usually relational (can be NoSQL) · banking, ATM, airline bookings |
| **Analytical** | **OLAP** — Online Analytical Processing | Complex analytics | Warehouses, data marts, lakes, big-data stores (SQL & NoSQL) |

**Choose repo by:** Type, format, sources, and **context of use** (not one-size-fits-all).

| Building block | Role |
|---|---|
| **Data integration** | Process, cleanse, integrate collated data; **unified view** — one interface to query and manipulate |
| **Data pipelines** | Tools + processes for source → destination; integrate via **ETL** (Extract, Transform, Load) or **ELT** (Extract, Load, Transform) |
| **Languages** | Query (SQL), programming (e.g. Python for data apps), shell/script (repetitive ops) |
| **BI & reporting** | Connect sources → visual dashboards (real-time or scheduled); low-code for analysts — **engineers enable and manage** |
| **Automation** | Tools/frameworks across analytics stages — part of the DE ecosystem |

---

## Languages for Data Professionals

> Aim for at least one strong language in each category: **query**, **programming**, **shell/scripting**.

| Category | Purpose | Examples |
|---|---|---|
| **Query** | Access and manipulate data in databases | **SQL** — Structured Query Language (+ SQL-like dialects on some NoSQL stores) |
| **Programming** | Applications, control flow, analytics / ML | Python, R, Java |
| **Shell & scripting** | Repeatable, time-consuming ops work | Unix/Linux shell scripts, **PowerShell** |

| Language | Role & notes |
|---|---|
| **SQL** | Insert/update/delete; create DBs, tables, views; stored procedures. Portable, English-like keywords (`SELECT`, `INSERT`, …), fast on large sets, interpreted for quick trials; vendor extensions exist |
| **Python** | Open-source, readable, large community; NumPy/Pandas for heavy data; libs — Pandas (clean/analyze), NumPy/SciPy (stats), BeautifulSoup/Scrapy (scrape), Matplotlib/Seaborn (viz), OpenCV (images); multi-paradigm |
| **R** | Stats, viz, ML; ggplot2/Plotly; structured & unstructured data; reports and interactive apps; extensible; pairs with Python |
| **Java** | OO, platform-independent; common base for Hadoop, Hive, Spark; import/export, cleaning, stats, viz; strong for speed-critical pipelines |
| **Unix/Linux shell** | Plain-text command sequences — files, batches, backups, log checks, installs |
| **PowerShell** | Cross-platform Microsoft automation; JSON/CSV/XML, REST, Office; object pipelines (filter, sort, group); GUIs, charts, dashboards |

---

## Metadata & Metadata Management

> **Metadata** — data that describes other data (DBs, warehouses, BI, lakes, platforms).

### Types of metadata

| Type | Focus | Examples |
|---|---|---|
| **Technical** | Structures and physical layout | Table/column names, types, row/column counts; enterprise **data catalog** (DBs, columns, which tables hold them); relational **system catalog** tables |
| **Process** | Runtime behavior of systems (DW, ERP, CRM, …) | Job start/end, disk use, source→target moves, concurrent users — troubleshoot and optimize |
| **Business** | Meaning for discovery & analysis | How data is collected, what it measures, relationships to other datasets; documents the warehouse/BI environment |

### Managing metadata

**Goal:** Policies and processes so data is **accessible**, **integrated** from many sources, and **shared** appropriately across the org.

**Data catalog:** User-friendly (often web) index of key attributes (e.g. `CustomerName`, `ProductType`) — central to **data governance** and system inventory.

**Why it matters:** Better **discovery**, repeatability, and governance; easier access.

| Concept | Value |
|---|---|
| **Data lineage** | Track origin, transforms, and movement — find root cause of bad data |
| **Data governance** | **Availability**, usability, **consistency**, **integrity**, **security**; clear ownership of quality; responsible use everywhere |

**Tools (examples):** IBM InfoSphere Information Server, IBM Watson Knowledge Catalog · Alation Data Catalog · Informatica Enterprise Data Catalog · Microsoft Azure Data Catalog · Oracle Enterprise Metadata Management (OEMM), Oracle Warehouse Builder · Talend Data Fabric · CA Erwin Data Modeler · SAP Information Steward · SAS Data Integration Server · Adaptive Metadata Manager · Unifi Data Catalog · data.world
