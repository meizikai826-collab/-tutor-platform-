// frontend/src/stores/teacherProfile.store.js - 教师简历表单状态管理
import { defineStore } from 'pinia';

export const useTeacherProfileStore = defineStore('teacherProfile', {
  state: () => ({
    // 表单数据
    form: {
      name: '',
      title: '',
      location: '',
      slogan: '',
      school: '',
      major: '',
      degree: '',
      certificate: '',
      experience: '',
      students: '',
      rating: '',
      subjects: [],
      methods: [],
      advantages: [],
      cases: []
    },
    // 加载状态
    isLoading: false,
    isLoaded: false,
    // 是否有未保存的修改
    hasUnsavedChanges: false,
    // 当前正在操作的案例对象引用（防止异步期间被删除）
    // ⭐ 放在 store 中，组件重新挂载也不会丢失
    currentCaseRef: null,
    currentCaseIndex: null
  }),

  getters: {
    // 获取表单数据
    getForm: (state) => state.form,
    // 是否已加载
    getIsLoaded: (state) => state.isLoaded,
    // 是否有未保存的修改
    getHasUnsavedChanges: (state) => state.hasUnsavedChanges
  },

  actions: {
    // 从后端加载简历数据
    async loadProfile(businessAPI) {
      this.isLoading = true;
      try {
        console.log('📡 [Store] 开始加载简历数据...');
        const response = await businessAPI.get('/teacher/profile');
        console.log('📡 [Store] 收到 API 响应:', response.success ? '成功' : '失败');

        if (response.success && response.data) {
          // 检查是否有未保存的修改
          if (this.hasUnsavedChanges) {
            console.log('⚠️ 检测到未保存的修改，但仍加载数据（用户可能刷新了页面）');
          }
          // 直接替换整个表单数据
          this.form = response.data;
          this.isLoaded = true;
          this.hasUnsavedChanges = false; // 重置未保存标志
          console.log('✅ [Store] 简历数据加载完成');
          return { success: true };
        }
        return { success: false, message: '加载失败' };
      } catch (error) {
        console.error('❌ [Store] 加载简历失败:', error);
        return { success: false, error: error.message };
      } finally {
        this.isLoading = false;
      }
    },

    // 保存简历数据
    async saveProfile(businessAPI) {
      this.isLoading = true;
      try {
        console.log('📤 [Store] 开始保存简历...', JSON.stringify(this.form));
        const response = await businessAPI.post('/teacher/profile', this.form);
        console.log('📤 [Store] 保存响应:', response);

        if (response.success) {
          // 清除未保存标志
          this.hasUnsavedChanges = false;
          // 清除 sessionStorage
          sessionStorage.removeItem('teacherProfile_hasUnsavedChanges');
          console.log('✅ [Store] 简历保存成功');
          return { success: true };
        }
        return { success: false, message: response.error?.message || '保存失败' };
      } catch (error) {
        console.error('❌ [Store] 保存简历失败:', error);
        return { success: false, error: error.message };
      } finally {
        this.isLoading = false;
      }
    },

    // 标记有未保存的修改
    setHasUnsavedChanges(value) {
      this.hasUnsavedChanges = value;
      if (value) {
        sessionStorage.setItem('teacherProfile_hasUnsavedChanges', 'true');
      } else {
        sessionStorage.removeItem('teacherProfile_hasUnsavedChanges');
      }
    },

    // 添加提分案例
    addCase() {
      this.form.cases.push({
        subject: '',
        grade: '',
        duration: '',
        title: '',
        description: '',
        beforeScore: 0,
        afterScore: 0,
        images: []
      });
      this.setHasUnsavedChanges(true);
    },

    // 删除提分案例
    removeCase(index) {
      this.form.cases.splice(index, 1);
      this.setHasUnsavedChanges(true);
    },

    // 设置当前操作的案例引用（防止异步期间组件重新挂载导致引用丢失）
    setCurrentCase(caseIndex) {
      this.currentCaseIndex = caseIndex;
      this.currentCaseRef = this.form.cases[caseIndex] || null;
      console.log('📌 [Store] 设置案例引用:', caseIndex, this.currentCaseRef);
    },

    // 清除当前案例引用
    clearCurrentCase() {
      this.currentCaseRef = null;
      this.currentCaseIndex = null;
    },

    // 在图片上传完成后，尝试将URL添加到案例
    // ⭐ 使用索引而非对象引用：避免异步期间 store 状态被意外清除
    addImageToCurrentCase(imageUrl, caseIndex = null) {
      // 优先使用传入的索引，其次使用存储的索引
      const targetIndex = caseIndex !== null ? caseIndex : this.currentCaseIndex;
      if (targetIndex !== null && this.form.cases[targetIndex]) {
        const targetCase = this.form.cases[targetIndex];
        if (targetCase.images) {
          targetCase.images.push(imageUrl);
          console.log('✅ [Store] 图片已添加到案例 (索引:', targetIndex, ')');
          return true;
        }
      }
      console.warn('⚠️ [Store] 无法添加图片：索引', targetIndex, '无效或案例不存在');
      return false;
    },

    // 更新表单字段
    updateForm(path, value) {
      // 支持嵌套路径，如 'cases.0.title'
      const keys = path.split('.');
      let obj = this.form;
      for (let i = 0; i < keys.length - 1; i++) {
        obj = obj[keys[i]];
      }
      obj[keys[keys.length - 1]] = value;
      this.setHasUnsavedChanges(true);
    }
  }
});
