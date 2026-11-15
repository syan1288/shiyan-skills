# 计数字段命名规范

## 核心规则

凡是表示「数量/计数」含义的字段别名，统一使用 `_num` 后缀。

## 禁止使用的后缀变体

| 禁止后缀 | 正确替换 | 示例 |
|---------|---------|------|
| `_count` | `_num` | `session_count` → `session_num` |
| `_cnt` | `_num` | `trace_cnt` → `trace_num` |
| `_Count` | `_num` | `error_Count` → `error_num` |

## 适用范围

- **SELECT 别名**：`AS session_count` → `AS session_num`
- **CTE 输出字段名**：CTE 中 `SELECT` 子句的字段别名
- **建表字段名**：`CREATE TABLE` 语句中定义的字段名

## 不适用范围

- **上游源表字段名**：`FROM` 子句中引用的表列名不修改，仅修改本文件中自行命名的别名或新建表字段名。
- **非计数含义的字段**：若 `_count` 后缀并非表示「数量/计数」（例如 `discount_count` 表示折扣类别），不应强制修改。

## 替换示例

### SELECT 别名替换

修改前：
```sql
SELECT
    user_id,
    COUNT(DISTINCT session_id)  AS session_count,
    SUM(trace_cnt)              AS trace_cnt
FROM dws_metrics
GROUP BY user_id
```

修改后：
```sql
SELECT
    user_id,
    COUNT(DISTINCT session_id)  AS session_num,
    SUM(trace_cnt)              AS trace_num
FROM dws_metrics
GROUP BY user_id
```

### CTE 输出字段替换

修改前：
```sql
dwd_session AS (
    SELECT
        dt,
        user_id,
        COUNT(DISTINCT session_id) AS session_count
    FROM example_data.session_events
    GROUP BY dt, user_id
)
```

修改后：
```sql
dwd_session AS (
    SELECT
        dt,
        user_id,
        COUNT(DISTINCT session_id) AS session_num
    FROM example_data.session_events
    GROUP BY dt, user_id
)
```

### 建表字段替换

修改前：
```sql
CREATE TABLE dw.user_metrics AS
SELECT
    user_id,
    session_count,
    trace_count
FROM source_table
```

修改后：
```sql
CREATE TABLE dw.user_metrics AS
SELECT
    user_id,
    session_count AS session_num,
    trace_count AS trace_num
FROM source_table
```

## 不应做的事

- 不要修改上游源表中已存在的字段名。
- 不要将 `_num` 再改为其他后缀（如 `_count`、`_cnt`），`_num` 是最终统一后缀。
- 不要对非计数含义的字段强行修改。
- 不要遗漏 CTE 输出字段和建表字段名的检查。
