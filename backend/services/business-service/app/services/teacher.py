"""
Teacher Service
教师业务逻辑服务
"""
from typing import Optional, List, Tuple
from datetime import datetime, timedelta
from sqlalchemy import select, func, or_, and_, desc
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.teacher import (
    Resume, Subject, TeachingMethod, Advantage, Certificate, Service,
    TeachingCase, Favorite, UploadedFile
)
from app.schemas.teacher import (
    ResumeCreate, ResumeUpdate, TeacherListItem, TeacherDetailResponse,
    TeacherStatsResponse
)


class TeacherService:
    """教师服务"""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_all_teachers(
        self,
        page: int = 1,
        page_size: int = 10,
        subject: Optional[str] = None,
        location: Optional[str] = None,
        min_rating: Optional[float] = None,
        is_verified: Optional[bool] = None,
        is_active: Optional[bool] = True,
        keyword: Optional[str] = None,
    ) -> Tuple[List[TeacherListItem], int]:
        """
        获取教师列表（分页）

        Args:
            page: 页码
            page_size: 每页数量
            subject: 科目筛选
            location: 地点筛选
            min_rating: 最低评分
            is_verified: 是否认证
            is_active: 是否激活
            keyword: 关键词搜索（姓名、标题、学校等）

        Returns:
            (教师列表, 总数)
        """
        # 构建基础查询
        query = select(Resume).options(
            selectinload(Resume.subjects)
        )
        count_query = select(func.count(Resume.id))

        # 应用筛选条件
        conditions = []

        if is_active is not None:
            conditions.append(Resume.is_active == is_active)

        if is_verified is not None:
            conditions.append(Resume.is_verified == is_verified)

        if min_rating is not None:
            conditions.append(Resume.rating >= min_rating)

        if location:
            conditions.append(Resume.location.ilike(f"%{location}%"))

        if subject:
            # 通过科目名称筛选
            query = query.join(Resume.subjects)
            count_query = count_query.join(Resume.subjects)
            conditions.append(Subject.name.ilike(f"%{subject}%"))

        if keyword:
            keyword_filter = or_(
                Resume.name.ilike(f"%{keyword}%"),
                Resume.title.ilike(f"%{keyword}%"),
                Resume.school.ilike(f"%{keyword}%"),
                Resume.slogan.ilike(f"%{keyword}%"),
            )
            conditions.append(keyword_filter)

        if conditions:
            query = query.where(and_(*conditions))
            count_query = count_query.where(and_(*conditions))

        # 获取总数
        total_result = await self.db.execute(count_query)
        total = total_result.scalar() or 0

        # 分页
        offset = (page - 1) * page_size
        query = query.order_by(desc(Resume.is_verified), desc(Resume.rating), desc(Resume.updated_at))
        query = query.offset(offset).limit(page_size)

        # 执行查询
        result = await self.db.execute(query)
        resumes = result.scalars().all()

        # 转换为响应模型
        teachers = []
        for resume in resumes:
            teachers.append(TeacherListItem(
                id=resume.id,
                user_id=resume.user_id,
                name=resume.name,
                title=resume.title,
                slogan=resume.slogan,
                location=resume.location,
                school=resume.school,
                experience=resume.experience,
                students=resume.students,
                rating=resume.rating,
                rating_count=resume.rating_count,
                rating_text=resume.rating_text,
                photo_url=resume.photo_url,
                hourly_rate=resume.hourly_rate,
                subjects=[s.name for s in resume.subjects],
                is_verified=resume.is_verified,
            ))

        return teachers, total

    async def get_teacher_by_id(self, teacher_id: int) -> Optional[Resume]:
        """通过ID获取教师详情"""
        query = select(Resume).where(Resume.id == teacher_id).options(
            selectinload(Resume.subjects),
            selectinload(Resume.teaching_methods),
            selectinload(Resume.advantages),
            selectinload(Resume.certificates),
            selectinload(Resume.services),
            selectinload(Resume.teaching_cases),
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_teacher_by_user_id(self, user_id: int) -> Optional[Resume]:
        """通过用户ID获取教师简历"""
        query = select(Resume).where(Resume.user_id == user_id).options(
            selectinload(Resume.subjects),
            selectinload(Resume.teaching_methods),
            selectinload(Resume.advantages),
            selectinload(Resume.certificates),
            selectinload(Resume.services),
            selectinload(Resume.teaching_cases),
            selectinload(Resume.uploaded_files),
        )
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def create_resume(self, data: ResumeCreate) -> Resume:
        """创建教师简历"""
        # 检查是否已存在
        existing = await self.get_teacher_by_user_id(data.user_id)
        if existing:
            raise ValueError("简历已存在")

        # 获取关联对象
        subjects = []
        if data.subject_ids:
            result = await self.db.execute(
                select(Subject).where(Subject.id.in_(data.subject_ids))
            )
            subjects = list(result.scalars().all())

        methods = []
        if data.method_ids:
            result = await self.db.execute(
                select(TeachingMethod).where(TeachingMethod.id.in_(data.method_ids))
            )
            methods = list(result.scalars().all())

        advantages = []
        if data.advantage_ids:
            result = await self.db.execute(
                select(Advantage).where(Advantage.id.in_(data.advantage_ids))
            )
            advantages = list(result.scalars().all())

        certificates = []
        if data.certificate_ids:
            result = await self.db.execute(
                select(Certificate).where(Certificate.id.in_(data.certificate_ids))
            )
            certificates = list(result.scalars().all())

        services = []
        if data.service_ids:
            result = await self.db.execute(
                select(Service).where(Service.id.in_(data.service_ids))
            )
            services = list(result.scalars().all())

        # 创建简历
        resume = Resume(
            user_id=data.user_id,
            name=data.name,
            title=data.title,
            slogan=data.slogan,
            location=data.location,
            school=data.school,
            major=data.major,
            degree=data.degree,
            experience=data.experience,
            students=data.students,
            rating=data.rating,
            rating_text=data.rating_text,
            photo_url=data.photo_url,
            bio=data.bio,
            hourly_rate=data.hourly_rate,
            is_active=data.is_active,
        )
        resume.subjects = subjects
        resume.teaching_methods = methods
        resume.advantages = advantages
        resume.certificates = certificates
        resume.services = services

        self.db.add(resume)
        await self.db.commit()
        await self.db.refresh(resume)

        return resume

    async def update_resume(self, user_id: int, data: ResumeUpdate) -> Optional[Resume]:
        """更新教师简历"""
        resume = await self.get_teacher_by_user_id(user_id)
        if not resume:
            return None

        # 更新基础字段
        update_data = data.model_dump(exclude_unset=True)

        # 处理关联字段
        relation_fields = ['subject_ids', 'method_ids', 'advantage_ids', 'certificate_ids', 'service_ids']

        for field in relation_fields:
            if field in update_data:
                ids = update_data.pop(field)
                if ids is not None:
                    await self._update_relation(resume, field, ids)

        # 更新基础字段
        for key, value in update_data.items():
            if hasattr(resume, key):
                setattr(resume, key, value)

        resume.updated_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(resume)

        # 重新加载完整数据
        return await self.get_teacher_by_user_id(user_id)

    async def _update_relation(self, resume: Resume, field: str, ids: List[int]) -> None:
        """更新关联关系"""
        relation_map = {
            'subject_ids': (resume.subjects, Subject),
            'method_ids': (resume.teaching_methods, TeachingMethod),
            'advantage_ids': (resume.advantages, Advantage),
            'certificate_ids': (resume.certificates, Certificate),
            'service_ids': (resume.services, Service),
        }

        if field in relation_map:
            relation_list, model_class = relation_map[field]

            if ids:
                result = await self.db.execute(
                    select(model_class).where(model_class.id.in_(ids))
                )
                related_objects = list(result.scalars().all())
                relation_list.clear()
                relation_list.extend(related_objects)
            else:
                relation_list.clear()

    async def increment_view_count(self, teacher_id: int) -> None:
        """增加浏览次数"""
        resume = await self.get_teacher_by_id(teacher_id)
        if resume:
            resume.view_count += 1
            await self.db.commit()

    async def increment_contact_count(self, teacher_id: int) -> None:
        """增加联系次数"""
        resume = await self.get_teacher_by_id(teacher_id)
        if resume:
            resume.contact_count += 1
            await self.db.commit()

    async def get_teacher_stats(self, user_id: int) -> TeacherStatsResponse:
        """获取教师统计"""
        resume = await self.get_teacher_by_user_id(user_id)
        if not resume:
            return TeacherStatsResponse()

        # 获取收藏数
        favorites_result = await self.db.execute(
            select(func.count(Favorite.id)).where(Favorite.teacher_id == resume.id)
        )
        total_favorites = favorites_result.scalar() or 0

        # 获取案例数
        cases_result = await self.db.execute(
            select(func.count(TeachingCase.id)).where(TeachingCase.resume_id == resume.id)
        )
        total_cases = cases_result.scalar() or 0

        # 计算本月的浏览和联系数（简化版，实际需要访问日志表）
        monthly_views = resume.view_count // 2  # 简化估算
        monthly_contacts = resume.contact_count // 2  # 简化估算

        return TeacherStatsResponse(
            total_views=resume.view_count,
            total_contacts=resume.contact_count,
            total_favorites=total_favorites,
            total_cases=total_cases,
            monthly_views=monthly_views,
            monthly_contacts=monthly_contacts,
        )

    async def add_teaching_case(
        self, user_id: int, case_data: dict
    ) -> Optional[TeachingCase]:
        """添加教学案例"""
        resume = await self.get_teacher_by_user_id(user_id)
        if not resume:
            return None

        # 获取最大排序号
        result = await self.db.execute(
            select(func.max(TeachingCase.sort_order))
            .where(TeachingCase.resume_id == resume.id)
        )
        max_order = result.scalar() or 0

        case = TeachingCase(
            resume_id=resume.id,
            title=case_data.get('title'),
            description=case_data.get('description'),
            subject=case_data.get('subject'),
            student_info=case_data.get('student_info'),
            duration=case_data.get('duration'),
            result=case_data.get('result'),
            images=case_data.get('images', []),
            sort_order=case_data.get('sort_order', max_order + 1),
        )
        self.db.add(case)
        await self.db.commit()
        await self.db.refresh(case)
        return case

    async def update_teaching_case(
        self, user_id: int, case_id: int, case_data: dict
    ) -> Optional[TeachingCase]:
        """更新教学案例"""
        resume = await self.get_teacher_by_user_id(user_id)
        if not resume:
            return None

        result = await self.db.execute(
            select(TeachingCase).where(
                TeachingCase.id == case_id,
                TeachingCase.resume_id == resume.id
            )
        )
        case = result.scalar_one_or_none()
        if not case:
            return None

        for key, value in case_data.items():
            if hasattr(case, key) and value is not None:
                setattr(case, key, value)

        case.updated_at = datetime.utcnow()
        await self.db.commit()
        await self.db.refresh(case)
        return case

    async def delete_teaching_case(self, user_id: int, case_id: int) -> bool:
        """删除教学案例"""
        resume = await self.get_teacher_by_user_id(user_id)
        if not resume:
            return False

        result = await self.db.execute(
            select(TeachingCase).where(
                TeachingCase.id == case_id,
                TeachingCase.resume_id == resume.id
            )
        )
        case = result.scalar_one_or_none()
        if not case:
            return False

        await self.db.delete(case)
        await self.db.commit()
        return True

    async def search_teachers(
        self, keyword: str, page: int = 1, page_size: int = 10
    ) -> Tuple[List[TeacherListItem], int]:
        """搜索教师"""
        return await self.get_all_teachers(
            page=page,
            page_size=page_size,
            keyword=keyword,
            is_active=True,
        )

    async def delete_resume(self, user_id: int) -> bool:
        """删除教师简历"""
        resume = await self.get_teacher_by_user_id(user_id)
        if not resume:
            return False

        await self.db.delete(resume)
        await self.db.commit()
        return True
