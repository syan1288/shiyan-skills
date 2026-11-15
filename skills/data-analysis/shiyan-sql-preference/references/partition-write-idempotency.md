# 分区写入幂等模式规范

## 核心规则

写入按天分区的目标表时，统一采用「先 DELETE 旧分区再 INSERT」的幂等写法，确保任务可重跑。

## 标准写法

```sql
-- 先删旧分区，保证重跑幂等
DELETE FROM <table>
WHERE partition_date = DATE '${RUN_DATE}' - INTERVAL '1' DAY;

-- 再插入当天数据
INSERT INTO <table>
...
```

## 关键要点

### DELETE 必须在 INSERT 之前

- DELETE 语句放在 INSERT 语句之前，两者之间可加注释说明。
- 先删后插的顺序保证了任务重跑时不会产生重复数据。

### 分区过滤条件必须一致

- DELETE 的分区过滤条件（`WHERE partition_date = ...`）必须与 INSERT 写入的 `partition_date` 表达式**完全一致**。
- 如果 DELETE 删的是 `DATE '${RUN_DATE}' - INTERVAL '1' DAY`，INSERT 写入的 `partition_date` 也必须是 `DATE '${RUN_DATE}' - INTERVAL '1' DAY`。
- 避免删错分区或漏删分区。

### 适用场景

- 所有按天分区的 ETL 任务，包括 Presto SQL 和 Spark SQL。
- 无论是新建任务还是修改已有任务，均需遵守此规范。

## 触发时机

- 每次生成或修改向分区表写入数据的任务脚本时，自动检查是否有 DELETE 前置步骤。
- 若无 DELETE 前置步骤，提示用户补充。
- 若有 DELETE 前置步骤，确认 DELETE 与 INSERT 的分区过滤条件一致。

## 检查清单

1. INSERT 语句之前是否存在对应的 DELETE 语句？
2. DELETE 的 `WHERE` 条件是否与 INSERT 的 `partition_date` 表达式完全一致？
3. DELETE 和 INSERT 操作的是同一张目标表？
4. 分区列名称是否正确（通常为 `partition_date`）？

## 完整示例

```sql
-- 先删旧分区，保证重跑幂等
DELETE FROM example_data.daily_activity_summary
WHERE partition_date = DATE '${RUN_DATE}' - INTERVAL '1' DAY;

-- 再插入当天数据
INSERT INTO example_data.daily_activity_summary

WITH entity_info AS (
    SELECT
        entity_id
        ,max_by(name, partition_date)         AS entity_name
        ,max_by(email, partition_date)        AS entity_label
    FROM example_data.entity_directory
    GROUP BY 1
)

SELECT
    a.event_id
    ,a.category_id
    ...
    ,DATE '${RUN_DATE}' - INTERVAL '1' DAY AS partition_date
FROM example_data.activity_events AS a
WHERE a.partition_date = DATE '${RUN_DATE}' - INTERVAL '1' DAY;
```

## 不应做的事

- 不要在缺少 DELETE 前置步骤的情况下直接 INSERT 分区数据。
- 不要让 DELETE 和 INSERT 的分区过滤条件不一致。
- 不要对非分区表使用此模式（非分区表无分区可删）。
- 不要在 DELETE 语句中使用与 INSERT 不同的目标表名。
