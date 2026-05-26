import request from '@/utils/request'

export const authApi = {
  login: (data) => request.post('/auth/login', data),
  logout: () => request.post('/auth/logout'),
  getCaptcha: () => request.get('/auth/captcha'),
  getUserInfo: () => request.get('/auth/userinfo'),
  refreshToken: () => request.post('/auth/refresh')
}

export const userApi = {
  getList: (params) => request.get('/users', { params }),
  getById: (id) => request.get(`/users/${id}`),
  create: (data) => request.post('/users', data),
  update: (id, data) => request.put(`/users/${id}`, data),
  delete: (id) => request.delete(`/users/${id}`),
  getRoles: () => request.get('/users/roles')
}

export const productApi = {
  getList: (params) => request.get('/products', { params }),
  getAll: () => request.get('/products/all'),
  getById: (id) => request.get(`/products/${id}`),
  create: (data) => request.post('/products', data),
  update: (id, data) => request.put(`/products/${id}`, data),
  delete: (id) => request.delete(`/products/${id}`),
  importExcel: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/products/import', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  getLowStock: () => request.get('/products/low-stock')
}

export const categoryApi = {
  getTree: () => request.get('/categories/tree'),
  getList: (params) => request.get('/categories', { params }),
  getById: (id) => request.get(`/categories/${id}`),
  create: (data) => request.post('/categories', data),
  update: (id, data) => request.put(`/categories/${id}`, data),
  delete: (id) => request.delete(`/categories/${id}`)
}

export const orderApi = {
  getList: (params) => request.get('/orders', { params }),
  getById: (id) => request.get(`/orders/${id}`),
  create: (data) => request.post('/orders', data),
  updateStatus: (id, data) => request.put(`/orders/${id}/status`, data),
  refund: (id) => request.post(`/orders/${id}/refund`)
}

export const memberApi = {
  getLevels: () => request.get('/members/levels'),
  getList: (params) => request.get('/members', { params }),
  getAll: (params) => request.get('/members/all', { params }),
  getById: (id) => request.get(`/members/${id}`),
  getByPhone: (phone) => request.get(`/members/phone/${phone}`),
  create: (data) => request.post('/members', data),
  update: (id, data) => request.put(`/members/${id}`, data),
  delete: (id) => request.delete(`/members/${id}`),
  recharge: (id, data) => request.post(`/members/${id}/recharge`, data),
  getTransactions: (id, params) => request.get(`/members/${id}/transactions`, { params })
}

export const inventoryApi = {
  getLogs: (params) => request.get('/inventory/logs', { params }),
  stockIn: (data) => request.post('/inventory/in', data),
  stockOut: (data) => request.post('/inventory/out', data),
  adjust: (data) => request.post('/inventory/adjust', data),
  getStatistics: () => request.get('/inventory/statistics')
}

export const statisticsApi = {
  getOverview: () => request.get('/statistics/overview'),
  getSalesTrend: (params) => request.get('/statistics/sales-trend', { params }),
  getHotProducts: (params) => request.get('/statistics/hot-products', { params }),
  getSalesByCategory: () => request.get('/statistics/sales-by-category'),
  getMemberGrowth: (params) => request.get('/statistics/member-growth', { params }),
  getPaymentMethods: () => request.get('/statistics/payment-methods')
}

export const cashierApi = {
  getProductByBarcode: (barcode) => request.get(`/cashier/product/${barcode}`),
  searchProducts: (params) => request.get('/cashier/products/search', { params }),
  getMemberByPhone: (phone) => request.get(`/cashier/member/${phone}`),
  pay: (data) => request.post('/cashier/pay', data),
  getTodayOrders: () => request.get('/cashier/today-orders')
}

export const uploadApi = {
  uploadImage: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/upload/image', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
  uploadExcel: (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request.post('/upload/excel', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  }
}
