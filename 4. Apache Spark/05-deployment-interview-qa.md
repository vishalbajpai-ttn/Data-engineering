## Table of Contents

- [spark-submit](#spark-submit)
- [YARN and Kubernetes](#yarn-and-kubernetes)
- [Packaging dependencies](#packaging-dependencies)
- [Monitoring](#monitoring)
- [Security](#security)
- [Scenarios](#scenarios)
- [Rapid-fire](#rapid-fire)
- [Trick questions](#trick-questions)

# Deployment and operations Q&A

---

## spark-submit

```bash
spark-submit \
  --master yarn \
  --deploy-mode cluster \
  --conf spark.sql.shuffle.partitions=500 \
  --conf spark.executor.memory=8g \
  --conf spark.executor.cores=4 \
  --py-files deps.zip \
  job.py --dt 2024-01-01
```

| Flag | Meaning |
|------|---------|
| `--master yarn` | Cluster manager |
| `--deploy-mode cluster` | Driver on cluster |
| `--num-executors` / dynamic | Parallelism |
| `--jars` | Extra dependencies |
| `--conf` | SparkConf overrides |

---

## YARN and Kubernetes

**YARN:**

- **Cluster mode:** driver in AM; logs via YARN UI
- **Executor** containers sized by memory+overhead
- **Shuffle service** on NodeManager for dynamic allocation

**Kubernetes:**

- Driver/executor **pods**; service accounts; PVC for shuffle (config-dependent)
- **Spark on K8s operator** common in cloud

**Standalone:** Spark master/workers—simpler, less multi-tenant.

---

## Packaging dependencies

| Approach | When |
|----------|------|
| **Fat jar** (Maven shade) | Scala/Java apps |
| `--py-files` zip | Python modules |
| **Conda env** archive | Python deps on cluster |
| **Container image** | K8s / Databricks |

Avoid conflicting dependency versions on shared cluster.

---

## Monitoring

- **Spark UI** (4040): stages, SQL, executors
- **Spark History Server** — event logs from HDFS/S3
- **Metrics** sinks: Prometheus, Ganglia
- **Integrations:** Datadog, Spark listener APIs

**Key alerts:** job duration SLA, failed stages, executor loss rate.

---

## Security

- **Kerberos** on YARN/HDFS
- **ACLs** on event logs
- **S3** IAM roles for executors (no keys in code)
- **SSL** for RPC in regulated envs
- **Secrets** via env / vault hooks—not hardcoded

---

## Scenarios

**1. Daily ETL 2 TB Parquet, job 4 hours.**  
Shuffle partitions, skew, AQE, executor count, column pruning, file compaction, explain plan diff vs yesterday.

**2. OOM on executor during join.**  
Broadcast only if small; else sort-merge; skew; memory+overhead; avoid cartesian.

**3. Same code slow after Spark upgrade.**  
AQE defaults, ANSI SQL, shuffle partition defaults—diff configs.

**4. Client mode notebook killed laptop sleep.**  
Switch **cluster mode** or Databricks cluster for long jobs.

---

## Rapid-fire

**Fair scheduler pools?** `spark.scheduler.pool` for sub-pools within app.

**Dynamic allocation min/max executors?** Bounds for autoscale.

**Barrier execution stage?** Synchronize ML training tasks.

**Spark Connect?** Separate driver service; thin client.

**Delta Lake?** Transaction log on Parquet.

**Iceberg connector?** Catalog + snapshot reads.

**Hive support level?** Metastore, SerDes, ORC/Parquet tables.

---

## Trick questions

**1. collect() in production DAG.**  
Driver OOM—write to distributed storage instead.

**2. More executors than partitions.**  
Idle executors—tasks bound by partition count per stage.