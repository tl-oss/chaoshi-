import dayjs from 'dayjs'

export function formatDate(date, format = 'YYYY-MM-DD HH:mm:ss') {
  if (!date) return ''
  return dayjs(date).format(format)
}

export function formatMoney(amount, decimals = 2) {
  if (amount === null || amount === undefined) return '0.00'
  return Number(amount).toFixed(decimals)
}

export function getStatusText(status) {
  const statusMap = {
    pending: '待支付',
    paid: '已支付',
    completed: '已完成',
    refunded: '已退款'
  }
  return statusMap[status] || status
}

export function getStatusType(status) {
  const typeMap = {
    pending: 'warning',
    paid: 'primary',
    completed: 'success',
    refunded: 'info'
  }
  return typeMap[status] || 'info'
}

export function getPaymentText(method) {
  const methodMap = {
    cash: '现金',
    wechat: '微信支付',
    alipay: '支付宝',
    balance: '余额支付'
  }
  return methodMap[method] || method
}

export function getGenderText(gender) {
  const genderMap = {
    0: '未知',
    1: '男',
    2: '女'
  }
  return genderMap[gender] || '未知'
}

export function getInventoryTypeText(type) {
  const typeMap = {
    in: '入库',
    out: '出库',
    adjust: '调整',
    order: '订单出库'
  }
  return typeMap[type] || type
}

export function getInventoryTypeColor(type) {
  const colorMap = {
    in: 'success',
    out: 'danger',
    adjust: 'warning',
    order: 'primary'
  }
  return colorMap[type] || 'info'
}

export function generateOrderNo() {
  const now = new Date()
  const year = now.getFullYear()
  const month = String(now.getMonth() + 1).padStart(2, '0')
  const day = String(now.getDate()).padStart(2, '0')
  const random = Math.random().toString(36).substring(2, 6).toUpperCase()
  return `SO${year}${month}${day}${random}`
}

export function debounce(func, wait = 300) {
  let timeout
  return function executedFunction(...args) {
    const later = () => {
      clearTimeout(timeout)
      func(...args)
    }
    clearTimeout(timeout)
    timeout = setTimeout(later, wait)
  }
}

export function throttle(func, limit = 300) {
  let inThrottle
  return function(...args) {
    if (!inThrottle) {
      func.apply(this, args)
      inThrottle = true
      setTimeout(() => inThrottle = false, limit)
    }
  }
}

export function downloadFile(data, filename, type = 'application/json') {
  const blob = new Blob([data], { type })
  const url = window.URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
  window.URL.revokeObjectURL(url)
}
