// backend/services/payment-service/src/controllers/payment.controller.js
const { pool } = require('../config/database');

class PaymentController {
  /**
   * 创建支付订单
   */
  async createPaymentOrder(req, res) {
    try {
      const { parent_id, teacher_id, amount = 10.00 } = req.body;

      if (!parent_id || !teacher_id) {
        return res.status(400).json({
          success: false,
          error: {
            code: 'INVALID_INPUT',
            message: '缺少必需字段：parent_id 和 teacher_id'
          }
        });
      }

      // 生成订单ID
      const orderId = `ORD${Date.now()}${Math.random().toString(36).substring(2, 8).toUpperCase()}`;

      // 插入订单记录
      const result = await pool.query(
        `INSERT INTO payment_orders (id, parent_id, teacher_id, amount, status)
         VALUES ($1, $2, $3, $4, 'pending')
         RETURNING *`,
        [orderId, parent_id, teacher_id, amount]
      );

      res.status(201).json({
        success: true,
        data: {
          orderId: result.rows[0].id,
          amount: result.rows[0].amount,
          status: result.rows[0].status
        }
      });
    } catch (error) {
      console.error('创建支付订单失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'CREATE_ORDER_FAILED',
          message: '创建支付订单失败'
        }
      });
    }
  }

  /**
   * 查询订单状态
   */
  async getPaymentStatus(req, res) {
    try {
      const { id } = req.params;

      const result = await pool.query(
        `SELECT po.*,
                u_parent.username as parent_name,
                u_teacher.username as teacher_name
         FROM payment_orders po
         LEFT JOIN users u_parent ON po.parent_id = u_parent.id
         LEFT JOIN users u_teacher ON po.teacher_id = u_teacher.id
         WHERE po.id = $1`,
        [id]
      );

      if (!result.rows.length) {
        return res.status(404).json({
          success: false,
          error: {
            code: 'ORDER_NOT_FOUND',
            message: '订单不存在'
          }
        });
      }

      res.json({
        success: true,
        data: result.rows[0]
      });
    } catch (error) {
      console.error('查询订单状态失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'GET_ORDER_FAILED',
          message: '查询订单状态失败'
        }
      });
    }
  }

  /**
   * 支付回调处理
   */
  async paymentCallback(req, res) {
    try {
      const { order_id, transaction_id, status } = req.body;

      // 更新订单状态
      const result = await pool.query(
        `UPDATE payment_orders
         SET status = $1, transaction_id = $2, paid_at = CURRENT_TIMESTAMP
         WHERE id = $3
         RETURNING *`,
        [status === 'success' ? 'success' : 'failed', transaction_id, order_id]
      );

      if (!result.rows.length) {
        return res.status(404).json({
          success: false,
          error: {
            code: 'ORDER_NOT_FOUND',
            message: '订单不存在'
          }
        });
      }

      res.json({
        success: true,
        message: '支付状态已更新'
      });
    } catch (error) {
      console.error('支付回调处理失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'CALLBACK_FAILED',
          message: '支付回调处理失败'
        }
      });
    }
  }

  /**
   * 获取支付历史
   */
  async getPaymentHistory(req, res) {
    try {
      const parentId = req.user.id;
      const page = parseInt(req.query.page) || 1;
      const limit = parseInt(req.query.limit) || 20;

      const offset = (page - 1) * limit;

      const result = await pool.query(
        `SELECT po.*, u_teacher.username as teacher_name
         FROM payment_orders po
         LEFT JOIN users u_teacher ON po.teacher_id = u_teacher.id
         WHERE po.parent_id = $1
         ORDER BY po.created_at DESC
         LIMIT $2 OFFSET $3`,
        [parentId, limit, offset]
      );

      const countResult = await pool.query(
        'SELECT COUNT(*) as total FROM payment_orders WHERE parent_id = $1',
        [parentId]
      );

      res.json({
        success: true,
        data: {
          orders: result.rows,
          pagination: {
            page: page,
            limit: limit,
            total: parseInt(countResult.rows[0].total)
          }
        }
      });
    } catch (error) {
      console.error('获取支付历史失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'GET_HISTORY_FAILED',
          message: '获取支付历史失败'
        }
      });
    }
  }

  /**
   * 模拟支付（用于测试）
   */
  async simulatePayment(req, res) {
    try {
      const { order_id } = req.body;

      // 生成模拟交易ID
      const transactionId = `SIM${Date.now()}${Math.random().toString(36).substring(2, 8).toUpperCase()}`;

      // 更新订单状态
      const result = await pool.query(
        `UPDATE payment_orders
         SET status = 'success', transaction_id = $1, paid_at = CURRENT_TIMESTAMP
         WHERE id = $2
         RETURNING *`,
        [transactionId, order_id]
      );

      if (!result.rows.length) {
        return res.status(404).json({
          success: false,
          error: {
            code: 'ORDER_NOT_FOUND',
            message: '订单不存在'
          }
        });
      }

      res.json({
        success: true,
        message: '模拟支付成功',
        data: {
          orderId: result.rows[0].id,
          transactionId: transactionId,
          status: 'success'
        }
      });
    } catch (error) {
      console.error('模拟支付失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'SIMULATE_PAYMENT_FAILED',
          message: '模拟支付失败'
        }
      });
    }
  }
}

const paymentController = new PaymentController();

// 绑定所有方法的上下文
const boundController = {};
Object.getOwnPropertyNames(Object.getPrototypeOf(paymentController))
  .filter(method => method !== 'constructor' && typeof paymentController[method] === 'function')
  .forEach(method => {
    boundController[method] = paymentController[method].bind(paymentController);
  });

module.exports = boundController;