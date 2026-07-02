// frontend/src/stores/auth.store.js - 认证状态管理
import { defineStore } from 'pinia';
import { register, login, logout, refreshAccessToken } from '../services/auth.service';

export const useAuthStore = defineStore('auth', {
  state: () => ({
    user: JSON.parse(localStorage.getItem('user') || 'null'),
    accessToken: localStorage.getItem('accessToken') || null,
    refreshToken: localStorage.getItem('refreshToken') || null,
    isAuthenticated: !!localStorage.getItem('accessToken')
  }),

  getters: {
    getUser: (state) => state.user,
    isLoggedIn: (state) => state.isAuthenticated,
    getAccessToken: (state) => state.accessToken
  },

  actions: {
    async handleRegister(userData) {
      try {
        const response = await register(userData);
        if (response.success) {
          return { success: true, user: response.data.user };
        }
        return response;
      } catch (error) {
        return { success: false, error: error.error?.message || '注册失败' };
      }
    },

    async handleLogin(username, password) {
      try {
        const response = await login(username, password);
        if (response.success) {
          this.accessToken = response.data.accessToken;
          this.refreshToken = response.data.refreshToken;
          this.user = response.data.user;
          this.isAuthenticated = true;

          localStorage.setItem('accessToken', response.data.accessToken);
          localStorage.setItem('refreshToken', response.data.refreshToken);
          localStorage.setItem('user', JSON.stringify(response.data.user));

          return { success: true, user: response.data.user };
        }
        return response;
      } catch (error) {
        return { success: false, error: error.error?.message || '登录失败' };
      }
    },

    async handleLogout() {
      try {
        await logout();
      } catch (error) {
        console.error('登出失败:', error);
      } finally {
        this.clearAuth();
      }
    },

    clearAuth() {
      this.user = null;
      this.accessToken = null;
      this.refreshToken = null;
      this.isAuthenticated = false;

      localStorage.removeItem('accessToken');
      localStorage.removeItem('refreshToken');
      localStorage.removeItem('user');
    },

    async refreshTokenIfNeeded() {
      if (!this.refreshToken) return false;

      try {
        const response = await refreshAccessToken(this.refreshToken);
        if (response.success) {
          this.accessToken = response.data.accessToken;
          localStorage.setItem('accessToken', response.data.accessToken);
          return true;
        }
      } catch (error) {
        console.error('刷新 Token 失败:', error);
        this.clearAuth();
      }
      return false;
    }
  }
});