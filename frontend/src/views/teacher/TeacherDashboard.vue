<!-- frontend/src/views/teacher/TeacherDashboard.vue -->
<template>
  <div class="dashboard-page">
    <!-- 顶部导航 -->
    <div class="navbar">
      <div class="nav-brand">
        <h2 @click="goHome" style="cursor:pointer;">🎓 家教平台</h2>
      </div>
      <div class="nav-links">
        <el-button @click="goHome">首页</el-button>
        <el-button type="danger" @click="handleLogout">退出登录</el-button>
      </div>
    </div>

    <div class="dashboard-container">
      <!-- 欢迎卡片 -->
      <div class="welcome-card">
        <div class="welcome-content">
          <h1>👋 欢迎回来，{{ user?.username }}</h1>
          <p>管理您的家教业务</p>
        </div>
        <div class="welcome-actions">
          <el-button type="primary" @click="goToEditProfile">
            ✏️ 编辑简历
          </el-button>
        </div>
      </div>

      <!-- 统计数据 -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon">👁️</div>
          <div class="stat-number">{{ stats.views }}</div>
          <div class="stat-label">简历浏览</div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">📞</div>
          <div class="stat-number">{{ stats.contacts }}</div>
          <div class="stat-label">联系我的人</div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">⭐</div>
          <div class="stat-number">{{ stats.rating }}</div>
          <div class="stat-label">平均评分</div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">💰</div>
          <div class="stat-number">¥{{ stats.earnings }}</div>
          <div class="stat-label">总收入</div>
        </div>
      </div>

      <!-- 功能卡片 -->
      <div class="action-grid">
        <div class="action-card" @click="goToEditProfile">
          <div class="action-icon">📝</div>
          <div class="action-title">编辑简历</div>
          <div class="action-desc">完善您的教学经历和资质</div>
        </div>
        <div class="action-card" @click="goToMyResume">
          <div class="action-icon">👁️</div>
          <div class="action-title">预览简历</div>
          <div class="action-desc">查看您在平台上的展示效果</div>
        </div>
        <div class="action-card" @click="goToMyContacts">
          <div class="action-icon">📋</div>
          <div class="action-title">联系记录</div>
          <div class="action-desc">查看谁联系了您</div>
        </div>
        <div class="action-card" @click="goToMyReviews">
          <div class="action-icon">⭐</div>
          <div class="action-title">我的评价</div>
          <div class="action-desc">查看家长对您的评价</div>
        </div>
      </div>

      <!-- 最近联系 -->
      <div class="recent-contacts">
        <h3>📞 最近联系我的人</h3>
        <div v-if="recentContacts.length === 0" class="empty-state">
          <p>暂无联系记录</p>
        </div>
        <div v-else class="contact-list">
          <div v-for="contact in recentContacts" :key="contact.id" class="contact-item">
            <div class="contact-info">
              <div class="contact-name">{{ contact.parent_name || '家长' }}</div>
              <div class="contact-time">{{ formatTime(contact.created_at) }}</div>
            </div>
            <div class="contact-status" :class="contact.payment_status">
              {{ contact.payment_status === 'success' ? '已支付' : '待处理' }}
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth.store'
import { businessAPI } from '../../utils/http'

const router = useRouter()
const authStore = useAuthStore()

const user = computed(() => authStore.user)

// 统计数据
const stats = ref({
  views: 0,
  contacts: 0,
  rating: '4.9',
  earnings: 0
})

// 最近联系记录
const recentContacts = ref([])

onMounted(() => {
  loadStats()
  loadContacts()
})

// 加载统计数据
const loadStats = async () => {
  try {
    const response = await businessAPI.get('/teacher/stats')
    if (response.success && response.data) {
      stats.value = response.data
    }
  } catch (error) {
    console.log('加载统计数据失败，使用默认值')
  }
}

// 加载联系记录
const loadContacts = async () => {
  try {
    const response = await businessAPI.get('/teacher/contacts', {
      params: { page: 1, limit: 5 }
    })
    if (response.success && response.data?.contacts) {
      recentContacts.value = response.data.contacts
    }
  } catch (error) {
    console.log('加载联系记录失败，使用默认值')
  }
}

const goHome = () => {
  router.push('/')
}

const goToEditProfile = () => {
  router.push('/teacher/profile')
}

const goToMyResume = () => {
  router.push('/teacher/resume')
}

const goToMyContacts = () => {
  router.push('/teacher/contacts')
}

const goToMyReviews = () => {
  router.push('/teacher/reviews')
}

const handleLogout = async () => {
  await authStore.handleLogout()
  router.push('/login')
}

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  return date.toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.dashboard-page {
  min-height: 100vh;
  background: var(--bg-primary);
  padding-bottom: 40px;
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 40px;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  margin: 20px 40px;
  box-shadow: var(--shadow-card);
}

.nav-brand h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: var(--accent-primary);
}

.dashboard-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 40px;
}

.welcome-card {
  background: var(--accent-gradient);
  border-radius: var(--radius-xl);
  padding: 40px;
  margin-bottom: 24px;
  box-shadow: var(--shadow-lg);
}

.welcome-content h1 {
  margin: 0 0 8px 0;
  font-size: 28px;
  font-weight: 600;
  color: white;
}

.welcome-content p {
  margin: 0;
  color: rgba(255, 255, 255, 0.9);
}

.welcome-actions .el-button {
  background: white;
  color: var(--accent-primary);
  border: none;
  border-radius: var(--radius-md);
  font-weight: 600;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

.stat-card {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  padding: 24px;
  text-align: center;
  box-shadow: var(--shadow-card);
}

.stat-icon {
  font-size: 32px;
  margin-bottom: 12px;
}

.stat-number {
  font-size: 36px;
  font-weight: 700;
  color: var(--accent-primary);
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: var(--text-secondary);
}

.action-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

@media (max-width: 768px) {
  .action-grid {
    grid-template-columns: repeat(2, 1fr);
  }
}

.action-card {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  padding: 28px 20px;
  text-align: center;
  box-shadow: var(--shadow-card);
  cursor: pointer;
  transition: all var(--transition-normal) ease;
}

.action-card:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
}

.action-icon {
  font-size: 40px;
  margin-bottom: 16px;
}

.action-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.action-desc {
  font-size: 13px;
  color: var(--text-secondary);
}

.recent-contacts {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-card);
}

.recent-contacts h3 {
  margin: 0 0 20px 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}

.empty-state {
  text-align: center;
  padding: 40px;
  color: var(--text-muted);
}

.contact-list {
  display: flex;
  flex-direction: column;
}

.contact-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 0;
  border-bottom: 1px solid var(--border-light);
}

.contact-item:last-child {
  border-bottom: none;
}

.contact-name {
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.contact-time {
  font-size: 12px;
  color: var(--text-muted);
}

.contact-status {
  padding: 4px 12px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 500;
}

.contact-status.success {
  background: #DCFCE7;
  color: #166534;
}

.contact-status.pending {
  background: #FEF3C7;
  color: #92400E;
}
</style>