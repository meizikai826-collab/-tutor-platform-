// backend/services/business-service/src/routes/parent.routes.js
const express = require('express');
const router = express.Router();
const parentController = require('../controllers/parent.controller');
const authMiddleware = require('../middleware/auth');

// 所有路由都需要认证
router.use(authMiddleware);

// 获取家长统计数据
router.get('/stats', parentController.getStats);

// 获取最近联系记录
router.get('/recent-contacts', parentController.getRecentContacts);

// 获取收藏的老师列表
router.get('/favorites', parentController.getFavorites);

// 添加收藏
router.post('/favorites', parentController.addFavorite);

// 取消收藏
router.delete('/favorites/:teacherId', parentController.removeFavorite);

// 获取推荐老师
router.get('/recommended', parentController.getRecommendedTeachers);

module.exports = router;
