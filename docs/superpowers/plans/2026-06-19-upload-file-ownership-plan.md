# 上传文件用户隔离实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 实现上传文件的用户归属记录和权限控制

**Architecture:** 新建 uploaded_files 表记录文件归属，在上传/删除/查询接口中添加认证和权限验证，删除简历时级联删除关联图片

**Tech Stack:** Node.js, PostgreSQL, Express, multer

---

## 文件结构

| 文件 | 操作 | 职责 |
|------|------|------|
| `business-service/src/models/UploadedFile.js` | 新建 | 文件表模型 |
| `business-service/src/controllers/upload.controller.js` | 修改 | 上传/删除/列表接口 |
| `business-service/src/routes/upload.routes.js` | 修改 | 添加认证中间件 |
| `business-service/src/routes/resume.routes.js` | 修改 | 添加认证中间件 |
| `business-service/src/controllers/resume.controller.js` | 修改 | 实现删除简历功能 |
| `deploy/init-db.sql` | 修改 | 添加表结构 |

---

## Task 1: 创建数据库表

**Files:**
- Modify: `deploy/init-db.sql`

- [ ] **Step 1: 添加 uploaded_files 表结构**

在 `deploy/init-db.sql` 末尾添加：

```sql
-- 上传文件记录表
CREATE TABLE IF NOT EXISTS uploaded_files (
    id SERIAL PRIMARY KEY,
    user_id INT NOT NULL,
    filename VARCHAR(255) NOT NULL,
    original_name VARCHAR(255),
    file_type VARCHAR(50) DEFAULT 'image',
    file_size INT,
    resume_id INT,
    teaching_case_id INT,
    uploaded_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_uploaded_files_user_id ON uploaded_files(user_id);
CREATE INDEX IF NOT EXISTS idx_uploaded_files_resume_id ON uploaded_files(resume_id);
CREATE INDEX IF NOT EXISTS idx_uploaded_files_filename ON uploaded_files(filename);
```

- [ ] **Step 2: 提交**

```bash
git add deploy/init-db.sql
git commit -m "feat: add uploaded_files table for file ownership tracking"
```

---

## Task 2: 创建 UploadedFile 模型

**Files:**
- Create: `business-service/src/models/UploadedFile.js`

- [ ] **Step 1: 创建模型文件**

```javascript
// business-service/src/models/UploadedFile.js
const { pool } = require('../config/database');

class UploadedFile {
  /**
   * 创建文件记录
   */
  static async create({ userId, filename, originalName, fileType, fileSize, resumeId, teachingCaseId }) {
    const result = await pool.query(
      `INSERT INTO uploaded_files (user_id, filename, original_name, file_type, file_size, resume_id, teaching_case_id)
       VALUES ($1, $2, $3, $4, $5, $6, $7)
       RETURNING *`,
      [userId, filename, originalName, fileType || 'image', fileSize, resumeId, teachingCaseId]
    );
    return result.rows[0];
  }

  /**
   * 根据文件名查询
   */
  static async findByFilename(filename) {
    const result = await pool.query(
      'SELECT * FROM uploaded_files WHERE filename = $1',
      [filename]
    );
    return result.rows[0];
  }

  /**
   * 查询用户的所有文件（分页）
   */
  static async findByUserId(userId, page = 1, limit = 20) {
    const offset = (page - 1) * limit;

    const countResult = await pool.query(
      'SELECT COUNT(*) FROM uploaded_files WHERE user_id = $1',
      [userId]
    );
    const total = parseInt(countResult.rows[0]?.count || '0');

    const result = await pool.query(
      `SELECT id, filename, original_name, file_type, file_size, uploaded_at
       FROM uploaded_files WHERE user_id = $1
       ORDER BY uploaded_at DESC
       LIMIT $2 OFFSET $3`,
      [userId, limit, offset]
    );

    return {
      files: result.rows,
      pagination: {
        page,
        limit,
        total,
        totalPages: Math.ceil(total / limit)
      }
    };
  }

  /**
   * 根据简历ID查询所有文件
   */
  static async findByResumeId(resumeId) {
    const result = await pool.query(
      'SELECT * FROM uploaded_files WHERE resume_id = $1',
      [resumeId]
    );
    return result.rows;
  }

  /**
   * 更新文件的简历关联
   */
  static async updateResumeId(id, resumeId) {
    await pool.query(
      'UPDATE uploaded_files SET resume_id = $1 WHERE id = $2',
      [resumeId, id]
    );
  }

  /**
   * 删除文件记录
   */
  static async delete(id) {
    await pool.query('DELETE FROM uploaded_files WHERE id = $1', [id]);
  }

  /**
   * 根据文件名删除
   */
  static async deleteByFilename(filename) {
    await pool.query('DELETE FROM uploaded_files WHERE filename = $1', [filename]);
  }

  /**
   * 批量删除
   */
  static async deleteMany(ids) {
    if (!ids.length) return;
    await pool.query(
      `DELETE FROM uploaded_files WHERE id = ANY($1)`,
      [ids]
    );
  }
}

module.exports = UploadedFile;
```

- [ ] **Step 2: 提交**

```bash
git add business-service/src/models/UploadedFile.js
git commit -m "feat: add UploadedFile model for file ownership tracking"
```

---

## Task 3: 修改上传路由添加认证

**Files:**
- Modify: `business-service/src/routes/upload.routes.js:43-64`

- [ ] **Step 1: 添加 authMiddleware 导入**

在 `const uploadController = require('../controllers/upload.controller');` 之前添加：

```javascript
const authMiddleware = require('../middleware/auth');
```

- [ ] **Step 2: 给上传和删除路由添加认证**

将：
```javascript
router.post('/image', upload.single('image'), uploadController.uploadImage);
router.post('/images', upload.array('images', 9), uploadController.uploadImages);
router.delete('/image/:filename', uploadController.deleteImage);
```

改为：
```javascript
router.post('/image', authMiddleware, upload.single('image'), uploadController.uploadImage);
router.post('/images', authMiddleware, upload.array('images', 9), uploadController.uploadImages);
router.delete('/image/:filename', authMiddleware, uploadController.deleteImage);
```

- [ ] **Step 3: 添加文件列表路由**

在 `module.exports = router;` 之前添加：

```javascript
/**
 * @route   GET /api/v1/upload/files
 * @desc    获取当前用户上传的文件列表
 * @access  Private (需要认证)
 */
router.get('/files', authMiddleware, uploadController.getFileList);
```

- [ ] **Step 4: 提交**

```bash
git add business-service/src/routes/upload.routes.js
git commit -m "feat: add auth middleware and file list route to upload routes"
```

---

## Task 4: 修改上传控制器

**Files:**
- Modify: `business-service/src/controllers/upload.controller.js`

- [ ] **Step 1: 添加 UploadedFile 导入**

在文件顶部添加：

```javascript
const UploadedFile = require('../models/UploadedFile');
```

- [ ] **Step 2: 修改 uploadImage 方法**

将整个 `uploadImage` 方法替换为：

```javascript
async uploadImage(req, res) {
  try {
    if (!req.file) {
      return res.status(400).json({
        success: false,
        error: {
          code: 'NO_FILE',
          message: '请选择要上传的图片'
        }
      });
    }

    const userId = req.user?.user_id || req.user?.id;
    if (!userId) {
      return res.status(401).json({
        success: false,
        error: {
          code: 'UNAUTHORIZED',
          message: '请先登录'
        }
      });
    }

    // 验证文件类型
    const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'];
    if (!allowedTypes.includes(req.file.mimetype)) {
      try { await fs.unlink(req.file.path); } catch (err) {}
      return res.status(400).json({
        success: false,
        error: {
          code: 'INVALID_FILE_TYPE',
          message: '只支持 JPG、PNG、GIF、WebP 格式的图片'
        }
      });
    }

    // 验证文件大小（10MB）
    const maxSize = 10 * 1024 * 1024;
    if (req.file.size > maxSize) {
      try { await fs.unlink(req.file.path); } catch (err) {}
      return res.status(400).json({
        success: false,
        error: {
          code: 'FILE_TOO_LARGE',
          message: '图片大小不能超过 10MB'
        }
      });
    }

    // 生成唯一文件名
    const ext = path.extname(req.file.originalname);
    const filename = `${randomUUID()}${ext}`;
    const uploadPath = path.join(__dirname, '../../uploads', filename);

    // 移动文件到 uploads 目录
    await fs.rename(req.file.path, uploadPath);

    // 记录到数据库
    const fileRecord = await UploadedFile.create({
      userId,
      filename,
      originalName: req.file.originalname,
      fileType: 'image',
      fileSize: req.file.size
    });

    const baseUrl = process.env.API_BASE_URL || `${req.protocol}://${req.get('host')}`;
    const fileUrl = `${baseUrl}/uploads/${filename}`;

    res.json({
      success: true,
      data: {
        url: fileUrl,
        filename: filename,
        originalName: req.file.originalname,
        size: req.file.size,
        fileId: fileRecord.id
      }
    });
  } catch (error) {
    console.error('上传图片失败:', error);
    res.status(500).json({
      success: false,
      error: {
        code: 'UPLOAD_FAILED',
        message: error.message || '上传失败'
      }
    });
  }
}
```

- [ ] **Step 3: 修改 uploadImages 方法**

将整个 `uploadImages` 方法替换为：

```javascript
async uploadImages(req, res) {
  try {
    if (!req.files || req.files.length === 0) {
      return res.status(400).json({
        success: false,
        error: {
          code: 'NO_FILES',
          message: '请选择要上传的图片'
        }
      });
    }

    const userId = req.user?.user_id || req.user?.id;
    if (!userId) {
      return res.status(401).json({
        success: false,
        error: {
          code: 'UNAUTHORIZED',
          message: '请先登录'
        }
      });
    }

    const uploadedFiles = [];
    const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'];
    const maxSize = 10 * 1024 * 1024;

    for (const file of req.files) {
      if (!allowedTypes.includes(file.mimetype) || file.size > maxSize) {
        try { await fs.unlink(file.path); } catch (err) {}
        continue;
      }

      const ext = path.extname(file.originalname);
      const filename = `${randomUUID()}${ext}`;
      const uploadPath = path.join(__dirname, '../../uploads', filename);

      await fs.rename(file.path, uploadPath);

      const fileRecord = await UploadedFile.create({
        userId,
        filename,
        originalName: file.originalname,
        fileType: 'image',
        fileSize: file.size
      });

      const baseUrl = process.env.API_BASE_URL || `${req.protocol}://${req.get('host')}`;
      uploadedFiles.push({
        url: `${baseUrl}/uploads/${filename}`,
        filename: filename,
        originalName: file.originalname,
        size: file.size,
        fileId: fileRecord.id
      });
    }

    res.json({
      success: true,
      data: uploadedFiles
    });
  } catch (error) {
    console.error('批量上传失败:', error);
    res.status(500).json({
      success: false,
      error: {
        code: 'UPLOAD_FAILED',
        message: error.message || '上传失败'
      }
    });
  }
}
```

- [ ] **Step 4: 修改 deleteImage 方法**

将整个 `deleteImage` 方法替换为：

```javascript
async deleteImage(req, res) {
  try {
    const { filename } = req.params;
    const userId = req.user?.user_id || req.user?.id;

    if (!userId) {
      return res.status(401).json({
        success: false,
        error: {
          code: 'UNAUTHORIZED',
          message: '请先登录'
        }
      });
    }

    if (!filename) {
      return res.status(400).json({
        success: false,
        error: {
          code: 'INVALID_FILENAME',
          message: '文件名无效'
        }
      });
    }

    // 查询文件记录
    const fileRecord = await UploadedFile.findByFilename(filename);

    if (!fileRecord) {
      return res.status(404).json({
        success: false,
        error: {
          code: 'FILE_NOT_FOUND',
          message: '文件不存在'
        }
      });
    }

    // 验证权限：只有上传者才能删除
    if (fileRecord.user_id !== userId) {
      return res.status(403).json({
        success: false,
        error: {
          code: 'FORBIDDEN',
          message: '无权删除此文件'
        }
      });
    }

    const filepath = path.join(__dirname, '../../uploads', filename);

    // 删除物理文件
    try {
      await fs.unlink(filepath);
    } catch (err) {
      console.error('删除物理文件失败:', err);
    }

    // 删除数据库记录
    await UploadedFile.deleteByFilename(filename);

    res.json({
      success: true,
      message: '删除成功'
    });
  } catch (error) {
    console.error('删除图片失败:', error);
    res.status(500).json({
      success: false,
      error: {
        code: 'DELETE_FAILED',
        message: error.message || '删除失败'
      }
    });
  }
}
```

- [ ] **Step 5: 添加 getFileList 方法**

在 `deleteImage` 方法之后、`uploadController` 实例创建之前添加：

```javascript
/**
 * 获取当前用户上传的文件列表
 */
async getFileList(req, res) {
  try {
    const userId = req.user?.user_id || req.user?.id;

    if (!userId) {
      return res.status(401).json({
        success: false,
        error: {
          code: 'UNAUTHORIZED',
          message: '请先登录'
        }
      });
    }

    const { page = 1, limit = 20 } = req.query;
    const baseUrl = process.env.API_BASE_URL || `${req.protocol}://${req.get('host')}`;

    const result = await UploadedFile.findByUserId(
      parseInt(userId),
      parseInt(page),
      parseInt(limit)
    );

    const files = result.files.map(f => ({
      id: f.id,
      filename: f.filename,
      originalName: f.original_name,
      size: f.file_size,
      url: `${baseUrl}/uploads/${f.filename}`,
      uploadedAt: f.uploaded_at
    }));

    res.json({
      success: true,
      data: {
        files,
        pagination: result.pagination
      }
    });
  } catch (error) {
    console.error('获取文件列表失败:', error);
    res.status(500).json({
      success: false,
      error: {
        code: 'GET_LIST_FAILED',
        message: error.message || '获取文件列表失败'
      }
    });
  }
}
```

- [ ] **Step 6: 更新绑定**

修改文件末尾的绑定代码，确保包含新方法：

```javascript
const uploadController = new UploadController();

const boundController = {};
Object.getOwnPropertyNames(Object.getPrototypeOf(uploadController))
  .filter(method => method !== 'constructor' && typeof uploadController[method] === 'function')
  .forEach(method => {
    boundController[method] = uploadController[method].bind(uploadController);
  });

module.exports = boundController;
```

- [ ] **Step 7: 提交**

```bash
git add business-service/src/controllers/upload.controller.js
git commit -m "feat: add user ownership tracking and permission check to upload controller"
```

---

## Task 5: 实现删除简历功能

**Files:**
- Modify: `business-service/src/routes/resume.routes.js`
- Modify: `business-service/src/controllers/resume.controller.js`

- [ ] **Step 1: 添加 authMiddleware 到简历路由**

在 `resume.routes.js` 中：

```javascript
const express = require('express');
const router = express.Router();
const resumeController = require('../controllers/resume.controller');
const authMiddleware = require('../middleware/auth');

// 简历相关路由
router.get('/resumes/me', resumeController.getMyResume);
router.post('/resumes', resumeController.createResume);
router.put('/resumes/:id', authMiddleware, resumeController.updateResume);
router.delete('/resumes/:id', authMiddleware, resumeController.deleteResume);

// 简历导出
router.post('/export-resume', resumeController.exportResume);
```

- [ ] **Step 2: 添加删除简历需要的导入**

在 `resume.controller.js` 顶部添加：

```javascript
const UploadedFile = require('../models/UploadedFile');
const fs = require('fs').promises;
```

- [ ] **Step 3: 实现 deleteResume 方法**

将 `deleteResume` 方法替换为：

```javascript
async deleteResume(req, res) {
  const client = await pool.connect();
  try {
    const { id } = req.params;
    const userId = req.user?.user_id || req.user?.id;

    if (!userId) {
      return res.status(401).json({
        success: false,
        error: {
          code: 'UNAUTHORIZED',
          message: '请先登录'
        }
      });
    }

    // 查询简历
    const resumeResult = await client.query(
      'SELECT * FROM resumes WHERE id = $1',
      [id]
    );

    if (!resumeResult.rows.length) {
      return res.status(404).json({
        success: false,
        error: {
          code: 'RESUME_NOT_FOUND',
          message: '简历不存在'
        }
      });
    }

    const resume = resumeResult.rows[0];

    // 验证权限：只有简历所有者才能删除
    if (resume.user_id !== userId) {
      return res.status(403).json({
        success: false,
        error: {
          code: 'FORBIDDEN',
          message: '无权删除此简历'
        }
      });
    }

    await client.query('BEGIN');

    // 1. 查询该简历关联的案例图片
    const casesResult = await client.query(
      'SELECT id FROM teaching_cases WHERE resume_id = $1',
      [resumeId || id]
    );
    const caseIds = casesResult.rows.map(r => r.id);

    // 2. 查询 uploaded_files 中关联的文件
    const filesResult = await client.query(
      `SELECT filename FROM uploaded_files
       WHERE resume_id = $1 OR teaching_case_id = ANY($2)`,
      [id, caseIds]
    );

    // 3. 删除物理文件
    for (const file of filesResult.rows) {
      const filepath = path.join(UPLOADS_DIR, file.filename);
      try {
        await fs.unlink(filepath);
        console.log('已删除文件:', filepath);
      } catch (err) {
        console.error('删除文件失败:', err);
      }
    }

    // 4. 删除 uploaded_files 记录
    await client.query(
      `DELETE FROM uploaded_files
       WHERE resume_id = $1 OR teaching_case_id = ANY($2)`,
      [id, caseIds]
    );

    // 5. 删除 teaching_cases 记录
    await client.query('DELETE FROM teaching_cases WHERE resume_id = $1', [id]);

    // 6. 删除其他关联表数据（根据实际需要添加）
    await client.query('DELETE FROM subjects WHERE resume_id = $1', [id]);
    await client.query('DELETE FROM teaching_methods WHERE resume_id = $1', [id]);
    await client.query('DELETE FROM advantages WHERE resume_id = $1', [id]);
    await client.query('DELETE FROM certificates WHERE resume_id = $1', [id]);
    await client.query('DELETE FROM services WHERE resume_id = $1', [id]);

    // 7. 删除 resumes 记录
    await client.query('DELETE FROM resumes WHERE id = $1', [id]);

    await client.query('COMMIT');

    console.log('简历删除成功, ID:', id);

    res.json({
      success: true,
      message: '删除成功'
    });
  } catch (error) {
    await client.query('ROLLBACK');
    console.error('删除简历失败:', error);
    res.status(500).json({
      success: false,
      error: {
        code: 'DELETE_RESUME_FAILED',
        message: error.message || '删除简历失败'
      }
    });
  } finally {
    client.release();
  }
}
```

- [ ] **Step 4: 提交**

```bash
git add business-service/src/routes/resume.routes.js business-service/src/controllers/resume.controller.js
git commit -m "feat: implement delete resume with cascade file deletion"
```

---

## Task 6: 测试

- [ ] **Step 1: 重启服务**

```bash
taskkill /F /IM node.exe
cd backend/services/auth-service && npm start &
cd backend/services/business-service && npm start &
cd backend/services/payment-service && npm start &
```

- [ ] **Step 2: 测试上传接口（需先登录获取 token）**

```bash
# 1. 登录获取 token
TOKEN=$(curl -s -X POST http://localhost:3001/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"test@test.com","password":"password"}' | jq -r '.data.token')

# 2. 上传图片
curl -X POST http://localhost:3002/api/v1/upload/image \
  -H "Authorization: Bearer $TOKEN" \
  -F "image=@test.jpg"

# 3. 验证返回包含 fileId
```

- [ ] **Step 3: 测试权限隔离**

```bash
# 用用户 A 上传，获取 filename
curl -X POST http://localhost:3002/api/v1/upload/image \
  -H "Authorization: Bearer $TOKEN_A" \
  -F "image=@test.jpg"

# 用用户 B 尝试删除（应该失败）
curl -X DELETE http://localhost:3002/api/v1/upload/image/test.jpg \
  -H "Authorization: Bearer $TOKEN_B"
# 预期: {"success": false, "error": {"code": "FORBIDDEN"}}

# 用用户 A 删除（应该成功）
curl -X DELETE http://localhost:3002/api/v1/upload/image/test.jpg \
  -H "Authorization: Bearer $TOKEN_A"
# 预期: {"success": true}
```

- [ ] **Step 4: 测试文件列表**

```bash
curl http://localhost:3002/api/v1/upload/files \
  -H "Authorization: Bearer $TOKEN"
# 预期: 返回当前用户的文件列表
```

---

## 验证清单

- [ ] 上传图片后数据库有 uploaded_files 记录
- [ ] 上传图片返回 fileId
- [ ] 用户 A 无法删除用户 B 的文件
- [ ] 删除简历时关联图片同时删除
- [ ] 文件列表只返回当前用户的文件
