// frontend/src/utils/api.js - API 配置

// API 服务地址配置
// 开发环境使用相对路径，让 Vite 代理处理
const API_CONFIG = {
  // 开发环境 - 使用相对路径
  development: {
    auth: '/api/v1/auth',
    business: '/api/v1',
    payment: '/api/v1'
  },
  // 生产环境 - 使用相对路径
  production: {
    auth: '/api/v1/auth',
    business: '/api/v1',
    payment: '/api/v1'
  }
};

// 获取当前环境配置
const getEnv = () => {
  if (typeof import.meta !== 'undefined' && import.meta.env) {
    return import.meta.env.MODE || 'development';
  }
  return 'development';
};

// 获取 API 地址
const getApiUrl = (service) => {
  const env = getEnv();
  return API_CONFIG[env]?.[service] || API_CONFIG.development[service];
};

// API 服务地址
export const API_URLS = {
  auth: getApiUrl('auth'),
  business: getApiUrl('business'),
  payment: getApiUrl('payment')
};

// API端点
export const API_ENDPOINTS = {
  //认证
  register: '/register',
  login: '/login',
  logout: '/logout',
  refresh: '/refresh',
  forgotPassword: '/forgot-password',
  resetPassword: '/reset-password',

  // 老师
  teachers: '/teachers',
  teacherSearch: '/teachers/search',
  teacherResume: '/teachers/:id/resume',

  // 简历
  myResume: '/resumes/me',
  resumes: '/resumes',

  // 支付
  createPayment: '/payments/create',
  paymentCallback: '/payments/callback',
  paymentHistory: '/payments/history',
  simulatePayment: '/payments/simulate'
};

export default { API_URLS, API_ENDPOINTS };