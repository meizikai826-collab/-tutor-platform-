// frontend/src/utils/http.js - HTTP 请求工具

import axios from 'axios';
import { API_URLS } from './api';

// 创建认证服务 axios 实例
const createAuthInstance = () => {
  const instance = axios.create({
    baseURL: API_URLS.auth,
    timeout: 10000,
    headers: {
      'Content-Type': 'application/json'
    }
  });

  // 请求拦截器
  instance.interceptors.request.use(
    (config) => {
      const token = localStorage.getItem('accessToken');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    (error) => Promise.reject(error)
  );

  // 响应拦截器
  instance.interceptors.response.use(
    (response) => response.data,
    (error) => {
      // 不处理 401，因为登录页面不需要刷新 token
      return Promise.reject(error.response?.data || error);
    }
  );

  return instance;
};

// 创建业务服务 axios 实例
const createBusinessInstance = () => {
  const instance = axios.create({
    baseURL: API_URLS.business,
    timeout: 10000,
    headers: {
      'Content-Type': 'application/json'
    }
  });

  // 请求拦截器
  instance.interceptors.request.use(
    (config) => {
      const token = localStorage.getItem('accessToken');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    (error) => Promise.reject(error)
  );

  // 响应拦截器
  instance.interceptors.response.use(
    (response) => response.data,
    (error) => Promise.reject(error.response?.data || error)
  );

  return instance;
};

// 创建支付服务 axios 实例
const createPaymentInstance = () => {
  const instance = axios.create({
    baseURL: API_URLS.payment,
    timeout: 10000,
    headers: {
      'Content-Type': 'application/json'
    }
  });

  // 请求拦截器
  instance.interceptors.request.use(
    (config) => {
      const token = localStorage.getItem('accessToken');
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    },
    (error) => Promise.reject(error)
  );

  // 响应拦截器
  instance.interceptors.response.use(
    (response) => response.data,
    (error) => Promise.reject(error.response?.data || error)
  );

  return instance;
};

// 刷新 Token
const refreshToken = async () => {
  const refreshToken = localStorage.getItem('refreshToken');
  if (!refreshToken) {
    throw new Error('No refresh token');
  }

  const response = await axios.post(`${API_URLS.auth}/refresh`, { refreshToken });
  if (response.data.success) {
    localStorage.setItem('accessToken', response.data.data.accessToken);
    return response.data.data.accessToken;
  }
  throw new Error('Refresh failed');
};

// 创建导出专用 API 实例（不经过响应拦截器，直接返回原始响应用于下载）
const createExportInstance = () => {
  const instance = axios.create({
    baseURL: API_URLS.business,
    timeout: 60000,
    responseType: 'blob'  // 关键：告诉 axios 返回 blob 而不是 JSON
  });

  instance.interceptors.request.use((config) => {
    const token = localStorage.getItem('accessToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  });

  // 不设置响应拦截器，直接返回原始响应以获得 blob 数据

  return instance;
};

// 导出 API 实例
export const authAPI = createAuthInstance();
export const businessAPI = createBusinessInstance();
export const paymentAPI = createPaymentInstance();
export const exportAPI = createExportInstance();
export { refreshToken };