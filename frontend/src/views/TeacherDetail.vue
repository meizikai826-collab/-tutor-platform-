<!-- frontend/src/views/TeacherDetail.vue -->
<template>
  <div class="teacher-detail-page">
    <!-- 顶部导航 -->
    <div class="navbar">
      <div class="nav-brand">
        <h2 @click="goToTeacherList" style="cursor:pointer;">🎓 家教平台</h2>
      </div>
      <div class="nav-links">
        <el-button @click="goToTeacherList">返回列表</el-button>
      </div>
    </div>

    <!-- 加载状态 -->
    <div v-if="loading" class="loading-container">
      <el-icon class="is-loading" size="40"><Loading /></el-icon>
      <span>加载中...</span>
    </div>

    <!-- 老师详情 -->
    <div v-else-if="teacher" class="detail-content">
      <div class="teacher-header-section">
        <div class="teacher-avatar-large">
          <el-avatar :size="100" :icon="UserFilled" />
        </div>
        <div class="teacher-main-info">
          <h1>{{ teacher.name || teacher.username }}</h1>
          <p class="title">{{ teacher.title }}</p>
          <div class="rating-row">
            <el-rate v-model="ratingNum" disabled show-score />
            <span class="rating-text">{{ teacher.rating_text }}</span>
          </div>
        </div>
      </div>

      <div class="info-cards">
        <!-- 基本信息卡片 -->
        <el-card class="info-card">
          <template #header>
            <div class="card-header">📋 基本信息</div>
          </template>
          <div class="info-item">
            <span class="label">📍 所在地区：</span>
            <span class="value">{{ teacher.location || '未填写' }}</span>
          </div>
          <div class="info-item">
            <span class="label">🎓 最高学历：</span>
            <span class="value">{{ teacher.degree || '未填写' }}</span>
          </div>
          <div class="info-item">
            <span class="label">🏫 毕业院校：</span>
            <span class="value">{{ teacher.school || '未填写' }}</span>
          </div>
          <div class="info-item">
            <span class="label">📚 所学专业：</span>
            <span class="value">{{ teacher.major || '未填写' }}</span>
          </div>
        </el-card>

        <!-- 教学信息卡片 -->
        <el-card class="info-card">
          <template #header>
            <div class="card-header">📖 教学信息</div>
          </template>
          <div class="info-item">
            <span class="label">📅 教龄：</span>
            <span class="value">{{ teacher.experience || '未填写' }}</span>
          </div>
          <div class="info-item">
            <span class="label">👨‍🎓 学员数量：</span>
            <span class="value">{{ teacher.students || '未填写' }}</span>
          </div>
          <div class="info-item">
            <span class="label">📚 授课科目：</span>
            <div class="subject-tags">
              <el-tag v-for="(subject, index) in teacher.subjects" :key="index" size="small">
                {{ subject.name }}
              </el-tag>
              <span v-if="!teacher.subjects?.length">未填写</span>
            </div>
          </div>
        </el-card>
      </div>

      <!-- 老师寄语 -->
      <el-card v-if="teacher.slogan" class="slogan-card">
        <template #header>
          <div class="card-header">💬 老师寄语</div>
        </template>
        <p class="slogan-text">{{ teacher.slogan }}</p>
      </el-card>

      <!-- 底部操作 -->
      <div class="action-bar">
        <el-button type="primary" size="large" @click="contactTeacher">
          💬 联系老师
        </el-button>
        <el-button size="large" @click="toggleFavorite" :type="isFavorited ? 'warning' : 'default'">
          {{ isFavorited ? '⭐ 已收藏' : '☆ 收藏' }}
        </el-button>
        <el-button size="large" @click="goToTeacherList">
          返回列表
        </el-button>
      </div>
    </div>

    <!-- 错误状态 -->
    <div v-else class="error-container">
      <el-empty description="未找到老师信息" />
      <el-button type="primary" @click="goToTeacherList">返回列表</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Loading, UserFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useTeacherStore } from '../stores/teacher.store'
import { useAuthStore } from '../stores/auth.store'
import { businessAPI } from '../utils/http'

const router = useRouter()
const route = useRoute()
const teacherStore = useTeacherStore()
const authStore = useAuthStore()

const teacher = computed(() => teacherStore.getCurrentTeacher)
const loading = computed(() => teacherStore.isLoading)
const isFavorited = ref(false)

const ratingNum = computed(() => {
  return parseFloat(teacher.value?.rating) || 4.5
})

onMounted(() => {
  const teacherId = route.params.id
  if (teacherId) {
    console.log('加载老师详情:', teacherId)
    teacherStore.fetchTeacherById(teacherId)
    checkFavorite(teacherId)
  } else {
    ElMessage.error('缺少老师ID')
    router.push('/teachers')
  }
})

// 检查是否已收藏
const checkFavorite = async (teacherId) => {
  try {
    const response = await businessAPI.get('/parent/favorites')
    if (response.success && response.data?.favorites) {
      isFavorited.value = response.data.favorites.some(f => f.teacher_id === parseInt(teacherId))
    }
  } catch (e) {
    // 未登录或出错，忽略
  }
}

// 切换收藏状态
const toggleFavorite = async () => {
  if (!authStore.user) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  if (!teacher.value) return

  try {
    if (isFavorited.value) {
      // 取消收藏
      const response = await businessAPI.delete(`/parent/favorites/${teacher.value.id}`)
      if (response.success) {
        isFavorited.value = false
        ElMessage.success('已取消收藏')
      }
    } else {
      // 添加收藏
      const response = await businessAPI.post('/parent/favorites', {
        teacher_id: teacher.value.id
      })
      if (response.success) {
        isFavorited.value = true
        ElMessage.success('收藏成功')
      }
    }
  } catch (error) {
    console.error('收藏操作失败:', error)
    ElMessage.error(error?.error?.message || '操作失败')
  }
}

const contactTeacher = () => {
  // 检查是否真正登录（有用户对象）
  if (!authStore.user) {
    ElMessage.warning('请先登录后再联系老师')
    router.push('/login')
    return
  }

  if (teacher.value) {
    router.push(`/contact/${teacher.value.id}`)
  } else {
    ElMessage.error('老师信息未加载')
  }
}

const goToTeacherList = () => {
  router.push('/teachers')
}
</script>

<style scoped>
.teacher-detail-page {
  min-height: 100vh;
  background: var(--bg-primary);
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 40px;
  background: var(--bg-card);
  border-bottom: 1px solid var(--border-light);
}

.nav-brand h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: var(--accent-primary);
}

.loading-container {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  padding: 100px;
  font-size: 18px;
  color: var(--text-secondary);
}

.detail-content {
  max-width: 1000px;
  margin: 0 auto;
  padding: 40px 20px;
}

.teacher-header-section {
  display: flex;
  gap: 32px;
  align-items: center;
  background: var(--bg-card);
  padding: 40px;
  border-radius: var(--radius-xl);
  margin-bottom: 24px;
  box-shadow: var(--shadow-card);
}

@media (max-width: 768px) {
  .teacher-header-section {
    flex-direction: column;
    text-align: center;
  }
}

.teacher-avatar-large {
  flex-shrink: 0;
}

.teacher-avatar-large :deep(.el-avatar) {
  border: 4px solid var(--accent-primary);
  box-shadow: 0 0 0 4px rgba(16, 185, 129, 0.2);
}

.teacher-main-info h1 {
  margin: 0 0 8px 0;
  font-size: 28px;
  font-weight: 600;
  color: var(--text-primary);
}

.teacher-main-info .title {
  margin: 0 0 12px 0;
  font-size: 16px;
  color: var(--accent-primary);
  font-weight: 500;
}

.rating-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.rating-row :deep(.el-rate__icon) {
  font-size: 20px;
}

.rating-text {
  color: var(--text-secondary);
  font-size: 14px;
}

.teacher-meta {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
  color: var(--text-secondary);
  font-size: 14px;
}

.info-cards {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 24px;
  margin-bottom: 24px;
}

@media (max-width: 768px) {
  .info-cards {
    grid-template-columns: 1fr;
  }
}

.info-card {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  overflow: hidden;
  box-shadow: var(--shadow-card);
}

.info-card :deep(.el-card__header) {
  padding: 16px 24px;
  background: var(--bg-primary);
  border-bottom: none;
  font-weight: 600;
  color: var(--text-primary);
}

.info-card :deep(.el-card__body) {
  padding: 20px 24px;
}

.info-item {
  display: flex;
  margin-bottom: 12px;
}

.info-item:last-child {
  margin-bottom: 0;
}

.info-item .label {
  color: var(--text-secondary);
  min-width: 100px;
  flex-shrink: 0;
}

.info-item .value {
  color: var(--text-primary);
  font-weight: 500;
}

.subject-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.subject-tags :deep(.el-tag) {
  border-radius: var(--radius-full);
  border: none;
  background: var(--bg-primary);
  color: var(--accent-primary);
}

/* 教学案例 - 核心展示区 */
.cases-card {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  margin-bottom: 24px;
  box-shadow: var(--shadow-card);
}

.cases-card :deep(.el-card__header) {
  padding: 20px 24px;
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: white;
  font-size: 18px;
  font-weight: 600;
  border-bottom: none;
}

.cases-card :deep(.el-card__body) {
  padding: 24px;
}

.case-item {
  background: var(--bg-primary);
  border-radius: var(--radius-lg);
  padding: 24px;
  margin-bottom: 20px;
}

.case-item:last-child {
  margin-bottom: 0;
}

.case-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.case-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.case-meta {
  font-size: 12px;
  color: var(--text-muted);
}

.case-screenshots {
  display: flex;
  align-items: center;
  gap: 24px;
  margin-bottom: 16px;
  flex-wrap: wrap;
}

.screenshot-box {
  flex: 1;
  min-width: 200px;
  max-width: 280px;
  background: var(--bg-card);
  border-radius: var(--radius-md);
  overflow: hidden;
  border: 2px solid var(--border-light);
}

.screenshot-box.before {
  border-color: var(--text-muted);
}

.screenshot-box.after {
  border-color: var(--success);
}

.screenshot-box img {
  width: 100%;
  height: 160px;
  object-fit: cover;
}

.screenshot-label {
  padding: 8px 12px;
  text-align: center;
  font-size: 13px;
  font-weight: 500;
}

.screenshot-box.before .screenshot-label {
  background: #F3F4F6;
  color: var(--text-secondary);
}

.screenshot-box.after .screenshot-label {
  background: #DCFCE7;
  color: #166534;
}

.arrow-icon {
  font-size: 28px;
  color: var(--accent-primary);
  flex-shrink: 0;
}

.case-stats {
  display: flex;
  gap: 24px;
  flex-wrap: wrap;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: var(--text-secondary);
}

.stat-value {
  font-weight: 600;
  color: var(--accent-primary);
}

.other-screenshots {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px dashed var(--border-light);
}

.other-screenshots h4 {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 12px 0;
}

.slogan-card {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  margin-bottom: 24px;
  box-shadow: var(--shadow-card);
}

.slogan-card :deep(.el-card__header) {
  padding: 16px 24px;
  background: var(--bg-primary);
  font-weight: 600;
  color: var(--text-primary);
  border-bottom: none;
}

.slogan-card :deep(.el-card__body) {
  padding: 24px;
}

.slogan-text {
  font-size: 16px;
  line-height: 1.8;
  color: var(--text-primary);
  margin: 0;
  font-style: italic;
}

.action-bar {
  display: flex;
  justify-content: center;
  gap: 16px;
  padding: 24px 0;
  flex-wrap: wrap;
}

.action-bar .el-button {
  min-width: 160px;
  height: 48px;
  font-size: 16px;
  border-radius: var(--radius-md);
}

.action-bar :deep(.el-button--primary) {
  background: var(--accent-gradient);
  border: none;
}

.error-container {
  text-align: center;
  padding: 100px 20px;
}
</style>