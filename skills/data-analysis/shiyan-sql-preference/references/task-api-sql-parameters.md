# 普通任务与 API SQL 参数写法

## 适用范围与识别顺序

编写、审查或修改带 Studio 参数的普通任务 SQL、API SQL，或在点查 CTE 中使用这些参数时应用本规范。先根据实际 Studio 任务/API 定义识别类型，再选择语法；不能把普通任务替换语法与 API 类型化参数混用。无法识别时先确认定义，不凭同名占位符猜测。

以下是用户要求的参数写法约定，示例均为合成内容。具体参数类型、宏名、支持位置及展开行为以实际 Studio 任务/API 定义为准。若参数类型与源列不匹配，先调整参数类型；不要为适配参数而在源过滤列上套无必要的类型转换。API 类型化参数对引号和数组的处理不能推广为所有引擎、接口均使用相同机制。

## 紧凑对比表

| 场景 | 普通任务 SQL | API SQL |
| --- | --- | --- |
| 字符串等值 | `grass_region = '${grass_region}'`；面板输入裸值 `PH` | `grass_region = ${grass_region}`；`VARCHAR` 裸值 `PH`，由类型处理引号 |
| 数字 IN | `compensation_id IN (${compensation_id})`；面板输入 `123456, 789012` | `compensation_id IN ${compensation_id}`；`Array<Integer>`，不加括号 |
| 字符串 IN | 优先硬编码 `grass_region IN ('PH', 'TH', 'VN')` | `grass_region IN ${grass_region}`；`Array<VARCHAR>`，不加括号或引号 |
| 日期 | `grass_date = DATE '${bizTimeFormatter(BIZ_TIME, 'yyyy-MM-dd', '-1d')}'` | `grass_date = date(${grass_date})`；按实际 API 日期类型传参 |
| 表名/字段名 | 平台支持的位置用 `marketplace.example_table__${grass_region}_df`；标识符不加引号，替换值先校验 | 固定标识符；普通参数不能绑定标识符。仅明确支持 RAW SQL 标识符参数时使用 `#{...}` 并先校验允许值 |

## 1. 字符串等值

普通任务 SQL：SQL 单引号包围替换占位符，参数面板输入不带引号的 `PH`，不要在面板再包一层 SQL 引号。

```sql
SELECT grass_region
FROM example_data.region_metrics
WHERE grass_region = '${grass_region}';
```

API SQL：将 `grass_region` 定义为 `VARCHAR`，提供裸值 `PH`。SQL 中不额外包 SQL 单引号，由 API 参数类型处理字符串引号。

```sql
SELECT grass_region
FROM example_data.region_metrics
WHERE grass_region = ${grass_region};
```

两种写法不可互换。普通替换不是通用安全绑定机制；值中若含特殊字符，按实际平台支持的转义/输入校验处理，不能任意拼接不可信输入。

## 2. IN 列表与数组

### 普通任务：数字列表

面板输入逗号分隔数字，例如 `123456, 789012`。SQL 保留 IN 后的括号，不给整个数字列表加字符串引号；核对每个元素均为与源列匹配的合法数字。

```sql
SELECT compensation_id
FROM example_data.compensations
WHERE compensation_id IN (${compensation_id});
```

### 普通任务：字符串列表

优先直接硬编码字符串列表，逐个值带 SQL 单引号，不将 `PH, TH, VN` 当成一个可自动变成字符串列表的普通参数。

```sql
SELECT grass_region
FROM example_data.region_metrics
WHERE grass_region IN ('PH', 'TH', 'VN');
```

### API：数字数组

将 `compensation_id` 定义为 `Array<Integer>`，以实际 API 定义支持的数组格式提供数值，例如概念值 `[123456, 789012]`。SQL 中写 `IN ${compensation_id}`，不添加外围括号，由平台展开；若源列不是该整数类型，先将参数类型调整为实际支持且匹配源列的数组类型。

```sql
SELECT compensation_id
FROM example_data.compensations
WHERE compensation_id IN ${compensation_id};
```

### API：字符串数组

将 `grass_region` 定义为 `Array<VARCHAR>`，以实际 API 支持的数组格式提供字符串，例如概念值 `["PH", "TH", "VN"]`。SQL 不给参数加括号或 SQL 引号，由平台展开。这里的数组输入表示法不是要求在 SQL 中直接嵌入 JSON。

```sql
SELECT grass_region
FROM example_data.region_metrics
WHERE grass_region IN ${grass_region};
```

空列表、NULL 和无效元素的行为依实际任务/API 定义确认。点查参数为空时仍遵循第七条规则，返回空结果或阻止查询，不得取消过滤并退化为大范围扫描。

## 3. 日期

普通任务 SQL 使用平台支持的时间宏：

```sql
SELECT grass_date
FROM example_data.daily_metrics
WHERE grass_date = DATE '${bizTimeFormatter(BIZ_TIME, 'yyyy-MM-dd', '-1d')}';
```

保留宏的完整格式；内部 `'yyyy-MM-dd'`、`'-1d'` 是宏参数，不要当作独立 SQL 字符串重新拆开处理。宏名、BIZ_TIME 含义、时区和展开结果按实际任务定义确认。`-1d` 只展示写法，不把 T-1 变成固定业务规则；日期范围仍遵循第五条对时区、分区语义、数据到齐和迟到回补的要求。

API SQL 使用 API 日期入参：

```sql
SELECT grass_date
FROM example_data.daily_metrics
WHERE grass_date = date(${grass_date});
```

按实际 API 日期类型提供 `grass_date`，不擅自把它改为普通任务宏或手工包引号。参数日期类型、输入格式及 `date(...)` 在目标引擎中的支持，以实际 API 定义和任务引擎为准；若与源列类型不匹配，先调整参数类型。

## 4. 表名拼接与标识符

普通任务在平台明确支持的标识符位置可以替换表名片段，不给标识符加引号：

```sql
SELECT grass_region
FROM marketplace.example_table__${grass_region}_df;
```

这里的表名为合成示例。替换前使用明确允许值集合校验，例如仅允许已维护映射中的区域后缀 `ph`、`th`、`vn`；值的大小写和表名映射按真实定义处理，不能把等值过滤示例中的 `PH` 自动当作表名后缀。拒绝任意 SQL 片段、未经允许的表名/字段名及非法输入；只做字符形状检查不足以代替允许值校验。

API SQL 使用固定表名和字段名，不得把 `${table_name}` 或普通绑定参数当成标识符。只有平台/API 定义明确支持 RAW SQL 标识符参数时才可使用 `#{...}`，例如经确认支持的 `#{table_name}`；先把输入映射或校验到明确允许的标识符集合。没有明确支持时不生成这种写法，继续使用固定标识符。RAW SQL 不能被当成安全绑定参数，也不能接收任意输入。

## 点查 CTE 与审查要点

在 `query_params` 等点查 CTE 中引用 Studio 参数，也须先区分普通任务/API，再采用对应的字符串、数组和日期写法；不能因为参数进入 CTE 就改用另一种任务的语法。保留第七条的类型匹配、无有效 key 防护、源头提前过滤及执行计划检查要求。

审查时确认：任务类型已识别；字符串引号放置正确；数字列表与类型化数组的括号不同；日期宏和 API 日期类型未混用；标识符使用固定值或受控且明确受支持的替换；实际参数类型与源列匹配，展开行为与定义一致。本文示例仅用于技能规范，不授权执行或发布 SQL。
