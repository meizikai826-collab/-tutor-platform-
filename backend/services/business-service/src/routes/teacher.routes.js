// backend/services/business-service/src/routes/teacher.routes.js
const express = require('express');
const router = express.Router();
const teacherController = require('../controllers/teacher.controller');
const authMiddleware = require('../middleware/auth');

// 老师相关路由
router.get('/teachers', teacherController.getAllTeachers);
router.get('/teachers/search', teacherController.searchTeachers);
router.get('/teachers/:id', teacherController.getTeacherById);
router.get('/teachers/:id/resume', teacherController.getTeacherFullResume);

// 老师个人中心路由（需要认证）
router.get('/teacher/profile', authMiddleware, teacherController.getTeacherProfile);
router.post('/teacher/profile', authMiddleware, teacherController.saveTeacherProfile);
router.get('/teacher/contacts', authMiddleware, teacherController.getTeacherContacts);
router.get('/teacher/reviews', authMiddleware, teacherController.getTeacherReviews);
router.get('/teacher/stats', authMiddleware, teacherController.getTeacherStats);

module.exports = router;
