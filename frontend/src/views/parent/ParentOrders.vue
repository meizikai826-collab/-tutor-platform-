<!-- frontend/src/views/parent/ParentOrders.vue -->
<template>
  <div class="orders-page">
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

    <div class="orders-container">
      <h1 class="page-title">📋 我的订单</h1>

      <!-- 加载状态 -->
      <div v-if="loading" class="loading-state">
        <el-icon class="is-loading" size="40"><Loading /></el-icon>
        <span>加载中...</span>
      </div>

      <!-- 订单列表 -->
      <div v-else-if="orders.length > 0" class="orders-list">
        <el-card v-for="order in orders" :key="order.id" class="order-card">
          <div class="order-header">
            <div class="order-teacher">{{ order.teacher_name || '老师' }}</div>
            <div class="order-status" :class="order.status">
              {{ order.status === 'success' ? '✅ 已支付' : '⏳ 待支付' }}
            </div>
          </div>
          <div class="order-details">
            <div class="order-row">
              <span class="label">订单号：</span>
              <span class="value">{{ order.id }}</span>
            </div>
            <div class="order-row">
              <span class="label">金额：</span>
              <span class="value price">¥{{ order.amount }}</span>
            </div>
            <div class="order-row">
              <span class="label">时间：</span>
              <span class="value">{{ formatTime(order.created_at) }}</span>
            </div>
            <div v-if="order.paid_at" class="order-row">
              <span class="label">支付时间：</span>
              <span class="value">{{ formatTime(order.paid_at) }}</span>
            </div>
          </div>
        </el-card>

        <!-- 分页 -->
        <div class="pagination-wrapper">
          <el-pagination
            v-model:current-page="currentPage"
            :page-size="pageSize"
            :total="total"
            layout="prev, pager, next"
            @current-change="loadOrders"
          />
        </div>
      </div>

      <!-- 空状态 -->
      <div v-else class="empty-state">
        <p>还没有订单记录</p>
        <el-button type="primary" @click="goToTeacherList">立即搜索老师</el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Loading } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../../stores/auth.store'
import { paymentAPI } from '../../utils/http'

const router = useRouter()
const authStore = useAuthStore()

const loading = ref(false)
const orders = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

onMounted(() => {
  loadOrders()
})

const loadOrders = async () => {
  loading.value = true
  try {
    const response = await paymentAPI.get('/payments/history', {
      params: {
        parent_id: authStore.user.id,
        page: currentPage.value,
        limit: pageSize.value
      }
    })
    if (response.success && response.data) {
      orders.value = response.data.orders || []
      total.value = response.data.pagination?.total || 0
    }
  } catch (error) {
    console.error('加载订单失败:', error)
    ElMessage.error('加载订单失败')
  } finally {
    loading.value = false
  }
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

const formatTime = (time) => {
  if (!time) return '-'
  const date = new Date(time)
  return date.toLocaleDateString('zh-CN') + ' ' + date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}
</script>

<style scoped>
.orders-page {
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

.orders-container {
  max-width: 800px;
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

.orders-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.order-card {
  border-radius: var(--radius-lg);
}

:deep(.el-card) {
  background: var(--bg-card);
  box-shadow: var(--shadow-card);
  border-radius: var(--radius-lg);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.order-teacher {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}

.order-status {
  padding: 4px 12px;
  border-radius: var(--radius-md);
  font-size: 12px;
  font-weight: 600;
}

.order-status.success {
  background: #e8f5e9;
  color: #4caf50;
}

.order-status.pending {
  background: #fff3e0;
  color: #ff9800;
}

.order-details {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.order-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.order-row .label {
  color: var(--text-secondary);
  font-size: 13px;
  min-width: 70px;
}

.order-row .value {
  color: var(--text-secondary);
  font-size: 13px;
}

.order-row .price {
  font-weight: 600;
  color: var(--color-danger);
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 20px;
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
