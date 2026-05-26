<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="title">库存管理</span>
          <div class="actions">
            <el-button type="primary" @click="openDialog('in')" :icon="Plus" v-if="hasPerm('inventory:manage')">商品入库</el-button>
            <el-button type="warning" @click="openDialog('out')" :icon="Minus" v-if="hasPerm('inventory:manage')">商品出库</el-button>
            <el-button type="info" @click="openDialog('adjust')" :icon="Edit" v-if="hasPerm('inventory:manage')">库存调整</el-button>
          </div>
        </div>
      </template>

      <el-row :gutter="20" class="stat-row">
        <el-col :span="6">
          <el-statistic title="商品总数" :value="stats.total_products || 0" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="库存总量" :value="stats.total_stock || 0" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="库存总值" :value="stats.total_value || 0" :precision="2" prefix="¥" />
        </el-col>
        <el-col :span="6">
          <el-statistic title="预警商品" :value="stats.low_stock || 0" value-color="#f56c6c" />
        </el-col>
      </el-row>

      <el-tabs v-model="activeTab" class="inventory-tabs">
        <el-tab-pane label="库存日志" name="logs">
          <el-form :model="queryForm" inline class="query-form">
            <el-form-item label="操作类型">
              <el-select v-model="queryForm.type" placeholder="全部" clearable style="width: 120px">
                <el-option label="入库" value="in" />
                <el-option label="出库" value="out" />
                <el-option label="调整" value="adjust" />
                <el-option label="订单出库" value="order" />
              </el-select>
            </el-form-item>
            <el-form-item label="商品名称">
              <el-input v-model="queryForm.keyword" placeholder="请输入商品名称" clearable @keyup.enter="loadLogs" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="loadLogs" :icon="Search">搜索</el-button>
              <el-button @click="resetQuery" :icon="Refresh">重置</el-button>
            </el-form-item>
          </el-form>

          <el-table :data="logData" v-loading="loading" stripe>
            <el-table-column prop="product_name" label="商品名称" min-width="150" />
            <el-table-column prop="type" label="类型" width="100">
              <template #default="{ row }">
                <el-tag :type="getInventoryTypeColor(row.type)" size="small">
                  {{ getInventoryTypeText(row.type) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="数量" width="100">
              <template #default="{ row }">
                <span :class="row.quantity > 0 ? 'increase' : 'decrease'">
                  {{ row.quantity > 0 ? '+' : '' }}{{ row.quantity }}
                </span>
              </template>
            </el-table-column>
            <el-table-column prop="stock_before" label="操作前" width="100" />
            <el-table-column prop="stock_after" label="操作后" width="100" />
            <el-table-column prop="operator_name" label="操作人" width="100" />
            <el-table-column prop="remark" label="备注" min-width="150" />
            <el-table-column prop="created_at" label="操作时间" width="160">
              <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
            </el-table-column>
          </el-table>

          <el-pagination
            class="pagination"
            :current-page="queryForm.page"
            :page-size="queryForm.per_page"
            :total="total"
            :page-sizes="[10, 20, 50, 100]"
            layout="total, sizes, prev, pager, next, jumper"
            @size-change="handleSizeChange"
            @current-change="handlePageChange"
          />
        </el-tab-pane>

        <el-tab-pane label="库存预警" name="warning">
          <el-table :data="lowStockData" v-loading="lowStockLoading" stripe>
            <el-table-column prop="product_code" label="商品编号" width="120" />
            <el-table-column prop="name" label="商品名称" min-width="150" />
            <el-table-column prop="category_name" label="分类" width="100" />
            <el-table-column prop="stock" label="当前库存" width="100">
              <template #default="{ row }">
                <el-tag type="danger" size="small">{{ row.stock }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="warning_stock" label="预警值" width="100" />
            <el-table-column label="操作" width="120">
              <template #default="{ row }">
                <el-button size="small" @click="openDialog('in', row)" v-if="hasPerm('inventory:manage')">补货</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-tab-pane>
      </el-tabs>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="商品" prop="product_id">
          <el-select
            v-model="form.product_id"
            filterable
            remote
            reserve-keyword
            placeholder="请输入商品名称搜索"
            :remote-method="searchProducts"
            :loading="productLoading"
            style="width: 100%"
          >
            <el-option
              v-for="product in productOptions"
              :key="product.id"
              :label="`${product.name} (库存: ${product.stock})`"
              :value="product.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="数量" prop="quantity">
          <el-input-number
            v-model="form.quantity"
            :min="form.type === 'out' ? 1 : form.type === 'in' ? 1 : -9999"
            :max="form.type === 'out' ? maxQuantity : 9999"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="form.remark" type="textarea" :rows="3" placeholder="请输入备注信息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Minus, Edit, Search, Refresh } from '@element-plus/icons-vue'
import { inventoryApi, productApi } from '@/api'
import { useUserStore } from '@/store/user'
import { formatDate, getInventoryTypeText, getInventoryTypeColor } from '@/utils'

const userStore = useUserStore()
const hasPerm = (perm) => userStore.hasPermission(perm)

const loading = ref(false)
const lowStockLoading = ref(false)
const dialogVisible = ref(false)
const formRef = ref()
const productLoading = ref(false)
const activeTab = ref('logs')
const logData = ref([])
const lowStockData = ref([])
const productOptions = ref([])
const stats = ref({})
const total = ref(0)
const maxQuantity = ref(9999)

const queryForm = reactive({
  page: 1,
  per_page: 10,
  type: null,
  keyword: ''
})

const form = reactive({
  type: 'in',
  product_id: null,
  quantity: 1,
  remark: ''
})

const rules = {
  product_id: [{ required: true, message: '请选择商品', trigger: 'change' }],
  quantity: [{ required: true, message: '请输入数量', trigger: 'blur' }]
}

const dialogTitle = computed(() => {
  const titleMap = { in: '商品入库', out: '商品出库', adjust: '库存调整' }
  return titleMap[form.type] || '库存操作'
})

const loadStats = async () => {
  try {
    const res = await inventoryApi.getStatistics()
    stats.value = res
  } catch (e) {}
}

const loadLogs = async () => {
  loading.value = true
  try {
    const res = await inventoryApi.getLogs(queryForm)
    logData.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

const loadLowStock = async () => {
  lowStockLoading.value = true
  try {
    const res = await productApi.getLowStock()
    lowStockData.value = res
  } finally {
    lowStockLoading.value = false
  }
}

const resetQuery = () => {
  queryForm.page = 1
  queryForm.type = null
  queryForm.keyword = ''
  loadLogs()
}

const searchProducts = async (keyword) => {
  if (!keyword) return
  productLoading.value = true
  try {
    const res = await productApi.getAll({ keyword, status: 1 })
    productOptions.value = res.slice(0, 20)
  } finally {
    productLoading.value = false
  }
}

const openDialog = (type, product = null) => {
  form.type = type
  form.product_id = product?.id || null
  form.quantity = type === 'adjust' ? 0 : 1
  form.remark = ''
  maxQuantity.value = product?.stock || 9999
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  try {
    if (form.type === 'in') {
      await inventoryApi.stockIn(form)
    } else if (form.type === 'out') {
      await inventoryApi.stockOut(form)
    } else {
      await inventoryApi.adjust(form)
    }
    ElMessage.success('操作成功')
    dialogVisible.value = false
    loadStats()
    loadLogs()
    loadLowStock()
  } catch (e) {}
}

const handleSizeChange = (size) => {
  queryForm.per_page = size
  queryForm.page = 1
  loadLogs()
}

const handlePageChange = (page) => {
  queryForm.page = page
  loadLogs()
}

onMounted(() => {
  loadStats()
  loadLogs()
  loadLowStock()
})
</script>

<style scoped lang="scss">
.page-container {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;

    .title {
      font-size: 16px;
      font-weight: 600;
    }
  }

  .stat-row {
    margin-bottom: 20px;
    padding: 20px;
    background: #f5f7fa;
    border-radius: 8px;
  }

  .inventory-tabs {
    .query-form {
      margin-bottom: 20px;
    }

    .increase {
      color: #67c23a;
      font-weight: 600;
    }

    .decrease {
      color: #f56c6c;
      font-weight: 600;
    }

    .pagination {
      margin-top: 20px;
      justify-content: flex-end;
      display: flex;
    }
  }
}
</style>
