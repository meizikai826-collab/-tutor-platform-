<!-- frontend/src/views/TeacherList.vue -->
<template>
  <div class="teacher-list-page">
    <!-- 顶部导航 -->
    <div class="navbar">
      <div class="nav-brand">
        <h2>🎓 家教平台</h2>
      </div>
      <div class="nav-links">
        <el-button type="primary" @click="goToHome">首页</el-button>
        <el-button v-if="isLoggedIn" type="danger" @click="handleLogout">退出登录</el-button>
        <el-button v-else type="primary" @click="goToLogin">登录</el-button>
      </div>
    </div>

    <div class="content">
      <h1>📚 选择家教老师</h1>

      <!-- 搜索筛选 -->
      <div class="search-bar">
        <el-input
          v-model="searchQuery"
          placeholder="搜索老师姓名、科目或地点..."
          style="width: 400px"
          size="large"
          clearable
          @clear="handleSearch"
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" size="large" @click="handleSearch">搜索</el-button>
      </div>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading">
        <el-icon class="is-loading" size="32"><Loading /></el-icon>
        <span>加载中...</span>
      </div>

      <!-- 老师列表 -->
      <div v-else-if="teachers.length > 0" class="teacher-grid">
        <el-card
          v-for="teacher in teachers"
          :key="teacher.id"
          class="teacher-card"
          shadow="hover"
        >
          <div class="teacher-info">
            <div class="teacher-header">
              <div class="avatar">
                <el-avatar :size="64" :icon="UserFilled" />
              </div>
              <div class="teacher-basic">
                <h3>{{ teacher.name || teacher.username }}</h3>
                <p class="title">{{ teacher.title }}</p>
              </div>
            </div>

            <div class="rating">
              <el-rate
                v-model="teacher.ratingNum"
                disabled
                show-score
                score-template="{value} 分"
              />
              <span class="rating-text">{{ teacher.rating_text }}</span>
            </div>

            <div class="tags">
              <el-tag v-if="teacher.location" size="small" type="warning">
                📍 {{ teacher.location }}
              </el-tag>
              <el-tag v-if="teacher.experience" size="small" type="info">
                📅 {{ teacher.experience }}教龄
              </el-tag>
              <el-tag v-if="teacher.students" size="small" type="success">
                👨‍🎓 {{ teacher.students }}学员
              </el-tag>
            </div>

            <p class="slogan">{{ teacher.slogan }}</p>

            <div class="actions">
              <el-button type="primary" @click="contactTeacher(teacher)">
                联系老师
              </el-button>
            </div>
          </div>
        </el-card>
      </div>

      <!-- 空状态 -->
      <div v-else class="empty-state">
        <el-empty description="暂无老师数据" />
        <el-button type="primary" @click="handleSearch">刷新列表</el-button>
      </div>

      <!-- 分页 -->
      <div v-if="!loading && teachers.length > 0" class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pagination.limit"
          :total="pagination.total"
          layout="total, prev, pager, next"
          @current-change="handlePageChange"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Search, Loading, UserFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useTeacherStore } from '../stores/teacher.store'
import { useAuthStore } from '../stores/auth.store'

const router = useRouter()
const teacherStore = useTeacherStore()
const authStore = useAuthStore()

const searchQuery = ref('')
const currentPage = ref(1)

const teachers = computed(() => {
  // 转换 rating 为数字
  return teacherStore.getTeachers.map(t => ({
    ...t,
    ratingNum: parseFloat(t.rating) || 4.5
  }))
})
const pagination = computed(() => teacherStore.getPagination)
const loading = computed(() => teacherStore.isLoading)
const isLoggedIn = computed(() => authStore.isLoggedIn)

onMounted(() => {
  teacherStore.fetchTeachers()
})

const handleSearch = () => {
  if (searchQuery.value.trim()) {
    teacherStore.search(searchQuery.value)
  } else {
    teacherStore.fetchTeachers()
  }
}

const handlePageChange = (page) => {
  teacherStore.fetchTeachers(page)
}

const contactTeacher = (teacher) => {
  if (!isLoggedIn.value) {
    ElMessage.warning('请先登录后再联系老师')
    router.push('/login')
    return
  }
  // 跳转到老师详情页面
  router.push(`/teachers/${teacher.id}`)
}

const goToHome = () => {
  router.push('/')
}

const goToLogin = () => {
  router.push('/login')
}

const handleLogout = async () => {
  await authStore.handleLogout()
  router.push('/login')
}
</script>

<style scoped>
.teacher-list-page {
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
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-brand h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: var(--accent-primary);
}

.nav-links {
  display: flex;
  gap: 12px;
}

.content {
  max-width: 1200px;
  margin: 0 auto;
  padding: 40px 20px;
}

.content h1 {
  text-align: center;
  font-size: 32px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 32px;
}

.search-bar {
  display: flex;
  justify-content: center;
  gap: 12px;
  margin-bottom: 40px;
  flex-wrap: wrap;
}

.search-bar :deep(.el-input__wrapper) {
  border-radius: var(--radius-md);
  padding: 8px 16px;
}

.search-bar :deep(.el-button--primary) {
  background: var(--accent-gradient);
  border: none;
  border-radius: var(--radius-md);
}

.loading {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 12px;
  padding: 100px;
  color: var(--text-secondary);
  font-size: 18px;
}

.teacher-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
  gap: 24px;
}

.teacher-card {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-card);
  transition: all var(--transition-normal) ease;
  cursor: pointer;
}

.teacher-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
}

.teacher-info {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.teacher-header {
  display: flex;
  gap: 16px;
  align-items: center;
}

.avatar {
  flex-shrink: 0;
}

.avatar :deep(.el-avatar) {
  border: 3px solid var(--accent-primary);
}

.teacher-basic h3 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
}

.teacher-basic .title {
  margin: 4px 0 0;
  font-size: 14px;
  color: var(--text-secondary);
}

.rating {
  display: flex;
  align-items: center;
  gap: 12px;
}

.rating-text {
  font-size: 14px;
  color: var(--text-muted);
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.tags :deep(.el-tag) {
  border-radius: var(--radius-full);
  border: none;
  padding: 4px 12px;
}

.slogan {
  margin: 0;
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.actions .el-button {
  width: 100%;
  border-radius: var(--radius-md);
}

.actions :deep(.el-button--primary) {
  background: var(--accent-gradient);
  border: none;
}

.empty-state {
  text-align: center;
  padding: 80px 20px;
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 48px;
}

.pagination :deep(.el-pager li) {
  border-radius: var(--radius-md);
}

.pagination :deep(.el-pager li.is-active) {
  background: var(--accent-primary);
}
</style>