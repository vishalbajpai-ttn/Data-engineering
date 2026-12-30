# Hands-on PySpark notebooks

Runnable Jupyter notebooks for learning Apache Spark with PySpark: `SparkSession`, RDDs, DataFrames, SQL, joins, windows, partitions, cache, file formats, and a short Structured Streaming lab.

Theory notes live in the parent folder: [Apache Spark README](../README.md).

**Learning order:** follow the phased plan in **[ROADMAP.md](ROADMAP.md)** (theory + notebooks `00`–`18`, milestones, interview phase).

---

## Prerequisites

| Requirement | Docker path (recommended) | Local path |
|-------------|---------------------------|------------|
| **Docker Desktop** | Installed and running on your Mac | — |
| **Python 3.10+** | Only if you run validation/regenerate on the host | Required |
| **Java 17** | Not needed (inside the image) | Required (`java -version`) |

---

## Folder layout

```
hands-on-notebooks/
├── README.md                 ← you are here
├── docker-compose.yml        ← Jupyter + PySpark container
├── requirements.txt          ← local pip installs (PySpark + JupyterLab)
├── data/                     ← sample CSV / JSON for exercises
├── notebooks/
│   ├── spark_common.py       ← SparkSession + Docker-friendly UI settings
│   └── 00 — … through 18 — … .ipynb
├── ROADMAP.md                ← phased study plan (theory + notebooks)
├── scripts/
│   ├── generate_notebooks.py ← rebuild .ipynb after editing notebook source
│   └── validate_hands_on.py  ← run all notebooks headlessly
└── output/                   ← created when you run notebook 11 (gitignored)
```

---

## What’s included (notebook order)

Run notebooks in numeric order **`00` → `18`** the first time through.

| File | Topics |
|------|--------|
| `00 — Environment & SparkSession.ipynb` | `SparkSession`, version, Spark UI URL, lazy vs action |
| `01 — RDD basics.ipynb` | `parallelize`, `map`, `filter`, word count |
| `02 — DataFrame basics.ipynb` | Schema, read CSV, `select` / `filter` |
| `03 — Lazy evaluation & physical plans.ipynb` | `explain()`, when jobs run |
| `04 — Aggregations & groupBy.ipynb` | `groupBy`, `agg` |
| `05 — Joins.ipynb` | Inner / left join, `broadcast` |
| `06 — Spark SQL.ipynb` | Temp views, `spark.sql` |
| `07 — Window functions.ipynb` | `Window`, running totals, `row_number` |
| `08 — Partitions & shuffle.ipynb` | `repartition`, `coalesce` |
| `09 — Cache & persistence.ipynb` | `cache`, `unpersist` |
| `10 — Column functions vs UDFs.ipynb` | Built-ins vs UDF cost |
| `11 — Read & write formats.ipynb` | CSV, JSON, Parquet write/read |
| `12 — Structured Streaming intro.ipynb` | `rate` source, watermark (~12s demo) |
| `13 — Data quality & cleaning.ipynb` | Nulls, casts, `dropDuplicates`, filters |
| `14 — Configs, AQE & join plans.ipynb` | `spark.conf`, `explain`, broadcast hints |
| `15 — Partitioned writes & pruning.ipynb` | `partitionBy`, partition pruning on read |
| `16 — Semi, anti & union patterns.ipynb` | `left_semi`, `left_anti`, `unionByName` |
| `17 — Persistence levels & memory.ipynb` | `persist(StorageLevel…)`, reuse |
| `18 — Mini ETL pipeline (medallion style).ipynb` | Bronze → silver → gold, Parquet gold table |

Sample data:

| File | Used for |
|------|----------|
| `data/employees.csv` | DataFrames, joins, UDFs, configs |
| `data/departments.csv` | Joins, SQL |
| `data/orders.csv` | Aggregations, windows, quality, partitions, ETL |
| `data/products.csv` | Semi/anti joins, ETL gold metrics |
| `data/events.jsonl` | JSON read in notebook 11 |

---

## Option A — Docker (recommended, step by step)

### A1 — One-time setup

1. **Open Terminal** on your Mac.
2. **Go to this folder** (adjust if your repo path differs):

   ```bash
   cd "/Users/vishalbajpai/Documents/projects/learning/Data-engineering/4. Apache Spark/hands-on-notebooks"
   ```

3. **Confirm Docker is running** (Docker Desktop icon in the menu bar; or):

   ```bash
   docker info
   ```

   If this errors, start **Docker Desktop** and wait until it is ready.

4. **(Optional)** Pull the image ahead of time (first `up` does this automatically):

   ```bash
   docker compose pull
   ```

### A2 — Start the lab

**Foreground** (logs in the terminal; stop with `Ctrl+C` twice):

```bash
docker compose up
```

**Background** (keeps running after you close the terminal):

```bash
docker compose up -d
```

Wait until logs show something like: `Jupyter Server … is running at`.

### A3 — Get the Jupyter URL and token

1. If you used **`-d`**, read logs:

   ```bash
   docker compose logs pyspark-lab
   ```

2. Find a line like:

   ```text
   http://127.0.0.1:8888/lab?token=xxxxxxxx
   ```

3. **Open that full URL in your browser** (Chrome/Safari on your Mac).  
   Or open [http://localhost:8888](http://localhost:8888) and paste the **token** when asked.

   **Shortcut to print only the token line:**

   ```bash
   docker compose logs pyspark-lab 2>&1 | grep "127.0.0.1:8888/lab"
   ```

### A4 — Open JupyterLab and notebooks

1. In the **left file browser**, you should see the project root (`work` = this repo folder on your machine).
2. Open the folder **`notebooks/`**.
3. Double-click **`00 — Environment & SparkSession.ipynb`**.
4. **Important:** In the menu, use **`Run` → `Run All Cells`** only after you have read each notebook once; for the first run, use **`Shift+Enter`** cell by cell.

### A5 — Run notebook 00 (first session)

1. **Kernel:** top right should say **Python 3 (ipykernel)**. If it says busy or stuck, use **`Kernel` → `Restart Kernel…`** → **Restart**.
2. Run the **first code cell** (`SparkSession`, prints version and **Spark UI** URL).
3. Run the **second code cell** (large `sum()` — gives Spark a real job to show in the UI).
4. Read the printed line **`Spark UI (open on your computer): http://localhost:4040`** (port may differ).

### A6 — Open Spark UI in your browser

1. While the **same kernel is still running** (do not shut down the kernel), open a **new browser tab**.
2. Go to **`http://localhost:4040`** (use the exact URL from notebook 00).
3. You should see the Spark UI (**Jobs**, **Stages**, **Storage**, etc.).

**Rules:**

- The UI exists **only while that notebook kernel has an active `SparkSession`** and you have **not** called `stop_spark()` or stopped the kernel.
- Use **`http://localhost:PORT`** on your Mac. **Do not** open URLs that look like `http://some-container-id:4040` — those do not work outside Docker.
- If **4040** does not load, try **4041, 4042, … 4045** (another notebook kernel may already use 4040). Docker maps those ports in `docker-compose.yml`.
- Run at least **one action** (`count`, `show`, `sum`) so a job appears under the **Jobs** tab.

### A7 — Continue the learning path

1. Still in `notebooks/`, open **`01 — RDD basics.ipynb`**, then **`02`**, … through **`18`** in order.
2. For each notebook:
   - **`Kernel` → `Restart Kernel`** if you switched topics or hit a odd error (optional but helps).
   - Run cells **top to bottom** (first cell imports `spark_common` — required in the Docker image).
3. Notebook **12** runs streaming for about **12 seconds** then finishes.

### A8 — Stop the lab when done

From the same folder as `docker-compose.yml`:

```bash
docker compose down
```

This stops the container. Your notebooks and `data/` on disk are unchanged (volume mount).

### A9 — Start again later

```bash
cd "/Users/vishalbajpai/Documents/projects/learning/Data-engineering/4. Apache Spark/hands-on-notebooks"
docker compose up -d
docker compose logs pyspark-lab 2>&1 | grep "127.0.0.1:8888/lab"
```

Token changes each new container unless you configure a fixed password (not required for learning).

### A10 — After editing `docker-compose.yml`

Recreate the container so **ports** and **environment** apply:

```bash
docker compose up -d --force-recreate
```

---

## Option B — Local setup (no Docker), step by step

### B1 — Install Java 17 (macOS)

1. Check Java:

   ```bash
   java -version
   ```

2. If missing or wrong version:

   ```bash
   brew install openjdk@17
   export JAVA_HOME="$(/usr/libexec/java_home -v 17 2>/dev/null || echo /opt/homebrew/opt/openjdk@17)"
   export PATH="$JAVA_HOME/bin:$PATH"
   ```

3. Add the `export JAVA_HOME=…` line to your `~/.zshrc` if you use local PySpark often.

### B2 — Create virtualenv and install packages

```bash
cd "/Users/vishalbajpai/Documents/projects/learning/Data-engineering/4. Apache Spark/hands-on-notebooks"
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### B3 — Start Jupyter from `notebooks/`

```bash
cd notebooks
jupyter lab
```

1. Open the URL shown in the terminal (usually [http://localhost:8888](http://localhost:8888)).
2. Open **`00 — Environment & SparkSession.ipynb`** and run cells in order.
3. Spark UI on local runs: **http://localhost:4040** while the session is active (no Docker port mapping needed).

### B4 — Deactivate venv

```bash
deactivate
```

---

## Validate all notebooks (optional)

Use this to confirm data files, `SparkSession`, Spark UI HTTP, and **all 19 notebooks (`00`–`18`)** execute without errors.

### From the host (Docker must be running)

```bash
cd "/Users/vishalbajpai/Documents/projects/learning/Data-engineering/4. Apache Spark/hands-on-notebooks"
docker exec -u jovyan hands-on-notebooks-pyspark-lab-1 \
  bash -lc 'export SPARK_DATA_DIR=/home/jovyan/work/data && cd /home/jovyan/work && python3 scripts/validate_hands_on.py'
```

Expect: `Notebooks: 19/19 passed` (notebooks `00` through `18`).

### Local venv (Java + `pip install -r requirements.txt`)

```bash
cd "/Users/vishalbajpai/Documents/projects/learning/Data-engineering/4. Apache Spark/hands-on-notebooks"
source .venv/bin/activate
export SPARK_DATA_DIR="$(pwd)/data"
cd notebooks
python ../scripts/validate_hands_on.py
```

---

## Regenerate notebooks after editing source

Notebook **content** is maintained in `scripts/generate_notebooks.py` (not by hand-editing every `.ipynb`).

1. Edit `scripts/generate_notebooks.py`.
2. Run:

   ```bash
   cd "/Users/vishalbajpai/Documents/projects/learning/Data-engineering/4. Apache Spark/hands-on-notebooks"
   python3 scripts/generate_notebooks.py
   ```

3. Restart Jupyter kernels so they pick up changes to `spark_common.py` or notebook cells.

---

## Troubleshooting

### Jupyter does not open on localhost:8888

1. Check container status:

   ```bash
   docker ps --filter name=pyspark
   ```

2. If no container: `docker compose up -d` from this folder.
3. If port in use: stop other Jupyter on 8888 or change the left side of `"8888:8888"` in `docker-compose.yml`.

### `ModuleNotFoundError: No module named 'pyspark'`

1. Run the **first code cell** in the notebook (it imports `spark_common` first).
2. **`Kernel` → `Restart Kernel`**, then run cells again.
3. In Docker, open notebooks under **`notebooks/`**, not only the repo root without running the bootstrap cell.

### Spark UI blank / connection refused

1. Run notebook **00**, cells **1 and 2**, and keep that kernel **running**.
2. Use **`http://localhost:4040`** (or 4041–4045), not a container hostname.
3. Ensure Docker publishes UI ports:

   ```bash
   docker port hands-on-notebooks-pyspark-lab-1
   ```

   You should see `4040/tcp -> 0.0.0.0:4040` (and 4041–4045). If not: `docker compose up -d --force-recreate`.
4. Close extra notebook tabs that each started a Spark session, or restart kernels you do not need.

### `Service 'SparkUI' could not bind on port 4040`

Spark tried the next port (4041, etc.). Use the URL from **`ui_url_for_browser`** in notebook 00, or try `http://localhost:4041`.

### Data file not found

1. In Docker, `SPARK_DATA_DIR` must point to `data/` (set in `docker-compose.yml`).
2. Paths are resolved in `spark_common.data_path()` — files must live in `hands-on-notebooks/data/`.

### Docker image download is slow

First `docker compose up` pulls a large image (`quay.io/jupyter/pyspark-notebook:spark-3.5.0`). Wait until pull completes; later starts are fast.

---

## Generated artifacts (gitignored)

| Path | Created by |
|------|------------|
| `output/` | Notebooks 11, 15, 18 (Parquet) |
| `spark-warehouse/` | Spark SQL warehouse dir |
| `checkpoints/` | Notebook 12 (streaming) |
| `.ipynb_checkpoints/` | Jupyter autosave |
| `.validate-output/` | `validate_hands_on.py` |
| `.venv/` | Local Python env |

Safe to delete `output/`, `checkpoints/`, `spark-warehouse/` to reset I/O labs.

---

## Pair notebooks with theory docs

| Notebooks | Read in parent folder |
|-----------|------------------------|
| 00–01 | [01-architecture-concepts.md](../01-architecture-concepts.md), [02-rdd-dataframe-dataset.md](../02-rdd-dataframe-dataset.md) |
| 03, 08, 14 | [03-shuffle-partitioning-tuning.md](../03-shuffle-partitioning-tuning.md), [09-schedulers-stages-lineage.md](../09-schedulers-stages-lineage.md), [14-config-reference.md](../14-config-reference.md) |
| 05, 16 | [08-joins-broadcast-skew-bucketing.md](../08-joins-broadcast-skew-bucketing.md) |
| 09, 17 | [07-memory-internals-storage.md](../07-memory-internals-storage.md) |
| 10 | [10-pyspark-udfs-serialization.md](../10-pyspark-udfs-serialization.md) |
| 11, 15 | [11-io-formats-pushdown-partitioning.md](../11-io-formats-pushdown-partitioning.md) |
| 12 | [04-spark-sql-streaming.md](../04-spark-sql-streaming.md) |
| 13, 18 | [16-code-snippets-pyspark-sql.md](../16-code-snippets-pyspark-sql.md), [../../2. Data warehousing/03-etl-elt-medallion.md](../../2.%20Data%20warehousing/03-etl-elt-medallion.md) |

Suggested flow: read the theory file → run the matching notebook → skim [06-interview-cheatsheet.md](../06-interview-cheatsheet.md) when revising.

---

## Quick reference (copy/paste)

```bash
# Start lab (background)
cd "/Users/vishalbajpai/Documents/projects/learning/Data-engineering/4. Apache Spark/hands-on-notebooks"
docker compose up -d
docker compose logs pyspark-lab 2>&1 | grep "127.0.0.1:8888/lab"

# Stop lab
docker compose down

# Validate all notebooks inside Docker
docker exec -u jovyan hands-on-notebooks-pyspark-lab-1 \
  bash -lc 'export SPARK_DATA_DIR=/home/jovyan/work/data && cd /home/jovyan/work && python3 scripts/validate_hands_on.py'
```

**Jupyter:** [http://localhost:8888](http://localhost:8888) (with token from logs)  
**Spark UI:** [http://localhost:4040](http://localhost:4040) (while notebook 00+ kernel is running; try 4041–4045 if needed)