// frontend/src/stores/teacher.store.js - 老师状态管理
import { defineStore } from 'pinia';
import { getTeacherList, getTeacherById, searchTeachers } from '../services/teacher.service';

export const useTeacherStore = defineStore('teacher', {
  state: () => ({
    teachers: [],
    currentTeacher: null,
    pagination: {
      page: 1,
      limit: 20,
      total: 0,
      totalPages: 0
    },
    loading: false,
    error: null,
    filters: {
      subject: '',
      location: '',
      level: '',
      min_rating: 0
    }
  }),

  getters: {
    getTeachers: (state) => state.teachers,
    getCurrentTeacher: (state) => state.currentTeacher,
    getPagination: (state) => state.pagination,
    isLoading: (state) => state.loading,
    getFilters: (state) => state.filters
  },

  actions: {
    async fetchTeachers(page = 1, limit = 20) {
      this.loading = true;
      this.error = null;

      try {
        const params = {
          page,
          limit,
          ...this.filters
        };

        const response = await getTeacherList(params);

        if (response.success) {
          this.teachers = response.data.teachers;
          this.pagination = response.data.pagination;
        } else {
          this.error = response.error?.message || '获取老师列表失败';
        }
      } catch (error) {
        this.error = error.error?.message || '网络错误';
      } finally {
        this.loading = false;
      }
    },

    async fetchTeacherById(id) {
      this.loading = true;
      this.error = null;

      try {
        const response = await getTeacherById(id);

        if (response.success) {
          this.currentTeacher = response.data;
        } else {
          this.error = response.error?.message || '获取老师详情失败';
        }
      } catch (error) {
        this.error = error.error?.message || '网络错误';
      } finally {
        this.loading = false;
      }
    },

    async search(query, page = 1, limit = 20) {
      this.loading = true;
      this.error = null;

      try {
        const response = await searchTeachers(query, page, limit);

        if (response.success) {
          this.teachers = response.data.teachers;
          this.pagination = response.data.pagination;
        } else {
          this.error = response.error?.message || '搜索失败';
        }
      } catch (error) {
        this.error = error.error?.message || '网络错误';
      } finally {
        this.loading = false;
      }
    },

    setFilters(filters) {
      this.filters = { ...this.filters, ...filters };
    },

    clearFilters() {
      this.filters = {
        subject: '',
        location: '',
        level: '',
        min_rating: 0
      };
    },

    clearCurrentTeacher() {
      this.currentTeacher = null;
    }
  }
});