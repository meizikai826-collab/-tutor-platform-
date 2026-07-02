// backend/services/business-service/src/controllers/parent.controller.js
const { pool } = require('../config/database');

class ParentController {
  /**
   * 获取家长统计数据
   */
  static async getStats(req, res) {
    try {
      const parentId = req.user.id;

      // 获取联系过的老师数（从 payment_orders 查询）
      const contactsResult = await pool.query(
        'SELECT COUNT(DISTINCT teacher_id) as count FROM payment_orders WHERE parent_id = $1',
        [parentId]
      );
      const totalContacts = parseInt(contactsResult.rows[0]?.count || '0');

      // 获取已支付数
      const paidResult = await pool.query(
        `SELECT COUNT(*) as count FROM payment_orders WHERE parent_id = $1 AND status = 'success'`,
        [parentId]
      );
      const paidContacts = parseInt(paidResult.rows[0]?.count || '0');

      // 获取累计消费
      const spentResult = await pool.query(
        `SELECT COALESCE(SUM(amount), 0) as total FROM payment_orders WHERE parent_id = $1 AND status = 'success'`,
        [parentId]
      );
      const totalSpent = parseFloat(spentResult.rows[0]?.total || '0');

      res.json({
        success: true,
        data: {
          totalContacts,
          paidContacts,
          totalSpent
        }
      });
    } catch (error) {
      console.error('获取统计数据失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'GET_STATS_FAILED',
          message: '获取统计数据失败'
        }
      });
    }
  }

  /**
   * 获取最近联系记录
   */
  static async getRecentContacts(req, res) {
    try {
      const parentId = req.user.id;
      const limit = parseInt(req.query.limit) || 5;

      const result = await pool.query(
        `SELECT po.id, po.teacher_id, po.status as payment_status, po.amount as payment_amount, po.created_at,
                u.username as teacher_name
         FROM payment_orders po
         LEFT JOIN users u ON po.teacher_id = u.id
         WHERE po.parent_id = $1
         ORDER BY po.created_at DESC
         LIMIT $2`,
        [parentId, limit]
      );

      res.json({
        success: true,
        data: {
          contacts: result.rows
        }
      });
    } catch (error) {
      console.error('获取联系记录失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'GET_CONTACTS_FAILED',
          message: '获取联系记录失败'
        }
      });
    }
  }

  /**
   * 获取收藏的老师列表
   */
  static async getFavorites(req, res) {
    try {
      const parentId = req.user.id;

      const result = await pool.query(
        `SELECT f.id as favorite_id, f.created_at as favorited_at,
                u.id as teacher_id, u.username as teacher_name,
                r.name, r.title, r.rating, r.rating_text, r.location, r.slogan
         FROM favorites f
         JOIN users u ON f.teacher_id = u.id
         LEFT JOIN resumes r ON u.id = r.user_id
         WHERE f.parent_id = $1
         ORDER BY f.created_at DESC`,
        [parentId]
      );

      res.json({
        success: true,
        data: {
          favorites: result.rows
        }
      });
    } catch (error) {
      console.error('获取收藏列表失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'GET_FAVORITES_FAILED',
          message: '获取收藏列表失败'
        }
      });
    }
  }

  /**
   * 添加收藏
   */
  static async addFavorite(req, res) {
    try {
      const parentId = req.user.id;
      const { teacher_id } = req.body;

      if (!teacher_id) {
        return res.status(400).json({
          success: false,
          error: {
            code: 'INVALID_INPUT',
            message: '缺少 teacher_id'
          }
        });
      }

      // 检查是否已收藏
      const existingResult = await pool.query(
        'SELECT id FROM favorites WHERE parent_id = $1 AND teacher_id = $2',
        [parentId, teacher_id]
      );

      if (existingResult.rows.length > 0) {
        return res.status(400).json({
          success: false,
          error: {
            code: 'ALREADY_FAVORITED',
            message: '已经收藏过该老师'
          }
        });
      }

      // 添加收藏
      const result = await pool.query(
        'INSERT INTO favorites (parent_id, teacher_id) VALUES ($1, $2) RETURNING *',
        [parentId, teacher_id]
      );

      res.status(201).json({
        success: true,
        data: {
          favorite_id: result.rows[0].id
        }
      });
    } catch (error) {
      console.error('添加收藏失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'ADD_FAVORITE_FAILED',
          message: '添加收藏失败'
        }
      });
    }
  }

  /**
   * 取消收藏
   */
  static async removeFavorite(req, res) {
    try {
      const parentId = req.user.id;
      const teacherId = req.params.teacherId;

      const result = await pool.query(
        'DELETE FROM favorites WHERE parent_id = $1 AND teacher_id = $2 RETURNING id',
        [parentId, teacherId]
      );

      if (result.rows.length === 0) {
        return res.status(404).json({
          success: false,
          error: {
            code: 'FAVORITE_NOT_FOUND',
            message: '收藏记录不存在'
          }
        });
      }

      res.json({
        success: true,
        message: '已取消收藏'
      });
    } catch (error) {
      console.error('取消收藏失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'REMOVE_FAVORITE_FAILED',
          message: '取消收藏失败'
        }
      });
    }
  }

  /**
   * 获取推荐老师（用于家长中心展示）
   */
  static async getRecommendedTeachers(req, res) {
    try {
      const limit = parseInt(req.query.limit) || 4;

      const result = await pool.query(
        `SELECT u.id, u.username, r.name, r.title, r.rating, r.rating_text, r.location
         FROM users u
         LEFT JOIN resumes r ON u.id = r.user_id
         WHERE u.user_type = 'teacher' AND r.is_active = true
         ORDER BY r.rating DESC
         LIMIT $1`,
        [limit]
      );

      res.json({
        success: true,
        data: {
          teachers: result.rows
        }
      });
    } catch (error) {
      console.error('获取推荐老师失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'GET_RECOMMENDED_FAILED',
          message: '获取推荐老师失败'
        }
      });
    }
  }
}

module.exports = ParentController;
