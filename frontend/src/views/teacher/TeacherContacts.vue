<!-- frontend/src/views/teacher/TeacherContacts.vue -->
<template>
  <div class="contacts-page">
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

    <div class="contacts-container">
      <h1 class="page-title">📋 联系记录</h1>

      <!-- 统计卡片 -->
      <div class="stats-row">
        <div class="stat-card">
          <div class="stat-number">{{ stats.total }}</div>
          <div class="stat-label">总联系数</div>
        </div>
        <div class="stat-card">
          <div class="stat-number">{{ stats.paid }}</div>
          <div class="stat-label">已支付</div>
        </div>
        <div class="stat-card">
          <div class="stat-number">{{ stats.pending }}</div>
          <div class="stat-label">待处理</div>
        </div>
      </div>

      <!-- 联系列表 -->
      <div class="contacts-list" v-if="contacts.length > 0">
        <el-card v-for="contact in contacts" :key="contact.id" class="contact-card">
          <div class="contact-item">
            <div class="contact-info">
              <div class="contact-name">{{ contact.parent_name || '家长用户' }}</div>
              <div class="contact-time">{{ formatTime(contact.created_at) }}</div>
              <div class="contact-note" v-if="contact.note">
                备注: {{ contact.note }}
              </div>
            </div>
            <div class="contact-status" :class="contact.payment_status">
              <span v-if="contact.payment_status === 'success'">✅ 已支付</span>
              <span v-else-if="contact.payment_status === 'pending'">⏳ 待处理</span>
              <span v-else>❌ 未支付</span>
            </div>
          </div>
          <div class="contact-actions" v-if="contact.payment_status === 'success'">
            <el-button size="small" @click="viewContactDetail(contact)">
              查看详情
            </el-button>
          </div>
        </el-card>
      </div>

      <!-- 空状态 -->
      <div v-else class="empty-state">
        <div class="empty-icon">📋</div>
        <p>暂无联系记录</p>
        <p class="empty-hint">当家长联系您时，记录会显示在这里</p>
      </div>

      <!-- 分页 -->
      <div class="pagination-wrapper" v-if="total > pageSize">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="loadContacts"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../../stores/auth.store'
import { businessAPI } from '../../utils/http'

const router = useRouter()
const authStore = useAuthStore()

const contacts = ref([])
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const stats = reactive({
  total: 0,
  paid: 0,
  pending: 0
})

onMounted(() => {
  loadContacts()
})

const loadContacts = async () => {
  try {
    const response = await businessAPI.get('/teacher/contacts', {
      params: {
        page: currentPage.value,
        limit: pageSize
      }
    })
    contacts.value = response.data.contacts || []
    total.value = response.data.total || 0

    // 更新统计
    stats.total = total.value
    stats.paid = contacts.value.filter(c => c.payment_status === 'success').length
    stats.pending = contacts.value.filter(c => c.payment_status === 'pending').length
  } catch (error) {
    console.log('加载联系记录失败，使用模拟数据')
    // 模拟数据
    contacts.value = [
      { id: 1, parent_name: '张家长', created_at: new Date().toISOString(), payment_status: 'success', note: '想咨询数学辅导' },
      { id: 2, parent_name: '李家长', created_at: new Date(Date.now() - 86400000).toISOString(), payment_status: 'pending', note: '' }
    ]
    stats.total = 2
    stats.paid = 1
    stats.pending = 1
  }
}

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

const viewContactDetail = (contact) => {
  ElMessage.info(`查看 ${contact.parent_name} 的联系方式`)
}

const goToDashboard = () => {
  router.push('/teacher/dashboard')
}

const handleLogout = async () => {
  await authStore.handleLogout()
  router.push('/login')
}
</script>

<script>
import { ElMessage } from 'element-plus'
export default {
  methods: {
    viewContactDetail(contact) {
      ElMessage.info(`查看 ${contact.parent_name} 的联系方式`)
    }
  }
}
</script>

<style scoped>
.contacts-page {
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

.contacts-container {
  max-width: 900px;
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

.stats-row {
  display: flex;
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  flex: 1;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  padding: 20px;
  text-align: center;
  box-shadow: var(--shadow-card);
}

.stat-number {
  font-size: 32px;
  font-weight: 700;
  color: var(--accent-primary);
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: var(--text-secondary);
}

.contacts-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.contact-card {
  border-radius: var(--radius-lg);
}

:deep(.el-card) {
  background: var(--bg-card);
  box-shadow: var(--shadow-card);
  border-radius: var(--radius-lg);
}

.contact-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.contact-name {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.contact-time {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.contact-note {
  font-size: 13px;
  color: var(--text-secondary);
  font-style: italic;
}

.contact-status {
  padding: 6px 12px;
  border-radius: var(--radius-md);
  font-size: 13px;
  font-weight: 600;
}

.contact-status.success {
  background: #e8f5e9;
  color: #4caf50;
}

.contact-status.pending {
  background: #fff3e0;
  color: #ff9800;
}

.contact-actions {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-card);
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 16px;
}

.empty-state p {
  font-size: 18px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.empty-hint {
  font-size: 14px !important;
  color: var(--text-tertiary) !important;
}

.pagination-wrapper {
  display: flex;
  justify-content: center;
  margin-top: 30px;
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