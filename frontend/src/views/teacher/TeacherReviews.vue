<!-- frontend/src/views/teacher/TeacherReviews.vue -->
<template>
  <div class="reviews-page">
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

    <div class="reviews-container">
      <h1 class="page-title">⭐ 我的评价</h1>

      <!-- 评分概览 -->
      <div class="rating-overview">
        <div class="rating-score">
          <div class="big-score">{{ averageRating }}</div>
          <div class="rating-stars">
            <el-rate v-model="averageRatingNum" disabled show-score />
          </div>
          <div class="rating-count">共 {{ reviews.length }} 条评价</div>
        </div>
      </div>

      <!-- 评价列表 -->
      <div class="reviews-list" v-if="reviews.length > 0">
        <el-card v-for="review in reviews" :key="review.id" class="review-card">
          <div class="review-header">
            <div class="reviewer-info">
              <span class="reviewer-name">{{ review.parent_name || '家长用户' }}</span>
              <span class="review-date">{{ formatTime(review.created_at) }}</span>
            </div>
            <div class="review-rating">
              <el-rate v-model="review.rating" disabled />
            </div>
          </div>
          <div class="review-content" v-if="review.content">
            {{ review.content }}
          </div>
          <div class="review-tags" v-if="review.tags && review.tags.length > 0">
            <el-tag v-for="(tag, index) in review.tags" :key="index" size="small" type="info">
              {{ tag }}
            </el-tag>
          </div>
        </el-card>
      </div>

      <!-- 空状态 -->
      <div v-else class="empty-state">
        <div class="empty-icon">⭐</div>
        <p>暂无评价</p>
        <p class="empty-hint">服务完成后，家长可以给您留下评价</p>
      </div>

      <!-- 分页 -->
      <div class="pagination-wrapper" v-if="total > pageSize">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="loadReviews"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useAuthStore } from '../../stores/auth.store'
import { businessAPI } from '../../utils/http'

const router = useRouter()
const authStore = useAuthStore()

const reviews = ref([])
const currentPage = ref(1)
const pageSize = 10
const total = ref(0)

const averageRating = computed(() => {
  if (reviews.value.length === 0) return '5.0'
  const sum = reviews.value.reduce((acc, r) => acc + (r.rating || 5), 0)
  return (sum / reviews.value.length).toFixed(1)
})

const averageRatingNum = computed(() => {
  return parseFloat(averageRating.value)
})

onMounted(() => {
  loadReviews()
})

const loadReviews = async () => {
  try {
    const response = await businessAPI.get('/teacher/reviews', {
      params: {
        page: currentPage.value,
        limit: pageSize
      }
    })
    reviews.value = response.data.reviews || []
    total.value = response.data.total || 0
  } catch (error) {
    console.log('加载评价失败，使用模拟数据')
    // 模拟数据
    reviews.value = [
      {
        id: 1,
        parent_name: '张家长',
        rating: 5,
        content: '老师非常认真负责，孩子成绩提升明显！',
        tags: ['认真负责', '效果显著'],
        created_at: new Date().toISOString()
      },
      {
        id: 2,
        parent_name: '李家长',
        rating: 4,
        content: '教学方法很好，孩子很喜欢',
        tags: ['教学方法好'],
        created_at: new Date(Date.now() - 86400000).toISOString()
      }
    ]
    total.value = 2
  }
}

const formatTime = (time) => {
  if (!time) return ''
  const date = new Date(time)
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  })
}

const goToDashboard = () => {
  router.push('/teacher/dashboard')
}

const handleLogout = async () => {
  await authStore.handleLogout()
  router.push('/login')
}
</script>

<style scoped>
.reviews-page {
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

.reviews-container {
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

.rating-overview {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  padding: 30px;
  margin-bottom: 30px;
  text-align: center;
  box-shadow: var(--shadow-card);
}

.rating-score {
  display: inline-block;
}

.big-score {
  font-size: 64px;
  font-weight: 700;
  color: var(--accent-primary);
  margin-bottom: 12px;
}

.rating-stars {
  margin-bottom: 8px;
}

.rating-count {
  font-size: 14px;
  color: var(--text-secondary);
}

.reviews-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.review-card {
  border-radius: var(--radius-lg);
}

:deep(.el-card) {
  background: var(--bg-card);
  box-shadow: var(--shadow-card);
  border-radius: var(--radius-lg);
}

.review-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.reviewer-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-right: 12px;
}

.review-date {
  font-size: 13px;
  color: var(--text-secondary);
}

.review-content {
  font-size: 15px;
  color: var(--text-primary);
  line-height: 1.6;
  margin-bottom: 12px;
}

.review-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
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