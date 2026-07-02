// backend/services/auth-service/src/services/auth.service.js
const jwt = require('jsonwebtoken');
const bcrypt = require('bcrypt');
const User = require('../models/User');

class AuthService {
  constructor() {
    this.JWT_SECRET = process.env.JWT_SECRET || 'your-super-secret-key';
    this.JWT_REFRESH_SECRET = process.env.JWT_REFRESH_SECRET || 'your-refresh-secret-key';
    this.ACCESS_TOKEN_EXPIRY = '15m';
    this.REFRESH_TOKEN_EXPIRY = '7d';
  }

  /**
   * 生成 Access Token
   */
  generateAccessToken(user) {
    return jwt.sign(
      {
        sub: user.id.toString(),
        username: user.username,
        user_type: user.user_type
      },
      this.JWT_SECRET,
      { expiresIn: this.ACCESS_TOKEN_EXPIRY }
    );
  }

  /**
   * 生成 Refresh Token
   */
  async generateRefreshToken(userId) {
    const refreshToken = jwt.sign(
      {
        sub: userId.toString(),
        type: 'refresh'
      },
      this.JWT_REFRESH_SECRET,
      { expiresIn: this.REFRESH_TOKEN_EXPIRY }
    );

    // 存储到数据库
    const { pool } = require('../config/database');

    try {
      // 先删除该用户的旧 refresh tokens
      await pool.query(
        'DELETE FROM refresh_tokens WHERE user_id = $1 AND expires_at < NOW()',
        [userId]
      );

      // 插入新 refresh token
      await pool.query(
        `INSERT INTO refresh_tokens (user_id, token, expires_at)
         VALUES ($1, $2, NOW() + INTERVAL '7 days')`,
        [userId, refreshToken]
      );
    } catch (error) {
      console.error('存储 refresh token 失败:', error);
    }

    return refreshToken;
  }

  /**
   * 验证 Refresh Token
   */
  async verifyRefreshToken(token) {
    try {
      const decoded = jwt.verify(token, this.JWT_REFRESH_SECRET);

      // 从数据库验证 token 是否存在且未过期
      const { pool } = require('../config/database');
      const result = await pool.query(
        'SELECT * FROM refresh_tokens WHERE token = $1 AND expires_at > NOW()',
        [token]
      );

      if (!result.rows.length) {
        throw new Error('Invalid refresh token');
      }

      return decoded.sub;
    } catch (error) {
      throw new Error('Invalid refresh token');
    }
  }

  /**
   * 用户注册
   */
  async register(userData) {
    const user = await User.create(userData);
    return user;
  }

  /**
   * 用户登录
   */
  async login(username, password) {
    const user = await User.findByUsername(username);
    if (!user) {
      const error = new Error('用户不存在，请先注册');
      error.code = 'USER_NOT_FOUND';
      throw error;
    }

    const isValid = await User.verifyPassword(user.id, password);
    if (!isValid) {
      const error = new Error('密码错误，请重新输入');
      error.code = 'INVALID_PASSWORD';
      throw error;
    }

    await User.updateLastLogin(user.id);

    // 生成 tokens
    const accessToken = this.generateAccessToken(user);
    const refreshToken = await this.generateRefreshToken(user.id);

    return {
      user: {
        id: user.id,
        username: user.username,
        email: user.email,
        user_type: user.user_type
      },
      accessToken,
      refreshToken
    };
  }

  /**
   * 刷新 Access Token
   */
  async refreshAccessToken(refreshToken) {
    try {
      const userId = await this.verifyRefreshToken(refreshToken);

      const user = await User.findById(userId);
      if (!user) {
        throw new Error('用户不存在');
      }

      // 生成新的 access token
      const accessToken = this.generateAccessToken(user);

      return { accessToken };
    } catch (error) {
      throw new Error('Invalid refresh token');
    }
  }
}

module.exports = AuthService;
