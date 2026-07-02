// frontend/src/services/payment.service.js - 支付服务 API

import { paymentAPI } from '../utils/http';
import { API_ENDPOINTS } from '../utils/api';

/**
 * 创建支付订单
 */
export const createPaymentOrder = async (parentId, teacherId, amount = 10.00) => {
  return paymentAPI.post(API_ENDPOINTS.createPayment, {
    parent_id: parentId,
    teacher_id: teacherId,
    amount
  });
};

/**
 * 获取订单状态
 */
export const getPaymentStatus = async (orderId) => {
  return paymentAPI.get(`${API_ENDPOINTS.createPayment.replace('/create', '')}/${orderId}`);
};

/**
 * 支付回调处理
 */
export const paymentCallback = async (orderId, transactionId, status) => {
  return paymentAPI.post(API_ENDPOINTS.paymentCallback, {
    order_id: orderId,
    transaction_id: transactionId,
    status
  });
};

/**
 * 获取支付历史
 */
export const getPaymentHistory = async (parentId, page = 1, limit = 20) => {
  return paymentAPI.get(API_ENDPOINTS.paymentHistory, {
    params: { parent_id: parentId, page, limit }
  });
};

/**
 * 模拟支付（用于测试）
 */
export const simulatePayment = async (orderId) => {
  return paymentAPI.post(API_ENDPOINTS.simulatePayment, {
    order_id: orderId
  });
};

export default {
  createPaymentOrder,
  getPaymentStatus,
  paymentCallback,
  getPaymentHistory,
  simulatePayment
};