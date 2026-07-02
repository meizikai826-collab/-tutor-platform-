<!-- frontend/src/views/parent/ParentDashboard.vue -->
<template>
  <div class="dashboard-page">
    <!-- 顶部导航 -->
    <div class="navbar">
      <div class="nav-brand">
        <h2 @click="goHome" style="cursor:pointer;">🎓 家教平台</h2>
      </div>
      <div class="nav-links">
        <el-button @click="goToTeacherList">搜索老师</el-button>
        <el-button type="danger" @click="handleLogout">退出登录</el-button>
      </div>
    </div>

    <div class="dashboard-container">
      <!-- 欢迎卡片 -->
      <div class="welcome-card">
        <div class="welcome-content">
          <h1>👋 欢迎回来，{{ user?.username }}</h1>
          <p>为孩子找到最合适的家教老师</p>
        </div>
      </div>

      <!-- 统计数据 -->
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon">📚</div>
          <div class="stat-number">{{ stats.totalContacts }}</div>
          <div class="stat-label">联系过的老师</div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">✅</div>
          <div class="stat-number">{{ stats.paidContacts }}</div>
          <div class="stat-label">已支付</div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">💰</div>
          <div class="stat-number">¥{{ stats.totalSpent }}</div>
          <div class="stat-label">累计消费</div>
        </div>
      </div>

      <!-- 功能卡片 -->
      <div class="action-grid">
        <div class="action-card" @click="goToTeacherList">
          <div class="action-icon">🔍</div>
          <div class="action-title">搜索老师</div>
          <div class="action-desc">找到最适合孩子的家教老师</div>
        </div>
        <div class="action-card" @click="goToMyOrders">
          <div class="action-icon">📋</div>
          <div class="action-title">我的订单</div>
          <div class="action-desc">查看支付记录和联系方式</div>
        </div>
        <div class="action-card" @click="goToMyFavorites">
          <div class="action-icon">⭐</div>
          <div class="action-title">收藏的老师</div>
          <div class="action-desc">管理您收藏的老师</div>
        </div>
      </div>

      <!-- 最近订单 -->
      <div class="recent-orders">
        <h3>📋 最近的联系</h3>
        <div v-if="recentOrders.length === 0" class="empty-state">
          <p>还没有联系记录</p>
          <el-button type="primary" @click="goToTeacherList">立即搜索老师</el-button>
        </div>
        <div v-else class="order-list">
          <div v-for="order in recentOrders" :key="order.id" class="order-item">
            <div class="order-info">
              <div class="order-teacher">{{ order.teacher_name || '老师' }}</div>
              <div class="order-time">{{ formatTime(order.created_at) }}</div>
            </div>
            <div class="order-status" :class="order.payment_status">
              {{ order.payment_status === 'success' ? '✅ 已支付' : '⏳ 待支付' }}
            </div>
          </div>
        </div>
      </div>

      <!-- 推荐老师 -->
      <div class="recommended-section">
        <h3>🌟 为您推荐</h3>
        <div v-if="recommendedTeachers.length === 0" class="empty-state">
          <p>暂无推荐老师</p>
        </div>
        <div v-else class="recommended-grid">
          <div v-for="teacher in recommendedTeachers" :key="teacher.id" class="teacher-card-mini" @click="viewTeacher(teacher.id)">
            <div class="teacher-info">
              <div class="teacher-name">{{ teacher.name || teacher.username }}</div>
              <div class="teacher-tags">
                <span class="tag">{{ teacher.title || '专业家教老师' }}</span>
              </div>
            </div>
            <el-button type="primary" size="small">查看</el-button>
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
  totalContacts: 0,
  paidContacts: 0,
  totalSpent: 0
})

// 最近订单
const recentOrders = ref([])

// 推荐老师
const recommendedTeachers = ref([])

onMounted(() => {
  loadStats()
  loadRecentContacts()
  loadRecommendedTeachers()
})

// 加载统计数据
const loadStats = async () => {
  try {
    const response = await businessAPI.get('/parent/stats')
    if (response.success && response.data) {
      stats.value = response.data
    }
  } catch (error) {
    console.log('加载统计数据失败:', error)
  }
}

// 加载最近联系
const loadRecentContacts = async () => {
  try {
    const response = await businessAPI.get('/parent/recent-contacts', {
      params: { limit: 5 }
    })
    if (response.success && response.data?.contacts) {
      recentOrders.value = response.data.contacts
    }
  } catch (error) {
    console.log('加载联系记录失败:', error)
  }
}

// 加载推荐老师
const loadRecommendedTeachers = async () => {
  try {
    const response = await businessAPI.get('/parent/recommended', {
      params: { limit: 4 }
    })
    if (response.success && response.data?.teachers) {
      recommendedTeachers.value = response.data.teachers
    }
  } catch (error) {
    console.log('加载推荐老师失败:', error)
  }
}

const goHome = () => {
  router.push('/')
}

const goToTeacherList = () => {
  router.push('/teachers')
}

const goToMyOrders = () => {
  router.push('/parent/orders')
}

const goToMyFavorites = () => {
  router.push('/parent/favorites')
}

const viewTeacher = (id) => {
  router.push(`/teachers/${id}`)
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

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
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
  grid-template-columns: repeat(3, 1fr);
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

.recent-orders,
.recommended-section {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: var(--shadow-card);
}

.recent-orders h3,
.recommended-section h3 {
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

.order-list {
  display: flex;
  flex-direction: column;
}

.order-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 0;
  border-bottom: 1px solid var(--border-light);
}

.order-item:last-child {
  border-bottom: none;
}

.order-teacher {
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.order-time {
  font-size: 12px;
  color: var(--text-muted);
}

.order-status {
  padding: 4px 12px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 500;
}

.order-status.success {
  background: #DCFCE7;
  color: #166534;
}

.order-status.pending {
  background: #FEF3C7;
  color: #92400E;
}

.recommended-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 16px;
}

.teacher-card-mini {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all var(--transition-normal) ease;
}

.teacher-card-mini:hover {
  background: var(--accent-primary);
  color: white;
}

.teacher-card-mini:hover .teacher-name,
.teacher-card-mini:hover .tag {
  color: white;
}

.teacher-name {
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.teacher-tags {
  display: flex;
  gap: 8px;
}

.tag {
  padding: 2px 8px;
  background: var(--bg-card);
  color: var(--accent-primary);
  border-radius: var(--radius-full);
  font-size: 11px;
}

.teacher-card-mini .el-button {
  flex-shrink: 0;
}
</style>