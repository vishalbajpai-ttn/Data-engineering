# Airflow — one-page cheat sheet

**Orchestrator** — schedules & monitors; **does not** replace Spark/SQL engines

## Core
**DAG** → tasks · **DAG run** = one interval · **task instance** = one run of task

## Dates
`{{ ds }}` = logical date · **`catchup`** floods history

## Operators
Python · Bash · **providers** (Snowflake, S3…)

## Sensors
**reschedule** > poke for long waits · **deferrable** async

## XCom
Small metadata only — use **paths**

## Prod
Idempotent · pools · **HA Postgres** · DagBag tests

## Airflow 3
Task SDK / execution changes — check version

Files: [01](01-core-concepts-dags.md)–[05](05-interview-qa-scenarios.md)