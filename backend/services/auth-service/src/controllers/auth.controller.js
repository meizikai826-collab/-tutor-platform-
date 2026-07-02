// backend/services/auth-service/src/controllers/auth.controller.js
const AuthService = require('../services/auth.service');
const User = require('../models/User');
const { pool } = require('../config/database');

// 创建服务实例
const authService = new AuthService();

class AuthController {
  /**
   * 用户注册
   */
  async register(req, res) {
    try {
      const { username, email, password, user_type, phone } = req.validatedData;

      const user = await authService.register({
        username,
        email,
        password,
        user_type,
        phone
      });

      res.status(201).json({
        success: true,
        message: '注册成功',
        data: {
          user: {
            id: user.id,
            username: user.username,
            email: user.email,
            user_type: user.user_type
          }
        }
      });
    } catch (error) {
      console.error('注册失败:', error);
      // 根据错误类型返回不同的状态码
      let statusCode = 400;
      if (error.code === 'USERNAME_EXISTS' || error.code === 'EMAIL_EXISTS') {
        statusCode = 409; // Conflict
      }
      res.status(statusCode).json({
        success: false,
        error: {
          code: error.code || 'REGISTRATION_FAILED',
          message: error.message
        }
      });
    }
  }

  /**
   * 用户登录
   */
  async login(req, res) {
    try {
      const { username, password } = req.validatedData;

      const result = await authService.login(username, password);

      res.json({
        success: true,
        data: result
      });
    } catch (error) {
      console.error('登录失败:', error);
      const statusCode = error.code === 'USER_NOT_FOUND' ? 404 : 401;
      res.status(statusCode).json({
        success: false,
        error: {
          code: error.code || 'LOGIN_FAILED',
          message: error.message
        }
      });
    }
  }

  /**
   * 用户登出
   */
  async logout(req, res) {
    try {
      // TODO: 将 refresh token 加入黑名单
      res.json({
        success: true,
        message: '登出成功'
      });
    } catch (error) {
      console.error('登出失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'LOGOUT_FAILED',
          message: '登出失败'
        }
      });
    }
  }

  /**
   * 刷新 Access Token
   */
  async refreshAccessToken(req, res) {
    try {
      const { refreshToken } = req.body;

      const result = await authService.refreshAccessToken(refreshToken);

      res.json({
        success: true,
        data: result
      });
    } catch (error) {
      console.error('刷新 token 失败:', error);
      res.status(401).json({
        success: false,
        error: {
          code: 'REFRESH_FAILED',
          message: 'Token 无效或已过期'
        }
      });
    }
  }

  /**
   * 忘记密码
   */
  async forgotPassword(req, res) {
    try {
      const { email } = req.body;

      // TODO: 实现发送重置密码邮件
      // 临时生成重置 token，存储到数据库

      res.json({
        success: true,
        message: '如果邮箱存在，将收到密码重置邮件'
      });
    } catch (error) {
      console.error('发送重置密码失败:', error);
      res.status(500).json({
        success: false,
        error: {
          code: 'EMAIL_SEND_FAILED',
          message: '发送邮件失败'
        }
      });
    }
  }

  /**
   * 重置密码
   */
  async resetPassword(req, res) {
    try {
      const { token, newPassword } = req.body;

      // TODO: 验证重置 token
      // 更新用户密码

      res.json({
        success: true,
        message: '密码重置成功'
      });
    } catch (error) {
      console.error('重置密码失败:', error);
      res.status(400).json({
        success: false,
        error: {
          code: 'RESET_FAILED',
          message: error.message
        }
      });
    }
  }
}

// 创建实例并绑定方法
const authController = new AuthController();

// 绑定所有方法的 this 上下文
const boundController = {};
Object.getOwnPropertyNames(Object.getPrototypeOf(authController))
  .filter(method => method !== 'constructor' && typeof authController[method] === 'function')
  .forEach(method => {
    boundController[method] = authController[method].bind(authController);
  });

module.exports = boundController;
