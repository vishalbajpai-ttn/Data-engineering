# Hands-on Apache Airflow lab

Runnable **DAGs** (`lab_00` … `lab_12`) with Docker Compose: operators, TaskFlow, scheduling, XCom, branching, sensors, datasets, params, task groups, dynamic mapping, ETL patterns, callbacks, and trigger rules.

Theory notes: [Airflow README](../README.md). **Learning order:** [ROADMAP.md](ROADMAP.md).

---

## Prerequisites

| Requirement | Notes |
|-------------|--------|
| **Docker Desktop** | Running on your Mac |
| **Python 3** | On host only — to generate `AIRFLOW_FERNET_KEY` for `.env` |

No local Airflow install required for the Docker path.

---

## Folder layout

```
hands-on-lab/
├── README.md              ← you are here
├── ROADMAP.md             ← phased study plan
├── env.template           ← copy to .env
├── docker-compose.yml     ← webserver :8080, LocalExecutor
├── dags/                  ← lab DAG Python files
├── data/inbox/            ← FileSensor (lab_05)
├── data/gold/             ← Dataset producer (lab_06)
├── logs/                  ← created by Airflow (gitignored)
├── plugins/               ← optional custom plugins
└── scripts/
    ├── validate_dags.py   ← fast DagBag import check
    └── validate_lab.py    ← imports + full dag test suite
```

---

## Lab DAG catalog

Unpause and trigger from the UI unless noted. New DAGs start **paused**.

| DAG ID | Lab | Concepts |
|--------|-----|----------|
| `lab_00_hello_operators` | 00 | `BashOperator`, `PythonOperator`, manual run |
| `lab_01_taskflow_api` | 01 | `@dag`, `@task`, ETL chain |
| `lab_02_scheduling_and_catchup` | 02 | `@daily`, `catchup=False`, retries, `ds` |
| `lab_03_xcom_and_taskflow` | 03 | XCom via TaskFlow returns |
| `lab_04_branching` | 04 | `@task.branch`, trigger rules |
| `lab_05_file_sensor` | 05 | `FileSensor` — see steps below |
| `lab_06a_dataset_producer` | 06 | Dataset **outlet** |
| `lab_06b_dataset_consumer` | 06 | Schedule on **Dataset** |
| `lab_07_params_and_templating` | 07 | `params`, `{{ ds }}`, Jinja |
| `lab_08_task_groups` | 08 | `TaskGroup` |
| `lab_09_dynamic_task_mapping` | 09 | `.expand()` |
| `lab_10_etl_idempotent_pattern` | 10 | Partition-style idempotent load mock |
| `lab_11_callbacks_and_slack_pattern` | 11 | Success/failure callbacks (log only) |
| `lab_12_fan_in_trigger_rules` | 12 | Parallel tasks, fan-in |

---

## Step-by-step — first-time setup

### 1 — Open Terminal and go to this folder

```bash
cd "/Users/vishalbajpai/Documents/projects/learning/Data-engineering/5. Airflow/hands-on-lab"
```

### 2 — Create `.env` (required)

```bash
cp env.template .env
echo "AIRFLOW_UID=$(id -u)" >> .env
```

Generate **AIRFLOW_FERNET_KEY** (use Docker if host `cryptography` fails):

```bash
docker run --rm apache/airflow:2.10.4 python -c \
  "from cryptography.fernet import Fernet; print('AIRFLOW_FERNET_KEY=' + Fernet.generate_key().decode())" >> .env
```

Or on the host: `python3 -c "from cryptography.fernet import Fernet; print('AIRFLOW_FERNET_KEY=' + Fernet.generate_key().decode())" >> .env`

Edit `.env` and remove the placeholder line `AIRFLOW_FERNET_KEY=REPLACE_WITH_...` if you duplicated keys. You should have exactly one `AIRFLOW_FERNET_KEY=...` line.

### 3 — Start Airflow

**Foreground** (logs in terminal):

```bash
docker compose up
```

**Background:**

```bash
docker compose up -d
```

First start runs **`airflow-init`** (DB migrate + admin user). Wait until **webserver** and **scheduler** are healthy (1–3 minutes).

### 4 — Open the Airflow UI

| | |
|--|--|
| **URL** | [http://localhost:8080](http://localhost:8080) |
| **Username** | `admin` |
| **Password** | `admin` |

### 5 — Validate DAGs loaded

**Fast (imports only):**

```bash
docker compose exec airflow-scheduler python /opt/airflow/scripts/validate_lab.py
```

**Full (imports + `airflow dags test` for all 14 labs, ~1 min):**

```bash
docker compose exec airflow-scheduler python /opt/airflow/scripts/validate_lab.py
```

Expect: `OK — all 14 dag tests passed`.  
New installs create the **`fs_default`** filesystem connection in `airflow-init` (required for **lab_05** `FileSensor`).

### 6 — Run lab 00

1. **DAGs** → filter tag `hands-on-lab`.
2. Toggle **lab_00_hello_operators** ON (unpause).
3. Click **▶ Trigger DAG**.
4. Open the run → **Graph** → click tasks → **Log**.

### 7 — Run lab 05 (FileSensor)

In a terminal:

```bash
echo "ready-$(date +%s)" > data/inbox/ready.flag
```

Then trigger **lab_05_file_sensor**. The sensor waits for `data/inbox/ready.flag` (mounted at `/opt/airflow/data/inbox/ready.flag`).

### 8 — Run lab 06 (Datasets)

1. Unpause **lab_06a_dataset_producer** and **lab_06b_dataset_consumer**.
2. Trigger **lab_06a** manually (or wait for schedule).
3. After producer succeeds, the consumer should be **queued** by a dataset update (check **Datasets** in the UI).

---

## Step-by-step — daily use

```bash
cd "/Users/vishalbajpai/Documents/projects/learning/Data-engineering/5. Airflow/hands-on-lab"
docker compose up -d
open http://localhost:8080
```

Stop when finished:

```bash
docker compose down
```

Remove DB volume (full reset):

```bash
docker compose down -v
```

---

## CLI shortcuts (inside Docker)

```bash
# List DAGs
docker compose exec airflow-scheduler airflow dags list | grep lab_

# Test one run (no scheduler)
docker compose exec airflow-scheduler airflow dags test lab_00_hello_operators 2024-01-01

# Reserialize / parse check
docker compose exec airflow-scheduler python /opt/airflow/scripts/validate_lab.py
```

---

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `AIRFLOW_UID` / permission errors on `logs/` | Set `AIRFLOW_UID=$(id -u)` in `.env`, `mkdir -p logs && sudo chown -R $(id -u):0 logs`, recreate stack |
| Invalid Fernet key | Regenerate key in `.env`, `docker compose down -v`, `docker compose up -d` |
| DAG not visible | Wait 30s for scheduler parse; check **Browse → DAG Import Errors** |
| Port 8080 in use | Change `"8080:8080"` in `docker-compose.yml` |
| FileSensor never succeeds | Create `data/inbox/ready.flag` on the host; ensure connection **`fs_default`** exists (see below) |
| `conn_id fs_default isn't defined` | Run once: `docker compose exec airflow-scheduler airflow connections add fs_default --conn-type fs --conn-extra '{"path": "/"}'` — or `docker compose up -d --force-recreate` after pulling latest `docker-compose.yml` |
| Lab 04 only runs `path_a` | Edit `choose_path()` return to `"path_b"` in `dags/lab_04_branching.py` |

---

## Completion criteria

- [ ] `validate_lab.py` passes (**14** dag tests)  
- [ ] Triggered **lab_00** through **lab_12** at least once  
- [ ] Completed **lab_05** with a real inbox file  
- [ ] Saw a **dataset**-driven run for **lab_06b**  
- [ ] Read [ROADMAP.md](ROADMAP.md) Phase 6 interview links  

---

## Quick reference

```bash
cd "/Users/vishalbajpai/Documents/projects/learning/Data-engineering/5. Airflow/hands-on-lab"
cp env.template .env && echo "AIRFLOW_UID=$(id -u)" >> .env
docker run --rm apache/airflow:2.10.4 python -c "from cryptography.fernet import Fernet; print('AIRFLOW_FERNET_KEY=' + Fernet.generate_key().decode())" >> .env
docker compose up -d
docker compose exec airflow-scheduler python /opt/airflow/scripts/validate_lab.py
```

**UI:** [http://localhost:8080](http://localhost:8080) (`admin` / `admin`)