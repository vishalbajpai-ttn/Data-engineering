# Hive — one-page cheat sheet

**Hive** = HQL + **metastore** + engine (**Tez/Spark/MR**) over **files**

## Not RDBMS
High latency · batch scans · files on HDFS/S3

## Metastore
MySQL/Postgres — **DDL, partitions, SerDe, LOCATION**

## External vs managed
DROP external → **files stay**

## Partition
`dt=2024-01-01/` — **prune** in WHERE

## Bucket
`CLUSTERED BY` — joins, sampling

## Formats
**Parquet / ORC** >> CSV

## Joins
**Map join** = broadcast small table

## ACID
ORC transactional + **compactors**

## vs Impala/Trino
Hive = batch ETL · Impala/Trino = **interactive** MPP

Files: [01](01-architecture-metastore.md)–[05](05-interview-qa-scenarios.md)