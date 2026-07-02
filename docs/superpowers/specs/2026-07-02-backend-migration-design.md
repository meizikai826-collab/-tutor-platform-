# 后端 Node.js → Python (FastAPI) 迁移设计

**日期**: 2026-07-02
**状态**: 已批准
**范围**: auth-service, business-service, payment-service

---

## 1. 背景

当前项目后端使用 Node.js/Express 实现，已有的 word-export-service 使用 FastAPI/Python。为统一技术栈、简化维护，需要将剩余的 3 个 Node.js 服务迁移到 Python/FastAPI。

---

## 2. 技术栈决策

| 选择项 | 决策 |
|--------|------|
| 架构 | 微服务架构保持不变 |
| Python框架 | FastAPI |
| ORM | SQLAlchemy 2.0 + asyncpg |
| JWT认证 | python-jose + passlib[bcrypt] |
| 认证方式 | FastAPI 依赖注入 |
| 文件存储 | 本地存储 (uploads/) |
| 项目结构 | 保持现有目录结构 |
| 迁移策略 | 按服务逐个迁移 (auth → business → payment) |

---

## 3. 架构概览

```
frontend (5173)
    ↓ HTTP
├── auth-service (3001) → [迁移] Express → FastAPI
├── business-service (3002) → [迁移] Express → FastAPI
├── payment-service (3004) → [迁移] Express → FastAPI
└── word-export-service (3005) → [已存在] FastAPI

PostgreSQL (5432) ← tutor_db
```

---

## 4. 各服务结构

### 4.1 auth-service (3001)

```
backend/services/auth-service/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI 入口
│   ├── config.py             # 环境变量配置
│   ├── database.py           # SQLAlchemy async 连接
│   ├── models/
│   │   ├── __init__.py
│   │   └── user.py           # 用户模型 (SQLAlchemy)
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── auth.py           # Pydantic 请求/响应模型
│   ├── routers/
│   │   ├── __init__.py
│   │   └── auth.py           # 认证路由
│   ├── services/
│   │   ├── __init__.py
│   │   └── auth.py           # 认证业务逻辑
│   └── dependencies.py       # JWT 依赖注入
├── requirements.txt
├── .env.example
└── run.py                    # 启动脚本
```

### 4.2 business-service (3002)

```
backend/services/business-service/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── teacher.py
│   │   ├── resume.py
│   │   └── uploaded_file.py
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── teacher.py
│   │   ├── resume.py
│   │   └── upload.py
│   ├── routers/
│   │   ├── __init__.py
│   │   ├── teacher.py
│   │   ├── resume.py
│   │   ├── parent.py
│   │   └── upload.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── teacher.py
│   │   ├── resume.py
│   │   └── upload.py
│   └── dependencies.py      # 复用 auth-service 的 JWT 验证
├── uploads/                  # 保留原上传目录
├── requirements.txt
├── .env.example
└── run.py
```

### 4.3 payment-service (3004)

```
backend/services/payment-service/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── models/
│   │   └── __init__.py
│   ├── schemas/
│   │   └── __init__.py
│   ├── routers/
│   │   └── payment.py
│   └── services/
│       └── payment.py
├── requirements.txt
├── .env.example
└── run.py
```

---

## 5. API 兼容性策略

### 5.1 路径保持一致

所有 API 路径与原 Node.js 服务完全一致：

| 原路由 | 新路由 |
|--------|--------|
| POST `/api/v1/auth/register` | POST `/api/v1/auth/register` |
| POST `/api/v1/auth/login` | POST `/api/v1/auth/login` |
| GET `/api/v1/teachers` | GET `/api/v1/teachers` |
| POST `/api/v1/upload/image` | POST `/api/v1/upload/image` |

### 5.2 响应格式兼容

```json
// 成功
{ "success": true, "data": {...} }

// 错误
{ "success": false, "error": { "code": "ERROR_CODE", "message": "..." } }
```

### 5.3 JWT 格式兼容

- 算法: HS256
- payload 结构: `{ userId, username, userType, exp, iat }`
- 前端从 localStorage 获取 token，通过 `Authorization: Bearer <token>` 传递

---

## 6. 核心实现

### 6.1 JWT 依赖注入

```python
# dependencies.py
from fastapi import HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError

security = HTTPBearer()

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.SECRET_KEY,
            algorithms=["HS256"]
        )
        user_id = payload.get("userId")
        if user_id is None:
            raise HTTPException(status_code=401, detail="无效的认证信息")
        return payload
    except JWTError:
        raise HTTPException(status_code=401, detail="Token 已过期")
```

### 6.2 异步数据库操作

```python
# database.py
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

engine = create_async_engine(
    f"postgresql+asyncpg://{USER}:{PASS}@{HOST}:{PORT}/{DB}",
    echo=False
)

async_session = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

async def get_db():
    async with async_session() as session:
        yield session
```

### 6.3 文件上传

```python
# routers/upload.py
from fastapi import UploadFile, File

@router.post("/upload/image")
async def upload_image(file: UploadFile = File(...)):
    # 验证文件类型
    if not file.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="只支持图片文件")
    
    # 生成唯一文件名
    filename = f"{uuid.uuid4()}{Path(file.filename).suffix}"
    file_path = UPLOAD_DIR / filename
    
    # 保存文件
    contents = await file.read()
    if len(contents) > 10 * 1024 * 1024:  # 10MB
        raise HTTPException(status_code=400, detail="文件大小超过限制")
    
    with open(file_path, "wb") as f:
        f.write(contents)
    
    return {"success": True, "data": {"url": f"/uploads/{filename}"}}
```

---

## 7. 迁移顺序

1. **auth-service** → 最核心、最独立，便于验证技术栈
2. **business-service** → 依赖 auth-service 的 JWT，可复用模式
3. **payment-service** → 功能待确认，最后迁移

### 7.1 验证流程

每个服务迁移完成后：
1. 启动新 Python 服务
2. 使用前端测试核心功能
3. 验证通过后停止原 Node.js 服务
4. 进入下一个服务

---

## 8. 环境变量

### auth-service .env.example
```
PORT=3001
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/tutor_db
SECRET_KEY=your-secret-key-here
CORS_ORIGIN=http://localhost:5173
```

### business-service .env.example
```
PORT=3002
DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/tutor_db
AUTH_SERVICE_URL=http://localhost:3001
CORS_ORIGIN=http://localhost:5173
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=10485760
```

---

## 9. 依赖包

### requirements.txt (通用)
```
fastapi>=0.100.0
uvicorn[standard]>=0.23.0
sqlalchemy[asyncio]>=2.0.0
asyncpg>=0.28.0
python-jose[cryptography]>=3.3.0
passlib[bcrypt]>=1.7.4
python-multipart>=0.0.6
pydantic>=2.0.0
pydantic-settings>=2.0.0
aiofiles>=23.0.0
python-dotenv>=1.0.0
```

---

## 10. 测试账号 (保持不变)

- **用户名**: 111
- **密码**: 123456
- **用户ID**: 2
- **用户类型**: teacher
- **简历ID**: 6

---

## 11. 风险与应对

| 风险 | 应对措施 |
|------|----------|
| JWT 兼容性 | 使用相同算法(HS256)和payload结构 |
| 文件上传格式 | 保持 multipart/form-data 格式 |
| 数据库连接 | 复用现有 PostgreSQL 连接参数 |
| 前端缓存 | 迁移时通知清除浏览器缓存 |

---

## 12. 后续优化 (非本次范围)

- 引入 Redis 做 JWT 黑名单/缓存
- 接入 OSS 对象存储
- 添加请求限流
- API 版本管理
