// backend/services/business-service/src/controllers/upload.controller.js
const path = require('path');
const fs = require('fs').promises;
const { randomUUID } = require('crypto');
const UploadedFile = require('../models/UploadedFile');

class UploadController {
  /**
   * 上传单个图片文件
   */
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

  /**
   * 批量上传图片
   */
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

  /**
   * 删除图片
   */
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
}

const uploadController = new UploadController();

// 绑定所有方法的上下文
const boundController = {};
Object.getOwnPropertyNames(Object.getPrototypeOf(uploadController))
  .filter(method => method !== 'constructor' && typeof uploadController[method] === 'function')
  .forEach(method => {
    boundController[method] = uploadController[method].bind(uploadController);
  });

module.exports = boundController;
