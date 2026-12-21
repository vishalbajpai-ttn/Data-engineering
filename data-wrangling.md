# Data Wrangling & Cleaning

**Data wrangling** (also called **data munging**) turns raw data into analytics-ready data. It is **iterative**: explore, transform, validate, then make the data available for analysis.

---

## Structuring

Changes the **form** and **schema** of data, so sources with different formats (e.g. a relational DB and web APIs) can be merged. Can be simple (reorder fields) or complex (combine fields into nested structures).

**Joins vs unions**

| | **Join** | **Union** |
|---|---|---|
| **Combines** | **Columns** from two tables | **Rows** from two tables |
| **Result** | Each row has columns from both tables | Each row comes from one table or the other |

---

## Normalization & denormalization

- **Normalization:** removes unused data and reduces redundancy and inconsistency. Transactional data (many inserts, updates, and deletes) is highly normalized.
- **Denormalization:** merges tables into one so queries run faster. Normalized transactional data is usually denormalized before reporting and analysis.

---

## Cleaning workflow

1. **Detect issues**
   - Scripts or tools that check data against rules and constraints
   - **Data profiling:** inspect structure, content, and relationships; finds blanks or nulls, duplicates, and values outside the expected range
   - **Visualization:** statistical plots show outliers (e.g. average income by demographic group)
2. **Clean:** the technique depends on the use case and the issue found

---

## Common issues and fixes

| Issue | What to do |
|---|---|
| **Missing values** | Can bias results. Options: **filter out** the records; **source** the data again if it is essential (e.g. missing age in a demographic study); **impute** a value from statistics |
| **Duplicates** | Remove repeated data points |
| **Irrelevant data** | Remove data outside the use case (e.g. contact numbers in a general health study) |
| **Type conversion** | Store each value as its field's type (numbers as numeric, dates as date) |
| **Standardization** | Consistent case (e.g. lowercase strings), date formats, and units of measurement |
| **Syntax errors** | Extra spaces at the start or end; typos; format mismatches (e.g. "New York" vs "NY") |
| **Outliers** | Values far from the rest. Check them: some are **wrong** and must be corrected (e.g. voter age of 5); others are **valid but unusual** and need review (e.g. one $1M income in a $100K–$200K group) |

---

## Wrangling tools

| Tool | Type | Strengths |
|---|---|---|
| **Spreadsheets** (Excel, Google Sheets) + add-ins (**Power Query**, Sheets **Query**) | Manual | Built-in formulas to find, clean, and transform; add-ins import from many sources |
| **OpenRefine** | Open source, menu-based | Imports and exports TSV, CSV, XLS, XML, JSON; cleans, converts formats, and extends data with web services. No commands to memorize |
| **Google DataPrep** | Fully managed cloud service | Visual cleaning; suggests next steps; auto-detects schemas, types, and anomalies |
| **Watson Studio Refinery** (IBM Data Refinery) | In Watson Studio or Cloud Pak for Data | Discover, cleanse, transform across many sources; auto-detects types; enforces governance policies |
| **Trifacta Wrangler** | Interactive cloud service | Turns messy data into tables; exports to Excel, Tableau, R; several users can work at once |
| **Python** | Code | **Pandas** (merge, join, transform in short commands; reduces misaligned data); **NumPy** (arrays and math); **Jupyter Notebook** (cleaning, modeling, visualization) |
| **R** | Code | **dplyr** (wrangling, clear syntax); **data.table** (fast aggregation); **jsonlite** (JSON and web APIs) |

**Choosing a tool:** data size and structure, cleaning and transformation needs, infrastructure, ease of use, and how quickly the team can learn it.

---

**See also:** `data-platform-layers.md` (processing layer), `data-repositories.md` (normalization in store design), `data-gathering.md` (sources and import).
