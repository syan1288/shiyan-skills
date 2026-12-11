# Shiyan SQL Preference

为 Presto SQL 和 Spark SQL 编写与审查提供八条规范：建表头注释、变更记录、BLOCK 分层注释、计数字段命名、已有表更新与分区写入幂等模式、时间过滤列分区键、点查/生产切换与提前过滤，以及普通任务与 API SQL 参数写法。

第 5 条详见 [已有表更新与分区写入幂等模式规范](references/partition-write-idempotency.md)：区分首次初始化、日常刷新及用户明确要求的一次性重建。初始化按用户指定范围创建并加载，不默认回灌一年；目标不存在时直接创建，无需 DROP，并核对实际分区定义。日常只刷新配置范围，Presto 在支持 DELETE 时同表同范围先删后插，Spark SQL 使用明确范围的 INSERT OVERWRITE TABLE。

第 8 条详见 [普通任务与 API SQL 参数写法](references/task-api-sql-parameters.md)：带 Studio 参数的普通任务 SQL、API SQL 或点查 CTE，先识别任务类型，再选择字符串、IN、日期和标识符的对应语法。参数类型、宏名及展开行为以实际任务/API 定义为准；类型不匹配先调整参数类型，动态标识符须受控并经过允许值校验。

## 文件与安装

`SKILL.md` 是入口，`references/` 包含八份详细规范，`agents/openai.yaml` 提供 Codex 展示配置。Studio V5 的个人技能元数据位于 `agents/studio.yaml`；此安装仍为 Personal 范围。

将完整的 shiyan-sql-preference 目录复制到 Codex 的用户 skills 目录（通常为 ~/.codex/skills/），重新加载 skills 后，在 SQL 编辑请求中提及 $shiyan-sql-preference。其他 Agent Skills 兼容环境按各自安装方式使用同一目录。

## 最小使用示例

在 agent 中请求：“使用 $shiyan-sql-preference 审查这段 SQL，只返回修改建议：SELECT COUNT(*) AS session_count FROM example_data.session_events;”

期望建议将自行命名的 session_count 别名改为 session_num，不改上游列名。审查已有代码时应遵循变更记录规则。

## 运行环境与验证

| 环境 | 可安装 | 实际 agent 调用 |
| --- | --- | --- |
| Codex 本地 macOS | 静态检查通过 | 未验证 |
| Linux 或云端 Agent Skills 兼容环境 | 格式预期兼容 | 未验证 |

本 skill 为 Markdown 指令，没有可执行脚本，不依赖网络、凭证或本机数据。SQL 执行需要使用者自己配置执行引擎、连接器及权限。仅提取文本、检查引用和格式，未在真实数据库上执行示例，也未验证各 agent 的实际加载效果。

检查使用了严格最小 YAML 解析器；本机未安装 PyYAML 或 agentskills/skills-ref 官方参考校验器，因此完整 YAML 解析器和官方参考校验仍未验证。

## 边界

SQL 示例中的组织专有表名、字段名和调度变量均已替换为合成的 example_data 示例；Shiyan 保留在 skill 名称中。没有包含真实业务数据或组织专有品牌素材。

日常刷新不删除重建表；只有用户明确要求一次性重建，并先核对目标表、下游依赖、可用性影响及保留范围后才考虑 DROP TABLE + CREATE TABLE。首次初始化按用户明确指定的范围建表并加载，绝不默认回灌一年；目标不存在直接创建，无需 DROP，确认 CTAS/建表写入确实创建目标分区定义。初始化与日常刷新分开，日常只刷新配置范围且可重跑。T-1 依据任务时区、分区字段含义及源数据到齐时间确定，迟到或历史修正要评估滚动窗口或回补，不能默认只刷新 T-1。Presto 只有在连接器/表格式支持所需 DELETE 时才按同表同范围先删后插；两步不能默认视为原子事务，执行前需确认事务、并发协调、空数据窗口和失败恢复策略。Spark SQL 使用 INSERT OVERWRITE TABLE；部分刷新须显式指定分区或使用经确认且实际生效的动态分区配置，不能仅凭 SELECT WHERE 认定覆盖范围安全。只有预期全量替换时才覆盖整表，并确认动态覆盖空输入、并发和失败恢复行为。示例需按真实 schema、引擎和任务参数适配。安装 skill 不会执行 SQL。

## 版本

0.7.0，2026-12-11。新增第八条“普通任务与 API SQL 参数写法”及对照参考文件，保留原七条规范和未相关文件。本版本仅作技能静态校验，不代表真实数据库执行、覆盖行为或过滤下推已验证。
