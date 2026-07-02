// backend/services/business-service/src/routes/upload.routes.js
const express = require('express');
const router = express.Router();
const multer = require('multer');
const path = require('path');
const fs = require('fs').promises;

// 确保 uploads 目录存在
const uploadsDir = path.join(__dirname, '../../uploads');
fs.mkdir(uploadsDir, { recursive: true }).catch(console.error);

// 配置 multer 存储引擎
const storage = multer.diskStorage({
  destination: function (req, file, cb) {
    cb(null, uploadsDir);
  },
  filename: function (req, file, cb) {
    // 临时文件名，上传后会重命名
    const uniqueSuffix = Date.now() + '-' + Math.round(Math.random() * 1E9);
    cb(null, 'temp-' + uniqueSuffix + path.extname(file.originalname));
  }
});

// 文件过滤器
const fileFilter = (req, file, cb) => {
  const allowedTypes = ['image/jpeg', 'image/jpg', 'image/png', 'image/gif', 'image/webp'];
  if (allowedTypes.includes(file.mimetype)) {
    cb(null, true);
  } else {
    cb(new Error('只支持 JPG、PNG、GIF、WebP 格式的图片'), false);
  }
};

// 配置 multer
const upload = multer({
  storage: storage,
  fileFilter: fileFilter,
  limits: {
    fileSize: 10 * 1024 * 1024 // 10MB
  }
});

const uploadController = require('../controllers/upload.controller');
const authMiddleware = require('../middleware/auth');

/**
 * @route   POST /api/v1/upload/image
 * @desc    上传单个图片
 * @access  Private (需要认证)
 */
router.post('/image', authMiddleware, upload.single('image'), uploadController.uploadImage);

/**
 * @route   POST /api/v1/upload/images
 * @desc    批量上传图片
 * @access  Private (需要认证)
 */
router.post('/images', authMiddleware, upload.array('images', 9), uploadController.uploadImages);

/**
 * @route   DELETE /api/v1/upload/image/:filename
 * @desc    删除图片
 * @access  Private (需要认证)
 */
router.delete('/image/:filename', authMiddleware, uploadController.deleteImage);

/**
 * @route   GET /api/v1/upload/files
 * @desc    获取当前用户上传的文件列表
 * @access  Private (需要认证)
 */
router.get('/files', authMiddleware, uploadController.getFileList);

module.exports = router;
