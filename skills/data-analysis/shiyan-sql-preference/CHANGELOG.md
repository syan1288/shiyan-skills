# Changelog

## 0.7.0 — 2026-12-11

- 新增第八条“普通任务与 API SQL 参数写法”，覆盖字符串等值、IN 列表/数组、日期和表名拼接。
- 新增 references/task-api-sql-parameters.md，含普通任务/API 紧凑对比表及合成示例，要求先识别任务类型、核对参数类型与实际展开行为，动态标识符采用允许值校验。
- 同步技能描述、摘要、触发场景、约束、示例、引用、README 及 agents 元数据；原七条规则及原参考文件保留。

## 0.6.0 — 2026-12-10

- 区分首次初始化、已有表日常刷新与用户明确要求的一次性重建；初始化范围由用户明确指定，绝不默认回灌一年，表不存在直接创建且无需 DROP。
- 要求确认 CTAS/建表写入实际创建目标分区定义；一次性删除重建先核对目标、下游依赖、可用性影响和需保留数据范围，不用于日常任务。
- 日常仅刷新配置范围并可重跑；T-1 按任务时区、分区含义和源数据到齐时间确定，迟到/历史修正评估滚动窗口或回补。
- 同步描述、摘要、触发场景、规则五、约束、示例、参考文件、README 和 Studio 元数据；保留其他规范和文件。

## 0.5.0 — 2026-12-10

- 第 5 条更新为“已有表更新与分区写入幂等模式”：更新已有表避免 DROP TABLE + CREATE TABLE，首次建表仍可使用 CREATE TABLE。
- Presto 仅在连接器/表格式支持所需 DELETE 时同表同范围先删后插，明确并发、失败恢复及非原子性。
- Spark SQL 使用 INSERT OVERWRITE TABLE；部分刷新明确分区或确认动态分区配置，只有预期全量替换时才覆盖整表。
- 同步摘要、触发场景、示例、约束、参考链接、README 和 Studio 元数据；其他规范与未相关文件保持不变。

## 0.4.0 — 2026-12-08

- 新增第七条“点查/生产切换与提前过滤”，集中配置模式与 case 参数，并在各大表源头使用 filtered CTE。
- 新增点查缺少有效 key 时的防护、AND/OR 组合语义、参数类型适配和执行计划检查要求。
- 新增 references/point-lookup-filter-cte.md，包含 query_params 与 orders_filtered 可读模板；保留原六条规则和六份参考文件。

## 0.3.0 — 2026-12-07

- Added guidance to prefer frequently filtered date columns such as `grass_date` and `dt` as partition keys when creating tables.

## 0.2.0 — 2026-11-15

- Generalized organization-specific table, field, partition, and scheduler examples for public distribution.
- Kept the existing SQL conventions and added a public-distribution note to the README.

## 0.1.0 — 2026-10-13

- 从 Studio 读取 SKILL.md 与五份引用规范。
- 发布目录和 frontmatter 名称规范为 shiyan-sql-preference。
- 将示例中的真实用户名与内部表名替换为通用示例。
- 修正新加坡时区说明中的文字重复，添加 Codex 元数据、安装说明与验证边界。
- 保留五条 SQL 编写规范；说明先删后插模式的引擎及事务适用条件。
