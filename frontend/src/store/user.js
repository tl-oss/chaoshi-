import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api'
import Cookies from 'js-cookie'

export const useUserStore = defineStore('user', () => {
  const token = ref(Cookies.get('token') || '')
  const refreshToken = ref(Cookies.get('refresh_token') || '')
  const userInfo = ref(null)
  const permissions = ref([])
  const roles = ref([])

  const isLoggedIn = computed(() => !!token.value)

  const hasPermission = (perm) => {
    if (!permissions.value || permissions.value.length === 0) return false
    return permissions.value.includes(perm) || permissions.value.includes('*')
  }

  const hasRole = (role) => {
    if (!roles.value || roles.value.length === 0) return false
    return roles.value.some(r => r.code === role || r.code === 'super_admin')
  }

  const login = async (loginData) => {
    const res = await authApi.login(loginData)
    token.value = res.access_token
    refreshToken.value = res.refresh_token
    userInfo.value = res.user
    permissions.value = res.user.permissions || []
    roles.value = res.user.roles || []
    Cookies.set('token', res.access_token, { expires: 7 })
    Cookies.set('refresh_token', res.refresh_token, { expires: 30 })
    return res
  }

  const getUserInfo = async () => {
    const res = await authApi.getUserInfo()
    userInfo.value = res
    permissions.value = res.permissions || []
    roles.value = res.roles || []
    return res
  }

  const clearToken = () => {
    token.value = ''
    refreshToken.value = ''
    userInfo.value = null
    permissions.value = []
    roles.value = []
    Cookies.remove('token')
    Cookies.remove('refresh_token')
  }

  const logout = async () => {
    try {
      if (token.value) {
        await authApi.logout()
      }
    } catch (e) {
    }
    clearToken()
  }

  const setToken = (newToken) => {
    token.value = newToken
    Cookies.set('token', newToken, { expires: 7 })
  }

  return {
    token,
    refreshToken,
    userInfo,
    permissions,
    roles,
    isLoggedIn,
    hasPermission,
    hasRole,
    login,
    getUserInfo,
    logout,
    clearToken,
    setToken
  }
})
