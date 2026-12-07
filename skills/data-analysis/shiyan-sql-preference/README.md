# Shiyan SQL Preference

为 Presto SQL 和 Spark SQL 编写与审查提供六条规范：建表头注释、变更记录、BLOCK 分层注释、计数字段命名、分区写入顺序，以及优先将常用时间过滤列设为分区键。

## 文件与安装

`SKILL.md` 是入口，`references/` 包含六份详细规范，`agents/openai.yaml` 提供 Codex 展示配置。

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

分区先删后插是用户定义的写入规范，只有执行引擎和连接器支持 DELETE 时才可实施。DELETE 与 INSERT 两步并不构成通用的原子事务；执行前需确认事务、并发和失败恢复策略。示例含省略号与占位符，应先补全再执行。安装 skill 不会执行 SQL。

## 版本

0.3.0，2026-12-07。新增常用时间过滤列优先作为分区键的建表规范；本版本尚未重新运行发布包安全扫描或 Agent Skills 官方校验，真实数据库执行也未测试。
