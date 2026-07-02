<!-- frontend/src/views/teacher/TeacherProfile.vue -->
<template>
  <div class="profile-page">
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

    <div class="profile-container">
      <h1 class="page-title">📝 编辑我的简历</h1>

      <!-- 基本信息 -->
      <el-card class="form-card">
        <template #header>
          <div class="card-header">👤 基本信息</div>
        </template>
        <el-form :model="form" label-width="100px">
          <el-form-item label="姓名">
            <el-input v-model="form.name" placeholder="请输入姓名" />
          </el-form-item>
          <el-form-item label="头衔/职位">
            <el-input v-model="form.title" placeholder="如：专业数学家教老师" />
          </el-form-item>
          <el-form-item label="所在地区">
            <el-input v-model="form.location" placeholder="如：北京市海淀区" />
          </el-form-item>
          <el-form-item label="个人标语">
            <el-input v-model="form.slogan" placeholder="一句话介绍自己" />
          </el-form-item>
        </el-form>
      </el-card>

      <!-- 学历资质 -->
      <el-card class="form-card">
        <template #header>
          <div class="card-header">🎓 学历资质</div>
        </template>
        <el-form :model="form" label-width="100px">
          <el-form-item label="毕业院校">
            <el-input v-model="form.school" placeholder="请输入毕业院校" />
          </el-form-item>
          <el-form-item label="所学专业">
            <el-input v-model="form.major" placeholder="如：数学与应用数学" />
          </el-form-item>
          <el-form-item label="最高学历">
            <el-select v-model="form.degree" placeholder="请选择学历">
              <el-option label="高中" value="高中" />
              <el-option label="大专" value="大专" />
              <el-option label="本科" value="本科" />
              <el-option label="硕士" value="硕士" />
              <el-option label="博士" value="博士" />
            </el-select>
          </el-form-item>
          <el-form-item label="教师资格证">
            <el-input v-model="form.certificate" placeholder="如：高中数学教师资格证" />
          </el-form-item>
        </el-form>
      </el-card>

      <!-- 教学信息 -->
      <el-card class="form-card">
        <template #header>
          <div class="card-header">📖 教学信息</div>
        </template>
        <el-form :model="form" label-width="100px">
          <el-form-item label="教学经验">
            <el-input v-model="form.experience" placeholder="如：5年" />
          </el-form-item>
          <el-form-item label="辅导学生数">
            <el-input v-model="form.students" placeholder="如：100+" />
          </el-form-item>
          <el-form-item label="综合评分">
            <el-input v-model="form.rating" placeholder="如：4.9" disabled />
          </el-form-item>
        </el-form>
      </el-card>

      <!-- 授课科目 -->
      <el-card class="form-card">
        <template #header>
          <div class="card-header">📚 授课科目</div>
        </template>
        <div class="subject-list">
          <div v-for="(subject, index) in form.subjects" :key="index" class="subject-item">
            <el-input v-model="subject.name" placeholder="科目名称" style="width: 200px;" />
            <el-input v-model="subject.level" placeholder="适用年级" style="width: 150px;" />
            <el-button type="danger" @click="removeSubject(index)" :icon="Delete" circle />
          </div>
          <el-button type="primary" plain @click="addSubject">+ 添加科目</el-button>
        </div>
      </el-card>

      <!-- 教学方法 -->
      <el-card class="form-card">
        <template #header>
          <div class="card-header">💡 教学方法</div>
        </template>
        <div class="method-list">
          <div v-for="(method, index) in form.methods" :key="index" class="method-item">
            <el-input v-model="form.methods[index]" placeholder="输入教学方法" />
            <el-button type="danger" @click="removeMethod(index)" :icon="Delete" circle />
          </div>
          <el-button type="primary" plain @click="addMethod">+ 添加方法</el-button>
        </div>
      </el-card>

      <!-- 个人优势 -->
      <el-card class="form-card">
        <template #header>
          <div class="card-header">🌟 个人优势</div>
        </template>
        <div class="advantage-list">
          <div v-for="(advantage, index) in form.advantages" :key="index" class="advantage-item">
            <el-input v-model="form.advantages[index]" placeholder="输入个人优势" />
            <el-button type="danger" @click="removeAdvantage(index)" :icon="Delete" circle />
          </div>
          <el-button type="primary" plain @click="addAdvantage">+ 添加优势</el-button>
        </div>
      </el-card>

      <!-- 提分案例 -->
      <el-card class="form-card">
        <template #header>
          <div class="card-header">🏆 提分案例</div>
        </template>
        <div class="cases-list">
          <div v-for="(caseItem, index) in form.cases" :key="index" class="case-item">
            <div class="case-row">
              <el-input v-model="caseItem.subject" placeholder="科目" style="width: 120px;" />
              <el-input v-model="caseItem.grade" placeholder="年级" style="width: 100px;" />
              <el-input v-model="caseItem.duration" placeholder="辅导时长" style="width: 120px;" />
             <el-button
               type="danger"
               @click="removeCase(index)"
               :icon="Delete"
               circle
             />
            </div>
            <el-input v-model="caseItem.title" placeholder="案例标题" class="case-title-input" />
            <el-input v-model="caseItem.description" placeholder="案例描述" type="textarea" :rows="2" />
            <div class="score-row">
              <el-input-number v-model="caseItem.beforeScore" :min="0" :max="100" controls-position="right" />
              <span>→</span>
              <el-input-number v-model="caseItem.afterScore" :min="0" :max="100" controls-position="right" />
              <span style="font-size: 12px; color: #999;">辅导前/后分数</span>
            </div>
            <!-- 动态网格布局 -->
            <div class="case-images">
              <div class="nine-grid-container-dynamic">
                <!-- 已上传的图片 -->
                <div v-for="(image, imgIndex) in caseItem.images" :key="imgIndex" class="nine-grid-item">
                  <div class="image-cell" @click="previewImage(caseItem.images, imgIndex)">
                    <el-image
                      :src="processImageUrl(image)"
                      fit="cover"
                      class="grid-image"
                      :preview-src-list="processImageUrls(caseItem.images)"
                      :initial-index="imgIndex"
                      :preview-teleported="true"
                    />
                    <div class="image-actions">
                      <el-button
                        size="small"
                        type="danger"
                        :icon="Delete"
                        circle
                        @click.stop="removeImage(index, imgIndex)"
                        class="delete-btn"
                      />
                    </div>
                  </div>
                </div>

                <!-- 只在未满9张时显示加号 -->
                <div v-if="caseItem.images.length < 9" class="nine-grid-item upload-cell" @click="triggerUpload(index)">
                  <div class="upload-placeholder">
                    <el-icon :size="32" color="#999">
                      <Plus />
                    </el-icon>
                    <span class="upload-text">点击上传</span>
                  </div>
                </div>
              </div>

              <!-- 隐藏的文件输入 -->
              <input
                ref="fileInput"
                type="file"
                accept="image/*"
                style="display: none"
                @change="handleFileSelect"
              />
            </div>
          </div>
          <el-button
            type="primary"
            plain
            @click="addCase"
          >
            + 添加提分案例
          </el-button>
        </div>
      </el-card>

      <!-- 操作按钮 -->
      <div class="action-buttons">
        <el-button type="primary" size="large" @click="saveProfile" :loading="saving">
          💾 保存简历
        </el-button>
        <el-button size="large" @click="goToDashboard">
          返回中心
        </el-button>
      </div>
    </div>

    <!-- 图片裁剪对话框 -->
    <ImageCropper
      v-model="cropperVisible"
      :image-url="cropperImageUrl"
      @crop="handleCropComplete"
    />
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Delete, Plus } from '@element-plus/icons-vue'
import { useAuthStore } from '../../stores/auth.store'
import { useTeacherProfileStore } from '../../stores/teacherProfile.store'
import { businessAPI } from '../../utils/http'
import ImageCropper from '../../components/ImageCropper.vue'

const router = useRouter()
const authStore = useAuthStore()
const teacherProfileStore = useTeacherProfileStore()

const saving = ref(false)

// 常量定义
const MAX_IMAGE_SIZE = 10 * 1024 * 1024 // 10MB
const MAX_IMAGES_PER_CASE = 9

// 图片裁剪相关
// ⭐ 不再需要组件级别的 currentCaseRef，现在使用 store 中的引用

// 方便模板访问的computed引用
const form = computed(() => teacherProfileStore.form)

// 页面加载
onMounted(async () => {
  await teacherProfileStore.loadProfile(businessAPI)
})

// 组件卸载时清理资源
onUnmounted(() => {
  // 清理逻辑已移除
})

// 添加科目
const addSubject = () => {
  teacherProfileStore.form.subjects.push({ name: '', level: '' })
}

// 删除科目
const removeSubject = (index) => {
  teacherProfileStore.form.subjects.splice(index, 1)
}

// 添加方法
const addMethod = () => {
  teacherProfileStore.form.methods.push('')
}

// 删除方法
const removeMethod = (index) => {
  teacherProfileStore.form.methods.splice(index, 1)
}

// 添加优势
const addAdvantage = () => {
  teacherProfileStore.form.advantages.push('')
}

// 删除优势
const removeAdvantage = (index) => {
  teacherProfileStore.form.advantages.splice(index, 1)
}

// 提分案例相关方法
const addCase = () => {
  teacherProfileStore.addCase()
}

const removeCase = (index) => {
  teacherProfileStore.removeCase(index)
}

// 移除图片
const removeImage = (caseIndex, imgIndex) => {
  teacherProfileStore.removeImage(caseIndex, imgIndex)
  ElMessage.success('图片已删除')
}

// 预览图片
const previewImage = (images, index) => {
  // Element Plus 的 el-image 组件会自动处理预览
}

// 保存简历
const processImageUrl = (url) => {
  if (!url) return ''
  // 如果是绝对URL，转换为相对路径
  if (url.startsWith('http://') || url.startsWith('https://')) {
    try {
      const urlObj = new URL(url)
      return urlObj.pathname
    } catch (e) {
      console.warn('Invalid URL:', url)
      return url
    }
  }
  return url
}

// 处理图片URL列表（用于预览）
const processImageUrls = (urls) => {
  if (!urls || !Array.isArray(urls)) return []
  return urls.map(processImageUrl)
}

// 📱 九宫格相关函数
const currentUploadCaseIndex = ref(null)

// 图片裁剪相关
const cropperVisible = ref(false)
const cropperImageUrl = ref('')
const pendingFile = ref(null)

// 触发文件选择
const triggerUpload = (caseIndex) => {
  const currentCount = teacherProfileStore.form.cases[caseIndex].images?.length || 0
  if (currentCount >= MAX_IMAGES_PER_CASE) {
    ElMessage.warning('每个案例最多只能上传9张图片')
    return
  }

  currentUploadCaseIndex.value = caseIndex
  // 直接触发隐藏的文件输入（全局只有一个input）
  const fileInputElement = document.querySelector('.case-images input[type="file"]')
  if (fileInputElement) {
    fileInputElement.click()
  } else {
    console.error('找不到文件输入元素')
  }
}

// 处理文件选择
const handleFileSelect = (event) => {
  const file = event.target.files?.[0]
  if (!file) return

  // 1. 验证文件类型
  const isImage = file.type.startsWith('image/')
  if (!isImage) {
    ElMessage.error('只能上传图片文件！')
    resetFileInput()
    return
  }

  // 2. 验证文件大小
  const isLt10M = file.size / 1024 / 1024 < 10
  if (!isLt10M) {
    ElMessage.error('图片大小不能超过 10MB！')
    resetFileInput()
    return
  }

  // 3. 保存文件并显示裁剪对话框
  pendingFile.value = file
  cropperImageUrl.value = URL.createObjectURL(file)
  cropperVisible.value = true

  // 重置文件输入
  resetFileInput()
}

// 重置文件输入
const resetFileInput = () => {
  const fileInputElement = document.querySelector('.case-images input[type="file"]')
  if (fileInputElement) {
    fileInputElement.value = ''
  }
}

// 处理裁剪完成
const handleCropComplete = async (croppedFile) => {
  if (!pendingFile.value || currentUploadCaseIndex.value === null) return

  // 4. 检查图片数量限制
  const currentCount = teacherProfileStore.form.cases[currentUploadCaseIndex.value].images?.length || 0
  if (currentCount >= MAX_IMAGES_PER_CASE) {
    ElMessage.warning('每个案例最多只能上传9张图片')
    return
  }

  // 5. 上传裁剪后的图片
  try {
    ElMessage.info('正在上传图片...')

    const formData = new FormData()
    formData.append('image', croppedFile)

    const response = await businessAPI.post('/upload/image', formData, {
      headers: {
        'Content-Type': undefined
      }
    })

    if (response.success && response.data) {
      const imageUrl = response.data.url.replace(/^(https?:\/\/[^\/]+)(\/.*)$/, '$2')
      teacherProfileStore.addImageToCurrentCase(imageUrl, currentUploadCaseIndex.value)
      ElMessage.success('图片上传成功')
    } else {
      throw new Error(response.error?.message || '上传失败')
    }
  } catch (error) {
    console.error('图片上传失败:', error)
    ElMessage.error(error?.error?.message || error?.message || '图片上传失败')
  } finally {
    // 清理
    pendingFile.value = null
    currentUploadCaseIndex.value = null
    // 释放 blob URL
    if (cropperImageUrl.value) {
      URL.revokeObjectURL(cropperImageUrl.value)
      cropperImageUrl.value = ''
    }
  }
}

// 保存简历
const saveProfile = async () => {
  // 检查是否登录
  if (!authStore.isLoggedIn) {
    ElMessage.warning('请先登录')
    router.push('/login')
    return
  }

  saving.value = true
  try {
    // 使用 store 的保存方法
    const response = await teacherProfileStore.saveProfile(businessAPI)
    if (response.success) {
      ElMessage.success('简历保存成功！')
      router.push('/teacher/dashboard')
    } else {
      ElMessage.error(response.message || '保存失败')
    }
  } catch (error) {
    console.error('保存简历失败:', error)
    const errorMessage = error?.response?.data?.error?.message || error?.response?.data?.message || error?.message || '保存失败，请重试'
    ElMessage.error(errorMessage)
  } finally {
    saving.value = false
  }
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
.profile-page {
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

.profile-container {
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

.form-card {
  margin-bottom: 20px;
  border-radius: var(--radius-lg);
}

:deep(.el-card) {
  background: var(--bg-card);
  box-shadow: var(--shadow-card);
  border-radius: var(--radius-lg);
}

.card-header {
  font-size: 16px;
  font-weight: bold;
  color: var(--text-primary);
}

.subject-list,
.method-list,
.advantage-list,
.cases-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.subject-item,
.method-item,
.advantage-item {
  display: flex;
  gap: 12px;
  align-items: center;
}

/* 提分案例样式 */
.case-item {
  background: var(--bg-primary);
  border-radius: var(--radius-md);
  padding: 16px;
}

.case-row {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 12px;
}

.case-title-input {
  margin-bottom: 12px;
}

.score-row {
  display: flex;
  align-items: center;
  gap: 12px;
  margin: 12px 0;
}

.case-images {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 12px;
  margin-top: 12px;
}

.image-upload-btn {
  display: inline-block;
}

/* 动态网格：根据内容自动调整列数 */
.nine-grid-container-dynamic {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(100px, 1fr));
  gap: 8px;
  width: 100%;
  margin-top: 12px;
}

.nine-grid-item {
  aspect-ratio: 1 / 1;
  position: relative;
  overflow: hidden;
  border-radius: 8px;
  background: var(--bg-primary, #f5f5f5);
}

.image-cell {
  width: 100%;
  height: 100%;
  position: relative;
  cursor: pointer;
  border-radius: 8px;
  overflow: hidden;
  transition: all 0.3s ease;
}

.image-cell:hover {
  transform: scale(1.02);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.grid-image {
  width: 100%;
  height: 100%;
  display: block;
}

.image-cell :deep(.el-image__inner) {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.image-actions {
  position: absolute;
  top: 4px;
  right: 4px;
  opacity: 0;
  transition: opacity 0.2s ease;
}

.image-cell:hover .image-actions {
  opacity: 1;
}

.delete-btn {
  width: 24px !important;
  height: 24px !important;
  min-height: 24px !important;
  background: rgba(255, 59, 48, 0.9) !important;
  border: none !important;
  color: white !important;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.upload-cell {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  border: 2px dashed #ddd;
  border-radius: 8px;
  transition: all 0.3s ease;
  background: linear-gradient(135deg, #fafafa 0%, #f5f5f5 100%);
}

.upload-cell:hover {
  border-color: #409eff;
  background: linear-gradient(135deg, #ecf5ff 0%, #d9ecff 100%);
  transform: scale(1.05);
}

.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #999;
}

.upload-text {
  font-size: 12px;
  color: #999;
  font-weight: 500;
}

.upload-cell:hover .upload-text {
  color: #409eff;
}

/* 添加过渡动画 */
.nine-grid-item {
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

/* 移动端适配 */
@media (max-width: 768px) {
  .nine-grid-container-dynamic {
    grid-template-columns: repeat(auto-fill, minmax(80px, 1fr));
    gap: 4px;
  }

  .nine-grid-item {
    border-radius: 4px;
  }

  .upload-placeholder {
    gap: 4px;
  }

  .upload-text {
    font-size: 10px;
  }

  .delete-btn {
    width: 20px !important;
    height: 20px !important;
    min-height: 20px !important;
  }
}

.action-buttons {
  display: flex;
  justify-content: center;
  gap: 16px;
  margin-top: 30px;
}

.action-buttons .el-button {
  width: 160px;
  height: 48px;
  font-size: 16px;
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