// backend/services/payment-service/src/index.js
const express = require('express');
const cors = require('cors');
const helmet = require('helmet');
const dotenv = require('dotenv');

dotenv.config();

const paymentRoutes = require('./routes/payment.routes');
const { connectDatabase } = require('./config/database');

const app = express();
const PORT = process.env.PORT || 3003;

app.use(helmet());
app.use(cors({
  origin: process.env.CORS_ORIGIN.split(','),
  credentials: true
}));
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

app.use('/api/v1', paymentRoutes);
app.use('/health', (req, res) => res.json({ status: 'ok', service: 'payment-service' }));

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
      console.log(`支付服务启动成功: http://localhost:${PORT}`);
    });
  } catch (error) {
    console.error('启动失败:', error);
    process.exit(1);
  }
}

start();
