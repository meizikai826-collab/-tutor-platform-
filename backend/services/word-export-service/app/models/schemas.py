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
    beforeScore: float = Field(0, ge=0, description="提升前成绩")
    afterScore: float = Field(0, ge=0, description="提升后成绩")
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
