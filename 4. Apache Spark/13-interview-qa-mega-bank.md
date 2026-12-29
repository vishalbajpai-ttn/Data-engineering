## Table of Contents

- [Architecture and internals](#architecture-and-internals)
- [RDD and DataFrame](#rdd-and-dataframe)
- [Catalyst and SQL](#catalyst-and-sql)
- [Shuffle and partitions](#shuffle-and-partitions)
- [Joins](#joins)
- [Memory cache and spill](#memory-cache-and-spill)
- [Performance and tuning](#performance-and-tuning)
- [Structured Streaming](#structured-streaming)
- [Deployment and operations](#deployment-and-operations)
- [PySpark and UDFs](#pyspark-and-udfs)
- [I/O formats and lake](#io-formats-and-lake)
- [Comparisons](#comparisons)
- [Scenario and system design](#scenario-and-system-design)
- [Trick and rapid-fire](#trick-and-rapid-fire)

# Spark interview Q&A mega bank

Use with [06-interview-cheatsheet.md](06-interview-cheatsheet.md) for cramming. Answers are concise interview-length unless marked **deep**.

---

## Architecture and internals

**1. What is Spark?** Distributed **analytics engine** with DAG scheduler and in-memory caching for batch, SQL, streaming, ML.

**2. Driver responsibilities?** Build plan, schedule tasks, track shuffle metadata, broadcast, return results—not run all compute.

**3. Executor responsibilities?** Run tasks, cache blocks, shuffle read/write.

**4. Cluster manager role?** Allocate CPU/memory containers; YARN/K8s/Standalone.

**5. Job vs stage vs task?** Action → job; shuffle cuts → stages; partition work unit → tasks.

**6. What is a shuffle?** Repartition data across cluster by key—disk + network.

**7. Narrow dependency?** Each parent partition feeds at most one child partition in pipeline.

**8. Wide dependency?** Requires shuffle—multiple parent partitions contribute to child.

**9. Fault tolerance on RDD?** Recompute lost partition from lineage.

**10. Fault tolerance on shuffle?** Recompute **map stage** if shuffle files lost.

**11. Speculative execution?** Duplicate straggler task on another node.

**12. What is block manager?** Storage for cache and shuffle blocks on executor.

**13. External shuffle service?** Keeps shuffle files outside executor JVM lifecycle.

**14. Dynamic allocation?** Add/remove executors based on load.

**15. Client vs cluster mode?** Driver on submitter vs driver on cluster (YARN AM / K8s pod).

**16. Locality levels?** PROCESS_LOCAL, NODE_LOCAL, RACK_LOCAL, ANY.

**17. Why delay scheduling?** Wait for locality before launching task on ANY node.

**18. SparkSession vs SparkContext?** Session wraps context + SQL catalog.

**19. Can two SparkContexts in one JVM?** Discouraged/not supported pattern—one per app.

**20. Application ID and attempt?** YARN retry may increment attempt—checkpoint paths must account for streaming.

---

## RDD and DataFrame

**21. RDD vs DataFrame?** Schema + Catalyst vs opaque JVM objects.

**22. Transformation vs action?** Lazy vs triggers execution.

**23. Why avoid groupByKey?** Ships all values over network—use reduceByKey.

**24. reduceByKey vs aggregateByKey?** Associative reduce vs custom seq/comb op.

**25. map vs mapPartitions?** Per-row vs per-partition iterator—amortize setup in mapPartitions.

**26. cache vs persist?** cache = MEMORY_AND_DISK.

**27. Does cache survive stage retry?** Rebuilt if lost on failed executor.

**28. collect vs take vs toLocalIterator?** All risk driver OOM—take(n) bounded.

**29. broadcast variable use?** Read-only shared lookup in tasks (not for huge data uncontrolled).

**30. accumulator?** Add-only counter to driver—not for business logic re-use.

**31. Dataset in Python?** Not available—DataFrame only.

**32. Encoder purpose?** Typed Dataset serialization in Scala/Java.

**33. repartition on read?** Only via `maxPartitionBytes` / user repartition.

**34. union of DataFrames?** By column name; allows duplicates; may need distinct/dedup.

**35. dropDuplicates vs distinct?** Both expensive shuffle on large data.

---

## Catalyst and SQL

**36. Catalyst phases?** Parse → analyze → optimize → physical plan.

**37. Predicate pushdown?** Filter before scan/join when possible.

**38. Column pruning?** Read only SELECT columns from Parquet.

**39. Constant folding?** Evaluate literals at compile time.

**40. Cost-based join reorder?** Needs table statistics.

**41. EXPLAIN formatted shows?** Physical operators: Scan, Filter, Exchange, joins.

**42. Exchange operator?** Shuffle.

**43. Dynamic partition pruning?** Runtime partition elimination from subqueries.

**44. ANSI mode?** Stricter SQL semantics (division, casting).

**45. Global temp view scope?** Cluster session shared name in application.

**46. Hive metastore integration?** `spark.sql.catalogImplementation=hive`.

**47. spark.sql vs hive.sql differences?** Slight dialect; HiveQL compatibility mode varies.

---

## Shuffle and partitions

**48. Default shuffle partitions?** 200—often tune down for small data.

**49. repartition vs coalesce?** Full shuffle vs narrow decrease.

**50. What determines map partitions on read?** `maxPartitionBytes`, `openCostInBytes`, file count.

**51. Small files problem?** Too many tasks, listing overhead.

**52. AQE coalesce?** Merges small shuffle partitions post-map stats.

**53. AQE skew join?** Splits hot partition at runtime.

**54. spark.shuffle.compress?** Compress shuffle blocks—CPU for network gain.

**55. Hash partitioning formula?** `hash(expr) % numPartitions` (mudulo positive).

**56. Range partitioning use?** Range joins, sort orders.

**57. How to see shuffle bytes in UI?** Stage detail shuffle read/write.

**58. distinct implementation shuffle?** Yes—aggregate or sort on keys.

**59. orderBy global?** Requires **total order**—single partition or range sort expensive.

**60. sortWithinPartitions?** Sort without global shuffle.

---

## Joins

**61. Broadcast hash join condition?** Small table under threshold, equi-join.

**62. Sort-merge join?** Shuffle both sides, sort, merge.

**63. Shuffle hash join?** Build hash table after shuffle on build side.

**64. BROADCAST hint?** `SELECT /*+ BROADCAST(t) */`

**65. When disable broadcast?** `autoBroadcastJoinThreshold=-1`.

**66. Skew join manual fix?** Salt keys, isolate hot keys.

**67. Cartesian join danger?** M × N rows explosion.

**68. Semi join use case?** EXISTS pattern—filter left by keys in right.

**69. Anti join use case?** NOT EXISTS.

**70. Bucket join requirements?** Same bucket cols, count, sort order.

**71. Star schema fact-dim join pattern?** Broadcast dimensions.

**72. Fact-fact join?** Usually sort-merge both large.

**73. Null join keys behavior?** SQL null never equals null—may drop unless `<=>`.

**74. Map side join Hadoop term in Spark?** Broadcast join analogue.

---

## Memory cache and spill

**75. Unified memory?** Storage and execution share pool.

**76. storageFraction?** Limits cache stealing from execution.

**77. MEMORY_AND_DISK_SER?** Serialized bytes cache.

**78. spill to disk when?** Execution memory pressure during sort/hash.

**79. executor memoryOverhead?** Off-heap, Python, netty.

**80. broadcast joins memory pressure?** Duplicated table per executor.

**81. Off-heap memory?** `spark.memory.offHeap.enabled`.

**82. GC issues symptom?** Long task times, executor GC high in UI.

**83. driver.maxResultSize?** Caps collect size.

**84. Python worker memory?** OOM in Python process separate from JVM.

---

## Performance and tuning

**85. First tuning steps for slow SQL?** explain plan, shuffle size, skew, partitions, broadcast.

**86. Filter early?** Reduce bytes before shuffle.

**87. Avoid UDF?** Use built-in functions.

**88. Kryo when?** RDD shuffle custom types—register classes.

**89. spark.default.parallelism vs shuffle.partitions?** RDD vs SQL shuffle defaults.

**90. Data skew symptom?** One task in stage much longer.

**91. Straggler not skew?** Slow node, disk, network—speculation helps.

**92. Optimize file layout?** Partition by date, compact files, Z-order on Databricks.

**93. Z-order / liquid clustering?** Multi-dimensional data skipping (platform).

**94. Caching intermediate in multi-pass?** If reused > cost of storage.

**95. Serialize object in closure problem?** Task not serializable.

---

## Structured Streaming

**96. Micro-batch?** Discrete Spark jobs on stream intervals.

**97. Checkpoint mandatory when?** Stateful queries, Kafka offsets recovery.

**98. Watermark purpose?** Bound lateness; trim window state.

**99. Append vs complete output?** Raw vs full aggregate table.

**100. Kafka startingOffsets earliest vs latest?** Full replay vs only new.

**101. maxOffsetsPerTrigger?** Rate limit.

**102. Stream-static join?** Stream enriched with batch dimension.

**103. Stream-stream join?** Both watermarked; state grows with window.

**104. foreachBatch why?** MERGE into JDBC/Delta per micro-batch.

**105. EOS Kafka + Delta?** Checkpoint offsets + idempotent merge keys.

**106. failOnDataLoss false?** Dangerous—may skip lost offsets.

**107. Processing time vs event time?** Wall clock vs embedded timestamp in data.

**108. Late event handling?** Watermark drops or update mode depending on query.

---

## Deployment and operations

**109. spark-submit key args?** `--class`, `--master`, `--deploy-mode`, conf `-c`.

**110. YARN cluster mode driver?** Runs in ApplicationMaster container.

**111. K8s pod template?** Executor pods from images.

**112. Fair vs FIFO scheduler?** Pool sharing across apps on cluster.

**113. Spark UI port?** 4040 driver UI.

**114. History server?** Logs after app finishes.

**115. Event logs?** `spark.eventLog.enabled` for history.

**116. Isolation on shared cluster?** Queues, pools, dynamic allocation caps.

**117. Dependency jar shipping?** `--jars`, maven coordinate, fat jar.

**118. Version skew driver executors?** Must match Spark version.

---

## PySpark and UDFs

**119. Py4J role?** Python calls JVM Spark APIs.

**120. Python UDF cost?** Row callback breaks codegen.

**121. pandas UDF benefit?** Vectorized Arrow batches.

**122. Scalar pandas UDF types?** Type hints for schema.

**123. Arrow enabled for?** pandas conversion, some UDFs.

**124. Pickling closure pitfalls?** Large captured globals.

**125. Module-level UDF best practice?** Top-level functions importable.

**126. Pandas API on Spark?** Different API (Koalas lineage)—know name drop.

---

## I/O formats and lake

**127. Parquet vs ORC?** Both columnar; ecosystem preference often Parquet.

**128. JSON slow why?** Row parsing, no column stats.

**129. CSV pitfalls?** Typing, multiline, escaping.

**130. Delta on Spark?** ACID log over Parquet.

**131. MERGE INTO use?** Upserts CDC silver/gold.

**132. partitionBy on write?** Directory layout for prune.

**133. dynamic partition overwrite mode?** Replace only written partitions.

**134. read schema merging?** `mergeSchema` option for evolution.

**135. Iceberg / Hudi one-liner?** Alternative open table formats—ACID, time travel.

---

## Comparisons

**136. Spark vs MapReduce?** DAG, memory, speed iterative.

**137. Spark vs Flink?** Micro-batch vs true streaming CE.

**138. Spark vs Hive Tez?** General engine vs SQL warehouse compiler.

**139. Spark vs Pandas?** Distributed vs single-node.

**140. RDD vs DataFrame performance?** DataFrame almost always for SQL workloads.

---

## Scenario and system design

**141. Design daily 5 TB Parquet aggregation.** Partition by `dt`, filter pushdown, shuffle partitions tuned, AQE on, write gold idempotent overwrite, orchestrate Airflow.

**142. Debug executor OOM on join.** Check broadcast size, skew key, increase memory, sort-merge both, AQE skew.

**143. Duplicate rows in streaming sink.** At-least-once without merge keys—add MERGE on `(id, batch_id)`.

**144. Job fine on 10 GB, fails on 1 TB.** Skew revealed at scale—profile keys.

**145. Reduce cloud cost.** Right-size executors, autoscaling off for predictable batches, compact files, avoid shuffle on wide selects.

**146. ML feature pipeline in Spark?** Feature engineering in SQL/DataFrame, write training set Parquet, MLlib or export to Python.

**147. GDPR delete in lake?** Delta DELETE / merge; not raw Parquet overwrite only.

**148. Cross-region read S3.** Slow—process in-region or replicate data.

**149. Exactly-once JDBC sink?** foreachBatch + transaction per batch or staging merge.

**150. Backfill historical partition.** Dynamic partition overwrite `dt` range; validate counts.

---

## Trick and rapid-fire

**151. Spark stores data in driver?** No—unless collect.

**152. show() is lazy?** No—action.

**153. More executors always faster?** Diminishing returns; shuffle bound.

**154. cache before write once?** Usually useless.

**155. repartition(1) for production mart?** Single task bottleneck—OK tiny reports only.

**156. UDF on partition column stops prune?** Can if optimizer can't push through UDF.

**157. SQL API slower than DataFrame?** Same engine.

**158. Streaming needs HDFS?** Checkpoint on durable FS (S3 with careful config).

**159. shuffle partition = HDFS block?** Unrelated concepts.

**160. Spark replaces warehouse?** Spark **processes**; warehouse **serves** governed SQL—often both.

---

## Deep-dive prompts (senior roles)

**161. Explain whole-stage codegen.** Fuse operators into generated JVM loop for cache-friendly CPU.

**162. Explain sort-merge join execution after Exchange.** Sort partitions, merge iterators per join key.

**163. How does AQE detect skew?** Compare partition sizes to median post-map.

**164. RocksDB state store?** Incremental state checkpoint for streaming aggregations.

**165. Tungsten binary row format?** Avoid Java object overhead per field.

**166. Shuffle service on YARN?** NodeManager auxiliary service holding shuffle blocks.

**167. Barrier mode?** All-or-nothing tasks for ML synchronisation niche.

**168. Resource profiles?** Different executor hardware classes K8s.

**169. Connect architecture?** Client thin; planning can run remotely (version-dependent).

**170. Photon relation to Spark?** Databricks native engine—vectorized execution under Spark SQL API.