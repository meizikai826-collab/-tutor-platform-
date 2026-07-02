"""
Upload Routes
文件上传 API 路由
"""
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.dependencies import CurrentUser, get_current_teacher
from app.services.upload import UploadService
from app.schemas.teacher import UploadedFileResponse


router = APIRouter(prefix="/api/v1/upload", tags=["上传"])


@router.post("/image", response_model=UploadedFileResponse)
async def upload_single_image(
    file: UploadFile = File(..., description="图片文件"),
    file_type: str = Query("photo", description="文件类型: photo, case_image, certificate"),
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """
    上传单张图片

    - **file**: 图片文件 (JPEG, PNG, GIF, WebP)
    - **file_type**: 文件类型
      - `photo`: 头像照片
      - `case_image`: 案例图片
      - `certificate`: 证书图片
    """
    service = UploadService(db)

    # 验证文件类型
    is_valid, error_msg = service.validate_file(file)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )

    # 验证文件大小
    is_valid, error_msg = await service.validate_file_size(file)
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )

    # 生成存储文件名
    stored_name = service.generate_stored_name(file.filename or "unknown", file_type)

    # 保存文件
    success, result = await service.save_file(file, stored_name)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=result
        )

    # 获取文件大小
    await file.seek(0)
    content = await file.read()
    file_size = len(content)

    # 创建文件记录
    uploaded_file = await service.create_file_record(
        user_id=current_user.user_id,
        file_type=file_type,
        original_name=file.filename or "unknown",
        stored_name=stored_name,
        file_path=result,
        file_size=file_size,
        mime_type=file.content_type,
    )

    return UploadedFileResponse.model_validate(uploaded_file)


@router.post("/images", response_model=List[UploadedFileResponse])
async def upload_multiple_images(
    files: List[UploadFile] = File(..., description="多个图片文件"),
    file_type: str = Query("case_image", description="文件类型: photo, case_image, certificate"),
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """
    上传多张图片

    - **files**: 图片文件列表 (最多9张, JPEG, PNG, GIF, WebP)
    - **file_type**: 文件类型
    """
    # 限制最多9张图片
    if len(files) > 9:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="最多只能上传9张图片"
        )

    service = UploadService(db)
    results = []

    for file in files:
        # 验证文件类型
        is_valid, error_msg = service.validate_file(file)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"文件 {file.filename}: {error_msg}"
            )

        # 验证文件大小
        is_valid, error_msg = await service.validate_file_size(file)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"文件 {file.filename}: {error_msg}"
            )

        # 生成存储文件名
        stored_name = service.generate_stored_name(file.filename or "unknown", file_type)

        # 保存文件
        success, result = await service.save_file(file, stored_name)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"文件 {file.filename}: {result}"
            )

        # 获取文件大小
        await file.seek(0)
        content = await file.read()
        file_size = len(content)

        # 创建文件记录
        uploaded_file = await service.create_file_record(
            user_id=current_user.user_id,
            file_type=file_type,
            original_name=file.filename or "unknown",
            stored_name=stored_name,
            file_path=result,
            file_size=file_size,
            mime_type=file.content_type,
        )

        results.append(UploadedFileResponse.model_validate(uploaded_file))

    return results


@router.delete("/{filename}")
async def delete_image(
    filename: str,
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """
    删除图片

    - **filename**: 存储文件名
    """
    service = UploadService(db)

    success, message = await service.delete_file_record(filename, current_user.user_id)

    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=message
        )

    return {"success": True, "message": message}


@router.get("/files", response_model=dict)
async def get_file_list(
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=50, description="每页数量"),
    file_type: Optional[str] = Query(None, description="文件类型筛选"),
    current_user: CurrentUser = Depends(get_current_teacher),
    db: AsyncSession = Depends(get_db),
):
    """
    获取文件列表

    - **page**: 页码
    - **page_size**: 每页数量
    - **file_type**: 文件类型筛选 (photo, case_image, certificate)
    """
    service = UploadService(db)

    files, total = await service.get_user_files(
        user_id=current_user.user_id,
        page=page,
        page_size=page_size,
        file_type=file_type,
    )

    total_pages = (total + page_size - 1) // page_size if total > 0 else 0

    return {
        "items": [UploadedFileResponse.model_validate(f) for f in files],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }
