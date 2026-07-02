# 项目说明

这是一个纯python实现的分支

## 项目概述

这是一个**家教平台**项目，采用微服务架构，包含前后端分离的开发模式。

## 技术栈

### 前端 (Vue 3)

- **框架**: Vue 3 + Vite
- **UI**: Element Plus
- **状态管理**: Pinia
- **路由**: Vue Router
- **HTTP**: Axios
- **图片裁剪**: vue-advanced-cropper (3:4 比例裁剪)
- **简历导出**: 通过后端 word-export-service

### 后端微服务

#### Node.js/Express 服务

- **auth-service** (3001): 用户认证服务 (JWT, bcrypt)
- **business-service** (3002): 核心业务服务 (简历管理、图片上传)
- **payment-service** (3004): 支付服务

#### Python/FastAPI 服务

- **word-export-service** (3005): Word 简历导出服务
  - **技术栈**: FastAPI + docxtpl + python-docx + Pillow
  - **功能**: 生成包含教师照片和案例图片的 Word 简历
  - **模板**: `templates/template_final.docx`
  - **特性**: 智能图片尺寸计算、支持最多9张案例图片

### 数据库

- **PostgreSQL**: 端口 5432
- **数据库**: tutor_db

## 项目结构

```
├── frontend/                    # Vue 3 前端
│   ├── src/
│   │   ├── views/              # 页面组件
│   │   │   ├── teacher/        # 教师端页面
│   │   │   │   ├── TeacherDashboard.vue
│   │   │   │   ├── TeacherProfile.vue    # 简历编辑（含图片裁剪）
│   │   │   │   └── TeacherResume.vue
│   │   │   └── parent/        # 家长端页面
│   │   ├── components/         # 可复用组件
│   │   │   └── ImageCropper.vue  # 图片裁剪组件（3:4比例）
│   │   ├── services/           # API 服务
│   │   ├── stores/             # Pinia 状态管理
│   │   │   ├── auth.store.js
│   │   │   └── teacherProfile.store.js
│   │   └── utils/              # 工具函数
│   │       └── http.js         # Axios 配置
│   └── package.json
│
├── backend/services/           # 微服务
│   ├── auth-service/           # 认证服务 (3001)
│   ├── business-service/       # 业务服务 (3002)
│   │   ├── src/controllers/    # 控制器
│   │   ├── src/models/         # 数据模型
│   │   ├── src/services/       # 业务逻辑
│   │   └── uploads/            # 上传文件目录
│   ├── payment-service/        # 支付服务 (3004)
│   └── word-export-service/    # Word 导出服务 (3005)
│       ├── app/
│       │   ├── main.py         # FastAPI 应用入口
│       │   ├── api/routes.py   # API 路由
│       │   ├── services/       # 业务服务
│       │   │   ├── doc_generator.py  # 文档生成（智能图片尺寸）
│       │   │   └── image_handler.py   # 图片处理
│       │   ├── models/schemas.py      # 数据模型
│       │   └── utils/config.py       # 配置管理
│       ├── templates/
│       │   └── template_final.docx    # Word 模板
│       └── requirements.txt
│
├── deploy/                     # 部署配置
├── docs/                       # 文档
└── .claude/                    # Claude 工具配置
    └── skills/                 # 可复用工具
        └── db-manager.md       # 数据库管理工具
```

## Skills 工具

项目使用 `.claude/skills/` 目录管理可复用工具：

| Skill      | 说明                      |
| ---------- | ------------------------- |
| db-manager | PostgreSQL 数据库管理工具 |

### 数据库管理

```bash
# 查看数据库状态
python .claude/skills/scripts/db_manager.py status

# 初始化数据库
python .claude/skills/scripts/db_manager.py init

# 填充测试数据
python .claude/skills/scripts/db_manager.py seed

# 执行 SQL 查询
python .claude/skills/scripts/db_manager.py query "SELECT * FROM users"
```

详细文档: [.claude/skills/db-manager.md](.claude/skills/db-manager.md)

## 启动命令

### 前置条件

1. 启动 PostgreSQL 数据库
2. 确保端口 3001, 3002, 3004, 3005, 5173 未被占用

### 启动所有服务

```bash
# 1. 启动前端 (5173)
cd frontend && npm run dev

# 2. 启动认证服务 (3001)
cd backend/services/auth-service && npm run dev

# 3. 启动业务服务 (3002)
cd backend/services/business-service && npm run dev

# 4. 启动支付服务 (3004)
cd backend/services/payment-service && npm run dev

# 5. 启动 Word 导出服务 (3005)
cd backend/services/word-export-service && python -m uvicorn app.main:app --host 0.0.0.0 --port 3005
```

### 服务状态检查

- 前端: http://localhost:5173
- 认证服务: http://localhost:3001/health
- 业务服务: http://localhost:3002
- 支付服务: http://localhost:3004
- Word 导出: http://localhost:3005/health

## 开发规范

### 代码规范

- 前端使用 ES Module (type: module)
- 后端使用 ES Module (type: module)
- Python 服务遵循 PEP 8 规范

### 认证与授权

- 后端路由需添加认证中间件
- 使用 JWT 进行用户身份验证
- Token 存储在 localStorage

### 简历导出规范

- **教师照片**: 通过模板占位符替换
- **案例图片**: 每行1张，垂直排列
- **图片尺寸**: 智能计算（竖版图片优先保证高度）
  - 单张竖版图: 宽4.5英寸 × 高5.0英寸
  - 单张横版图: 宽5.5英寸 × 高相应
- **图片上传**: 强制 3:4 比例裁剪（适合聊天记录）
- **最多支持**: 每个案例9张图片

### 文件命名规范

- 组件文件: PascalCase (如 `ImageCropper.vue`)
- 工具文件: camelCase (如 `http.js`)
- 样式文件: kebab-case (如 `main.css`)

## 测试账号

- **用户名**: 111
- **密码**: 123456
- **用户ID**: 2
- **用户类型**: teacher
- **简历ID**: 6
- **测试数据文档**: `docs/test-data-111-account.md`

## 分支策略

- **主分支**: `main`
- **当前分支**: `feature/backend-migration`

## 常见问题

### Word 导出功能不工作

1. 检查 word-export-service 是否启动 (3005端口)
2. 检查模板文件是否存在: `backend/services/word-export-service/templates/template_final.docx`
3. 检查上传目录: `backend/services/business-service/uploads/`

### 图片上传失败

1. 检查 business-service 是否启动 (3002端口)
2. 检查 uploads 目录权限
3. 检查图片大小（限制10MB）

### 数据库连接失败

1. 确认 PostgreSQL 服务已启动
2. 检查端口 5432 是否被占用
3. 检查数据库配置: 数据库名 tutor_db

## 项目维护

### 临时文件清理

- 测试文件: `backend/services/business-service/test_*.docx`
- 日志文件: `*.log`
- 临时文件: `temp_*`, `*.tmp`, `*.bak`

### 依赖更新

- 前端: `cd frontend && npm update`
- 后端 Node.js: `cd backend/services/<service> && npm update`
- Python: `pip install --upgrade -r requirements.txt`
