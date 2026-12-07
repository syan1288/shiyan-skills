---
name: shiyan-sql-preference
description: "统一的 SQL 编写规范，适用于新建表或修改 SQL 代码时使用。规则一：新建表时在 CREATE TABLE 上方插入包含用途、粒度、更新时间、更新频率的标准注释块；规则二：每次修改 SQL 代码前在文件顶部插入 change record 注释（格式：--YYYY-MM-DD: 修改说明 author）；规则三：多 BLOCK SQL 文件使用分层注释（大 BLOCK 用 /* ─── BLOCK N 层名 ───*/ 格式，子 BLOCK 用 --- BLOCK NA: 说明 格式）；规则四：_count/_cnt 等计数字段统一改为 _num；规则五：写入分区表时采用先 DELETE 旧分区再 INSERT 的幂等模式；规则六：建表时优先将 grass_date/dt 等常用于时间过滤的日期列选为分区键。适用于 Presto SQL 和 Spark SQL。"
---

# Shiyan SQL Preference

## Description

本规范包含六条独立的 SQL 编写规则，适用于 Presto SQL 和 Spark SQL 文件：

1. **新建表头注释规则**：每次新建表时，在 `CREATE TABLE` 语句上方插入标准的元信息注释块（用途、粒度、更新时间、更新频率）。
2. **变更记录规则**：每次修改 SQL 代码前，在文件顶部插入 change record 注释（格式：`--YYYY-MM-DD: 修改说明 author`）。
3. **分层 BLOCK 注释规则**：包含多个 CTE 的 SQL 文件使用两级注释格式——大 BLOCK 用 `/* ─── BLOCK N 层级名称 ───*/` 标记顶层逻辑分组，子 BLOCK 用 `--- BLOCK NA: 子块名称（备注）` 标记各 CTE 或逻辑单元。
4. **字段命名统一规则**：凡是表示「数量/计数」含义的字段别名，统一使用 `_num` 后缀；禁止使用 `_count`、`_cnt` 等变体。
5. **分区写入幂等模式规则**：写入分区目标表时，统一采用「先 DELETE 旧分区再 INSERT」的幂等写法，确保任务可重跑。

6. **时间过滤列分区规则**：新建表时，优先评估 `grass_date`、`dt` 等经常用于时间过滤的日期列作为分区键；结合表粒度、查询模式、数据保留和存储引擎选择合适的日期列，避免盲目叠加多个分区键。
## When To Use

- 当需要新建表（SQL 中包含 `CREATE TABLE` 语句）时，使用规则一，在 `CREATE TABLE` 上方插入表头注释块。
- 当需要修改已有 SQL 代码逻辑时，使用规则二，先在文件顶部插入 change record 注释，再进行代码修改。
- 当编写包含 3 个及以上 CTE 的新 SQL 文件，或整理/重构已有 SQL 以提升可读性时，使用规则三，按分层 BLOCK 注释规范补充注释。
- 当编写或修改 SQL 时，若涉及计数字段命名，使用规则四，自动将 `_count`、`_cnt` 等后缀统一改为 `_num`。
- 当生成或修改向按天分区的目标表写入数据的 ETL 任务脚本时，使用规则五，确保脚本中包含先 DELETE 旧分区再 INSERT 的幂等写法。

- 当新建表时，使用规则六检查 `grass_date`、`dt` 或同类日期列是否经常用于时间过滤；若与表粒度、查询模式及引擎/表格式相符，优先将合适的日期列设为分区键；同一文件同时触发多条规则时，change record 插入文件顶部，表头注释块紧贴 `CREATE TABLE` 上方，BLOCK 注释按逻辑分组插入 CTE 之间，字段命名规则应用于所有 SELECT 别名、CTE 输出字段和建表字段名，分区写入规则应用于 INSERT 语句之前。

## Instructions

### 规则一：新建表头注释

1. 检测到 SQL 中包含 `CREATE TABLE` 语句时，在该建表语句上方插入标准的四行元信息注释块。
2. 注释格式（固定四行，使用 `--` 注释）：
   ```sql
   -- 用途: <描述该表的业务用途>
   -- 粒度: <描述数据粒度，例如：每行代表一个 SKU 每天的销售记录>
   -- 更新时间: <填写实际更新时间，格式 YYYY-MM-DD，或写 daily/weekly 等>
   -- 更新频率: <例如：每天、每周、每月>
   ```
3. 四个字段为必填项。若用户未提供具体内容，根据上下文推断填入；无法推断时使用 `<TODO>` 占位提示用户补充。
4. 注释块紧贴在 `CREATE TABLE` 语句上方，与建表语句之间无空行。
5. 若同一文件同时触发了规则二（修改已有逻辑），change record 按规则二插入到文件顶部，表头注释块紧贴 `CREATE TABLE` 上方。

### 规则二：变更记录

1. 在修改任何 SQL 代码逻辑之前，先执行 change record 注入步骤。
2. 确定日期，格式为 `YYYY-MM-DD`。日期取值以当前新加坡时区（Asia/Singapore，UTC+8）为准。若上下文中提供了 `timeContext`，以其 `Now` 指示的日期为准。
3. 确定修改说明。优先使用用户明确提供的说明文字；若用户未提供，则根据本次修改内容简洁概括（使用英文短语，例如 `add Event ID, is_eligible`）。
4. 确定 author（作者）。按以下优先级获取：
   - 优先使用用户明确提供的 author。
   - 若用户未提供，从当前 session context 或 editorContext 中推断（例如 task 路径 `Scheduled Tasks/example_user/...` 中的用户名 `example_user`）。
   - 若实在无法推断，可省略 author 或留空。
5. 构造注释行，格式为：
   ```sql
   --YYYY-MM-DD: 修改说明 author
   ```
   - 日期与说明之间为 `: `（冒号加一个空格）。
   - 说明与 author 之间为一个空格。
   - 说明内容用英文撰写，保持简洁；多条改动用英文逗号分隔（例如 `add Event ID, is_eligible`）。避免在说明中换行。
   - author 紧跟在说明之后，以一个空格分隔。
6. 插入位置规则：
   - 若文件顶部已存在一个或多个连续的 change record 注释行（以 `--YYYY-MM-DD:` 开头），将新的注释行插入到这一连续块的最上方，即第一行。
   - 若文件顶部有标题注释块（不符合日期格式的 `--` 注释），插入到标题注释块之后、代码之前。
   - 若文件顶部没有任何注释，插入为第一行。
7. 插入注释后，再进行实际的代码逻辑修改。
8. 识别已有 change record 块时注意：只识别紧贴文件顶部、以 `--` 开头且符合 `--YYYY-MM-DD:` 格式的连续注释行。判断顺序优先级：已有的同格式 change record 块 > 标题注释块之后 > 文件第一行。

### 规则三：分层 BLOCK 注释

SQL 文件中的逻辑分组使用两级注释格式：**大 BLOCK 注释** 和 **子 BLOCK 注释**。

#### 3.1 大 BLOCK 注释（层级标题）

用于标记一个顶层逻辑分组（如「数据源层」、「指标 层」等）。格式：

```sql
/* ────────────────────── BLOCK N 层级名称 ──────────────────────*/
```

规则：
- 使用 `/* */` 块注释，整体占一行。
- `BLOCK N` 与层级名称之间空一格；名称简洁，描述该组的业务含义。
- 破折号 `─`（Unicode U+2500）用于左右填充，使注释行视觉等宽，总长约 80～100 字符。
- 大 BLOCK 注释**前**空一行（与上方代码隔开），大 BLOCK 注释**后**空一行（与第一个子 BLOCK 之间留空行）。

#### 3.2 子 BLOCK 注释（CTE / 逻辑单元标题）

用于标记大 BLOCK 内每个具体 CTE 或逻辑单元。格式：

```sql
--- BLOCK NA: 子块名称（备注说明）
```

规则：
- 以 `---` 开头（三个连字符），后跟一个空格，再写 `BLOCK NA:`。
- `BLOCK NA:` 后接一个空格，然后是子块名称；括号内可写简短备注，也可省略。
- 子 BLOCK 注释紧贴在对应 CTE 或代码块的第一行上方，与代码之间**无空行**。
- 同一大 BLOCK 内相邻子 BLOCK 之间保留正常 CTE 分隔（逗号后换行），不需要额外空行。

#### 3.3 层级间距规则

```
<上方代码或空行>
                        ← 空一行
/* ─── BLOCK N 层级名称 ───*/
                        ← 空一行
--- BLOCK NA: 子块A名称（备注）
<子块A代码>
,
--- BLOCK NB: 子块B名称（备注）
<子块B代码>
,
```

#### 3.4 触发时机

- 编写包含 3 个及以上 CTE 的新 SQL 文件时，主动使用此规范。
- 整理或重构已有 SQL 文件时，若用户要求提升可读性，按此规范补充注释。
- 单个 CTE 或简单两层结构的 SQL 无需强制使用大 BLOCK 注释。

详细格式规范参见 [BLOCK 注释格式规范](references/block-comment-format.md)。

### 规则四：字段命名统一（_count / _cnt → _num）

1. 检测 SQL 中所有表示「数量/计数」含义的字段别名或字段名，将后缀统一改为 `_num`。
2. 禁止使用的后缀变体包括但不限于：`_count`、`_cnt`。
3. 替换示例：
   - `session_count` → `session_num`
   - `trace_cnt` → `trace_num`
   - `error_count` → `error_num`
4. 适用范围：
   - `SELECT` 子句中的字段别名（`AS session_count` → `AS session_num`）。
   - CTE 输出字段名。
   - `CREATE TABLE` 语句中的字段名。
5. 不改变上游源表中已存在的字段名（即 `FROM` 子句中引用的表列名不修改），只修改本文件中自行命名的别名或新建表字段名。
6. 触发时机：编写或修改 SQL 时，若涉及计数字段命名，自动应用此规范。

详细命名规范参见 [计数字段命名规范](references/count-field-naming.md)。

### 规则五：分区写入幂等模式

1. 当检测到 SQL 脚本中包含向按天分区表写入数据的 `INSERT INTO` 语句时，检查该 INSERT 之前是否有对应的 `DELETE` 语句。
2. 若无 DELETE 前置步骤，提示用户补充；若有，确认 DELETE 与 INSERT 的分区过滤条件一致。
3. 标准写法：
   ```sql
   -- 先删旧分区，保证重跑幂等
   DELETE FROM <table>
   WHERE partition_date = DATE '${RUN_DATE}' - INTERVAL '1' DAY;

   -- 再插入当天数据
   INSERT INTO <table>
   ...
   ```
4. DELETE 语句必须放在 INSERT 语句之前，两者之间可加注释说明。
5. DELETE 的分区过滤条件（`WHERE partition_date = ...`）必须与 INSERT 写入的 `partition_date` 表达式**完全一致**，避免删错分区或漏删分区。
6. 适用场景：所有按天分区的 ETL 任务，包括 Presto SQL 和 Spark SQL。
7. 触发时机：每次生成或修改向分区表写入数据的任务脚本时，自动检查是否有 DELETE 前置步骤；若无则提示补充。

详细规范参见 [分区写入幂等模式规范](references/partition-write-idempotency.md)。另：新建表时，检查 grass_date、dt 等日期列是否经常用于时间过滤；若与表粒度、查询模式和目标存储引擎相符，优先将合适的日期列设为分区键，以减少无关数据扫描；避免盲目增加多个日期分区，也不要擅自修改已有表的分区定义。

## Constraints

- 仅适用于 SQL 文件，包括 Presto SQL（`prestosql`、`presto`）与 Spark SQL（`sparksql`）。
- 变更记录注释格式必须严格为 `--YYYY-MM-DD: 修改说明 author`，不得使用 `/* */` 块注释或其他变体。
- 日期必须为四位年-两位月-两位日，例如 `2026-09-04`。
- 最新 change record 必须位于所有已有 change record 的最上方。
- 修改说明使用英文，保持简洁，避免换行。
- author 由用户提供或从上下文推断；实在无法推断时可省略。
- 不要删除或修改已有的 change record 行，只插入新行。
- 表头注释四字段为必填项，缺失时使用 `<TODO>` 占位。
- 表头注释块紧贴 `CREATE TABLE` 上方，与建表语句之间无空行。
- 大 BLOCK 注释中的破折号使用 Unicode `─`（U+2500），不使用普通连字符 `-`。
- 子 BLOCK 注释使用三个连字符 `---` 开头，不使用 `/* */`。
- 计数字段命名统一使用 `_num` 后缀，禁止使用 `_count`、`_cnt` 等变体。
- 仅修改本文件中自行命名的别名或新建表字段名，不改变上游源表的字段名。
- 写入按天分区表时，必须先执行 DELETE 旧分区语句，再执行 INSERT。
- DELETE 的分区过滤条件必须与 INSERT 写入的 partition_date 表达式完全一致。
- 标准写法：`DELETE FROM <table> WHERE partition_date = DATE '${RUN_DATE}' - INTERVAL '1' DAY;`，然后 INSERT。
- 新建表时，应优先考虑将常用于时间过滤的 `grass_date`、`dt` 或类似日期列作为分区键；根据表粒度、查询模式、数据保留及存储引擎/表格式限制选择合适列，避免盲目叠加分区键；不要擅自改变已有表分区定义。六条规则独立触发，互不干扰。

## Examples

### 示例一：新建表

```sql
-- 用途: 记录每个 SKU 在各仓库的每日库存快照
-- 粒度: SKU + 仓库 + 日期
-- 更新时间: 每天 06:00
-- 更新频率: 每天
CREATE TABLE dw.inventory_snapshot AS
SELECT
    sku_id,
    warehouse_id,
    snapshot_date,
    quantity
FROM ods.inventory_source
```

### 示例二：首次为文件添加 change record

修改前：
```sql
SELECT
    session_id,
    user_id
FROM example_data.activity_events
```

修改后（假设今天为 2026-09-04，修改说明为 `add Event ID, is_eligible`，author 为 `example_user`）：
```sql
--2026-09-04: add Event ID, is_eligible example_user
SELECT
    session_id,
    user_id,
    event_id,
    is_eligible
FROM example_data.activity_events
```

### 示例三：追加 change record

修改前：
```sql
--2026-09-01: initial version example_user
SELECT
    session_id,
    user_id
FROM example_data.activity_events
```

修改后：
```sql
--2026-09-04: add Event ID, is_eligible example_user
--2026-09-01: initial version example_user
SELECT
    session_id,
    user_id,
    event_id,
    is_eligible
FROM example_data.activity_events
```

### 示例四：同时触发两条规则（新建表 + 修改已有代码）

```sql
--2026-09-12: add inventory snapshot table example_user

-- 用途: 记录每个 SKU 在各仓库的每日库存快照
-- 粒度: SKU + 仓库 + 日期
-- 更新时间: 每天 06:00
-- 更新频率: 每天
CREATE TABLE dw.inventory_snapshot AS
SELECT
    sku_id,
    warehouse_id,
    snapshot_date,
    quantity
FROM ods.inventory_source
```

### 示例五：分层 BLOCK 注释示例

```sql
/* ────────────────────── BLOCK 1 数据源层 ──────────────────────*/

--- BLOCK 1A: 时间参数（freeze = BIZ_TIME 上一个完整月）
time_params AS (
    SELECT ...
),

--- BLOCK 1B: 工作日配置
workday_config AS (
    SELECT year, month, workday_num
    FROM example_data.workday_config
),

--- BLOCK 1C: queue → business_type 映射
queue_biz_map AS (
    SELECT queue, business_type
    FROM (VALUES ...)
),

/* ────────────────────── BLOCK 2 进线量层 ──────────────────────*/

--- BLOCK 2A: Chat/Email/Webform 进线量（日粒度 → 月聚合）
online_incoming_vol AS (
    SELECT ...
),

--- BLOCK 2B: Call 进线量
call_incoming_vol AS (
    SELECT ...
)
```

### 示例六：字段命名统一示例

修改前：
```sql
SELECT
    user_id,
    COUNT(DISTINCT session_id)  AS session_count,
    SUM(trace_cnt)              AS trace_cnt,
    SUM(error_count)            AS error_count
FROM dws_metrics
GROUP BY user_id
```

修改后：
```sql
SELECT
    user_id,
    COUNT(DISTINCT session_id)  AS session_num,
    SUM(trace_cnt)              AS trace_num,
    SUM(error_count)            AS error_num
FROM dws_metrics
GROUP BY user_id
```

### 示例七：分区写入幂等模式示例

修改前（缺少 DELETE 前置步骤）：
```sql
INSERT INTO example_data.daily_activity_summary

WITH entity_info AS (
    SELECT ...
)
SELECT ...
,DATE '${RUN_DATE}' - INTERVAL '1' DAY AS partition_date
FROM ...
WHERE a.partition_date = DATE '${RUN_DATE}' - INTERVAL '1' DAY;
```

修改后（补充 DELETE 前置步骤）：
```sql
-- 先删旧分区，保证重跑幂等
DELETE FROM example_data.daily_activity_summary
WHERE partition_date = DATE '${RUN_DATE}' - INTERVAL '1' DAY;

-- 再插入当天数据
INSERT INTO example_data.daily_activity_summary

WITH entity_info AS (
    SELECT ...
)
SELECT ...
,DATE '${RUN_DATE}' - INTERVAL '1' DAY AS partition_date
FROM ...
WHERE a.partition_date = DATE '${RUN_DATE}' - INTERVAL '1' DAY;
```

## References

- [Change Record 格式规范](references/change-record-format.md)
- [新建表头注释规范](references/create-table-header.md)
- [BLOCK 注释格式规范](references/block-comment-format.md)
- [计数字段命名规范](references/count-field-naming.md)
- [分区写入幂等模式规范](references/partition-write-idempotency.md)
- [时间过滤列分区键规范](references/time-filter-partition-key.md)
