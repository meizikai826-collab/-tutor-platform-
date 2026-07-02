"""
Teacher 模型
SQLAlchemy 模型定义
"""
from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    Column, Integer, String, Text, Float, Boolean, DateTime,
    ForeignKey, JSON, Table
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from typing_extensions import TypedDict

from app.database import Base


class TeacherDict(TypedDict):
    """Teacher 类型提示"""
    id: int
    user_id: int


# 中间表定义
teacher_subjects = Table(
    "teacher_subjects",
    Base.metadata,
    Column("teacher_id", Integer, ForeignKey("resumes.id", ondelete="CASCADE"), primary_key=True),
    Column("subject_id", Integer, ForeignKey("subjects.id", ondelete="CASCADE"), primary_key=True),
)

teacher_methods = Table(
    "teacher_methods",
    Base.metadata,
    Column("teacher_id", Integer, ForeignKey("resumes.id", ondelete="CASCADE"), primary_key=True),
    Column("method_id", Integer, ForeignKey("teaching_methods.id", ondelete="CASCADE"), primary_key=True),
)

teacher_advantages = Table(
    "teacher_advantages",
    Base.metadata,
    Column("teacher_id", Integer, ForeignKey("resumes.id", ondelete="CASCADE"), primary_key=True),
    Column("advantage_id", Integer, ForeignKey("advantages.id", ondelete="CASCADE"), primary_key=True),
)

teacher_certificates = Table(
    "teacher_certificates",
    Base.metadata,
    Column("teacher_id", Integer, ForeignKey("resumes.id", ondelete="CASCADE"), primary_key=True),
    Column("certificate_id", Integer, ForeignKey("certificates.id", ondelete="CASCADE"), primary_key=True),
)

teacher_services = Table(
    "teacher_services",
    Base.metadata,
    Column("teacher_id", Integer, ForeignKey("resumes.id", ondelete="CASCADE"), primary_key=True),
    Column("service_id", Integer, ForeignKey("services.id", ondelete="CASCADE"), primary_key=True),
)


class Subject(Base):
    """科目模型"""
    __tablename__ = "subjects"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, index=True)
    category: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)

    # 关系
    teachers: Mapped[List["Resume"]] = relationship(
        "Resume", secondary=teacher_subjects, back_populates="subjects"
    )


class TeachingMethod(Base):
    """教学方法模型"""
    __tablename__ = "teaching_methods"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # 关系
    teachers: Mapped[List["Resume"]] = relationship(
        "Resume", secondary=teacher_methods, back_populates="teaching_methods"
    )


class Advantage(Base):
    """优势特点模型"""
    __tablename__ = "advantages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)

    # 关系
    teachers: Mapped[List["Resume"]] = relationship(
        "Resume", secondary=teacher_advantages, back_populates="advantages"
    )


class Certificate(Base):
    """资质证书模型"""
    __tablename__ = "certificates"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    issuer: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    issue_date: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # 关系
    teachers: Mapped[List["Resume"]] = relationship(
        "Resume", secondary=teacher_certificates, back_populates="certificates"
    )


class Service(Base):
    """服务类型模型"""
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    price: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # 关系
    teachers: Mapped[List["Resume"]] = relationship(
        "Resume", secondary=teacher_services, back_populates="services"
    )


class TeachingCase(Base):
    """教学案例模型"""
    __tablename__ = "teaching_cases"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    resume_id: Mapped[int] = mapped_column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    subject: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    student_info: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)  # 学生年级
    duration: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # 辅导时长
    result: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # 教学成果
    images: Mapped[Optional[List[str]]] = mapped_column(JSON, nullable=True)  # 案例图片URLs
    sort_order: Mapped[int] = mapped_column(Integer, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    resume: Mapped["Resume"] = relationship("Resume", back_populates="teaching_cases")


class UploadedFile(Base):
    """上传文件模型"""
    __tablename__ = "uploaded_files"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    resume_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("resumes.id", ondelete="SET NULL"), nullable=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    file_type: Mapped[str] = mapped_column(String(20), nullable=False)  # 'photo', 'case_image', 'certificate'
    original_name: Mapped[str] = mapped_column(String(255), nullable=False)
    stored_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    mime_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # 关系
    resume: Mapped[Optional["Resume"]] = relationship("Resume", back_populates="uploaded_files")


class Favorite(Base):
    """收藏模型 - 家长收藏教师"""
    __tablename__ = "favorites"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    parent_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    teacher_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)

    # 关系
    teacher: Mapped["Resume"] = relationship("Resume", back_populates="favorites")


class Resume(Base):
    """教师简历模型"""
    __tablename__ = "resumes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_id: Mapped[int] = mapped_column(Integer, nullable=False, unique=True, index=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False)
    title: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    slogan: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    location: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    school: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    major: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    degree: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)  # 本科, 硕士, 博士
    experience: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # 教龄
    students: Mapped[int] = mapped_column(Integer, default=0)  # 辅导学生数
    rating: Mapped[float] = mapped_column(Float, default=5.0)  # 评分
    rating_count: Mapped[int] = mapped_column(Integer, default=0)  # 评分次数
    rating_text: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)  # 评分标签
    photo_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)  # 头像URL
    bio: Mapped[Optional[str]] = mapped_column(Text, nullable=True)  # 个人简介
    hourly_rate: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # 时薪
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    view_count: Mapped[int] = mapped_column(Integer, default=0)  # 浏览次数
    contact_count: Mapped[int] = mapped_column(Integer, default=0)  # 联系次数
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    subjects: Mapped[List["Subject"]] = relationship(
        "Subject", secondary=teacher_subjects, back_populates="teachers", lazy="selectin"
    )
    teaching_methods: Mapped[List["TeachingMethod"]] = relationship(
        "TeachingMethod", secondary=teacher_methods, back_populates="teachers", lazy="selectin"
    )
    advantages: Mapped[List["Advantage"]] = relationship(
        "Advantage", secondary=teacher_advantages, back_populates="teachers", lazy="selectin"
    )
    certificates: Mapped[List["Certificate"]] = relationship(
        "Certificate", secondary=teacher_certificates, back_populates="teachers", lazy="selectin"
    )
    services: Mapped[List["Service"]] = relationship(
        "Service", secondary=teacher_services, back_populates="teachers", lazy="selectin"
    )
    teaching_cases: Mapped[List["TeachingCase"]] = relationship(
        "TeachingCase", back_populates="resume", cascade="all, delete-orphan",
        order_by="TeachingCase.sort_order", lazy="selectin"
    )
    uploaded_files: Mapped[List["UploadedFile"]] = relationship(
        "UploadedFile", back_populates="resume", cascade="all, delete-orphan", lazy="selectin"
    )
    favorites: Mapped[List["Favorite"]] = relationship(
        "Favorite", back_populates="teacher", cascade="all, delete-orphan", lazy="selectin"
    )
