<!-- frontend/src/views/ContactTeacher.vue -->
<template>
  <div class="contact-page">
    <!-- 顶部导航 -->
    <div class="navbar">
      <div class="nav-brand">
        <h2 @click="goBack" style="cursor:pointer;">🎓 家教平台</h2>
      </div>
      <div class="nav-links">
        <el-button @click="goBack">返回</el-button>
      </div>
    </div>

    <div class="contact-container">
      <!-- 支付页面 -->
      <div v-if="!paymentSuccess" class="payment-card">
        <div class="payment-header">
          <h1>💬 联系老师</h1>
          <p>完成支付后即可查看联系方式</p>
        </div>

        <div class="teacher-info-card">
          <div class="teacher-avatar">
            <el-avatar :size="60" :icon="UserFilled" />
          </div>
          <div class="teacher-details">
            <div class="teacher-name">{{ teacher?.name || teacher?.username }}</div>
            <div class="teacher-subject">
              {{ teacher?.subjects?.map(s => s.name).join('、') || teacher?.title || '家教老师' }}
            </div>
          </div>
        </div>

        <div class="payment-amount">
          <div class="amount-label">支付金额</div>
          <div class="amount-value">¥{{ paymentAmount }}</div>
        </div>

        <div class="features-section">
          <div class="feature-title">您将获得</div>
          <div class="feature-list">
            <div class="feature-item">
              <div class="feature-icon">📞</div>
              <div class="feature-text">老师联系电话</div>
            </div>
            <div class="feature-item">
              <div class="feature-icon">💬</div>
              <div class="feature-text">老师微信/QQ</div>
            </div>
            <div class="feature-item">
              <div class="feature-icon">🛡️</div>
              <div class="feature-text">官方认证保障</div>
            </div>
          </div>
        </div>

        <div class="payment-methods">
          <div class="method-title">选择支付方式</div>
          <div class="methods-grid">
            <div
              class="method-item"
              :class="{ active: selectedMethod === 'wechat' }"
              @click="selectedMethod = 'wechat'"
            >
              <div class="method-icon wechat">💚</div>
              <div class="method-name">微信支付</div>
            </div>
            <div
              class="method-item"
              :class="{ active: selectedMethod === 'alipay' }"
              @click="selectedMethod = 'alipay'"
            >
              <div class="method-icon alipay">💙</div>
              <div class="method-name">支付宝</div>
            </div>
          </div>
        </div>

        <div class="payment-button-container">
          <el-button
            type="primary"
            size="large"
            :loading="isProcessing"
            class="pay-button"
            @click="initiatePayment"
          >
            立即支付 ¥{{ paymentAmount }}
          </el-button>
        </div>

        <div class="security-note">
          🔒 支付安全由平台保障，7x24小时客服支持
        </div>
      </div>

      <!-- 支付成功页面 -->
      <div v-else class="success-card">
        <div class="success-icon">✅</div>
        <h1>支付成功！</h1>
        <p class="success-message">您现在可以联系老师了</p>

        <div class="contact-info">
          <div class="contact-item">
            <div class="contact-icon">📞</div>
            <div class="contact-details">
              <div class="contact-label">联系电话</div>
              <div class="contact-value">{{ contactInfo.phone }}</div>
            </div>
          </div>
          <div class="contact-item">
            <div class="contact-icon">💬</div>
            <div class="contact-details">
              <div class="contact-label">微信号</div>
              <div class="contact-value">{{ contactInfo.wechat }}</div>
            </div>
          </div>
        </div>

        <div class="success-actions">
          <el-button type="primary" size="large" @click="goToTeacherList">
            返回搜索更多老师
          </el-button>
        </div>
      </div>
    </div>

    <!-- 加载遮罩 -->
    <div v-if="isProcessing" class="loading-overlay">
      <div class="loading-content">
        <el-icon class="is-loading" size="40"><Loading /></el-icon>
        <div class="loading-text">正在处理支付...</div>
      </div>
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
import { createPaymentOrder, simulatePayment } from '../services/payment.service'

const router = useRouter()
const route = useRoute()
const teacherStore = useTeacherStore()
const authStore = useAuthStore()

const teacher = computed(() => teacherStore.getCurrentTeacher)
const paymentAmount = ref(10)
const selectedMethod = ref('wechat')
const isProcessing = ref(false)
const paymentSuccess = ref(false)
const orderId = ref(null)

const contactInfo = ref({
  phone: '138-0000-0000',
  wechat: 'teacher_wxid'
})

onMounted(() => {
  // 检查是否登录
  if (!authStore.user) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  const teacherId = route.params.teacherId
  if (teacherId) {
    teacherStore.fetchTeacherById(teacherId)
  } else {
    ElMessage.error('缺少老师信息')
    router.push('/teachers')
  }
})

const initiatePayment = async () => {
  // 检查用户是否登录
  if (!authStore.user) {
    ElMessage.error('请先登录')
    router.push('/login')
    return
  }

  // 检查老师信息
  if (!teacher.value) {
    ElMessage.error('老师信息未加载，请返回重试')
    return
  }

  // 检查支付参数
  if (!authStore.user.id) {
    ElMessage.error('用户信息异常，请重新登录')
    router.push('/login')
    return
  }

  isProcessing.value = true

  try {
    console.log('开始支付流程:', {
      parentId: authStore.user.id,
      teacherId: teacher.value.id,
      amount: paymentAmount.value
    })

    // 创建支付订单
    const result = await createPaymentOrder(
      authStore.user.id,
      teacher.value.id,
      paymentAmount.value
    )

    console.log('创建订单结果:', result)

    if (result.success) {
      orderId.value = result.data.orderId

      // 模拟支付（实际项目中应该调用真实支付）
      const simulateResult = await simulatePayment(orderId.value)

      console.log('模拟支付结果:', simulateResult)

      if (simulateResult.success) {
        paymentSuccess.value = true
        ElMessage.success('支付成功！')
      } else {
        ElMessage.error(simulateResult.error?.message || '支付处理失败')
      }
    } else {
      ElMessage.error(result.error?.message || '创建订单失败')
    }
  } catch (error) {
    console.error('支付失败:', error)
    ElMessage.error(error.message || error.error?.message || '支付失败，请重试')
  } finally {
    isProcessing.value = false
  }
}

const goBack = () => {
  router.back()
}

const goToTeacherList = () => {
  router.push('/teachers')
}
</script>

<style scoped>
.contact-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 40px;
  background: rgba(255, 255, 255, 0.1);
}

.nav-brand h2 {
  margin: 0;
  color: white;
}

.contact-container {
  max-width: 480px;
  margin: 0 auto;
  padding: 20px;
}

.payment-card,
.success-card {
  background: white;
  border-radius: 20px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
}

.payment-header {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  padding: 30px 20px;
  text-align: center;
}

.payment-header h1 {
  margin: 0 0 8px 0;
  font-size: 24px;
}

.payment-header p {
  margin: 0;
  opacity: 0.9;
  font-size: 14px;
}

.teacher-info-card {
  display: flex;
  align-items: center;
  padding: 20px;
  background: #f8f9fa;
  margin: 20px;
  border-radius: 12px;
}

.teacher-details {
  flex: 1;
  margin-left: 15px;
}

.teacher-name {
  font-size: 18px;
  font-weight: bold;
  color: #333;
  margin-bottom: 4px;
}

.teacher-subject {
  font-size: 14px;
  color: #666;
}

.payment-amount {
  text-align: center;
  padding: 30px 20px;
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  margin: 0 20px 20px;
  border-radius: 12px;
  color: white;
}

.amount-label {
  font-size: 14px;
  margin-bottom: 8px;
  opacity: 0.9;
}

.amount-value {
  font-size: 48px;
  font-weight: bold;
}

.features-section {
  padding: 0 20px 20px;
}

.feature-title {
  font-size: 16px;
  font-weight: bold;
  color: #333;
  margin-bottom: 12px;
}

.feature-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.feature-item {
  display: flex;
  align-items: center;
  padding: 12px 15px;
  background: #f8f9fa;
  border-radius: 10px;
}

.feature-icon {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
  font-size: 18px;
}

.feature-text {
  flex: 1;
  font-size: 14px;
  color: #333;
}

.payment-methods {
  padding: 0 20px 20px;
}

.method-title {
  font-size: 16px;
  font-weight: bold;
  color: #333;
  margin-bottom: 12px;
}

.methods-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.method-item {
  padding: 20px;
  border: 2px solid #e0e0e0;
  border-radius: 12px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
}

.method-item:hover {
  border-color: #667eea;
  background: #f8f9fa;
}

.method-item.active {
  border-color: #667eea;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
}

.method-icon {
  font-size: 32px;
  margin-bottom: 8px;
}

.method-name {
  font-size: 14px;
  color: #333;
  font-weight: 500;
}

.payment-button-container {
  padding: 0 20px 20px;
}

.pay-button {
  width: 100%;
  height: 50px;
  font-size: 18px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

.pay-button:hover {
  background: linear-gradient(135deg, #5a6fd6 0%, #6a4190 100%);
}

.security-note {
  text-align: center;
  padding: 0 20px 20px;
  font-size: 12px;
  color: #999;
}

/* 成功页面 */
.success-card {
  padding: 40px 20px;
  text-align: center;
}

.success-icon {
  font-size: 80px;
  margin-bottom: 20px;
}

.success-card h1 {
  font-size: 28px;
  color: #333;
  margin: 0 0 8px 0;
}

.success-message {
  font-size: 14px;
  color: #666;
  margin: 0 0 30px 0;
}

.contact-info {
  background: #f8f9fa;
  border-radius: 15px;
  padding: 20px;
  margin: 0 20px 30px;
}

.contact-item {
  display: flex;
  align-items: center;
  padding: 15px;
  background: white;
  border-radius: 10px;
  margin-bottom: 10px;
}

.contact-item:last-child {
  margin-bottom: 0;
}

.contact-icon {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 15px;
  font-size: 18px;
}

.contact-details {
  flex: 1;
  text-align: left;
}

.contact-label {
  font-size: 12px;
  color: #999;
  margin-bottom: 2px;
}

.contact-value {
  font-size: 16px;
  color: #333;
  font-weight: 500;
}

.success-actions {
  padding: 0 20px;
}

.success-actions .el-button {
  width: 100%;
  height: 50px;
  font-size: 16px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border: none;
}

/* 加载遮罩 */
.loading-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.loading-content {
  background: white;
  padding: 40px;
  border-radius: 15px;
  text-align: center;
}

.loading-text {
  margin-top: 15px;
  font-size: 14px;
  color: #666;
}
</style>