<!-- frontend/src/views/parent/ParentFavorites.vue -->
<template>
  <div class="favorites-page">
    <!-- 顶部导航 -->
    <div class="navbar">
      <div class="nav-brand">
        <h2 @click="goToDashboard" style="cursor:pointer;">🎓 家教平台</h2>
      </div>
      <div class="nav-links">
        <el-button @click="goToDashboard">返回中心</el-button>
        <el-button type="danger" @click="handleLogout">退出登录</el-button>
      </div>
    </div>

    <div class="favorites-container">
      <h1 class="page-title">⭐ 我的收藏</h1>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-state">
        <el-icon class="is-loading" size="40"><Loading /></el-icon>
        <span>加载中...</span>
      </div>

      <!-- 收藏列表 -->
      <div v-else-if="favorites.length > 0" class="favorites-grid">
        <el-card v-for="item in favorites" :key="item.favorite_id" class="teacher-card">
          <div class="teacher-header">
            <el-avatar :size="60" :icon="UserFilled" />
          </div>
          <div class="teacher-info">
            <div class="teacher-name">{{ item.name || item.teacher_name }}</div>
            <div class="teacher-title">{{ item.title || '专业家教老师' }}</div>
            <div class="teacher-rating">
              <el-rate v-model="item.rating" disabled show-score />
            </div>
            <div class="teacher-location" v-if="item.location">
              <i class="el-icon-location"></i>
              <span>{{ item.location }}</span>
            </div>
          </div>
          <div class="teacher-actions">
            <el-button type="primary" @click="viewTeacher(item.teacher_id)">查看详情</el-button>
            <el-button type="danger" plain @click="handleRemoveFavorite(item.teacher_id)">取消收藏</el-button>
          </div>
        </el-card>
      </div>

      <!-- 空状态 -->
      <div v-else class="empty-state">
        <p>还没有收藏的老师</p>
        <el-button type="primary" @click="goToTeacherList">去搜索老师</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Loading, UserFilled } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useAuthStore } from '../../stores/auth.store'
import { businessAPI } from '../../utils/http'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(false)
const favorites = ref([])

onMounted(() => {
  loadFavorites()
})

const loadFavorites = async () => {
  loading.value = true
  try {
    const response = await businessAPI.get('/parent/favorites')
    if (response.success && response.data) {
      favorites.value = response.data.favorites || []
    }
  } catch (error) {
    console.error('加载收藏失败:', error)
    ElMessage.error('加载收藏失败')
  } finally {
    loading.value = false
  }
}

const handleRemoveFavorite = async (teacherId) => {
  try {
    await ElMessageBox.confirm('确定要取消收藏该老师吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
  } catch {
    return
  }

  try {
    const response = await businessAPI.delete(`/parent/favorites/${teacherId}`)
    if (response.success) {
      ElMessage.success('已取消收藏')
      // 从列表中移除
      favorites.value = favorites.value.filter(f => f.teacher_id !== teacherId)
    }
  } catch (error) {
    console.error('取消收藏失败:', error)
    ElMessage.error('取消收藏失败')
  }
}

const viewTeacher = (teacherId) => {
  router.push(`/teachers/${teacherId}`)
}

const goToDashboard = () => {
  router.push('/parent/dashboard')
}

const goToTeacherList = () => {
  router.push('/teachers')
}

const handleLogout = async () => {
  await authStore.handleLogout()
  router.push('/login')
}
</script>

<style scoped>
.favorites-page {
  min-height: 100vh;
  background: var(--bg-primary);
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 40px;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
}

.nav-brand h2 {
  margin: 0;
  color: var(--accent-primary);
}

.favorites-container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 30px 20px;
}

.page-title {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 24px;
  text-align: center;
}

.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 100px;
  color: var(--text-secondary);
}

.favorites-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.teacher-card {
  border-radius: var(--radius-lg);
  text-align: center;
}

:deep(.el-card) {
  background: var(--bg-card);
  box-shadow: var(--shadow-card);
  border-radius: var(--radius-lg);
}

.teacher-header {
  margin-bottom: 12px;
}

.teacher-header :deep(.el-avatar) {
  background: var(--accent-gradient);
}

.teacher-info {
  margin-bottom: 16px;
}

.teacher-name {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.teacher-title {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.teacher-rating {
  margin-bottom: 8px;
}

.teacher-rating :deep(.el-rate__icon) {
  font-size: 14px;
}

.teacher-location {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  font-size: 12px;
  color: var(--text-secondary);
}

.teacher-location i {
  color: var(--accent-primary);
}

.teacher-actions {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.teacher-actions .el-button {
  width: 100%;
}

.empty-state {
  text-align: center;
  padding: 60px;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
}

.empty-state p {
  color: var(--text-secondary);
  margin-bottom: 16px;
}

:deep(.el-button--primary) {
  background: var(--accent-gradient);
  border: none;
  border-radius: var(--radius-md);
}

:deep(.el-button) {
  border-radius: var(--radius-md);
}
</style>
