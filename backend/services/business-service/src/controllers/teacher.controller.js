// backend/services/business-service/src/controllers/teacher.controller.js
const Teacher = require('../models/Teacher');

class TeacherController {
  /**
   * 获取所有老师列表
   */
  async getAllTeachers(req, res) {
    try {
      const { page = 1, limit = 20, subject, location, level, min_rating } = req.query;

      const filters = {
        subject,
        location,
        level,
        min_rating: min_rating ? parseFloat(min_rating) : 0
      };

      const result = await Teacher.findAll(
        parseInt(page),
        parseInt(limit),
        filters
      );

      res.json({
        success: true,
        data: result
      });
    } catch (error) {
      console.error('获取老师列表失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'GET_TEACHERS_FAILED',
          message: '获取老师列表失败'
        }
      });
    }
  }

  /**
   * 获取老师详情
   */
  async getTeacherById(req, res) {
    try {
      const { id } = req.params;

      const teacher = await Teacher.findById(parseInt(id));

      if (!teacher) {
        return res.status(404).json({
          success: false,
          error: {
            code: 'TEACHER_NOT_FOUND',
            message: '老师不存在'
          }
        });
      }

      res.json({
        success: true,
        data: teacher
      });
    } catch (error) {
      console.error('获取老师详情失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'GET_TEACHER_FAILED',
          message: '获取老师详情失败'
        }
      });
    }
  }

  /**
   * 获取老师完整简历
   */
  async getTeacherFullResume(req, res) {
    try {
      const { id } = req.params;

      const teacher = await Teacher.getFullResume(parseInt(id));

      if (!teacher) {
        return res.status(404).json({
          success: false,
          error: {
            code: 'TEACHER_NOT_FOUND',
            message: '老师不存在'
          }
        });
      }

      res.json({
        success: true,
        data: teacher
      });
    } catch (error) {
      console.error('获取老师简历失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'GET_RESUME_FAILED',
          message: '获取老师简历失败'
        }
      });
    }
  }

  /**
   * 搜索老师
   */
  async searchTeachers(req, res) {
    try {
      const { q: query, page = 1, limit = 20 } = req.query;

      // 简单的搜索实现 - 可以扩展为更复杂的全文搜索
      const filters = {
        subject: query,
        location: query
      };

      const result = await Teacher.findAll(
        parseInt(page),
        parseInt(limit),
        filters
      );

      res.json({
        success: true,
        data: result
      });
    } catch (error) {
      console.error('搜索老师失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'SEARCH_FAILED',
          message: '搜索老师失败'
        }
      });
    }
  }

  /**
   * 获取老师个人简历（当前登录老师的简历）
   */
  async getTeacherProfile(req, res) {
    try {
      // 从 req.user 获取当前登录老师的 ID
      const teacherId = req.user?.user_id || req.user?.id;

      if (!teacherId) {
        return res.status(401).json({
          success: false,
          error: {
            code: 'UNAUTHORIZED',
            message: '请先登录'
          }
        });
      }

      const profile = await Teacher.getFullResume(parseInt(teacherId));

      if (!profile) {
        return res.status(404).json({
          success: false,
          error: {
            code: 'PROFILE_NOT_FOUND',
            message: '简历不存在'
          }
        });
      }

      res.json({
        success: true,
        data: profile
      });
    } catch (error) {
      console.error('获取简历失败:', error);
      console.error('Error stack:', error.stack);
      res.status(500).json({
        success: false,
        error: {
          code: 'GET_PROFILE_FAILED',
          message: error.message || '获取简历失败'
        }
      });
    }
  }

  /**
   * 保存老师个人简历
   */
  async saveTeacherProfile(req, res) {
    try {
      const teacherId = req.user?.user_id || req.user?.id;

      if (!teacherId) {
        return res.status(401).json({
          success: false,
          error: {
            code: 'UNAUTHORIZED',
            message: '请先登录'
          }
        });
      }

      const profileData = req.body;

      // 更新简历数据
      await Teacher.updateProfile(parseInt(teacherId), profileData);

      res.json({
        success: true,
        message: '简历保存成功'
      });
    } catch (error) {
      console.error('保存简历失败:', error);
      console.error('Error stack:', error.stack);
      res.status(500).json({
        success: false,
        error: {
          code: 'SAVE_PROFILE_FAILED',
          message: error.message || '保存简历失败'
        }
      });
    }
  }

  /**
   * 获取老师的联系记录
   */
  async getTeacherContacts(req, res) {
    try {
      const teacherId = req.user?.user_id || req.user?.id;

      if (!teacherId) {
        return res.status(401).json({
          success: false,
          error: {
            code: 'UNAUTHORIZED',
            message: '请先登录'
          }
        });
      }

      const { page = 1, limit = 10 } = req.query;

      const result = await Teacher.getContacts(
        parseInt(teacherId),
        parseInt(page),
        parseInt(limit)
      );

      res.json({
        success: true,
        data: result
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
   * 获取老师的评价
   */
  async getTeacherReviews(req, res) {
    try {
      const teacherId = req.user?.user_id || req.user?.id;

      if (!teacherId) {
        return res.status(401).json({
          success: false,
          error: {
            code: 'UNAUTHORIZED',
            message: '请先登录'
          }
        });
      }

      const { page = 1, limit = 10 } = req.query;

      const result = await Teacher.getReviews(
        parseInt(teacherId),
        parseInt(page),
        parseInt(limit)
      );

      res.json({
        success: true,
        data: result
      });
    } catch (error) {
      console.error('获取评价失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'GET_REVIEWS_FAILED',
          message: '获取评价失败'
        }
      });
    }
  }

  /**
   * 获取老师的统计数据
   */
  async getTeacherStats(req, res) {
    try {
      const teacherId = req.user?.user_id || req.user?.id;

      if (!teacherId) {
        return res.status(401).json({
          success: false,
          error: {
            code: 'UNAUTHORIZED',
            message: '请先登录'
          }
        });
      }

      const stats = await Teacher.getStats(parseInt(teacherId));

      res.json({
        success: true,
        data: stats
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
}

const teacherController = new TeacherController();

// 绑定所有方法的上下文
const boundController = {};
Object.getOwnPropertyNames(Object.getPrototypeOf(teacherController))
  .filter(method => method !== 'constructor' && typeof teacherController[method] === 'function')
  .forEach(method => {
    boundController[method] = teacherController[method].bind(teacherController);
  });

module.exports = boundController;
