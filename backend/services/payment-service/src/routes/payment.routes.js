// backend/services/payment-service/src/routes/payment.routes.js
const express = require('express');
const router = express.Router();
const paymentController = require('../controllers/payment.controller');
const authMiddleware = require('../middleware/auth');

// 所有路由都需要认证
router.use(authMiddleware);

// 支付相关路由
router.post('/payments/create', paymentController.createPaymentOrder);
router.get('/payments/history', paymentController.getPaymentHistory);
router.get('/payments/:id', paymentController.getPaymentStatus);
router.post('/payments/callback', paymentController.paymentCallback);
router.post('/payments/simulate', paymentController.simulatePayment);

module.exports = router;
