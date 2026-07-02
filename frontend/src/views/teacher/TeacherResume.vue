<template>
  <div class="resume-page">
    <div class="navbar">
      <div class="nav-brand">
        <h2 @click="goToDashboard" style="cursor:pointer;">🎓 家教平台</h2>
      </div>
      <div class="nav-links">
        <el-button @click="goToDashboard">返回中心</el-button>
        <el-button type="primary" @click="goToEditProfile">编辑简历</el-button>
      </div>
    </div>

    <div class="resume-container">
      <div v-if="loading" class="loading-state">
        <el-icon class="is-loading" size="40"><Loading /></el-icon>
        <span>加载中...</span>
      </div>

      <div v-else class="resume-content">
        <div class="export-actions">
          <el-button type="primary" @click="exportToWord" :loading="exporting">📄 导出Word</el-button>
        </div>

        <!-- 重新设计的头部区域：绿色渐变背景 + 大头像 + 白色文字 -->
        <div class="resume-header-new">
          <div class="header-avatar">
            <el-avatar :size="120" :icon="UserFilled" />
          </div>
          <div class="header-info">
            <h1>{{ profile.name || '未设置姓名' }}</h1>
            <p class="header-title">{{ profile.title || '专业家教老师' }}</p>
            <div class="header-rating">
              <el-rate v-model="ratingNum" disabled show-score score-template="{value} 分" />
              <span class="rating-text">{{ profile.rating_text || '超赞老师' }}</span>
            </div>
            <div class="header-location">
              <i class="el-icon-location"></i>
              <span>{{ profile.location || '未设置地区' }}</span>
            </div>
          </div>
        </div>

        <div v-if="profile.slogan" class="slogan-section">
          <p>"{{ profile.slogan }}"</p>
        </div>

        <!-- 重新设计的统计数据区域：3个圆形卡片 -->
        <div class="stats-section-new">
          <div class="stat-card-new">
            <div class="stat-icon">⏰</div>
            <div class="stat-value">{{ profile.experience || '0' }}</div>
            <div class="stat-label">教学经验(年)</div>
          </div>
          <div class="stat-card-new">
            <div class="stat-icon">👥</div>
            <div class="stat-value">{{ profile.students || '0' }}</div>
            <div class="stat-label">辅导学生</div>
          </div>
          <div class="stat-card-new">
            <div class="stat-icon">⭐</div>
            <div class="stat-value">{{ ratingNum || 4.9 }}</div>
            <div class="stat-label">综合评分</div>
          </div>
        </div>

        <el-card v-if="profile.school || profile.degree" class="section-card education-card">
          <template #header>
            <div class="section-title"><i class="el-icon-reading"></i>学历资质</div>
          </template>
          <div class="education-content">
            <div class="education-info">
              <div class="school-row"><span class="school-name">{{ profile.school || '未填写' }}</span></div>
              <p class="major-text">{{ profile.major || '' }} · {{ profile.degree || '' }}</p>
            </div>
            <div v-if="profile.certificate" class="certificate-item">
              <i class="el-icon-circle-check"></i><span>{{ profile.certificate }}</span>
            </div>
          </div>
        </el-card>

        <el-card class="section-card">
          <template #header>
            <div class="section-title"><i class="el-icon-notebook-2"></i>授课科目</div>
          </template>
          <div class="subject-tags">
            <el-tag v-for="(subject, index) in profile.subjects" :key="index" type="primary">
              {{ subject.name }} ({{ subject.level || '全年级' }})
            </el-tag>
            <span v-if="!profile.subjects?.length" class="empty-text">暂无授课科目</span>
          </div>
        </el-card>

        <el-card v-if="profile.methods?.length" class="section-card">
          <template #header>
            <div class="section-title"><i class="el-icon-lightbulb"></i>教学方法</div>
          </template>
          <ul class="method-list">
            <li v-for="(method, index) in profile.methods" :key="index" class="method-item">{{ method }}</li>
          </ul>
        </el-card>

        <!-- 教学案例区块（重点展示） -->
        <div v-if="profile.cases && profile.cases.length > 0" class="cases-section">
          <div class="section-title-cases">🏆 教学案例展示</div>
          <div v-for="(case_item, index) in profile.cases" :key="index" class="case-item">
            <div class="case-header">
              <div class="case-title">{{ case_item.studentName || '学生' }} · {{ case_item.subject || '科目' }}</div>
              <div class="case-meta">{{ case_item.date || '' }}</div>
            </div>

            <!-- 分数对比区 -->
            <div v-if="case_item.beforeScore !== undefined || case_item.afterScore !== undefined" class="score-comparison">
              <div class="score-box before">
                <div class="score-label">补习前</div>
                <div class="score-value">{{ case_item.beforeScore || 0 }}分</div>
              </div>
              <div class="arrow-icon">→</div>
              <div class="score-box after">
                <div class="score-label">补习后</div>
                <div class="score-value">{{ case_item.afterScore || 0 }}分</div>
              </div>
            </div>

            <!-- 案例图片网格 -->
            <div v-if="case_item.images && case_item.images.length > 0" class="case-images-grid">
              <div v-for="(image, imgIndex) in case_item.images" :key="imgIndex" class="image-item">
                <el-image
                  :src="image"
                  fit="cover"
                  :preview-src-list="case_item.images"
                  :initial-index="imgIndex"
                  :preview-teleported="true"
                  class="case-image"
                />
              </div>
            </div>

            <!-- 案例描述 -->
            <div v-if="case_item.description" class="case-desc">{{ case_item.description }}</div>
          </div>
        </div>

        <el-card v-if="profile.advantages?.length" class="section-card">
          <template #header>
            <div class="section-title"><i class="el-icon-star-off"></i>个人优势</div>
          </template>
          <div class="advantages-list">
            <div v-for="(advantage, index) in profile.advantages" :key="index" class="advantage-item">
              <span class="advantage-num">{{ index + 1 }}</span>
              <span class="advantage-text">{{ advantage }}</span>
            </div>
          </div>
        </el-card>

        <el-card v-if="profile.services?.length" class="section-card">
          <template #header>
            <div class="section-title"><i class="el-icon-service"></i>课后服务</div>
          </template>
          <div class="services-grid">
            <div v-for="(service, index) in profile.services" :key="index" class="service-item">
              <i class="el-icon-chat-line-round"></i><span>{{ service }}</span>
            </div>
          </div>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Loading, UserFilled } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { businessAPI, exportAPI } from '../../utils/http'

const router = useRouter()
const loading = ref(true)
const exporting = ref(false)
const profile = ref({})

const ratingNum = computed(() => parseFloat(profile.value.rating) || 4.9)

onMounted(() => loadProfile())

const loadProfile = async () => {
  try {
    const response = await businessAPI.get('/teacher/profile')
    if (response.success && response.data) profile.value = response.data
  } catch (error) {
    console.log('加载简历失败')
  } finally {
    loading.value = false
  }
}

const goToDashboard = () => router.push('/teacher/dashboard')
const goToEditProfile = () => router.push('/teacher/profile')

// 导出Word
const exportToWord = async () => {
  if (exporting.value) return
  exporting.value = true

  try {
    const d = profile.value
    if (!d?.name) {
      ElMessage.error('请先填写教师姓名')
      return
    }

    if (!d?.cases || d.cases.length === 0) {
      ElMessage.error('请先添加教学案例')
      return
    }

    // 调用后端 API 导出 Word
    const requestData = {
      name: d.name || '',
      phone: d.phone || '',
      title: d.title || '',
      photo: d.photo || '',
      location: d.location || '',
      school: d.school || '',
      major: d.major || '',
      degree: d.degree || '',
      certificate: d.certificate || '',
      experience: d.experience || '',
      students: d.students || '',
      slogan: d.slogan || '',
      rating: d.rating || '',
      subjects: d.subjects || [],
      methods: d.methods || [],
      advantages: d.advantages || [],
      cases: (d.cases || []).map(c => ({
        subject: c.subject || '',
        grade: c.grade || '',
        duration: c.duration || '',
        title: c.title || '',
        description: c.description || '',
        beforeScore: c.beforeScore || 0,
        afterScore: c.afterScore || 0,
        images: (c.images || []).map(img => {
          // 如果是完整 URL，转为相对路径
          if (img && img.startsWith('http')) {
            const match = img.match(/\/uploads\/[^\/]+\.(png|jpg|jpeg|gif)$/i);
            if (match) return '/' + match[0];
          }
          return img;
        })
      }))
    }
    console.log('导出请求数据:', JSON.stringify(requestData, null, 2));

    // exportAPI 设置了 responseType: 'blob'，axios 返回 AxiosResponse { data: Blob }
    const response = await exportAPI.post('/export-resume', requestData)
    console.log('API响应类型:', typeof response);

    // axios 返回 AxiosResponse，Blob 在 response.data 中
    const blobData = response?.data;
    if (!blobData || !(blobData instanceof Blob)) {
      console.error('获取 Blob 失败:', blobData);
      throw new Error('获取文件失败');
    }
    console.log('blobData:', blobData instanceof Blob ? '是 Blob ✓' : '不是 Blob ✗', blobData.size + ' bytes');

    // 直接使用 blobData 创建下载链接
    const url = window.URL.createObjectURL(blobData)
    const link = document.createElement('a')
    link.href = url
    link.download = d.name + '_简历.docx'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)

    ElMessage.success('Word导出成功')
  } catch (error) {
    console.error('导出Word失败:', error);
    console.error('错误详情:', error.response?.data);
    ElMessage.error(error?.message || '导出Word失败')
  } finally {
    exporting.value = false
  }
}

// 将 Blob 转换为 base64
const blobToBase64 = (blob) => {
  return new Promise((resolve, reject) => {
    const reader = new FileReader()
    reader.onload = () => resolve(reader.result)
    reader.onerror = reject
    reader.readAsDataURL(blob)
  })
}
</script>

<style scoped>
.resume-page {
  min-height: 100vh;
  background: var(--bg-primary);
  padding: 40px 20px;
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 40px;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  margin-bottom: 24px;
  box-shadow: var(--shadow-card);
}

.nav-brand h2 {
  margin: 0;
  font-size: 20px;
  font-weight: 600;
  color: var(--accent-primary);
}

.resume-container {
  max-width: 800px;
  margin: 0 auto;
}

/* 简历卡片 - 模拟A4纸张 */
.resume-card {
  background: white;
  border-radius: var(--radius-lg);
  box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.25);
  overflow: hidden;
  position: relative;
}

/* 模拟窗口装饰 */
.window-header {
  background: #F3F4F6;
  padding: 12px 16px;
  display: flex;
  gap: 8px;
  align-items: center;
}

.window-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #E5E7EB;
}

.window-dot:nth-child(1) { background: #EF4444; }
.window-dot:nth-child(2) { background: #F59E0B; }
.window-dot:nth-child(3) { background: #22C55E; }

.window-title {
  flex: 1;
  text-align: center;
  font-size: 12px;
  color: var(--text-muted);
}

/* 简历内容 */
.resume-content {
  padding: 40px;
}

/* 重新设计的头部区域：绿色渐变背景 */
.resume-header-new {
  background: linear-gradient(135deg, #10B981 0%, #34D399 100%);
  border-radius: var(--radius-xl);
  padding: 48px 40px;
  margin-bottom: 24px;
  display: flex;
  gap: 32px;
  align-items: center;
  box-shadow: var(--shadow-xl);
}

.header-avatar :deep(.el-avatar) {
  border: 4px solid white;
  box-shadow: 0 0 0 4px rgba(255, 255, 255, 0.3);
}

.header-info {
  flex: 1;
  color: white;
}

.header-info h1 {
  margin: 0 0 8px 0;
  font-size: 32px;
  font-weight: 700;
  color: white;
}

.header-title {
  margin: 0 0 16px 0;
  font-size: 16px;
  color: rgba(255, 255, 255, 0.9);
  font-weight: 500;
}

.header-rating {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 12px;
}

.header-rating :deep(.el-rate__icon) {
  color: white;
  font-size: 20px;
}

.header-rating .rating-text {
  color: rgba(255, 255, 255, 0.9);
  font-size: 14px;
}

.header-location {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: rgba(255, 255, 255, 0.8);
}

.header-location i {
  font-size: 16px;
}

.resume-header {
  display: flex;
  gap: 24px;
  align-items: center;
  padding-bottom: 24px;
  border-bottom: 2px solid var(--border-light);
  margin-bottom: 24px;
}

.avatar-section :deep(.el-avatar) {
  border: 4px solid var(--accent-primary);
  box-shadow: 0 0 0 4px rgba(16, 185, 129, 0.2);
}

.info-section h1 {
  margin: 0 0 4px 0;
  font-size: 28px;
  font-weight: 600;
  color: var(--text-primary);
}

.info-section .title {
  margin: 0 0 8px 0;
  font-size: 16px;
  color: var(--accent-primary);
  font-weight: 500;
}

.rating-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.rating-text {
  font-size: 14px;
  color: var(--text-secondary);
}

.location-row {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  color: var(--text-muted);
}

.rating-badge {
  margin-left: auto;
  text-align: center;
}

.rating-circle {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  background: var(--accent-gradient);
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
  font-size: 24px;
  font-weight: 700;
  margin: 0 auto 4px;
}

/* 标语区 - 优化样式 */
.slogan-section {
  background: linear-gradient(135deg, #F0FDF4 0%, #ECFDF5 100%);
  border-left: 4px solid var(--accent-primary);
  padding: 20px 24px;
  margin-bottom: 24px;
  border-radius: 0 var(--radius-lg) var(--radius-lg) 0;
  box-shadow: var(--shadow-card);
}

.slogan-section p {
  margin: 0;
  font-size: 16px;
  color: var(--text-secondary);
  font-style: italic;
  text-align: center;
  line-height: 1.6;
  font-weight: 500;
}

/* 重新设计的统计数据区域：3个圆形卡片 */
.stats-section-new {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card-new {
  flex: 1;
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  padding: 24px;
  text-align: center;
  box-shadow: var(--shadow-card);
  transition: all var(--transition-normal) ease;
  cursor: default;
}

.stat-card-new:hover {
  transform: translateY(-4px);
  box-shadow: var(--shadow-hover);
}

.stat-card-new .stat-icon {
  font-size: 32px;
  margin-bottom: 12px;
  display: block;
}

.stat-card-new .stat-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--accent-primary);
  margin-bottom: 8px;
  display: block;
}

.stat-card-new .stat-label {
  font-size: 12px;
  color: var(--text-secondary);
  display: block;
}

/* 内容区域 - 优化所有section-card基础样式 */
.section-card {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  margin-bottom: 24px;
  box-shadow: var(--shadow-card);
  border: 1px solid var(--border-light);
  transition: all var(--transition-normal) ease;
}

.section-card:hover {
  box-shadow: var(--shadow-hover);
}

.section-card :deep(.el-card__header) {
  padding: 20px 24px;
  background: var(--bg-primary);
  border-bottom: 2px solid var(--accent-primary);
}

.section-card :deep(.el-card__body) {
  padding: 24px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 8px;
  color: var(--text-primary);
}

.section-title i {
  font-size: 20px;
  color: var(--accent-primary);
}

/* 教育背景区块：左侧绿色渐变竖条 */
.education-card {
  position: relative;
}

.education-card :deep(.el-card__body) {
  position: relative;
  padding-left: 24px;
}

.education-card::before {
  content: '';
  position: absolute;
  left: 20px;
  top: 16px;
  bottom: 16px;
  width: 4px;
  background: linear-gradient(180deg, #10B981 0%, #34D399 100%);
  border-radius: 2px;
}

.education-content {
  margin-bottom: 12px;
}

.education-info {
  margin-bottom: 12px;
}

.school-row {
  margin-bottom: 8px;
}

.school-name {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}

.major-text {
  margin: 0;
  color: var(--text-secondary);
  font-size: 14px;
}

.education-info {
  margin-bottom: 12px;
}

.certificate-item {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: #DCFCE7;
  color: #166534;
  padding: 4px 12px;
  border-radius: var(--radius-full);
  font-size: 13px;
  margin-top: 8px;
}

/* 科目标签 - 优化样式 */
.subject-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.subject-tags :deep(.el-tag) {
  border-radius: var(--radius-full);
  border: none;
  background: linear-gradient(135deg, #ECFDF5 0%, #D1FAE5 100%);
  color: #059669;
  padding: 10px 18px;
  font-size: 14px;
  font-weight: 500;
  transition: all var(--transition-normal) ease;
}

.subject-tags :deep(.el-tag:hover) {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

/* 教学方法 - 优化列表样式 */
.method-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.method-item {
  position: relative;
  padding: 14px 0 14px 28px;
  border-bottom: 1px dashed var(--border-light);
  color: var(--text-secondary);
  font-size: 15px;
  line-height: 1.7;
  transition: all var(--transition-fast) ease;
}

.method-item:last-child {
  border-bottom: none;
}

.method-item:hover {
  color: var(--text-primary);
  padding-left: 32px;
}

.method-item::before {
  content: '●';
  position: absolute;
  left: 0;
  color: var(--accent-primary);
  font-size: 12px;
  top: 50%;
  transform: translateY(-50%);
}

/* 个人优势 - 优化列表样式 */
.advantages-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.advantage-item {
  display: flex;
  align-items: flex-start;
  gap: 16px;
  padding: 12px;
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  transition: all var(--transition-normal) ease;
}

.advantage-item:hover {
  background: #ECFDF5;
  transform: translateX(4px);
}

.advantage-num {
  width: 28px;
  height: 28px;
  background: var(--accent-gradient);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 14px;
  font-weight: 600;
  flex-shrink: 0;
  box-shadow: 0 2px 8px rgba(16, 185, 129, 0.3);
}

.advantage-text {
  font-size: 15px;
  color: var(--text-secondary);
  line-height: 1.7;
  flex: 1;
}

/* 教学案例 - 核心展示区 */
.cases-section {
  background: linear-gradient(135deg, #F0FDF4 0%, #ECFDF5 100%);
  border-radius: var(--radius-lg);
  margin-bottom: 24px;
  overflow: hidden;
  box-shadow: var(--shadow-card);
}

.section-title-cases {
  background: linear-gradient(135deg, #10B981 0%, #059669 100%);
  color: white;
  font-size: 18px;
  font-weight: 600;
  padding: 20px 24px;
  text-align: center;
}

.case-item {
  background: white;
  border-radius: var(--radius-md);
  padding: 24px;
  margin: 16px 20px;
  border: 1px solid var(--border-light);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.case-item:last-child {
  margin-bottom: 20px;
}

.case-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.case-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}

.case-meta {
  font-size: 12px;
  color: var(--text-muted);
}

/* 分数对比区 */
.score-comparison {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 24px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.score-box {
  flex: 1;
  min-width: 120px;
  max-width: 200px;
  text-align: center;
  padding: 16px;
  border-radius: var(--radius-md);
  border: 2px solid var(--border-light);
  transition: all var(--transition-normal) ease;
}

.score-box:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.score-box.before {
  background: #F9FAFB;
  border-color: #D1D5DB;
}

.score-box.after {
  background: #DCFCE7;
  border-color: #10B981;
}

.score-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.score-value {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
}

.score-box.after .score-value {
  color: #059669;
}

/* 案例图片网格 */
.case-images-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(120px, 1fr));
  gap: 12px;
  margin-bottom: 20px;
}

.image-item {
  aspect-ratio: 1 / 1;
  overflow: hidden;
  border-radius: var(--radius-md);
  border: 2px solid var(--border-light);
  cursor: pointer;
  transition: all var(--transition-normal) ease;
}

.image-item:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  border-color: var(--accent-primary);
}

.case-image {
  width: 100%;
  height: 100%;
}

.case-images-grid :deep(.el-image__inner) {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.case-desc {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px dashed var(--border-light);
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
}

/* 兼容旧的cases-section样式 */

/* 课后服务 - 优化网格样式 */
.services-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px;
}

.service-item {
  display: flex;
  align-items: center;
  gap: 12px;
  background: var(--bg-primary);
  padding: 16px 20px;
  border-radius: var(--radius-md);
  font-size: 15px;
  color: var(--text-secondary);
  transition: all var(--transition-normal) ease;
  border: 1px solid transparent;
}

.service-item:hover {
  background: #ECFDF5;
  border-color: var(--accent-primary);
  transform: translateY(-2px);
}

.service-item i {
  color: var(--accent-primary);
  font-size: 18px;
}

/* 导出按钮 */
.export-actions {
  display: flex;
  justify-content: center;
  padding: 24px;
}

.export-actions .el-button {
  min-width: 200px;
  height: 48px;
  font-size: 16px;
  border-radius: var(--radius-md);
}

.export-actions :deep(.el-button--primary) {
  background: var(--accent-gradient);
  border: none;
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

/* 移动端响应式适配 */
@media (max-width: 768px) {
  .resume-page {
    padding: 20px 16px;
  }

  .navbar {
    flex-direction: column;
    gap: 12px;
    padding: 16px 20px;
    margin-bottom: 16px;
  }

  .nav-brand h2 {
    font-size: 18px;
  }

  .nav-links {
    width: 100%;
    display: flex;
    gap: 8px;
  }

  .nav-links .el-button {
    flex: 1;
  }

  /* 重新设计的头部区域移动端 */
  .resume-header-new {
    flex-direction: column;
    text-align: center;
    padding: 32px 24px;
    gap: 20px;
  }

  .header-avatar {
    display: flex;
    justify-content: center;
  }

  .header-avatar :deep(.el-avatar) {
    width: 100px !important;
    height: 100px !important;
  }

  .header-info h1 {
    font-size: 24px;
  }

  .header-title {
    font-size: 14px;
  }

  .header-rating {
    justify-content: center;
    flex-wrap: wrap;
  }

  .header-location {
    justify-content: center;
  }

  /* 统计数据移动端 */
  .stats-section-new {
    flex-direction: column;
    gap: 12px;
  }

  .stat-card-new {
    padding: 20px;
  }

  .stat-card-new .stat-value {
    font-size: 20px;
  }

  /* 简历内容移动端 */
  .resume-content {
    padding: 24px 20px;
  }

  /* 导出按钮移动端 */
  .export-actions {
    padding: 16px;
  }

  .export-actions .el-button {
    width: 100%;
    max-width: none;
  }

  /* 教学案例移动端 */
  .score-comparison {
    flex-direction: column;
    gap: 12px;
  }

  .score-box {
    min-width: 100%;
    max-width: 100%;
  }

  .case-images-grid {
    grid-template-columns: repeat(2, 1fr);
    gap: 8px;
  }

  .case-title {
    font-size: 16px;
  }

  /* 课后服务移动端 */
  .services-grid {
    grid-template-columns: 1fr;
  }

  /* section卡片移动端 */
  .section-card :deep(.el-card__header) {
    padding: 16px 20px;
  }

  .section-card :deep(.el-card__body) {
    padding: 20px;
  }

  /* 标语移动端 */
  .slogan-section {
    padding: 16px 20px;
    border-radius: var(--radius-md);
  }

  .slogan-section p {
    font-size: 14px;
  }

  /* 授课科目标签移动端 */
  .subject-tags :deep(.el-tag) {
    padding: 8px 14px;
    font-size: 13px;
  }
}

/* 超小屏幕适配（小于480px） */
@media (max-width: 480px) {
  .resume-header-new {
    padding: 24px 16px;
  }

  .header-info h1 {
    font-size: 20px;
  }

  .header-title {
    font-size: 13px;
  }

  .stat-card-new .stat-value {
    font-size: 18px;
  }

  .stat-card-new .stat-icon {
    font-size: 28px;
  }

  .case-title {
    font-size: 16px;
  }

  .other-screenshots {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>