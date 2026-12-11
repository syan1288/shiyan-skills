# 点查/生产切换与提前过滤规范

## 适用场景与参数位置

用户给出 `order_sn`、`shop_id`、`compensation_id` 等 case 查询验证时，在 SQL 顶部、重型读取之前集中配置 `query_mode`（`point` / `production`）和 case 参数。已有变更记录、必要文件头注释可保留在参数区上方。模式和 case 输入不应散落在下游查询中。

点查要求至少一个可过滤当前源表的有效 key；有效表示类型正确、值有效且能直接约束该表真实列。字符串空值、空字符串和业务上无效的值不能算有效 key。无有效 key 时返回空结果或阻止查询，不能退化成全表扫描。非法或 NULL 模式也应返回空结果或阻止查询。

生产模式自动跳过全部 case 专属条件，只保留正常业务条件和必要日期/分区条件。交付生产配置时清空示例 case 参数，并核对模式，避免样例值误带到生产；不应通过删除必要日期或业务条件来切换模式。

## 源头过滤与组合语义

- 在相关大表源头尽早建立语义清楚的 `<source>_filtered` CTE，把可用 case key 条件放进该源表 `WHERE`。后续 JOIN、聚合、窗口和最终 SELECT 都从已过滤 CTE 读取，不能等最终结果再过滤，也不能绕过 CTE 重读对应大表。
- 只在当前源表实际有该列时应用条件。key 分布在多张表时，为每张相关大表分别建立过滤 CTE；不在 orders 表的 key 不可硬写进 orders 条件。
- 共同限定同一个 case 的多个非空 key 用 `AND`；只有业务上互相替代的查询入口才用 `OR`。不要把所有非空 key 任意用 `OR` 拼接而扩大扫描范围。
- 过滤 CTE 仅选下游需要的字段。不在过滤列上套函数或做无必要类型转换；必要类型转换、空字符串规范化放在参数侧，类型必须与真实源字段一致。
- 某张大表没有直接可用 key 时，不得把其他表的 key 算作本表已受限；应阻止该表无约束读取，或先通过已受限数据得到本表有效 key，再在源头施加约束，并检查执行计划。不能为了性能过滤而破坏业务需要的关联行或聚合口径。

## 可读模板

下例是假设 schema 的 Presto 风格模板：`order_sn` 为 `VARCHAR`，`shop_id`、`compensation_id` 为 `BIGINT`，`grass_date` 为 `DATE`。它不代表任何真实表的结构。按真实 schema 删除不适用字段及其所有参数、投影、有效 key 检查和条件引用，并调整类型；若 `compensation_id` 为字符串，应将其 NULL 类型改为实际字符串类型。删除不适用 key 后仍须保留至少一个当前源表有效 key 的防护。

日期仅为示例范围，实际日期应按查询需求配置。这里不预设额外业务条件，应用到实际查询时应将正常业务条件与日期范围一起放在模式分支之外，确保两种模式都保留它们。模板只包含两个 CTE，无需强制使用大 BLOCK 注释。

```sql
WITH query_params AS (
    -- 模式与 case 集中配置；必要的转换只在参数侧完成
    SELECT
        'point' AS query_mode,
        NULLIF(TRIM('CASE_ORDER_SN'), '') AS order_sn,
        CAST(NULL AS BIGINT) AS shop_id,
        CAST(NULL AS BIGINT) AS compensation_id,
        DATE '2026-12-01' AS start_date,
        DATE '2026-12-08' AS end_date
),
orders_filtered AS (
    SELECT
        o.order_sn,
        o.shop_id,
        o.compensation_id,
        o.grass_date
    FROM example_data.orders AS o
    CROSS JOIN query_params AS p
    WHERE o.grass_date >= p.start_date
      AND o.grass_date < p.end_date
      -- 实际查询的正常业务条件也应放在模式分支之外
      AND (
          p.query_mode = 'production'
          OR (
              p.query_mode = 'point'
              -- 至少一个当前源表可用的非空 key，全部为空时不返回行
              AND (
                  p.order_sn IS NOT NULL
                  OR p.shop_id IS NOT NULL
                  OR p.compensation_id IS NOT NULL
              )
              -- 多个非空 key 共同限定同一 case，按 AND 组合
              AND (p.order_sn IS NULL OR o.order_sn = p.order_sn)
              AND (p.shop_id IS NULL OR o.shop_id = p.shop_id)
              AND (
                  p.compensation_id IS NULL
                  OR o.compensation_id = p.compensation_id
              )
          )
      )
)
SELECT
    order_sn,
    shop_id,
    compensation_id,
    grass_date
FROM orders_filtered;
```

本模板将 `order_sn` 设为 `CASE_ORDER_SN`，`shop_id` 和 `compensation_id` 是与假设源字段类型匹配的 NULL。模式为 `point` 时至少一个 key 非空且所有非空 key 必须匹配；`production` 分支跳过 case 条件，仍保留 `grass_date` 范围。生产配置将模式显式改为 `production`，并将示例字符串改为类型匹配的 NULL。若源字段是字符串且允许空字符串，应按真实业务定义判断有效 key；数值 key 的有效范围也按实际业务定义检查。

多个源表有不同 key 时，分别构造 `orders_filtered`、`compensations_filtered` 等有明确含义的 CTE，使用各表存在的列提前约束。后续 JOIN 应使用它们，而不是从最终结果上补 case 条件。

## 引擎适配与执行计划

- 该模板用单行 `query_params` 和 `CROSS JOIN` 展示逻辑，不保证任何引擎、连接器或表格式必定将布尔分支常量折叠或下推到源表。CTE 可能物化，也可能内联，不应依赖任一假设。
- Presto 与 Spark 的字符串类型、参数绑定、变量替换语法可能不同。例如 Spark 通常使用 `STRING`，Presto 使用 `VARCHAR`；按实际任务引擎和版本适配，不能照搬不支持的参数语法。日期/分区字段若不是 `DATE`，在参数侧使用与其类型匹配的边界，避免对源分区列套转换函数。
- 实际使用前，在用户授权范围内用 `EXPLAIN` 检查：点查模式分支是否常量折叠，非空 case key 是否成为源表扫描约束，日期/分区裁剪是否生效；无有效 key 时计划是否避免读取大表。返回空行不等于物理上避免扫描。
- 若 `EXPLAIN` 仍显示大范围扫描，停止执行数据查询，改用当前引擎支持的参数绑定，或显式生成／选择点查与生产两种 SQL 分支。点查分支直接写入已绑定的 key 等值条件；生产分支移除全部 case 专属条件。两者共用顶部输入，避免在下游散落样例值。
- 调整后再次检查执行计划，直到有效 key 和日期约束按预期限制源表读取。缺少有效 key 时优先在提交前阻止查询；若采用恒假条件返回空结果，也须确认不会大范围扫描。不能把本模板的逻辑正确性当作过滤下推已经验证。

## 审查要点

1. 模式和 case 参数是否集中于顶部？生产模式是否跳过 case 条件并保留业务、日期/分区条件？
2. 点查是否有至少一个当前源表有效 key？无 key 或非法模式是否返回空结果或阻止查询，且不会退化成全表扫描？
3. 每张相关大表是否在源头提前约束？下游是否只使用已过滤 CTE？
4. 字段是否存在、类型是否一致、共同限定条件是否按 AND 组合？
5. 是否只投影必要字段，且未对过滤列套函数或做无必要转换？
6. 模式分支常量折叠、谓词下推及分区裁剪是否已经按引擎检查？若未检查，应明确标注，不声称已验证扫描效率。
