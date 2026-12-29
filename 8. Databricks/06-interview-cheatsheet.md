# Databricks — one-page cheat sheet

**Lakehouse** = storage + **Delta ACID** + Spark + **Unity Catalog**

## Delta
`_delta_log` · MERGE · **time travel** · OPTIMIZE / VACUUM

## UC
`catalog.schema.table` · grants · **row/column** masks

## Compute
**Job cluster** for ETL · **SQL warehouse** for BI

## Photon
Faster Spark/SQL engine (runtime)

## Patterns
Medallion bronze/silver/gold · Autoloader · multi-task **jobs**

## vs Snowflake
Spark/ML lakehouse vs SQL WH — often **both**

Files: [01](01-lakehouse-delta.md)–[05](05-interview-qa-scenarios.md)