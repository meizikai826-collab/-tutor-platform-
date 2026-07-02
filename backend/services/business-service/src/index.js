// backend/services/business-service/src/index.js
const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const dotenv = require('dotenv');
const path = require('path');

dotenv.config();

const teacherRoutes = require('./routes/teacher.routes');
const resumeRoutes = require('./routes/resume.routes');
const parentRoutes = require('./routes/parent.routes');
const uploadRoutes = require('./routes/upload.routes');
const { connectDatabase } = require('./config/database');

const app = express();
const PORT = process.env.PORT || 3002;

app.use(helmet());
app.use(cors({
  origin: process.env.CORS_ORIGIN.split(','),
  credentials: true
}));
app.use(express.json({ limit: '50mb' }));
app.use(express.urlencoded({ extended: true, limit: '50mb' }));

// 静态文件服务 - 提供uploads目录的访问
// uploads目录在business-service根目录下，从src目录向上一级
app.use('/uploads', express.static(path.join(__dirname, '../uploads')));

app.get('/health', (req, res) => {
  res.json({ status: 'ok', service: 'business-service', timestamp: new Date().toISOString() });
});

app.use('/api/v1', teacherRoutes);
app.use('/api/v1', resumeRoutes);
app.use('/api/v1/parent', parentRoutes);
app.use('/api/v1/upload', uploadRoutes);

app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({
    success: false,
    error: {
      code: 'INTERNAL_ERROR',
      message: process.env.NODE_ENV === 'production' ? '服务器错误' : err.message
    }
  });
});

async function start() {
  try {
    await connectDatabase();
    app.listen(PORT, () => {
      console.log(`业务服务启动成功: http://localhost:${PORT}`);
    });
  } catch (error) {
    console.error('启动失败:', error);
    process.exit(1);
  }
}

start();
