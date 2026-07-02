// frontend/src/services/auth.service.js - 认证服务 API

import { authAPI } from '../utils/http';
import { API_ENDPOINTS } from '../utils/api';

/**
 * 用户注册
 */
export const register = async (userData) => {
  return authAPI.post(API_ENDPOINTS.register, userData);
};

/**
 * 用户登录
 */
export const login = async (username, password) => {
  return authAPI.post(API_ENDPOINTS.login, { username, password });
};

/**
 * 用户登出
 */
export const logout = async () => {
  return authAPI.post(API_ENDPOINTS.logout);
};

/**
 * 刷新 Access Token
 */
export const refreshAccessToken = async (refreshToken) => {
  return authAPI.post(API_ENDPOINTS.refresh, { refreshToken });
};

/**
 * 忘记密码
 */
export const forgotPassword = async (email) => {
  return authAPI.post(API_ENDPOINTS.forgotPassword, { email });
};

/**
 * 重置密码
 */
export const resetPassword = async (token, newPassword) => {
  return authAPI.post(API_ENDPOINTS.resetPassword, { token, newPassword });
};

export default {
  register,
  login,
  logout,
  refreshAccessToken,
  forgotPassword,
  resetPassword
};