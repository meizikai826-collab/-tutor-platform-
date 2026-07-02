// backend/services/auth-service/src/models/User.js
const { pool } = require('../config/database');

class User {
  /**
   * 通过用户名查找用户
   */
  static async findByUsername(username) {
    const result = await pool.query(
      'SELECT * FROM users WHERE username = $1',
      [username]
    );
    return result.rows[0];
  }

  /**
   * 通过邮箱查找用户
   */
  static async findByEmail(email) {
    const result = await pool.query(
      'SELECT * FROM users WHERE email = $1',
      [email]
    );
    return result.rows[0];
  }

  /**
   * 通过ID查找用户
   */
  static async findById(id) {
    const result = await pool.query(
      'SELECT id, username, email, user_type, phone, is_verified, created_at, last_login FROM users WHERE id = $1',
      [id]
    );
    return result.rows[0];
  }

  /**
   * 通过ID查找用户（包含密码哈希）
   */
  static async findByIdWithPassword(id) {
    const result = await pool.query(
      'SELECT * FROM users WHERE id = $1',
      [id]
    );
    return result.rows[0];
  }

  /**
   * 创建新用户
   */
  static async create(userData) {
    const { username, email, password, user_type, phone } = userData;

    // 检查用户名是否已存在
    const existingUser = await this.findByUsername(username);
    if (existingUser) {
      const error = new Error('用户名已被注册，请换一个用户名');
      error.code = 'USERNAME_EXISTS';
      throw error;
    }

    // 检查邮箱是否已存在
    if (email) {
      const existingEmail = await this.findByEmail(email);
      if (existingEmail) {
        const error = new Error('该邮箱已被注册');
        error.code = 'EMAIL_EXISTS';
        throw error;
      }
    }

    // 加密密码
    const bcrypt = require('bcrypt');
    const saltRounds = 10;
    const password_hash = await bcrypt.hash(password, saltRounds);

    // 创建用户
    const result = await pool.query(
      `INSERT INTO users (username, email, password_hash, user_type, phone)
       VALUES ($1, $2, $3, $4, $5)
       RETURNING id, username, email, user_type, created_at`,
      [username, email, password_hash, user_type, phone || null]
    );

    return result.rows[0];
  }

  /**
   * 更新最后登录时间
   */
  static async updateLastLogin(userId) {
    await pool.query(
      'UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = $1',
      [userId]
    );
  }

  /**
   * 验证密码
   */
  static async verifyPassword(userId, plainPassword) {
    const user = await this.findByIdWithPassword(userId);
    if (!user) {
      return false;
    }

    const bcrypt = require('bcrypt');
    return bcrypt.compare(plainPassword, user.password_hash);
  }
}

module.exports = User;
