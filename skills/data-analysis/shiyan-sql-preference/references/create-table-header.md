# 新建表头注释规范

## 标准格式

```sql
-- 用途: <描述该表的业务用途>
-- 粒度: <描述数据粒度>
-- 更新时间: <实际更新时间或周期>
-- 更新频率: <更新周期>
CREATE TABLE ...
```

## 字段说明

| 字段 | 说明 | 示例 |
|------|------|------|
| 用途 | 描述该表的业务用途 | `记录每个 SKU 在各仓库的每日库存快照` |
| 粒度 | 描述数据粒度，即每行代表什么 | `SKU + 仓库 + 日期` |
| 更新时间 | 实际更新时间，格式 YYYY-MM-DD 或周期描述 | `每天 06:00`、`2026-09-12` |
| 更新频率 | 数据更新的周期 | `每天`、`每周`、`每月` |

## 格式要点

- 四行注释，每行以 `-- ` 开头。
- 字段名与值之间为 `: `（冒号加一个空格）。
- 四个字段均为必填项。
- 若用户未提供具体内容且无法推断，使用 `<TODO>` 占位，提示用户补充。
- 注释块紧贴在 `CREATE TABLE` 语句上方，与建表语句之间无空行。

## 插入位置

- 注释块始终紧贴在 `CREATE TABLE` 语句正上方。
- 若文件顶部有 change record（按变更记录规则插入），表头注释块位于 change record 下方、`CREATE TABLE` 上方。
- 若文件顶部有标题注释块，表头注释块位于标题注释块下方、`CREATE TABLE` 上方。

## 示例

### 简单场景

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

### 信息不全时使用 TODO 占位

```sql
-- 用途: <TODO>
-- 粒度: <TODO>
-- 更新时间: <TODO>
-- 更新频率: <TODO>
CREATE TABLE dw.new_table AS
SELECT *
FROM ods.source_table
```

### 与 change record 同时触发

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
