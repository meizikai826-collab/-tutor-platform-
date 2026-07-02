# 上传文件用户隔离设计

## 背景

当前系统上传图片功能没有记录用户归属，也没有权限验证。需要添加用户隔离，确保：
1. 追踪每张图片是谁上传的
2. 用户只能删除自己上传的文件
3. 删除简历时级联删除关联图片

## 数据库设计

### 新建表：uploaded_files

```sql
CREATE TABLE uploaded_files (
  id SERIAL PRIMARY KEY,
  user_id INT NOT NULL,
  filename VARCHAR(255) NOT NULL,
  original_name VARCHAR(255),
  file_type VARCHAR(50) DEFAULT 'image',
  file_size INT,
  resume_id INT,                    -- 可选：关联简历
  teaching_case_id INT,             -- 可选：关联教学案例
  uploaded_at TIMESTAMP DEFAULT NOW(),
  FOREIGN KEY (user_id) REFERENCES users(id)
);

-- 索引
CREATE INDEX idx_uploaded_files_user_id ON uploaded_files(user_id);
CREATE INDEX idx_uploaded_files_resume_id ON uploaded_files(resume_id);
CREATE INDEX idx_uploaded_files_filename ON uploaded_files(filename);
```

## 接口设计

### 1. POST /api/v1/upload/image

**认证**：需要登录

**请求**：
- FormData: file (图片文件)

**响应**：
```json
{
  "success": true,
  "data": {
    "url": "/uploads/xxx.jpg",
    "filename": "xxx.jpg",
    "originalName": "原始文件名.jpg",
    "size": 102400,
    "fileId": 1
  }
}
```

**逻辑**：
1. 验证用户登录
2. 保存文件到 uploads 目录
3. 写入 uploaded_files 表（user_id = 当前用户）

### 2. DELETE /api/v1/upload/image/:filename

**认证**：需要登录

**响应**：
```json
{
  "success": true,
  "message": "删除成功"
}
```

**错误响应**：
```json
{
  "success": false,
  "error": {
    "code": "NOT_FOUND",
    "message": "文件不存在"
  }
}
```

**逻辑**：
1. 查询文件记录
2. 验证 user_id 匹配当前用户
3. 删除物理文件
4. 删除 uploaded_files 记录

### 3. GET /api/v1/upload/files

**认证**：需要登录

**查询参数**：
- page: 页码（默认1）
- limit: 每页数量（默认20）

**响应**：
```json
{
  "success": true,
  "data": {
    "files": [
      {
        "id": 1,
        "filename": "xxx.jpg",
        "originalName": "原始文件名.jpg",
        "size": 102400,
        "url": "/uploads/xxx.jpg",
        "uploadedAt": "2026-06-19T10:00:00Z"
      }
    ],
    "pagination": {
      "page": 1,
      "limit": 20,
      "total": 50,
      "totalPages": 3
    }
  }
}
```

### 4. DELETE /api/v1/resumes/:id

**认证**：需要登录

**响应**：
```json
{
  "success": true,
  "message": "删除成功"
}
```

**逻辑**：
1. 查询简历，确认存在
2. 验证简历的 user_id 匹配当前用户
3. 查询该简历关联的案例图片（从 uploaded_files）
4. 删除物理文件
5. 删除 uploaded_files 记录
6. 删除 teaching_cases 记录
7. 删除 resumes 记录

## 文件修改清单

### 新建文件

- `backend/services/business-service/src/models/UploadedFile.js` - 文件表模型

### 修改文件

- `backend/services/business-service/src/routes/upload.routes.js` - 添加 authMiddleware
- `backend/services/business-service/src/controllers/upload.controller.js` - 记录 user_id，添加列表查询
- `backend/services/business-service/src/routes/resume.routes.js` - 添加 authMiddleware
- `backend/services/business-service/src/controllers/resume.controller.js` - 实现 deleteResume

## 测试计划

1. 上传图片，记录 user_id
2. 用 A 用户上传，验证 A 能删除、B 不能删除
3. 删除简历，验证关联图片都被删除
4. 查询文件列表，只返回当前用户的文件
