# Performance, Monitoring & Troubleshooting

A data engineer monitors and tunes systems and data flows for **performance** and **availability**.

---

## Pipeline performance threats

- **Scalability:** growing data sets and workloads
- **Application failures**
- **Scheduled jobs:** not starting on time, waiting on dependencies, tasks running out of sequence, or not running at all
- **Tool incompatibilities:** pipelines combine many tools for different tasks

---

## Performance metrics

| Metric | Meaning |
|---|---|
| **Latency** | Time for a service to fulfill a request |
| **Failures** | Rate at which a service fails |
| **Resource utilization** | How much resources are used, and the usage patterns |
| **Traffic** | Number of user requests in a given period |

---

## Troubleshooting steps

1. **Confirm the issue.** Gather details and check whether the behavior is really a problem. Reports can come from alerts, users, or maintenance checks.
2. **Check versions and changes.** Confirm software and source code versions. If there was a recent deployment, see what changed.
3. **Check logs and metrics.** Find out whether the cause is infrastructure, data, software, or a mix. Look at error messages, network load, memory, and CPU at the time of failure.
4. **Reproduce if needed.** If logs don't isolate the cause, rebuild the issue in a test environment. This is iterative and can take time.
5. **Validate and release.** Test the root-cause hypothesis, then deploy the fix to production using the team's process.

---

## Database performance

**Metrics to monitor**
- System outages
- Capacity utilization
- Application slowdown
- Query performance
- Conflicts: many users running requests at once, or batch jobs using up resources

**Optimization practices**

| Practice | What it does |
|---|---|
| **Capacity planning** | Finds the hardware and software needed for performance. Accounts for daily load changes and future growth |
| **Indexing** | Finds rows without scanning every row. Reduces disk reads per query |
| **Partitioning** | Splits very large tables into smaller ones. Queries touch less data, and data is easier to manage |
| **Normalization** | Reduces inconsistency from redundant data and from insert, update, and delete anomalies. Affects the speed of queries, cleansing, and analysis (trade-offs: `data-repositories.md`, *Designing a data store*) |

---

## Monitoring and alerting

These systems collect real-time data on pipelines, platforms, databases, applications, tools, queries, and scheduled jobs.

| System | What it tracks |
|---|---|
| **Database monitoring** | Frequent snapshots of performance indicators. Shows when and how a problem started |
| **Application performance management (APM)** | Response times, error messages, and resource use per process. Supports proactive resource allocation |
| **Query performance monitoring** | Throughput, execution time, resource use, and usage patterns |
| **Job-level runtime monitoring** | Breaks a job into logical steps. Tracks completion and time for each step |
| **Data volume monitoring** | Amount of data processed. Shows whether workload size is slowing the system |

**Why job-level monitoring matters:** Pipeline jobs run for a long time. An error found at the end is costly, so catching problems at each step helps.

---

## Maintenance routines

Preventive maintenance produces data that shows which systems and procedures cause faults or low availability.

| Type | When it runs |
|---|---|
| **Time-based** | Scheduled at fixed intervals |
| **Condition-based** | When a fault or drop in performance is noted or flagged |
