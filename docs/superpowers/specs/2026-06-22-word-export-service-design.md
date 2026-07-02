# Word 导出微服务设计文档

**日期**: 2026-06-22  
**项目**: 家教平台 - Word 简历导出服务  
**状态**: 待审查

---

## 概述

创建一个独立的 Python FastAPI 微服务，用于生成包含图片的 Word 简历文档。该服务将替换当前 Node.js business-service 中不稳定的 docxtemplater 图片处理功能。

---

## 问题背景

**当前问题**：
- Node.js 的 docxtemplater v2.1.5 + ImageModule v1.0.4 存在严重兼容性问题
- ImageModule 的 `getImage` 回调从未被调用
- 所有图片占位符 `{%photo}` 和 `{%image1-9}` 显示为 "undefined"

**影响**：
- Word 文档无法正确显示教师照片和教学案例图片
- 用户体验受损

---

## 设计目标

**主要目标**：
1. ✅ 创建独立的 Python 微服务处理 Word 导出
2. ✅ 使用 docxtpl 实现可靠的图片插入
3. ✅ 保持现有 Word 模板格式不变
4. ✅ 提供稳定的 REST API

**非目标**：
- 不修改前端代码
- 不改变现有 Word 模板
- 不重构整个导出流程

---

## 架构设计

### 系统架构

```
┌─────────────────┐      ┌──────────────────┐      ┌─────────────────┐
│   Frontend      │─────▶│ business-service │─────▶│word-export-     │
│   (Vue 3)       │      │   (Node.js)      │      │service (Python) │
└─────────────────┘      └──────────────────┘      └─────────────────┘
                                                          │
                                                          ▼
                                                    ┌─────────────────┐
                                                    │ template.docx   │
                                                    │ uploads/        │
                                                    └─────────────────┘
```

### 组件职责

**1. word-export-service (Python)**
- **职责**: Word 文档生成
- **技术栈**: FastAPI + docxtpl
- **端口**: 3003

**2. business-service (Node.js)**
- **职责**: 请求转发
- **不变**: 保持现有 API 接口

**3. Frontend (Vue 3)**
- **职责**: 用户界面
- **不变**: 无需修改

---

## API 设计

### POST /api/v1/export-resume

**功能**: 生成 Word 简历文档

**请求头**:
```
Content-Type: application/json
```

**请求体**:
```json
{
  "name": "string (必填)",
  "phone": "string",
  "title": "string",
  "photo": "string (文件名)",
  "location": "string",
  "school": "string",
  "major": "string",
  "degree": "string",
  "certificate": "string",
  "experience": "string",
  "students": "string",
  "slogan": "string",
  "rating": "string",
  "subjects": [{"name": "string", "level": "string"}],
  "methods": ["string"],
  "advantages": ["string"],
  "cases": [
    {
      "subject": "string",
      "grade": "string",
      "beforeScore": "number",
      "afterScore": "number",
      "description": "string",
      "images": ["string"]
    }
  ]
}
```

**成功响应**:
```
HTTP 200 OK
Content-Type: application/vnd.openxmlformats-officedocument.wordprocessingml.document
Content-Disposition: attachment; filename="张哲_简历.docx"

[Word 文档二进制流]
```

**错误响应**:
```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "错误描述"
  }
}
```

**错误码**:
- `MISSING_NAME`: 缺少姓名
- `TEMPLATE_NOT_FOUND`: 模板文件不存在
- `IMAGE_NOT_FOUND`: 图片文件不存在
- `GENERATION_FAILED`: 文档生成失败

---

## 数据流

### 请求流程

```
1. Frontend 发送请求
   │
2. Node.js business-service 验证
   │
3. 转发到 Python 服务
   │  POST http://localhost:3003/api/v1/export-resume
   │
4. Python 服务处理
   ├─ 4.1 Pydantic 验证数据
   ├─ 4.2 读取图片文件 (从 ../business-service/uploads/)
   ├─ 4.3 转换数据格式
   ├─ 4.4 加载模板 (templates/template.docx)
   ├─ 4.5 使用 docxtpl 渲染
   └─ 4.6 返回文档流
   │
5. 返回给 Frontend
```

### 数据转换

**输入 → 内部格式**:
```python
# subjects 数组 → 字符串
subjects = "高中数学 (高考冲刺)"

# methods 数组 → 字符串
methods = "1. 注重基础\n2. 因材施教\n3. 互动教学"

# cases 保持结构
cases = [
    {
        'subject': '数学',
        'image1': InlineImage(...),
        'image2': InlineImage(...)
    }
]
```

---

## 项目结构

```
backend/services/word-export-service/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 应用入口
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py        # API 路由定义
│   ├── services/
│   │   ├── __init__.py
│   │   ├── doc_generator.py # Word 生成核心逻辑
│   │   └── image_handler.py # 图片处理服务
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py       # Pydantic 数据模型
│   └── utils/
│       ├── __init__.py
│       ├── file_utils.py    # 文件工具函数
│       └── config.py        # 配置管理
├── templates/
│   └── template.docx        # Word 模板（从 business-service 复制）
├── logs/                    # 日志目录
├── requirements.txt         # Python 依赖
├── .env                     # 环境变量
├── .env.example             # 环境变量示例
└── README.md                # 服务文档
```

---

## 技术实现要点

### 1. 图片处理（docxtpl）

```python
from docxtpl import DocxTemplate
from docx.shared import Inches

# 关键：docxtpl 使用 InlineImage 处理图片
def prepare_context(data):
    doc = DocxTemplate("templates/template.docx")
    
    context = {
        'name': data['name'],
        # 教师照片
        'photo': InlineImage(doc, image_path, width=Inches(2)),
        # 案例图片（循环中）
        'cases': []
    }
    
    for case in data['cases']:
        case_data = {
            'subject': case['subject'],
            'image1': InlineImage(doc, img1_path, width=Inches(1.5))
        }
        context['cases'].append(case_data)
    
    return context, doc
```

### 2. 数据验证

```python
from pydantic import BaseModel, Field
from typing import List, Optional

class ResumeRequest(BaseModel):
    name: str = Field(..., min_length=1, description="姓名必填")
    phone: Optional[str] = None
    title: Optional[str] = None
    photo: Optional[str] = None
    # ... 其他字段
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "张哲",
                "phone": "13800138000"
            }
        }
```

### 3. 错误处理策略

| 错误类型 | 处理方式 | HTTP 状态码 |
|---------|---------|-----------|
| 数据验证失败 | 返回具体字段错误 | 400 |
| 模板文件不存在 | 记录日志，返回友好消息 | 404 |
| 图片文件缺失 | 跳过该图片，继续生成 | 200 (警告) |
| docxtpl 渲染失败 | 记录详细错误 | 500 |
| 文件写入失败 | 检查磁盘空间 | 500 |

### 4. 性能优化

**策略**：
- 模板缓存：启动时加载到内存
- 图片懒加载：只在需要时读取
- 连接池：复用 HTTP 连接

**不做的优化**（YAGNI）：
- ❌ 异步任务队列（初期不需要）
- ❌ 分布式缓存（单机足够）
- ❌ 数据库缓存（无状态服务）

### 5. 安全考虑

**输入安全**：
```python
# 1. 文件路径验证
def safe_path(filename: str) -> bool:
    """防止路径遍历攻击"""
    return not ('..' in filename or filename.startswith('/'))

# 2. 文件大小限制
MAX_IMAGE_SIZE = 10 * 1024 * 1024  # 10MB

# 3. 文件类型验证
ALLOWED_EXTENSIONS = {'.png', '.jpg', '.jpeg'}
```

**服务间通信**：
- 仅接受 localhost 调用（生产环境可通过内网隔离）
- 可选：添加 API Key 验证

---

## 依赖清单

### Python 包 (requirements.txt)

```
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-docx==1.1.0
docxtpl==0.16.0
python-multipart==0.0.6
```

### 服务依赖

- Node.js business-service (图片文件源)
- PostgreSQL (不直接访问，通过 business-service)

---

## 环境配置

### .env 文件

```bash
# 服务配置
PORT=3003
HOST=0.0.0.0
DEBUG=false

# 路径配置
TEMPLATE_DIR=templates
UPLOADS_DIR=../business-service/uploads
LOGS_DIR=logs

# 安全配置
MAX_FILE_SIZE=10485760  # 10MB
ALLOWED_ORIGINS=http://localhost:5173
```

---

## 测试策略

### 单元测试

- **文档生成**: 测试各种数据组合
- **图片处理**: 测试图片加载、错误处理
- **数据验证**: 测试 Pydantic 模型

### 集成测试

- 端到端测试：从 API 请求到文档输出
- 与 Node.js business-service 集成测试

### 测试数据

使用现有的测试账号（用户 111）的数据进行测试。

---

## 部署方案

### 开发环境

```bash
cd backend/services/word-export-service
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 3003
```

### 生产环境

选项 1: Docker 容器
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY app ./app
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "3003"]
```

选项 2: 进程管理器 (PM2)
```javascript
// ecosystem.config.js
{
  name: "word-export-service",
  script: "uvicorn",
  args: "app.main:app --port 3003"
}
```

---

## 监控和日志

### 日志级别

- **DEBUG**: 开发调试
- **INFO**: 正常操作（文档生成）
- **WARNING**: 图片缺失，使用默认
- **ERROR**: 生成失败

### 关键指标

- 请求响应时间
- 成功/失败率
- 图片加载失败次数

---

## 实施计划

### 阶段 1: 基础搭建（30分钟）
1. 创建项目结构
2. 安装依赖
3. 配置 FastAPI 基础应用

### 阶段 2: 核心功能（60分钟）
1. 实现 docxtpl 文档生成
2. 图片处理逻辑
3. 数据验证

### 阶段 3: 集成测试（30分钟）
1. 与 business-service 对接
2. 端到端测试
3. 错误场景测试

### 阶段 4: 部署（15分钟）
1. 配置生产环境
2. 启动服务
3. 验证功能

**总时间**: 约 2-3 小时

---

## 风险和缓解

| 风险 | 概率 | 影响 | 缓解措施 |
|------|------|------|---------|
| docxtpl 图片失败 | 低 | 高 | 提前测试图片功能 |
| 性能问题 | 低 | 中 | 添加模板缓存 |
| 路径问题 | 中 | 中 | 使用绝对路径配置 |
| 内存溢出 | 低 | 中 | 限制文档大小 |

---

## 成功标准

**功能**：
- ✅ Word 文档正确显示所有文本
- ✅ 教师照片正确插入
- ✅ 教学案例图片正确插入（9 张）
- ✅ 错误处理友好

**性能**：
- ✅ 响应时间 < 5 秒（包含图片）
- ✅ 并发处理 10+ 请求

**稳定性**：
- ✅ 服务 24 小时稳定运行
- ✅ 错误率 < 1%

---

## 后续优化（未来）

不包含在初始实现：

- [ ] 异步任务队列（Celery）
- [ ] 分布式缓存（Redis）
- [ ] PDF 导出支持
- [ ] 批量导出
- [ ] 模板版本管理

---

## 变更历史

| 日期 | 版本 | 变更内容 |
|------|------|---------|
| 2026-06-22 | 1.0 | 初始设计 |
