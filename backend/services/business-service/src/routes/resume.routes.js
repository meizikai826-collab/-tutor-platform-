// backend/services/business-service/src/routes/resume.routes.js
const express = require('express');
const router = express.Router();
const resumeController = require('../controllers/resume.controller');
const authMiddleware = require('../middleware/auth');

// 简历相关路由（都需要认证）
router.get('/resumes/me', authMiddleware, resumeController.getMyResume);
router.post('/resumes', authMiddleware, resumeController.createResume);
router.put('/resumes/:id', authMiddleware, resumeController.updateResume);
router.delete('/resumes/:id', authMiddleware, resumeController.deleteResume);

// 简历导出
router.post('/export-resume', resumeController.exportResume);

module.exports = router;
