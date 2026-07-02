// backend/services/business-service/src/config/database.js
const { Pool } = require('pg');

const pool = new Pool({
  host: process.env.DB_HOST || 'localhost',
  port: process.env.DB_PORT || 5432,
  database: process.env.DB_NAME || 'tutor_db',
  user: process.env.DB_USER || 'tutor_user',
  password: process.env.DB_PASSWORD,
  max: 20,
  idleTimeoutMillis: 30000,
  connectionTimeoutMillis: 2000,
});

async function connectDatabase() {
  try {
    await pool.connect();
    console.log('✅ 业务服务数据库连接成功');
  } catch (error) {
    console.error('❌ 业务服务数据库连接失败:', error);
    throw error;
  }
}

async function closeDatabase() {
  await pool.end();
  console.log('业务服务数据库连接已关闭');
}

module.exports = { pool, connectDatabase, closeDatabase };
