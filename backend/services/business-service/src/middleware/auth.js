// backend/services/business-service/src/middleware/auth.js
const jwt = require('jsonwebtoken');

const JWT_SECRET = process.env.JWT_SECRET || 'your-super-secret-key';

/**
 * 认证中间件
 * 验证请求中的 JWT token
 */
const authMiddleware = async (req, res, next) => {
  try {
    // 从 Authorization header 获取 token
    const authHeader = req.headers.authorization;

    if (!authHeader) {
      return res.status(401).json({
        success: false,
        error: {
          code: 'UNAUTHORIZED',
          message: '请先登录'
        }
      });
    }

    // 解析 Bearer token
    const token = authHeader.replace('Bearer ', '');

    if (!token) {
      return res.status(401).json({
        success: false,
        error: {
          code: 'UNAUTHORIZED',
          message: '请先登录'
        }
      });
    }

    // 验证 token
    const decoded = jwt.verify(token, JWT_SECRET);

    // 将用户信息附加到请求对象
    req.user = {
      id: parseInt(decoded.sub),
      user_id: parseInt(decoded.sub),
      username: decoded.username,
      user_type: decoded.user_type
    };

    next();
  } catch (error) {
    console.error('认证失败:', error.message);

    if (error.name === 'TokenExpiredError') {
      return res.status(401).json({
        success: false,
        error: {
          code: 'TOKEN_EXPIRED',
          message: '登录已过期，请重新登录'
        }
      });
    }

    return res.status(401).json({
      success: false,
      error: {
        code: 'UNAUTHORIZED',
        message: '请先登录'
      }
    });
  }
};

module.exports = authMiddleware;