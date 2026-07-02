<!-- frontend/src/views/Login.vue -->
<template>
  <div class="login-container">
    <el-card class="login-card">
      <template #header>
        <div class="card-header">
          <span>登录家教平台</span>
        </div>
      </template>

      <el-form
        ref="formRef"
        :model="formData"
        :rules="rules"
        label-width="80px"
        @submit.prevent="handleLogin"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="formData.username"
            placeholder="请输入用户名"
            :prefix-icon="User"
          />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="formData.password"
            type="password"
            placeholder="请输入密码"
            show-password
            :prefix-icon="Lock"
            @keyup.enter="handleLogin"
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            :loading="loading"
            style="width: 100%"
            @click="handleLogin"
          >
            登录
          </el-button>
        </el-form-item>

        <div class="register-link">
          还没有账号？<el-link type="primary" @click="goToRegister">立即注册</el-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth.store'

const router = useRouter()
const authStore = useAuthStore()
const formRef = ref(null)
const loading = ref(false)

const formData = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码至少6位', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true

    try {
      const result = await authStore.handleLogin(formData.username, formData.password)

      if (result.success) {
        ElMessage.success('登录成功')
        // 根据用户类型跳转到对应页面
        const userType = result.user?.user_type || result.user?.type
        if (userType === 'teacher') {
          router.push('/teacher/dashboard')
        } else if (userType === 'parent') {
          router.push('/parent/dashboard')
        } else {
          router.push('/')
        }
      } else {
        // 根据错误类型显示不同的提示
        const errorCode = result.error?.code
        const errorMsg = result.error?.message || result.error

        let displayMsg = errorMsg
        if (errorCode === 'USER_NOT_FOUND') {
          displayMsg = '⚠️ 用户不存在，请先注册'
        } else if (errorCode === 'INVALID_PASSWORD') {
          displayMsg = '❌ 密码错误，请重新输入'
        }

        ElMessage.error(displayMsg)
      }
    } catch (error) {
      ElMessage.error('网络错误，请检查网络连接后重试')
    } finally {
      loading.value = false
    }
  })
}

const goToRegister = () => {
  router.push('/register')
}
</script>

<style scoped>
.login-container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: var(--accent-gradient);
  padding: 20px;
}

.login-card {
  width: 100%;
  max-width: 400px;
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-xl);
  overflow: hidden;
}

.card-header {
  text-align: center;
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  padding: 24px;
  border-bottom: 1px solid var(--border-light);
}

:deep(.el-form-item__label) {
  font-weight: 500;
  color: var(--text-primary);
}

:deep(.el-input__wrapper) {
  border-radius: var(--radius-md);
  box-shadow: 0 0 0 1px var(--border-light);
  padding: 4px 12px;
}

:deep(.el-input__wrapper:hover) {
  box-shadow: 0 0 0 1px var(--accent-primary);
}

:deep(.el-input__wrapper.is-focus) {
  box-shadow: 0 0 0 2px var(--accent-primary);
}

:deep(.el-button--primary) {
  background: var(--accent-gradient);
  border: none;
  border-radius: var(--radius-md);
  height: 44px;
  font-size: 16px;
  font-weight: 500;
}

:deep(.el-button--primary:hover) {
  background: var(--accent-primary);
  transform: translateY(-1px);
}

.register-link {
  text-align: center;
  margin-top: 24px;
  color: var(--text-secondary);
}

.register-link a {
  color: var(--accent-primary);
  font-weight: 500;
  text-decoration: none;
}

.register-link a:hover {
  text-decoration: underline;
}
</style>