"""
Teacher Schemas
Pydantic 模型定义
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field, ConfigDict


# ============ 基础模型 ============

class SubjectBase(BaseModel):
    """科目基础模型"""
    name: str
    category: Optional[str] = None


class SubjectResponse(SubjectBase):
    """科目响应模型"""
    id: int

    model_config = ConfigDict(from_attributes=True)


class TeachingMethodBase(BaseModel):
    """教学方法基础模型"""
    name: str
    description: Optional[str] = None


class TeachingMethodResponse(TeachingMethodBase):
    """教学方法响应模型"""
    id: int

    model_config = ConfigDict(from_attributes=True)


class AdvantageBase(BaseModel):
    """优势特点基础模型"""
    name: str


class AdvantageResponse(AdvantageBase):
    """优势特点响应模型"""
    id: int

    model_config = ConfigDict(from_attributes=True)


class CertificateBase(BaseModel):
    """证书基础模型"""
    name: str
    issuer: Optional[str] = None
    issue_date: Optional[datetime] = None


class CertificateResponse(CertificateBase):
    """证书响应模型"""
    id: int

    model_config = ConfigDict(from_attributes=True)


class ServiceBase(BaseModel):
    """服务类型基础模型"""
    name: str
    description: Optional[str] = None
    price: Optional[float] = None


class ServiceResponse(ServiceBase):
    """服务类型响应模型"""
    id: int

    model_config = ConfigDict(from_attributes=True)


# ============ TeachingCase ============

class TeachingCaseBase(BaseModel):
    """教学案例基础模型"""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = None
    subject: Optional[str] = None
    student_info: Optional[str] = None
    duration: Optional[str] = None
    result: Optional[str] = None
    images: Optional[List[str]] = Field(default_factory=list)
    sort_order: int = 0


class TeachingCaseCreate(TeachingCaseBase):
    """教学案例创建模型"""
    pass


class TeachingCaseUpdate(BaseModel):
    """教学案例更新模型"""
    title: Optional[str] = Field(None, max_length=200)
    description: Optional[str] = None
    subject: Optional[str] = None
    student_info: Optional[str] = None
    duration: Optional[str] = None
    result: Optional[str] = None
    images: Optional[List[str]] = None
    sort_order: Optional[int] = None


class TeachingCaseResponse(TeachingCaseBase):
    """教学案例响应模型"""
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ============ Resume ============

class ResumeBase(BaseModel):
    """简历基础模型"""
    name: str = Field(..., min_length=1, max_length=50)
    title: Optional[str] = Field(None, max_length=100)
    slogan: Optional[str] = Field(None, max_length=200)
    location: Optional[str] = Field(None, max_length=100)
    school: Optional[str] = Field(None, max_length=100)
    major: Optional[str] = Field(None, max_length=100)
    degree: Optional[str] = Field(None, max_length=20)
    experience: Optional[str] = Field(None, max_length=50)
    students: int = 0
    rating: float = 5.0
    rating_text: Optional[str] = Field(None, max_length=50)
    photo_url: Optional[str] = None
    bio: Optional[str] = None
    hourly_rate: Optional[float] = None
    is_active: bool = True


class ResumeCreate(ResumeBase):
    """简历创建模型"""
    user_id: int
    subject_ids: List[int] = Field(default_factory=list)
    method_ids: List[int] = Field(default_factory=list)
    advantage_ids: List[int] = Field(default_factory=list)
    certificate_ids: List[int] = Field(default_factory=list)
    service_ids: List[int] = Field(default_factory=list)


class ResumeUpdate(BaseModel):
    """简历更新模型"""
    name: Optional[str] = Field(None, max_length=50)
    title: Optional[str] = Field(None, max_length=100)
    slogan: Optional[str] = Field(None, max_length=200)
    location: Optional[str] = Field(None, max_length=100)
    school: Optional[str] = Field(None, max_length=100)
    major: Optional[str] = Field(None, max_length=100)
    degree: Optional[str] = Field(None, max_length=20)
    experience: Optional[str] = Field(None, max_length=50)
    students: Optional[int] = None
    rating: Optional[float] = None
    rating_text: Optional[str] = Field(None, max_length=50)
    photo_url: Optional[str] = None
    bio: Optional[str] = None
    hourly_rate: Optional[float] = None
    is_active: Optional[bool] = None
    subject_ids: Optional[List[int]] = None
    method_ids: Optional[List[int]] = None
    advantage_ids: Optional[List[int]] = None
    certificate_ids: Optional[List[int]] = None
    service_ids: Optional[List[int]] = None


# ============ 响应模型 ============

class TeacherListItem(BaseModel):
    """教师列表项"""
    id: int
    user_id: int
    name: str
    title: Optional[str] = None
    slogan: Optional[str] = None
    location: Optional[str] = None
    school: Optional[str] = None
    experience: Optional[str] = None
    students: int = 0
    rating: float = 5.0
    rating_count: int = 0
    rating_text: Optional[str] = None
    photo_url: Optional[str] = None
    hourly_rate: Optional[float] = None
    subjects: List[str] = []
    is_verified: bool = False

    model_config = ConfigDict(from_attributes=True)


class TeacherDetailResponse(BaseModel):
    """教师详情响应"""
    id: int
    user_id: int
    name: str
    title: Optional[str] = None
    slogan: Optional[str] = None
    location: Optional[str] = None
    school: Optional[str] = None
    major: Optional[str] = None
    degree: Optional[str] = None
    experience: Optional[str] = None
    students: int = 0
    rating: float = 5.0
    rating_count: int = 0
    rating_text: Optional[str] = None
    photo_url: Optional[str] = None
    bio: Optional[str] = None
    hourly_rate: Optional[float] = None
    is_verified: bool = False
    view_count: int = 0

    subjects: List[SubjectResponse] = []
    teaching_methods: List[TeachingMethodResponse] = []
    advantages: List[AdvantageResponse] = []
    certificates: List[CertificateResponse] = []
    services: List[ServiceResponse] = []

    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TeacherResumeResponse(TeacherDetailResponse):
    """教师完整简历响应"""
    teaching_cases: List[TeachingCaseResponse] = []


class TeacherProfileResponse(TeacherDetailResponse):
    """教师个人资料响应（包含完整信息）"""
    pass


# ============ 分页 ============

class PaginatedTeacherList(BaseModel):
    """分页教师列表"""
    items: List[TeacherListItem]
    total: int
    page: int
    page_size: int
    total_pages: int


# ============ 统计和联系人 ============

class TeacherStatsResponse(BaseModel):
    """教师统计响应"""
    total_views: int = 0
    total_contacts: int = 0
    total_favorites: int = 0
    total_cases: int = 0
    monthly_views: int = 0
    monthly_contacts: int = 0


class TeacherContactResponse(BaseModel):
    """教师联系信息响应"""
    name: str
    phone: Optional[str] = None
    wechat: Optional[str] = None
    email: Optional[str] = None


# ============ 审核相关 ============

class TeacherVerifyRequest(BaseModel):
    """教师认证请求"""
    certificate_ids: List[int] = Field(default_factory=list)
    verify_code: Optional[str] = None


class TeacherVerifyResponse(BaseModel):
    """教师认证响应"""
    is_verified: bool
    message: str


# ============ 上传相关 ============

class UploadedFileResponse(BaseModel):
    """上传文件响应"""
    id: int
    resume_id: Optional[int] = None
    user_id: int
    file_type: str
    original_name: str
    stored_name: str
    file_path: str
    file_size: int
    mime_type: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
