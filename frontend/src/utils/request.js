import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '@/store/user'
import NProgress from 'nprogress'

const service = axios.create({
  baseURL: '/api',
  timeout: 15000,
  withCredentials: true
})

let isRedirecting = false

service.interceptors.request.use(
  config => {
    NProgress.start()
    const userStore = useUserStore()
    if (userStore.token) {
      config.headers['Authorization'] = `Bearer ${userStore.token}`
    }
    return config
  },
  error => {
    NProgress.done()
    return Promise.reject(error)
  }
)

service.interceptors.response.use(
  response => {
    NProgress.done()
    const res = response.data

    if (res.code !== 200) {
      const url = response.config.url || ''
      const isAuthError = res.code === 401
      
      if (isAuthError && !isRedirecting && !url.includes('/auth/login') && !url.includes('/auth/captcha')) {
        isRedirecting = true
        const userStore = useUserStore()
        userStore.clearToken()
        ElMessage.warning('登录状态已过期，请重新登录')
        setTimeout(() => {
          if (window.location.pathname !== '/login') {
            window.location.href = '/login'
          }
          isRedirecting = false
        }, 500)
      } else if (!isAuthError) {
        ElMessage({
          message: res.message || '请求失败',
          type: 'error',
          duration: 3000
        })
      }
      return Promise.reject(new Error(res.message || '请求失败'))
    } else {
      return res.data
    }
  },
  error => {
    NProgress.done()
    let message = error.message || '网络错误'

    if (error.response) {
      const data = error.response.data
      const status = error.response.status
      const url = error.config?.url || ''
      
      message = data?.message || `请求错误(${status})`

      if (status === 401 && !isRedirecting && !url.includes('/auth/login') && !url.includes('/auth/captcha') && !url.includes('/auth/logout')) {
        isRedirecting = true
        const userStore = useUserStore()
        userStore.clearToken()
        ElMessage.warning('登录状态已过期，请重新登录')
        setTimeout(() => {
          if (window.location.pathname !== '/login') {
            window.location.href = '/login'
          }
          isRedirecting = false
        }, 500)
        return Promise.reject(error)
      }
      
      if (status === 403) {
        message = data?.message || '没有权限访问'
      } else if (status === 500) {
        message = data?.message || '服务器内部错误'
      }
    } else if (error.code === 'ECONNABORTED') {
      message = '请求超时，请稍后重试'
    } else if (!error.response) {
      message = '网络连接异常，请检查网络'
    }

    if (error.config && error.config.url !== '/auth/logout') {
      ElMessage({
        message,
        type: 'error',
        duration: 3000
      })
    }

    return Promise.reject(error)
  }
)

export default service
