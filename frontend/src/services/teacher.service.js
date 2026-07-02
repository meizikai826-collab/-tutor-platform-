// frontend/src/services/teacher.service.js - 老师服务 API

import { businessAPI } from '../utils/http';
import { API_ENDPOINTS } from '../utils/api';

/**
 * 获取老师列表
 */
export const getTeacherList = async (params = {}) => {
  return businessAPI.get(API_ENDPOINTS.teachers, { params });
};

/**
 * 获取老师详情
 */
export const getTeacherById = async (id) => {
  return businessAPI.get(`${API_ENDPOINTS.teachers}/${id}`);
};

/**
 * 搜索老师
 */
export const searchTeachers = async (query, page = 1, limit = 20) => {
  return businessAPI.get(API_ENDPOINTS.teacherSearch, {
    params: { q: query, page, limit }
  });
};

/**
 * 获取老师完整简历
 */
export const getTeacherFullResume = async (id) => {
  return businessAPI.get(`${API_ENDPOINTS.teacherResume.replace(':id', id)}`);
};

export default {
  getTeacherList,
  getTeacherById,
  searchTeachers,
  getTeacherFullResume
};