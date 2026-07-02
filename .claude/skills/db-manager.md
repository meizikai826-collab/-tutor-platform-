---
name: db-manager
description: 数据库管理工具，用于家教平台的 PostgreSQL 数据库操作
---

# 数据库管理 Skill

## 用途
管理家教平台项目的 PostgreSQL 数据库，包括表结构初始化、数据填充、备份恢复等操作。

## 文件结构

```
.claude/skills/
├── db-manager.md              # 本文件
├── scripts/
│   └── db_manager.py          # 数据库管理脚本
└── reference/
    └── schema.md             # 数据库表结构参考
```

## 前置要求

```bash
pip install psycopg2-binary
```

确保 `backend/` 目录下有 `.env` 文件，包含数据库配置：
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=tutor_db
DB_USER=tutor_user
DB_PASSWORD=your_password
```

## 使用方法

### 1. 查看数据库状态
```bash
python .claude/skills/scripts/db_manager.py status
```
显示所有表的记录数和用户统计信息。

### 2. 初始化数据库表
```bash
python .claude/skills/scripts/db_manager.py init
```
创建所有必要的表。

### 3. 填充测试数据
```bash
python .claude/skills/scripts/db_manager.py seed
```
插入示例用户和简历数据。

### 4. 重置数据库
```bash
python .claude/skills/scripts/db_manager.py reset
```
⚠️ 删除所有数据后重新创建（会提示确认）。

### 5. 备份数据库
```bash
# 默认备份到当前目录
python .claude/skills/scripts/db_manager.py backup

# 指定备份文件
python .claude/skills/scripts/db_manager.py backup -o my_backup.sql
```

### 6. 执行 SQL 查询
```bash
# 查看所有用户
python .claude/skills/scripts/db_manager.py query "SELECT * FROM users"

# 只返回第一条记录
python .claude/skills/scripts/db_manager.py query "SELECT * FROM users LIMIT 1" --single
```

## 表结构参考

详见 [schema.md](reference/schema.md)

## 常用操作示例

### 检查数据库连接
```bash
python .claude/skills/scripts/db_manager.py status
```

### 初始化空数据库
```bash
python .claude/skills/scripts/db_manager.py init
python .claude/skills/scripts/db_manager.py seed
```

### 导出教师简历数据
```bash
python .claude/skills/scripts/db_manager.py query "
  SELECT 
    u.username,
    r.name, r.title, r.rating
  FROM users u
  JOIN resumes r ON u.id = r.user_id
  WHERE u.user_type = 'teacher'
"
```

### 检查收藏功能
```bash
python .claude/skills/scripts/db_manager.py query "SELECT * FROM favorites LIMIT 10"
```

### 统计各科目教师数量
```bash
python .claude/skills/scripts/db_manager.py query "
  SELECT s.name, s.level, COUNT(*) as count
  FROM subjects s
  JOIN resumes r ON s.resume_id = r.id
  GROUP BY s.name, s.level
  ORDER BY count DESC
"
```

## 故障排查

| 问题 | 解决方法 |
|------|----------|
| 连接失败 | 检查 PostgreSQL 服务和 `.env` 配置 |
| 表不存在 | 执行 `python .claude/skills/scripts/db_manager.py init` |
| 权限不足 | 确保数据库用户有创建表的权限 |
