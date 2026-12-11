---
name: shiyan-sql-preference
description: "适用于 Presto SQL 和 Spark SQL 编写、修改与审查的八条个人规范：建表头注释、change record、分层 BLOCK 注释、计数字段 _num 命名、已有表更新与分区写入幂等模式、grass_date/dt 分区键、点查提前过滤，以及普通任务与 API SQL 参数写法。区分初始化、日常刷新与一次性重建，按指定范围初始化，不默认回灌一年；T-1 依业务确定。带 Studio 参数的普通任务 SQL、API SQL 或点查 CTE，先识别任务类型，区分普通替换与 API 类型化参数，并核对源列类型。"
---

# Shiyan SQL Preference

## Description

本规范包含八条独立的 SQL 编写规则，适用于 Presto SQL 和 Spark SQL 文件；带 Studio 参数时，还需区分普通任务 SQL 与 API SQL。

1. **新建表头注释规则**：每次新建表时，在 `CREATE TABLE` 语句上方插入标准的元信息注释块（用途、粒度、更新时间、更新频率）。
2. **变更记录规则**：每次修改 SQL 代码前，在文件顶部插入 change record 注释（格式：`--YYYY-MM-DD: 修改说明 author`）。
3. **分层 BLOCK 注释规则**：包含多个 CTE 的 SQL 文件使用两级注释格式——大 BLOCK 用 `/* ─── BLOCK N 层级名称 ───*/` 标记顶层逻辑分组，子 BLOCK 用 `--- BLOCK NA: 子块名称（备注）` 标记各 CTE 或逻辑单元。
4. **字段命名统一规则**：凡是表示「数量/计数」含义的字段别名，统一使用 `_num` 后缀；禁止使用 `_count`、`_cnt` 等变体。
5. **已有表更新与分区写入幂等模式规则**：首次初始化按用户明确指定的范围建表并加载，不默认回灌一年；目标不存在时直接创建并确认分区定义。日常只刷新配置范围，按引擎保证可重跑，不删除重建。已有表仅在用户明确要求一次性重建并核对目标、依赖、可用性和保留范围后才考虑 DROP TABLE + CREATE TABLE。T-1 仅在符合任务时区、分区语义和源数据到齐情况时使用，迟到或历史修正需评估滚动窗口或回补。

6. **时间过滤列分区规则**：新建表时，优先评估 `grass_date`、`dt` 等经常用于时间过滤的日期列作为分区键；结合表粒度、查询模式、数据保留和存储引擎选择合适的日期列，避免盲目叠加多个分区键。
7. **点查/生产切换与提前过滤规则**：case 验证查询在顶部集中配置 `query_mode` 和 case 参数，在相关大表源头的 `<source>_filtered` CTE 提前过滤；点查缺少有效 key 时返回空结果或阻止查询，生产模式跳过 case 专属条件。

8. **普通任务与 API SQL 参数写法**：先识别任务类型，再按对应语法处理字符串等值、IN 列表/数组、日期和标识符；不混用普通任务替换语法与 API 类型化参数。参数类型、宏名和展开行为以实际定义为准。

## When To Use

- 当需要新建表（SQL 中包含 `CREATE TABLE` 语句）时，使用规则一，在 `CREATE TABLE` 上方插入表头注释块。
- 当需要修改已有 SQL 代码逻辑时，使用规则二，先在文件顶部插入 change record 注释，再进行代码修改。
- 当编写包含 3 个及以上 CTE 的新 SQL 文件，或整理/重构已有 SQL 以提升可读性时，使用规则三，按分层 BLOCK 注释规范补充注释。
- 当编写或修改 SQL 时，若涉及计数字段命名，使用规则四，自动将 `_count`、`_cnt` 等后缀统一改为 `_num`。
- 当生成、修改或审查首次初始化、已有表日常刷新或一次性重建脚本时，使用规则五。先确认目标表是否存在、操作意图、引擎、分区定义和范围：初始化范围由用户明确指定，不能默认回灌一年；日常刷新按配置范围可重跑；只有用户明确要求并完成影响核对后才考虑一次性删除重建。业务要求 T-1 时，还要核对任务时区、分区含义、数据到齐时间及迟到/历史修正的处理方式。

- 当新建表时，使用规则六检查 `grass_date`、`dt` 或同类日期列是否经常用于时间过滤；若与表粒度、查询模式及引擎/表格式相符，优先将合适的日期列设为分区键；同一文件同时触发多条规则时，change record 插入文件顶部，表头注释块紧贴 `CREATE TABLE` 上方，BLOCK 注释按逻辑分组插入 CTE 之间，字段命名规则应用于所有 SELECT 别名、CTE 输出字段和建表字段名，已有表更新与分区写入规则用于选择写入方式并限定目标范围。

- 当用户给出 `order_sn`、`shop_id`、`compensation_id` 等 case 验证数据，或要求在点查与生产之间切换时，使用规则七；先阅读 [点查/生产切换与提前过滤规范](references/point-lookup-filter-cte.md)，按真实 schema 和任务引擎适配。参数位于 SQL 顶部、重型读取之前，下游使用已过滤 CTE。

- 当编写、审查或修改带 Studio 参数的普通任务 SQL、API SQL，或在点查 CTE 中使用这些参数时，使用规则八；先阅读 [普通任务与 API SQL 参数写法](references/task-api-sql-parameters.md)，识别任务类型，再核对参数类型、引号、IN 括号与展开行为。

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

### 规则五：已有表更新与分区写入幂等模式

1. **区分操作阶段**：先确认目标表是否存在，以及本次是首次初始化、日常刷新还是用户明确要求的一次性重建，不能把初始化加载范围混入日常任务。
   - **首次初始化**：目标表不存在时直接 CREATE TABLE，无需 DROP；遵循规则一的建表头注释。按用户明确指定的范围建表并加载，范围可以是全部历史、某段时间或其他需求，绝不默认回灌一年；范围未明确时先确认，不自行选择历史窗口。采用 CTAS 或先建表再写入时，明确声明目标分区定义并核对实际建成的表元数据，不能假定 CTAS 自动继承源表分区。
   - **已有表一次性重建**：仅在用户明确要求时才考虑 DROP TABLE + CREATE TABLE；先核对目标表、下游依赖、可用性影响和需要保留的数据范围，再准备一次性操作。不得把该步骤放入日常刷新。
   - **初始化后的日常刷新**：仅刷新配置的目标范围，保证可重跑；与一次性初始化/重建分开。按日分区且业务要求 T-1 时，Presto 仅在连接器/表格式支持时对同一 T-1 分区 DELETE + INSERT，Spark 用明确限定该分区的 INSERT OVERWRITE TABLE。
   - **日期与迟到数据**：T-1 不是固定规则。依据任务时区、分区字段含义及源数据到齐时间确定目标日期或范围；迟到、历史修正数据要评估滚动窗口或回补，不能默认只刷新 T-1。滚动窗口/回补也必须显式限定范围并可重跑。
2. 先确认目标是 Presto 还是 Spark SQL，以及连接器、表格式、真实 schema、分区定义和本次刷新范围；不把一种引擎的写入方式强制用于另一种引擎。
3. **Presto**：仅在连接器/表格式支持所需范围的 DELETE 时，对本次目标分区或数据范围先 DELETE 再 INSERT。两步必须操作同一目标表和完全一致的目标范围；非分区业务范围也要逐项对齐条件，不能删除范围大于或小于本次重建范围。缺少支持或无法确认时，停止套用此模式，明确能力缺口，再选择经过确认的兼容方案；日常刷新不退回删除重建表。
4. **Presto 边界**：DELETE 与 INSERT 两步不能默认视为原子事务；中间可能出现空数据窗口，INSERT 失败可能保留已删除状态。写入前确认实际事务能力、同表/同范围并发协调、失败后的数据恢复及重跑策略；可重跑不等于自动具备并发安全或原子性。
5. **Spark SQL**：使用 `INSERT OVERWRITE TABLE`。只刷新部分分区时，明确指定目标分区，或使用经过确认的动态分区配置；核对实际表类型/表格式支持及配置生效范围。只对 SELECT 加 WHERE 不能代替确认覆盖范围，防止意外覆盖其他分区或整表。只有预期全量替换时才覆盖整表。
6. **Spark 边界**：动态覆盖的行为依赖表类型、表格式和配置；确认实际会覆盖哪些分区、空输入时的行为、并发与失败恢复策略，不假定任何配置对所有表都有效。源数据为空但需清空目标分区时，不能默认动态覆盖会删除未产出行的分区。

标准示例、覆盖范围检查与恢复边界见 [已有表更新与分区写入幂等模式规范](references/partition-write-idempotency.md)。

### 规则六：时间过滤列分区键偏好（个人补充）

grass_date、dt 等经常用于时间过滤的列，建表时优先考虑作为分区键以提升查询效率；结合表粒度、数据量和引擎能力评估，避免过多小分区。

- 结合常见查询范围、数据保留周期、预计分区数和单分区数据量选择分区粒度，不仅凭列名选择分区键。
- 目标引擎、连接器及表格式须支持拟采用的分区方式；对已有表仍以实际结构为准，不擅自改变分区定义。

详细规范参见 [时间过滤列分区键规范](references/time-filter-partition-key.md)。

### 规则七：点查/生产切换与提前过滤

1. 用户提供 case 查询验证时，在 SQL 顶部、重型读取之前集中配置 `query_mode`（`point` / `production`）和 case 参数，方便显式切换。
2. 在相关大表源头建立语义清楚的 `<source>_filtered` CTE，把当前源表可用的 case key 条件放进源表 `WHERE`。后续 JOIN、聚合、窗口和最终 SELECT 都读取已过滤 CTE，不能只在最终结果过滤。
3. 点查至少需要一个可过滤当前源表的有效 key；缺少有效 key 时返回空结果或阻止查询，不能退化为全表扫描。生产模式自动跳过 case 专属条件，保留正常业务条件和必要日期/分区条件；示例 case 不可限制生产结果。
4. 只对当前源表实际存在的列过滤；key 分布在多张表时分别提前过滤。共同限定一个 case 的非空字段用 `AND`，只有互相替代的入口才用 `OR`。参数类型与源字段一致。
5. 过滤 CTE 只选择下游需要的字段；不要对过滤列套函数或做无必要类型转换。输入规范化与必要类型适配在参数侧完成。
6. 模式布尔分支需确认在点查下能被引擎常量折叠并下推过滤；经授权检查的 `EXPLAIN` 若仍显示大范围扫描，改用该引擎支持的参数绑定或显式模式切换，并再次检查计划。不要假设 CTE 一定物化或内联，Presto/Spark 参数语法按任务引擎适配。

完整参数模板、无 key 防护及多源处理见 [点查/生产切换与提前过滤规范](references/point-lookup-filter-cte.md)。

### 规则八：普通任务与 API SQL 参数写法

1. 编写、审查或修改带 Studio 参数的普通任务 SQL、API SQL，或在点查 CTE 中使用参数时，必须先识别任务类型，不能混用普通任务替换语法与 API 类型化参数。类型不明时先确认实际任务/API 定义。
2. 字符串等值：普通任务用 `WHERE grass_region = '${grass_region}'`，面板输入裸值 `PH`；API 用 `WHERE grass_region = ${grass_region}`，VARCHAR 入参提供裸值 `PH`，由 API 参数类型处理字符串引号。
3. IN：普通任务数字列表用 `IN (${compensation_id})`，面板输入 `123456, 789012`；普通任务字符串列表优先直接硬编码为 `IN ('PH', 'TH', 'VN')`。API 数字数组用 `IN ${compensation_id}`，参数为 `Array<Integer>`；字符串数组用 `IN ${grass_region}`，参数为 `Array<VARCHAR>`。API 数组参数外不加括号或引号，由平台展开。
4. 日期：普通任务用 `WHERE grass_date = DATE '${bizTimeFormatter(BIZ_TIME, 'yyyy-MM-dd', '-1d')}'`；API 用 `WHERE grass_date = date(${grass_date})`，按实际 API 日期类型提供参数。宏中的 -1d 仅为写法示例，是否采用 T-1 仍遵循规则五。
5. 表名拼接：普通任务只在平台支持的标识符位置使用 `marketplace.example_table__${grass_region}_df`，不给标识符加引号，且替换值必须受控并经过允许值校验。API 普通参数不得传表名/字段名，优先使用固定标识符；仅当平台明确支持 RAW SQL 标识符参数时才使用 `#{...}`，并先做允许值校验。
6. 参数具体类型、宏名及展开行为以实际 Studio 任务/API 定义为准。类型与源列不匹配时先调整参数类型，不靠对源过滤列套无必要的类型转换补救。点查 CTE 同样遵循本规则，并保留规则七的无有效 key 防护与提前过滤要求。

完整对比表、四类详细示例及边界见 [普通任务与 API SQL 参数写法](references/task-api-sql-parameters.md)。

本技能是个人 SQL 编写偏好，不额外授权修改、执行或发布 SQL。分区写入规则的引擎支持、事务及失败恢复边界见 [README.md](README.md) 的“边界”。

## Constraints

- 适用于 SQL 文件，包括 Presto SQL（`prestosql`、`presto`）与 Spark SQL（`sparksql`）；带 Studio 参数的普通任务 SQL、API SQL 和点查 CTE 须同时遵循规则八。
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
- 首次初始化按用户明确指定的范围建表并加载，不默认回灌一年。目标不存在时直接创建，无需 DROP；确认 CTAS/建表写入实际创建目标分区定义，不能仅因输出包含日期列就认定已分区。
- 日常刷新不使用 DROP TABLE + CREATE TABLE；只有用户明确要求一次性重建已有表，并先核对目标、下游依赖、可用性影响和需保留范围后才考虑删除重建。
- 初始化完成后只刷新配置目标范围，写入需可重跑；T-1 不是固定规则，须依据任务时区、分区含义和源数据到齐时间确定，迟到/历史修正要评估滚动窗口或回补，不能默认只刷新 T-1。
- Presto 仅在连接器/表格式支持所需 DELETE 时先删后插，两步目标表与目标分区/数据范围必须一致；写入前确认事务能力、并发协调、失败恢复及非原子性，不能把可重跑当作原子事务保证。
- Spark SQL 使用 INSERT OVERWRITE TABLE；部分刷新须显式指定目标分区或使用经过确认且对目标表生效的动态分区配置。只有预期全量替换时才覆盖整表；SELECT 的 WHERE 不等于已限制覆盖范围。
- 引擎或表格式不支持所需写入方式、覆盖范围不明时，先确认兼容方案，不执行猜测的写入。动态覆盖须确认空输入行为、并发与失败恢复边界。
- 新建表时，应优先考虑将常用于时间过滤的 `grass_date`、`dt` 或类似日期列作为分区键；根据表粒度、查询模式、数据保留及存储引擎/表格式限制选择合适列，避免盲目叠加分区键；不要擅自改变已有表分区定义。八条规则独立触发，互不干扰。
- 点查模式必须有可过滤当前源表的有效 key；无有效 key、无可用列或模式非法时返回空结果或阻止查询，不能退化为全表扫描。参数值、类型与源表 schema 相符。
- case 条件在各源表的 `<source>_filtered` CTE 提前应用；下游 JOIN、聚合、窗口和最终 SELECT 不得绕过过滤 CTE 重读对应大表。生产模式跳过 case 条件，保留正常业务条件和必要日期/分区条件。
- 共同限定 case 的字段使用 `AND`；替代入口才用 `OR`。只选必要字段，不对过滤列套函数或做无必要转换。
- 带模式布尔分支的模板不保证谓词下推；实际使用前按授权范围确认常量折叠、过滤下推和日期/分区裁剪。若计划仍显示大范围扫描，使用引擎支持的参数绑定或显式模式切换并重新检查，不假设 CTE 物化或内联。

- 带 Studio 参数时先确认任务类型及实际定义；遵循 [普通任务与 API SQL 参数写法](references/task-api-sql-parameters.md)，不混用普通任务替换与 API 类型化参数，不给 API 数组额外包括号或引号，类型不匹配先调整参数类型。
- 标识符不作为 API 普通绑定值传入；仅在明确支持 RAW SQL 标识符参数时使用 `#{...}`。所有动态标识符值均须受控并先做允许值校验，不能接受任意输入。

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

### 示例七：已有表更新与分区写入幂等模式

以下假设目标表已存在，`partition_date` 为 DATE，目标列为 `entity_id`、`metric_num`、`partition_date`；日期仅为示例。日常刷新不删除重建表。只有任务按已确认时区于 2026-12-10 运行、该分区表示业务日期、T-1 数据已到齐且业务要求刷新 T-1 时，示例日期 2026-12-09 才对应本次目标；其他场景须改为实际配置范围。

首次初始化与这些日常刷新示例分开：例如用户明确要求加载 2026-12-01（含）至 2026-12-10（不含），只加载该范围；若用户要求全部历史则按全部历史加载，不能替换成默认一年。目标不存在直接创建，无需 DROP；不论 CTAS 还是先建表后加载，都要明确并核对目标分区定义。一次性重建已有表需用户明确要求，并先核对目标表、下游依赖、可用性影响及保留范围。迟到或历史修正可采用确认后的滚动窗口或回补，对相应范围同样保证可重跑。

Presto：仅在连接器/表格式支持所需 DELETE，且并发与失败恢复策略已确认时使用。两步目标表相同，删除与插入均限定同一日期；它们不能默认视为原子事务。

```sql
DELETE FROM example_data.daily_activity_summary
WHERE partition_date = DATE '2026-12-09';

INSERT INTO example_data.daily_activity_summary
    (entity_id, metric_num, partition_date)
SELECT entity_id, metric_num, DATE '2026-12-09'
FROM example_data.daily_activity_source
WHERE partition_date = DATE '2026-12-09';
```

Spark SQL：假设目标表按 DATE 类型的 `partition_date` 分区，显式覆盖一个静态分区，不在 SELECT 中重复输出静态分区列；按实际 schema 与引擎支持适配分区字面量。

```sql
INSERT OVERWRITE TABLE example_data.daily_activity_summary
PARTITION (partition_date = DATE '2026-12-09')
SELECT entity_id, metric_num
FROM example_data.daily_activity_source
WHERE partition_date = DATE '2026-12-09';
```

动态分区和整表覆盖的边界见 [已有表更新与分区写入幂等模式规范](references/partition-write-idempotency.md)。

### 示例八：点查/生产切换与提前过滤

用户给出 `order_sn='CASE_ORDER_SN'` 时，把 `query_mode='point'` 和 case 参数放在顶部 `query_params` 中，随后建立 `orders_filtered`。该 CTE 在源表 `WHERE` 中保留 `grass_date` 范围，要求点查至少有一个有效 key，并对非空 key 用 `AND` 组合直接等值条件；下游从 `orders_filtered` 读取。切到 `production` 后 case 条件自动跳过；交付生产配置时清空示例 case，并核对执行计划。

完整可读 SQL 模板见 [点查/生产切换与提前过滤规范的模板](references/point-lookup-filter-cte.md#可读模板)。模板的 `shop_id`、`compensation_id` 为类型匹配的 NULL；必须根据真实 schema 删除不适用字段并调整类型，不能将模板的表名、字段类型或日期范围当作业务事实。

### 示例九：先识别普通任务与 API SQL

同样按 `grass_region` 等值过滤时，普通任务的 `${grass_region}` 外写 SQL 单引号，面板输入裸值 `PH`；API VARCHAR 入参使用无外围引号的 `${grass_region}`，由参数类型处理。数字列表、字符串数组、日期及表名拼接的完整写法见 [普通任务与 API SQL 参数写法](references/task-api-sql-parameters.md)。点查 `query_params` CTE 中使用这些参数也先按任务类型选择语法，再连接规则七的过滤流程。

## References

- [Change Record 格式规范](references/change-record-format.md)
- [新建表头注释规范](references/create-table-header.md)
- [BLOCK 注释格式规范](references/block-comment-format.md)
- [计数字段命名规范](references/count-field-naming.md)
- [已有表更新与分区写入幂等模式规范](references/partition-write-idempotency.md)
- [时间过滤列分区键规范](references/time-filter-partition-key.md)
- [点查/生产切换与提前过滤规范](references/point-lookup-filter-cte.md)
- [普通任务与 API SQL 参数写法](references/task-api-sql-parameters.md)
