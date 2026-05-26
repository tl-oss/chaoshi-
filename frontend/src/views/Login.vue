<template>
  <div class="login-container">
    <div class="login-box">
      <div class="login-header">
        <h1 class="title">超市商场管理系统</h1>
        <p class="subtitle">Supermarket Management System</p>
      </div>
      
      <el-form :model="form" :rules="rules" ref="formRef" @keyup.enter="handleLogin">
        <el-form-item prop="username">
          <el-input
            v-model="form.username"
            placeholder="请输入用户名/手机号"
            size="large"
            prefix-icon="User"
          />
        </el-form-item>
        
        <el-form-item prop="password">
          <el-input
            v-model="form.password"
            type="password"
            placeholder="请输入密码"
            size="large"
            prefix-icon="Lock"
            show-password
            @keyup.enter="handleLogin"
          />
        </el-form-item>
        
        <el-form-item prop="captcha_code">
          <div class="captcha-row">
            <el-input
              v-model="form.captcha_code"
              placeholder="请输入验证码"
              size="large"
              prefix-icon="Key"
              maxlength="4"
              @keyup.enter="handleLogin"
            />
            <div class="captcha-wrapper" @click="refreshCaptcha" title="点击刷新">
              <img v-if="captchaImage" :src="captchaImage" class="captcha-img" />
              <span v-else class="captcha-loading">加载中...</span>
            </div>
          </div>
        </el-form-item>
        
        <el-form-item>
          <el-checkbox v-model="form.remember">记住密码</el-checkbox>
        </el-form-item>
        
        <el-form-item>
          <el-button type="primary" size="large" :loading="loading" @click="handleLogin" class="login-btn">
            登 录
          </el-button>
        </el-form-item>
      </el-form>
      
      <div class="login-footer">
        <p>测试账号：admin / admin123（超级管理员）</p>
        <p>测试账号：cashier / 123456（收银员）</p>
      </div>
      
      <div v-if="debugMode" class="debug-info">
        <el-alert type="warning" :closable="false" show-icon>
          <template #title>
            调试模式 - 验证码可随意输入
          </template>
        </el-alert>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/store/user'
import { authApi } from '@/api'

const router = useRouter()
const userStore = useUserStore()
const formRef = ref()
const loading = ref(false)
const captchaImage = ref('')
const captchaKey = ref('')
const debugMode = ref(false)

const form = reactive({
  username: '',
  password: '',
  captcha_code: '',
  captcha_key: '',
  remember: false
})

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  captcha_code: [{ required: true, message: '请输入验证码', trigger: 'blur' }]
}

const refreshCaptcha = async () => {
  try {
    const res = await authApi.getCaptcha()
    captchaImage.value = res.captcha_image
    captchaKey.value = res.captcha_key
    form.captcha_key = res.captcha_key
  } catch (e) {
    console.error('获取验证码失败:', e)
  }
}

const handleLogin = async () => {
  if (!formRef.value) return
  
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) {
    ElMessage.warning('请填写完整的登录信息')
    return
  }

  loading.value = true
  try {
    form.captcha_key = captchaKey.value
    
    console.log('[登录] 发送登录请求:', {
      username: form.username,
      hasCaptchaKey: !!form.captcha_key,
      captchaCode: form.captcha_code
    })
    
    const res = await userStore.login(form)
    
    console.log('[登录] 登录成功:', {
      userId: res.user?.id,
      username: res.user?.username,
      roles: res.user?.roles?.map(r => r.code)
    })
    
    ElMessage.success('登录成功')
    router.push('/')
  } catch (e) {
    console.error('[登录] 登录失败:', e.message || e)
    if (!e.message?.includes('验证码')) {
      refreshCaptcha()
    }
  } finally {
    loading.value = false
  }
}

onMounted(async () => {
  await refreshCaptcha()
  
  try {
    const res = await fetch('/api/auth/captcha')
    const data = await res.json()
    if (data.data?.captcha_key) {
      debugMode.value = false
    }
  } catch (e) {
    console.warn('API 连接检查失败')
  }
})
</script>

<style scoped lang="scss">
.login-container {
  width: 100%;
  height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-box {
  width: 400px;
  padding: 40px;
  background: rgba(255, 255, 255, 0.95);
  border-radius: 12px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  backdrop-filter: blur(10px);
}

.login-header {
  text-align: center;
  margin-bottom: 30px;

  .title {
    font-size: 24px;
    font-weight: 700;
    color: #333;
    margin-bottom: 8px;
  }

  .subtitle {
    font-size: 14px;
    color: #999;
  }
}

.captcha-row {
  display: flex;
  gap: 10px;

  .el-input {
    flex: 1;
  }

  .captcha-wrapper {
    width: 120px;
    height: 40px;
    border-radius: 4px;
    cursor: pointer;
    border: 1px solid #dcdfe6;
    overflow: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    background: #fff;
    transition: border-color 0.3s;

    &:hover {
      border-color: #409eff;
    }

    .captcha-img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }

    .captcha-loading {
      font-size: 12px;
      color: #999;
    }
  }
}

.login-btn {
  width: 100%;
  font-size: 16px;
  letter-spacing: 4px;
}

.login-footer {
  margin-top: 20px;
  text-align: center;
  color: #999;
  font-size: 12px;

  p {
    margin: 4px 0;
  }
}

.debug-info {
  margin-top: 16px;
}
</style>
