# Word Export Service Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 创建独立的 Python FastAPI 微服务，使用 docxtpl 生成包含图片的 Word 简历文档

**Architecture:** 独立微服务（端口 3003），接收 Node.js business-service 转发的请求，使用 docxtpl 渲染 Word 模板并返回文档流

**Tech Stack:** FastAPI, docxtpl, python-docx, Pydantic, Uvicorn

---

## File Structure

```
backend/services/word-export-service/
├── app/
│   ├── __init__.py                 # 空文件，标记为 Python 包
│   ├── main.py                     # FastAPI 应用入口和配置
│   ├── api/
│   │   ├── __init__.py            # 空文件
│   │   └── routes.py              # API 路由定义（POST /export-resume）
│   ├── services/
│   │   ├── __init__.py            # 空文件
│   │   ├── doc_generator.py      # Word 文档生成核心逻辑
│   │   └── image_handler.py      # 图片加载和转换服务
│   ├── models/
│   │   ├── __init__.py            # 空文件
│   │   └── schemas.py            # Pydantic 数据模型（请求/响应）
│   └── utils/
│       ├── __init__.py            # 空文件
│       ├── file_utils.py         # 文件路径处理工具
│       └── config.py              # 配置加载（环境变量）
├── templates/
│   └── template.docx             # Word 模板（从 business-service 复制）
├── tests/
│   ├── __init__.py                # 空文件
│   ├── test_api.py               # API 端点测试
│   ├── test_doc_generator.py     # 文档生成测试
│   └── fixtures/
│       └── test_data.py          # 测试数据
├── requirements.txt               # Python 依赖
├── .env                          # 环境变量（创建时不提交）
├── .env.example                  # 环境变量示例
├── .gitignore                    # Git 忽略规则
├── README.md                     # 服务文档
└── logs/                         # 日志目录（gitignore）
```

---

## Task 1: 创建项目基础结构

**Files:**
- Create: `backend/services/word-export-service/app/__init__.py`
- Create: `backend/services/word-export-service/requirements.txt`
- Create: `backend/services/word-export-service/.gitignore`
- Create: `backend/services/word-export-service/.env.example`
- Create: `backend/services/word-export-service/README.md`

- [ ] **Step 1: 创建 Python 包结构**

创建 `backend/services/word-export-service/app/__init__.py`:

```python
"""
Word Export Service
使用 docxtpl 生成包含图片的 Word 简历文档
"""
__version__ = "1.0.0"
```

- [ ] **Step 2: 创建 requirements.txt**

创建 `backend/services/word-export-service/requirements.txt`:

```
fastapi==0.104.1
uvicorn[standard]==0.24.0
pydantic==2.5.0
python-docx==1.1.0
docxtpl==0.16.0
python-multipart==0.0.6
pydantic-settings==2.1.0
```

- [ ] **Step 3: 创建 .gitignore**

创建 `backend/services/word-export-service/.gitignore`:

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
.venv

# 环境变量
.env

# 日志
logs/
*.log

# IDE
.vscode/
.idea/
*.swp
*.swo

# 测试
.pytest_cache/
.coverage
htmlcov/

# 临时文件
*.tmp
*.bak
```

- [ ] **Step 4: 创建 .env.example**

创建 `backend/services/word-export-service/.env.example`:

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
MAX_FILE_SIZE=10485760
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3002

# CORS
CORS_ORIGINS=http://localhost:5173,http://localhost:3002
```

- [ ] **Step 5: 创建 README.md**

创建 `backend/services/word-export-service/README.md`:

```markdown
# Word Export Service

Python FastAPI 微服务，使用 docxtpl 生成包含图片的 Word 简历文档。

## 功能

- 接收简历数据（JSON）
- 加载 Word 模板
- 插入教师照片和教学案例图片
- 返回生成的 Word 文档

## 技术栈

- FastAPI 0.104.1
- docxtpl 0.16.0
- python-docx 1.1.0
- Pydantic 2.5.0

## 快速开始

### 安装依赖

```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 配置环境变量

```bash
cp .env.example .env
# 编辑 .env 文件，配置路径和端口
```

### 启动服务

```bash
uvicorn app.main:app --reload --port 3003
```

### 测试

```bash
pytest tests/
```

## API 端点

### POST /api/v1/export-resume

生成 Word 简历文档。

请求体：见 `tests/test_api.py` 中的示例

## 项目结构

```
app/
├── main.py              # FastAPI 应用
├── api/                 # API 路由
├── services/            # 业务逻辑
├── models/              # 数据模型
└── utils/               # 工具函数
```

## 环境要求

- Python 3.11+
- Node.js business-service（提供图片文件）
```

- [ ] **Step 6: 提交基础结构**

```bash
cd backend/services/word-export-service
git init
git add .
git commit -m "chore: initialize project structure"
```

---

## Task 2: 实现配置管理

**Files:**
- Create: `backend/services/word-export-service/app/utils/__init__.py`
- Create: `backend/services/word-export-service/app/utils/config.py`
- Create: `backend/services/word-export-service/app/utils/file_utils.py`

- [ ] **Step 1: 创建 utils 包初始化文件**

创建 `backend/services/word-export-service/app/utils/__init__.py`:

```python
"""工具函数包"""
```

- [ ] **Step 2: 实现配置管理**

创建 `backend/services/word-export-service/app/utils/config.py`:

```python
"""
配置管理
从环境变量加载配置
"""
import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""
    
    # 服务配置
    port: int = 3003
    host: str = "0.0.0.0"
    debug: bool = False
    
    # 路径配置
    template_dir: str = "templates"
    uploads_dir: str = "../business-service/uploads"
    logs_dir: str = "logs"
    
    # 安全配置
    max_file_size: int = 10485760  # 10MB
    
    # CORS
    cors_origins: str = "http://localhost:5173,http://localhost:3002"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def template_path(self) -> Path:
        """模板目录绝对路径"""
        return Path(__file__).parent.parent.parent / self.template_dir
    
    @property
    def uploads_path(self) -> Path:
        """上传目录绝对路径"""
        return Path(__file__).parent.parent.parent / self.uploads_dir
    
    @property
    def logs_path(self) -> Path:
        """日志目录绝对路径"""
        return Path(__file__).parent.parent.parent / self.logs_dir
    
    @property
    def cors_origins_list(self) -> list[str]:
        """CORS 允许的来源列表"""
        return [origin.strip() for origin in self.cors_origins.split(",")]


# 全局配置实例
settings = Settings()
```

- [ ] **Step 3: 实现文件工具函数**

创建 `backend/services/word-export-service/app/utils/file_utils.py`:

```python
"""
文件工具函数
处理文件路径验证和安全检查
"""
import os
from pathlib import Path
from typing import Optional


def validate_filename(filename: str) -> bool:
    """
    验证文件名安全性
    
    Args:
        filename: 文件名
        
    Returns:
        True 如果安全，False 如果包含路径遍历等危险字符
    """
    if not filename:
        return False
    
    # 防止路径遍历攻击
    if ".." in filename or filename.startswith("/"):
        return False
    
    # 检查文件扩展名
    allowed_extensions = {".png", ".jpg", ".jpeg", ".gif"}
    ext = Path(filename).suffix.lower()
    return ext in allowed_extensions


def resolve_image_path(filename: str, uploads_dir: Path) -> Optional[Path]:
    """
    解析图片文件的完整路径
    
    Args:
        filename: 图片文件名
        uploads_dir: 上传目录路径
        
    Returns:
        完整文件路径，如果文件不存在返回 None
    """
    if not validate_filename(filename):
        return None
    
    full_path = uploads_dir / filename
    
    if full_path.exists() and full_path.is_file():
        return full_path
    
    return None


def ensure_directory(path: Path) -> None:
    """
    确保目录存在
    
    Args:
        path: 目录路径
    """
    path.mkdir(parents=True, exist_ok=True)
```

- [ ] **Step 4: 提交配置管理代码**

```bash
git add app/utils/
git commit -m "feat: add configuration management and file utilities"
```

---

## Task 3: 实现数据模型

**Files:**
- Create: `backend/services/word-export-service/app/models/__init__.py`
- Create: `backend/services/word-export-service/app/models/schemas.py`

- [ ] **Step 1: 创建 models 包**

创建 `backend/services/word-export-service/app/models/__init__.py`:

```python
"""数据模型包"""
```

- [ ] **Step 2: 定义 Pydantic 数据模型**

创建 `backend/services/word-export-service/app/models/schemas.py`:

```python
"""
Pydantic 数据模型
定义请求和响应的数据结构
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class Subject(BaseModel):
    """授课科目"""
    name: str = Field(..., description="科目名称")
    level: Optional[str] = Field(None, description="级别")


class Case(BaseModel):
    """教学案例"""
    subject: str = Field(..., description="科目")
    grade: str = Field(..., description="年级")
    beforeScore: float = Field(0, description="提升前成绩")
    afterScore: float = Field(0, description="提升后成绩")
    description: str = Field("", description="案例描述")
    images: List[str] = Field(default_factory=list, description="案例图片文件名列表")


class ResumeRequest(BaseModel):
    """简历导出请求"""
    name: str = Field(..., min_length=1, description="姓名（必填）")
    phone: Optional[str] = Field(None, description="电话")
    title: Optional[str] = Field(None, description="职称")
    photo: Optional[str] = Field(None, description="教师照片文件名")
    location: Optional[str] = Field(None, description="地区")
    school: Optional[str] = Field(None, description="学校")
    major: Optional[str] = Field(None, description="专业")
    degree: Optional[str] = Field(None, description="学历")
    certificate: Optional[str] = Field(None, description="证书")
    experience: Optional[str] = Field(None, description="教学经验")
    students: Optional[str] = Field(None, description="辅导学生数")
    slogan: Optional[str] = Field(None, description="个人标语")
    rating: Optional[str] = Field(None, description="评分")
    subjects: List[Subject] = Field(default_factory=list, description="授课科目")
    methods: List[str] = Field(default_factory=list, description="教学方法")
    advantages: List[str] = Field(default_factory=list, description="个人优势")
    cases: List[Case] = Field(default_factory=list, description="教学案例")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "张哲",
                "phone": "13800138000",
                "title": "高级数学教师",
                "photo": "17e0d67a-0c2c-424a-a30f-03eee909e3f8.png",
                "location": "北京海淀",
                "school": "北京大学",
                "major": "数学与应用数学",
                "degree": "本科",
                "certificate": "高中数学教师资格证",
                "experience": "10年",
                "students": "500+",
                "slogan": "让数学变得简单有趣",
                "rating": "4.9",
                "subjects": [{"name": "高中数学", "level": "高考冲刺"}],
                "methods": ["注重基础", "因材施教", "互动教学"],
                "advantages": ["耐心细致", "经验丰富"],
                "cases": [
                    {
                        "subject": "数学",
                        "grade": "高三",
                        "beforeScore": 85,
                        "afterScore": 135,
                        "description": "通过3个月系统辅导提升50分",
                        "images": ["17e0d67a-0c2c-424a-a30f-03eee909e3f8.png"]
                    }
                ]
            }
        }


class ErrorResponse(BaseModel):
    """错误响应"""
    success: bool = False
    error: dict = Field(..., description="错误信息")
```

- [ ] **Step 3: 提交数据模型**

```bash
git add app/models/
git commit -m "feat: add Pydantic data models for resume export"
```

---

## Task 4: 实现图片处理服务

**Files:**
- Create: `backend/services/word-export-service/app/services/__init__.py`
- Create: `backend/services/word-export-service/app/services/image_handler.py`

- [ ] **Step 1: 创建 services 包**

创建 `backend/services/word-export-service/app/services/__init__.py`:

```python
"""业务逻辑服务包"""
```

- [ ] **Step 2: 实现图片处理服务**

创建 `backend/services/word-export-service/app/services/image_handler.py`:

```python
"""
图片处理服务
加载、验证和转换图片文件
"""
from pathlib import Path
from typing import Optional, Tuple
from docx.shared import Inches
from app.utils.file_utils import resolve_image_path
from app.utils.config import settings


class ImageHandler:
    """图片处理器"""
    
    def __init__(self, uploads_dir: Path):
        """
        初始化图片处理器
        
        Args:
            uploads_dir: 上传目录路径
        """
        self.uploads_dir = uploads_dir
    
    def load_photo(self, filename: Optional[str]) -> Optional[Tuple[Path, float, float]]:
        """
        加载教师照片
        
        Args:
            filename: 图片文件名
            
        Returns:
            (图片路径, 宽度英寸, 高度英寸) 或 None
        """
        if not filename:
            return None
        
        path = resolve_image_path(filename, self.uploads_dir)
        if path:
            # 教师照片尺寸：2英寸 x 2.5英寸
            return (path, 2.0, 2.5)
        
        return None
    
    def load_case_images(self, images: list) -> list:
        """
        加载教学案例图片（最多9张）
        
        Args:
            images: 图片文件名列表
            
        Returns:
            [(图片路径, 宽度, 高度), ...] 列表
        """
        result = []
        
        for i, filename in enumerate(images[:9], 1):  # 最多9张
            path = resolve_image_path(filename, self.uploads_dir)
            if path:
                # 案例图片尺寸：1.5英寸 x 2英寸
                result.append((path, 1.5, 2.0))
            else:
                # 图片缺失，用 None 占位
                result.append(None)
        
        return result
```

- [ ] **Step 3: 提交图片处理服务**

```bash
git add app/services/image_handler.py
git commit -m "feat: add image handler service"
```

---

## Task 5: 实现文档生成服务

**Files:**
- Create: `backend/services/word-export-service/app/services/doc_generator.py`

- [ ] **Step 1: 实现文档生成核心逻辑**

创建 `backend/services/word-export-service/app/services/doc_generator.py`:

```python
"""
Word 文档生成服务
使用 docxtpl 填充模板并插入图片
"""
from pathlib import Path
from typing import Dict, List, Any
from docxtpl import DocxTemplate
from docx.shared import Inches
import logging

from app.services.image_handler import ImageHandler
from app.models.schemas import ResumeRequest

logger = logging.getLogger(__name__)


class DocumentGenerator:
    """文档生成器"""
    
    def __init__(self, template_path: Path, uploads_dir: Path):
        """
        初始化文档生成器
        
        Args:
            template_path: 模板文件路径
            uploads_dir: 上传目录路径
        """
        self.template_path = template_path
        self.image_handler = ImageHandler(uploads_dir)
    
    def generate(self, data: ResumeRequest) -> bytes:
        """
        生成 Word 文档
        
        Args:
            data: 简历数据
            
        Returns:
            Word 文档的字节流
            
        Raises:
            FileNotFoundError: 模板文件不存在
            Exception: 生成失败
        """
        # 检查模板文件
        if not self.template_path.exists():
            raise FileNotFoundError(f"模板文件不存在: {self.template_path}")
        
        # 加载模板
        doc = DocxTemplate(str(self.template_path))
        
        # 构建上下文数据
        context = self._build_context(data, doc)
        
        # 渲染文档
        doc.render(context)
        
        # 生成字节流
        return doc.get_docx_bytes()
    
    def _build_context(self, data: ResumeRequest, doc: DocxTemplate) -> Dict[str, Any]:
        """
        构建模板渲染上下文
        
        Args:
            data: 简历数据
            doc: DocxTemplate 实例
            
        Returns:
            模板上下文字典
        """
        # 处理教师照片
        photo_data = self.image_handler.load_photo(data.photo)
        if photo_data:
            photo_path, width, height = photo_data
            photo_inline = InlineImage(doc, str(photo_path), width=Inches(width))
        else:
            logger.warning(f"教师照片加载失败: {data.photo}")
            photo_inline = ""
        
        # 处理科目数组
        subjects_text = self._format_subjects(data.subjects)
        
        # 处理教学方法数组
        methods_text = self._format_methods(data.methods)
        
        # 处理个人优势数组
        advantages_text = self._format_advantages(data.advantages)
        
        # 处理教学案例（包含图片）
        cases_data = self._process_cases(data.cases, doc)
        
        return {
            "name": data.name or "",
            "phone": data.phone or "",
            "title": data.title or "",
            "photo": photo_inline,
            "location": data.location or "",
            "school": data.school or "",
            "major": data.major or "",
            "degree": data.degree or "",
            "certificate": data.certificate or "",
            "experience": data.experience or "",
            "students": data.students or "",
            "slogan": data.slogan or "",
            "rating": data.rating or "",
            "subjects": subjects_text,
            "methods": methods_text,
            "advantages": advantages_text,
            "cases": cases_data
        }
    
    def _format_subjects(self, subjects: List) -> str:
        """格式化科目列表"""
        if not subjects:
            return ""
        return "、".join([f"{s.name}({s.level})" if s.level else s.name for s in subjects])
    
    def _format_methods(self, methods: List[str]) -> str:
        """格式化教学方法"""
        if not methods:
            return ""
        return "\n".join([f"{i+1}. {m}" for i, m in enumerate(methods)])
    
    def _format_advantages(self, advantages: List[str]) -> str:
        """格式化个人优势"""
        if not advantages:
            return ""
        return "；".join(advantages)
    
    def _process_cases(self, cases: List, doc: DocxTemplate) -> List[Dict]:
        """
        处理教学案例数据
        
        Args:
            cases: 原始案例数据
            doc: DocxTemplate 实例
            
        Returns:
            处理后的案例数据（包含图片对象）
        """
        processed = []
        
        for case in cases:
            case_data = {
                "subject": case.subject,
                "grade": case.grade,
                "beforeScore": case.beforeScore,
                "afterScore": case.afterScore,
                "description": case.description
            }
            
            # 加载案例图片
            case_images = self.image_handler.load_case_images(case.images)
            
            # 添加图片到案例数据
            for i, img_data in enumerate(case_images, 1):
                key = f"image{i}"
                if img_data:
                    img_path, width, height = img_data
                    case_data[key] = InlineImage(doc, str(img_path), width=Inches(width))
                else:
                    case_data[key] = ""
                    logger.warning(f"案例图片 {i} 加载失败")
            
            processed.append(case_data)
        
        return processed


# 为了类型检查，导入 InlineImage
from docxtpl import InlineImage
```

- [ ] **Step 2: 提交文档生成服务**

```bash
git add app/services/doc_generator.py
git commit -m "feat: add document generator service with docxtpl"
```

---

## Task 6: 实现 API 路由

**Files:**
- Create: `backend/services/word-export-service/app/api/__init__.py`
- Create: `backend/services/word-export-service/app/api/routes.py`

- [ ] **Step 1: 创建 api 包**

创建 `backend/services/word-export-service/app/api/__init__.py`:

```python
"""API 路由包"""
```

- [ ] **Step 2: 实现 API 路由**

创建 `backend/services/word-export-service/app/api/routes.py`:

```python
"""
API 路由定义
处理简历导出请求
"""
from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import StreamingResponse
from pathlib import Path
import logging

from app.models.schemas import ResumeRequest, ErrorResponse
from app.services.doc_generator import DocumentGenerator
from app.utils.config import settings
from app.utils.file_utils import ensure_directory

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post("/export-resume")
async def export_resume(data: ResumeRequest) -> Response:
    """
    生成 Word 简历文档
    
    Args:
        data: 简历数据
        
    Returns:
        Word 文档流或错误响应
    """
    try:
        # 确保日志目录存在
        ensure_directory(settings.logs_path)
        
        # 创建文档生成器
        generator = DocumentGenerator(
            template_path=settings.template_path,
            uploads_dir=settings.uploads_path
        )
        
        # 生成文档
        doc_bytes = generator.generate(data)
        
        # 构建文件名
        filename = f"{data.name}_简历.docx"
        safe_filename = filename.replace("/", "_").replace("\\", "_")
        
        logger.info(f"成功生成简历文档: {safe_filename}")
        
        # 返回文档流
        return Response(
            content=doc_bytes,
            media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            headers={
                "Content-Disposition": f"attachment; filename=\"{safe_filename}\"; filename*=UTF-8''{safe_filename}"
            }
        )
        
    except FileNotFoundError as e:
        logger.error(f"模板文件不存在: {e}")
        raise HTTPException(
            status_code=404,
            detail={"code": "TEMPLATE_NOT_FOUND", "message": "模板文件不存在"}
        )
    
    except Exception as e:
        logger.error(f"文档生成失败: {e}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail={"code": "GENERATION_FAILED", "message": str(e)}
        )
```

- [ ] **Step 3: 提交 API 路由**

```bash
git add app/api/
git commit -m "feat: add export-resume API endpoint"
```

---

## Task 7: 实现 FastAPI 主应用

**Files:**
- Create: `backend/services/word-export-service/app/main.py`

- [ ] **Step 1: 实现主应用**

创建 `backend/services/word-export-service/app/main.py`:

```python
"""
FastAPI 主应用
Word 导出微服务入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import logging

from app.api.routes import router
from app.utils.config import settings
from app.utils.file_utils import ensure_directory

# 配置日志
logging.basicConfig(
    level=logging.INFO if not settings.debug else logging.DEBUG,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(
    title="Word Export Service",
    description="使用 docxtpl 生成包含图片的 Word 简历文档",
    version="1.0.0"
)

# 配置 CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 包含路由
app.include_router(router, prefix="/api/v1", tags=["export"])


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "ok",
        "service": "word-export-service",
        "version": "1.0.0"
    }


@app.on_event("startup")
async def startup_event():
    """应用启动时的初始化"""
    logger.info("Word Export Service 启动中...")
    
    # 确保必要的目录存在
    ensure_directory(settings.logs_path)
    ensure_directory(settings.template_path)
    
    logger.info(f"模板目录: {settings.template_path}")
    logger.info(f"上传目录: {settings.uploads_path}")
    logger.info(f"日志目录: {settings.logs_path}")
    
    # 检查模板文件
    if not settings.template_path.exists():
        logger.warning(f"模板文件不存在: {settings.template_path}")
    else:
        logger.info("模板文件检查通过")
    
    logger.info("Word Export Service 启动完成")


@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭时的清理"""
    logger.info("Word Export Service 关闭中...")


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """全局异常处理"""
    logger.error(f"未处理的异常: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"success": False, "error": {"code": "INTERNAL_ERROR", "message": "服务器内部错误"}}
    )


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
```

- [ ] **Step 2: 提交主应用**

```bash
git add app/main.py
git commit -m "feat: add FastAPI main application"
```

---

## Task 8: 复制 Word 模板文件

**Files:**
- Copy: `backend/services/business-service/templates/template.docx` → `backend/services/word-export-service/templates/template.docx`

- [ ] **Step 1: 创建模板目录并复制文件**

```bash
cd backend/services/word-export-service
mkdir -p templates
cp ../business-service/templates/template.docx templates/
```

- [ ] **Step 2: 验证模板文件**

```bash
ls -lh templates/template.docx
```

预期输出：文件大小约 14KB

- [ ] **Step 3: 提交模板文件**

```bash
git add templates/
git commit -m "chore: add Word template from business-service"
```

---

## Task 9: 创建测试数据

**Files:**
- Create: `backend/services/word-export-service/tests/__init__.py`
- Create: `backend/services/word-export-service/tests/fixtures/test_data.py`

- [ ] **Step 1: 创建测试目录结构**

```bash
mkdir -p tests/fixtures
```

- [ ] **Step 2: 创建测试包初始化文件**

创建 `backend/services/word-export-service/tests/__init__.py`:

```python
"""测试包"""
```

- [ ] **Step 3: 创建测试数据**

创建 `backend/services/word-export-service/tests/fixtures/test_data.py`:

```python
"""
测试数据
用于单元测试和集成测试
"""
from app.models.schemas import ResumeRequest, Subject, Case


# 简单测试数据（无图片）
simple_resume = ResumeRequest(
    name="测试教师",
    phone="13800138000",
    title="高级教师",
    location="北京",
    school="北京大学",
    major="计算机科学",
    degree="本科",
    subjects=[Subject(name="数学", level="高考")],
    methods=["方法1", "方法2"],
    advantages=["优势1", "优势2"],
    cases=[
        Case(
            subject="数学",
            grade="高三",
            beforeScore=80,
            afterScore=130,
            description="提升显著"
        )
    ]
)

# 完整测试数据（包含真实图片文件名）
full_resume = ResumeRequest(
    name="张哲",
    phone="13800138000",
    title="高级数学教师",
    photo="17e0d67a-0c2c-424a-a30f-03eee909e3f8.png",
    location="北京海淀",
    school="北京大学",
    major="数学与应用数学",
    degree="本科",
    certificate="高中数学教师资格证",
    experience="10年",
    students="500+",
    slogan="让数学变得简单有趣",
    rating="4.9",
    subjects=[
        Subject(name="高中数学", level="高考冲刺"),
        Subject(name="初中数学", level="基础提升")
    ],
    methods=[
        "注重基础，循序渐进",
        "针对性强，因材施教",
        "互动教学，激发兴趣"
    ],
    advantages=[
        "耐心细致",
        "经验丰富",
        "方法灵活",
        "成果显著"
    ],
    cases=[
        Case(
            subject="数学",
            grade="高三",
            beforeScore=85,
            afterScore=135,
            description="通过3个月的系统辅导，学生数学成绩从85分提升到135分",
            images=["17e0d67a-0c2c-424a-a30f-03eee909e3f8.png"]
        )
    ]
)

# 无效数据测试用例
invalid_resume_missing_name = ResumeRequest(
    phone="13800138000"
)

invalid_resume_empty_name = ResumeRequest(
    name="",
    phone="13800138000"
)
```

- [ ] **Step 4: 提交测试数据**

```bash
git add tests/
git commit -m "test: add test fixtures and data"
```

---

## Task 10: 实现 API 端点测试

**Files:**
- Create: `backend/services/word-export-service/tests/test_api.py`

- [ ] **Step 1: 创建 API 测试**

创建 `backend/services/word-export-service/tests/test_api.py`:

```python
"""
API 端点测试
测试简历导出 API
"""
import pytest
from fastapi.testclient import TestClient
from pathlib import Path
import sys

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.main import app
from tests.fixtures.test_data import simple_resume, full_resume

client = TestClient(app)


class TestHealthCheck:
    """健康检查测试"""
    
    def test_health_check(self):
        """测试健康检查端点"""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "ok"
        assert data["service"] == "word-export-service"


class TestExportResumeAPI:
    """简历导出 API 测试"""
    
    def test_export_simple_resume(self, tmp_path):
        """测试简单简历导出（无图片）"""
        response = client.post(
            "/api/v1/export-resume",
            json=simple_resume.dict()
        )
        
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        
        # 保存文档用于检查
        doc_path = tmp_path / "test_simple_resume.docx"
        doc_path.write_bytes(response.content)
        
        # 检查文件大小（至少 1KB）
        assert len(response.content) > 1024
    
    def test_export_full_resume(self, tmp_path):
        """测试完整简历导出（包含图片）"""
        response = client.post(
            "/api/v1/export-resume",
            json=full_resume.dict()
        )
        
        assert response.status_code == 200
        
        # 保存文档
        doc_path = tmp_path / "test_full_resume.docx"
        doc_path.write_bytes(response.content)
        
        # 包含图片的文档应该更大
        assert len(response.content) > 10000  # 至少 10KB
    
    def test_export_missing_name(self):
        """测试缺少姓名字段"""
        from app.models.schemas import invalid_resume_missing_name
        
        response = client.post(
            "/api/v1/export-resume",
            json=invalid_resume_missing_name.dict()
        )
        
        # Pydantic 验证应该返回 422
        assert response.status_code == 422
    
    def test_export_empty_name(self):
        """测试姓名为空"""
        from app.models.schemas import invalid_resume_empty_name
        
        response = client.post(
            "/api/v1/export-resume",
            json=invalid_resume_empty_name.dict()
        )
        
        assert response.status_code == 422
    
    def test_export_content_disposition(self):
        """测试响应头 Content-Disposition"""
        response = client.post(
            "/api/v1/export-resume",
            json=simple_resume.dict()
        )
        
        assert response.status_code == 200
        assert "Content-Disposition" in response.headers
        
        # 检查文件名
        disposition = response.headers["Content-Disposition"]
        assert "attachment" in disposition
        assert "测试教师_简历.docx" in disposition
```

- [ ] **Step 2: 安装测试依赖**

```bash
pip install pytest pytest-asyncio httpx
```

- [ ] **Step 3: 运行测试**

```bash
pytest tests/test_api.py -v
```

预期输出：所有测试通过

- [ ] **Step 4: 提交测试代码**

```bash
git add tests/test_api.py
git commit -m "test: add API endpoint tests"
```

---

## Task 11: 创建本地环境配置

**Files:**
- Create: `backend/services/word-export-service/.env`

- [ ] **Step 1: 创建本地环境配置文件**

```bash
cd backend/services/word-export-service
cp .env.example .env
```

- [ ] **Step 2: 提交 .env.example（不提交 .env）**

```bash
git add .env.example
git commit -m "chore: add environment configuration example"
```

---

## Task 12: 启动服务并测试

- [ ] **Step 1: 创建虚拟环境并安装依赖**

```bash
cd backend/services/word-export-service
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

- [ ] **Step 2: 启动服务**

```bash
uvicorn app.main:app --reload --port 3003
```

预期输出：
```
INFO:     Started server process [PID]
INFO:     Waiting for application startup.
INFO:     Word Export Service 启动中...
INFO:     模板目录: [路径]
INFO:     上传目录: [路径]
INFO:     Word Export Service 启动完成
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:3003
```

- [ ] **Step 3: 测试健康检查**

在新终端：

```bash
curl http://localhost:3003/health
```

预期输出：
```json
{"status":"ok","service":"word-export-service","version":"1.0.0"}
```

- [ ] **Step 4: 测试文档导出**

```bash
curl -X POST http://localhost:3003/api/v1/export-resume \
  -H "Content-Type: application/json" \
  -o test_output.docx \
  -d @- << 'EOF'
{
  "name": "张哲",
  "phone": "13800138000",
  "title": "高级数学教师",
  "photo": "17e0d67a-0c2c-424a-a30f-03eee909e3f8.png",
  "location": "北京海淀",
  "school": "北京大学",
  "major": "数学与应用数学",
  "degree": "本科",
  "subjects": [{"name": "高中数学", "level": "高考冲刺"}],
  "methods": ["方法1", "方法2"],
  "advantages": ["优势1", "优势2"],
  "cases": [
    {
      "subject": "数学",
      "grade": "高三",
      "beforeScore": 85,
      "afterScore": 135,
      "description": "提升50分",
      "images": ["17e0d67a-0c2c-424a-a30f-03eee909e3f8.png"]
    }
  ]
}
EOF
```

预期：
- 生成 `test_output.docx` 文件
- 文件大小 > 10KB（包含图片）

- [ ] **Step 5: 验证生成的文档**

```bash
ls -lh test_output.docx
```

在 Windows 中打开 `test_output.docx`，验证：
- ✅ 文本内容正确显示
- ✅ 教师照片显示
- ✅ 案例图片显示

- [ ] **Step 6: 提交最终代码**

```bash
git add .
git commit -m "feat: complete word export service implementation"
```

---

## Task 13: 集成到 business-service

**Files:**
- Modify: `backend/services/business-service/src/controllers/resume.controller.js`
- Modify: `backend/services/business-service/src/routes/resume.routes.js`

- [ ] **Step 1: 修改 business-service 的导出控制器**

编辑 `backend/services/business-service/src/controllers/resume.controller.js`：

将原来的导出逻辑替换为转发到 Python 服务：

```javascript
  async exportResume(req, res) {
    console.log('========== 导出简历请求 START ==========');
    try {
      const { name, phone, title, photo, location, school, major, degree, certificate, experience, students, slogan, rating, subjects, methods, advantages, cases } = req.body;

      if (!name) return res.status(400).json({ success: false, error: { code: 'MISSING_NAME', message: '请提供姓名' } });

      // 转发到 Python Word 导出服务
      const axios = require('axios');
      const pythonServiceUrl = 'http://localhost:3003/api/v1/export-resume';

      console.log('转发请求到 Python 服务:', pythonServiceUrl);

      const response = await axios.post(pythonServiceUrl, req.body, {
        responseType: 'arraybuffer',
        headers: {
          'Content-Type': 'application/json'
        }
      });

      console.log('Python 服务响应状态:', response.status);

      // 返回文档流
      const filename = encodeURIComponent(name + '_简历.docx');
      res.setHeader('Content-Type', response.headers['content-type']);
      res.setHeader('Content-Disposition', response.headers['content-disposition']);
      res.setHeader('Content-Length', response.data.length);
      res.send(response.data);

      console.log('========== 导出完成 ==========');

    } catch (error) {
      console.error('导出简历失败:', error);
      
      // 处理 Python 服务错误响应
      if (error.response) {
        const errorData = JSON.parse(error.response.data.toString());
        res.status(error.response.status).json(errorData);
      } else {
        res.status(500).json({ success: false, error: { code: 'EXPORT_FAILED', message: error.message || '导出失败' } });
      }
    }
  }
```

- [ ] **Step 2: 安装 axios 依赖**

```bash
cd backend/services/business-service
npm install axios
```

- [ ] **Step 3: 测试集成**

```bash
# 重启 business-service
cd backend/services/business-service
npm run dev
```

在另一个终端测试前端 API：

```bash
curl -X POST http://localhost:3002/api/v1/export-resume \
  -H "Content-Type: application/json" \
  -o integration_test.docx \
  -d @- << 'EOF'
{
  "name": "集成测试",
  "phone": "13800138000",
  "title": "测试教师",
  "photo": "17e0d67a-0c2c-424a-a30f-03eee909e3f8.png",
  "subjects": [{"name": "数学"}],
  "methods": ["方法1"],
  "advantages": ["优势1"],
  "cases": [{"subject": "数学", "grade": "高三", "beforeScore": 80, "afterScore": 130, "description": "测试"}]
}
EOF
```

验证生成的文档包含图片。

- [ ] **Step 4: 提交集成代码**

```bash
cd backend/services/business-service
git add package.json package-lock.json src/controllers/resume.controller.js
git commit -m "feat: integrate with python word-export-service"
```

---

## Task 14: 最终验证和文档

- [ ] **Step 1: 完整端到端测试**

使用前端实际测试导出功能，验证：
1. 前端可以成功调用导出 API
2. Word 文档正确生成
3. 所有文本字段正确显示
4. 教师照片正确显示
5. 教学案例图片正确显示

- [ ] **Step 2: 检查错误处理**

测试错误场景：
- 缺少姓名字段
- 图片文件不存在
- 模板文件缺失

- [ ] **Step 3: 更新项目文档**

更新 `backend/services/word-export-service/README.md` 添加：
- 故障排查指南
- 常见问题解答
- 性能优化建议

- [ ] **Step 4: 创建启动脚本**

创建 `backend/services/word-export-service/start.sh`:

```bash
#!/bin/bash
# Word Export Service 启动脚本

echo "启动 Word Export Service..."

# 激活虚拟环境
source venv/bin/activate

# 启动服务
uvicorn app.main:app --host 0.0.0.0 --port 3003 --reload
```

Windows 版本 `start.bat`:

```batch
@echo off
echo Starting Word Export Service...

venv\Scripts\activate
uvicorn app.main:app --host 0.0.0.0 --port 3003 --reload
```

- [ ] **Step 5: 最终提交**

```bash
cd backend/services/word-export-service
git add .
git commit -m "docs: update documentation and add startup scripts"
```

---

## 实施完成检查清单

在声称实施完成之前，确保：

- [ ] 所有 14 个任务已完成
- [ ] 所有测试通过（pytest）
- [ ] 服务可以成功启动（uvicorn）
- [ ] 健康检查端点返回 200
- [ ] 可以生成包含图片的 Word 文档
- [ ] 与 business-service 集成成功
- [ ] 错误处理正确工作
- [ ] 文档完整且准确
- [ ] 代码已提交到 git

---

## 故障排查指南

### 问题 1: 服务无法启动

**症状**: 运行 `uvicorn app.main:app` 时报错

**可能原因和解决方案**:
1. `ModuleNotFoundError: No module named 'app'`
   - 确保在 `backend/services/word-export-service` 目录下运行
   - 检查 `app/__init__.py` 文件存在

2. `ImportError: No module named 'docxtpl'`
   - 安装依赖：`pip install -r requirements.txt`

### 问题 2: 模板文件不存在

**症状**: 日志显示 `模板文件不存在`

**解决方案**:
```bash
# 检查模板文件是否存在
ls templates/template.docx

# 如果不存在，从 business-service 复制
cp ../business-service/templates/template.docx templates/
```

### 问题 3: 图片无法显示

**症状**: 生成的文档中图片不显示

**可能原因**:
1. 图片文件路径错误
   - 检查 `.env` 中的 `UPLOADS_DIR` 配置
   - 确保路径指向 `business-service/uploads/`

2. 图片文件不存在
   - 检查 `uploads/` 目录是否有对应图片文件

### 问题 4: 422 Validation Error

**症状**: API 返回 422 状态码

**解决方案**:
- 检查请求体是否符合 `ResumeRequest` 模型
- 确保必填字段（name）存在且不为空

---

## 性能监控指标

建议监控以下指标：

- **响应时间**: 目标 < 5 秒（包含图片）
- **成功率**: 目标 > 99%
- **并发处理**: 支持 10+ 并发请求
- **内存使用**: < 500MB
- **错误率**: < 1%
