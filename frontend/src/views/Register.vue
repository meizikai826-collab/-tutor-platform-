<!-- frontend/src/views/Register.vue -->
<template>
  <div class="register-container">
    <el-card class="register-card">
      <template #header>
        <div class="card-header">
          <span>注册家教平台</span>
        </div>
      </template>

      <el-form
        ref="formRef"
        :model="formData"
        :rules="rules"
        label-width="80px"
        @submit.prevent="handleRegister"
      >
        <el-form-item label="用户名" prop="username">
          <el-input
            v-model="formData.username"
            placeholder="请输入用户名（至少3位）"
            :prefix-icon="User"
          />
        </el-form-item>

        <el-form-item label="邮箱" prop="email">
          <el-input
            v-model="formData.email"
            type="email"
            placeholder="请输入邮箱"
            :prefix-icon="Message"
          />
        </el-form-item>

        <el-form-item label="密码" prop="password">
          <el-input
            v-model="formData.password"
            type="password"
            placeholder="请输入密码（至少8位，需包含大小写和数字）"
            show-password
            :prefix-icon="Lock"
          />
        </el-form-item>

        <el-form-item label="确认密码" prop="confirmPassword">
          <el-input
            v-model="formData.confirmPassword"
            type="password"
            placeholder="请再次输入密码"
            show-password
            :prefix-icon="Lock"
          />
        </el-form-item>

        <el-form-item label="用户类型" prop="user_type">
          <el-select v-model="formData.user_type" style="width: 100%">
            <el-option label="我是老师" value="teacher" />
            <el-option label="我是家长" value="parent" />
          </el-select>
        </el-form-item>

        <el-form-item label="手机号" prop="phone">
          <el-input
            v-model="formData.phone"
            placeholder="请输入手机号（可选）"
            :prefix-icon="Phone"
          />
        </el-form-item>

        <el-form-item>
          <el-button
            type="primary"
            :loading="loading"
            style="width: 100%"
            @click="handleRegister"
          >
            注册
          </el-button>
        </el-form-item>

        <div class="login-link">
          已有账号？<el-link type="primary" @click="goToLogin">立即登录</el-link>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { User, Lock, Message, Phone } from '@element-plus/icons-vue'
import { useAuthStore } from '../stores/auth.store'

const router = useRouter()
const authStore = useAuthStore()
const formRef = ref(null)
const loading = ref(false)

const formData = reactive({
  username: '',
  email: '',
  password: '',
  confirmPassword: '',
  user_type: 'parent',
  phone: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== formData.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名至少3位', trigger: 'blur' }
  ],
  email: [
    { required: true, message: '请输入邮箱', trigger: 'blur' },
    { type: 'email', message: '请输入有效的邮箱地址', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 8, message: '密码至少8位', trigger: 'blur' },
    { pattern: /^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)/, message: '密码需包含大小写字母和数字', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ],
  user_type: [
    { required: true, message: '请选择用户类型', trigger: 'change' }
  ]
}

const handleRegister = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true

    try {
      const result = await authStore.handleRegister({
        username: formData.username,
        email: formData.email,
        password: formData.password,
        user_type: formData.user_type,
        phone: formData.phone || undefined
      })

      if (result.success) {
        ElMessage.success('注册成功，请登录')
        router.push('/login')
      } else {
        // 根据错误类型显示不同的提示
        const errorCode = result.error?.code
        const errorMsg = result.error?.message || result.error

        let displayMsg = errorMsg
        if (errorCode === 'USERNAME_EXISTS') {
          displayMsg = '⚠️ 用户名已被注册，请换一个用户名'
        } else if (errorCode === 'EMAIL_EXISTS') {
          displayMsg = '⚠️ 该邮箱已被注册，请换一个邮箱'
        } else if (errorCode === 'VALIDATION_ERROR') {
          displayMsg = '📝 ' + errorMsg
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

const goToLogin = () => {
  router.push('/login')
}
</script>

<style scoped>
.register-container {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  background: var(--accent-gradient);
  padding: 20px;
}

.register-card {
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

.login-link {
  text-align: center;
  margin-top: 24px;
  color: var(--text-secondary);
}

.login-link a {
  color: var(--accent-primary);
  font-weight: 500;
  text-decoration: none;
}

.login-link a:hover {
  text-decoration: underline;
}
</style>