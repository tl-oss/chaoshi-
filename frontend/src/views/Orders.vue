<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="title">订单管理</span>
        </div>
      </template>

      <el-form :model="queryForm" inline class="query-form">
        <el-form-item label="订单编号">
          <el-input v-model="queryForm.order_no" placeholder="请输入订单号" clearable @keyup.enter="loadList" />
        </el-form-item>
        <el-form-item label="会员手机号">
          <el-input v-model="queryForm.member_phone" placeholder="请输入手机号" clearable @keyup.enter="loadList" />
        </el-form-item>
        <el-form-item label="订单状态">
          <el-select v-model="queryForm.status" placeholder="全部" clearable style="width: 120px">
            <el-option label="待支付" value="pending" />
            <el-option label="已支付" value="paid" />
            <el-option label="已完成" value="completed" />
            <el-option label="已退款" value="refunded" />
          </el-select>
        </el-form-item>
        <el-form-item label="下单时间">
          <el-date-picker
            v-model="queryForm.date_range"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadList" :icon="Search">搜索</el-button>
          <el-button @click="resetQuery" :icon="Refresh">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="order_no" label="订单编号" width="180" />
        <el-table-column prop="member_name" label="会员" width="100" />
        <el-table-column label="商品信息" min-width="200">
          <template #default="{ row }">
            <div v-for="item in row.items.slice(0, 2)" :key="item.id" class="order-item">
              <span>{{ item.product_name }} x{{ item.quantity }}</span>
              <span class="item-price">¥{{ item.subtotal }}</span>
            </div>
            <el-tag v-if="row.items.length > 2" size="small">等{{ row.items.length }}件</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="金额" width="120">
          <template #default="{ row }">
            <div>
              <div class="total-price">¥{{ row.total_amount }}</div>
              <div class="discount-price" v-if="row.discount_amount > 0">优惠: -¥{{ row.discount_amount }}</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="payment_method" label="支付方式" width="100">
          <template #default="{ row }">{{ getPaymentText(row.payment_method) }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)" size="small">
              {{ getStatusText(row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="下单时间" width="160">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="viewDetail(row)">详情</el-button>
            <el-button size="small" type="success" @click="updateStatus(row, 'completed')" 
              v-if="row.status === 'paid' && hasPerm('order:edit')">完成</el-button>
            <el-button size="small" type="danger" @click="handleRefund(row)" 
              v-if="row.status !== 'refunded' && row.status !== 'pending' && hasPerm('order:edit')">退款</el-button>
          </template>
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
    </el-card>

    <el-dialog v-model="detailVisible" title="订单详情" width="600px">
      <div v-if="currentOrder" class="order-detail">
        <div class="detail-section">
          <h4>基本信息</h4>
          <el-descriptions :column="2" border size="small">
            <el-descriptions-item label="订单编号">{{ currentOrder.order_no }}</el-descriptions-item>
            <el-descriptions-item label="订单状态">
              <el-tag :type="getStatusType(currentOrder.status)">{{ getStatusText(currentOrder.status) }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="会员">{{ currentOrder.member_name || '散客' }}</el-descriptions-item>
            <el-descriptions-item label="联系电话">{{ currentOrder.member_phone || '-' }}</el-descriptions-item>
            <el-descriptions-item label="支付方式">{{ getPaymentText(currentOrder.payment_method) }}</el-descriptions-item>
            <el-descriptions-item label="收银员">{{ currentOrder.cashier_name || '-' }}</el-descriptions-item>
            <el-descriptions-item label="下单时间" :span="2">{{ formatDate(currentOrder.created_at) }}</el-descriptions-item>
          </el-descriptions>
        </div>

        <div class="detail-section">
          <h4>商品明细</h4>
          <el-table :data="currentOrder.items" size="small" border>
            <el-table-column prop="product_name" label="商品名称" />
            <el-table-column prop="price" label="单价" width="100">
              <template #default="{ row }">¥{{ row.price }}</template>
            </el-table-column>
            <el-table-column prop="quantity" label="数量" width="80" />
            <el-table-column prop="subtotal" label="小计" width="100">
              <template #default="{ row }">¥{{ row.subtotal }}</template>
            </el-table-column>
          </el-table>
        </div>

        <div class="detail-section">
          <h4>金额明细</h4>
          <div class="amount-detail">
            <div class="amount-row">
              <span>商品总额</span>
              <span>¥{{ currentOrder.total_amount }}</span>
            </div>
            <div class="amount-row" v-if="currentOrder.discount_amount > 0">
              <span>会员折扣</span>
              <span class="discount">-¥{{ currentOrder.discount_amount }}</span>
            </div>
            <div class="amount-row" v-if="currentOrder.points_deducted > 0">
              <span>积分抵扣</span>
              <span class="discount">-¥{{ currentOrder.points_deducted }}</span>
            </div>
            <div class="amount-row total">
              <span>实付金额</span>
              <span>¥{{ currentOrder.pay_amount }}</span>
            </div>
            <div class="amount-row" v-if="currentOrder.points_earned > 0">
              <span>获得积分</span>
              <span class="points">+{{ currentOrder.points_earned }}分</span>
            </div>
          </div>
        </div>
      </div>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
        <el-button type="primary" @click="printOrder" v-if="hasPerm('order:edit')">打印小票</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import { orderApi } from '@/api'
import { useUserStore } from '@/store/user'
import { formatDate, getStatusText, getStatusType, getPaymentText } from '@/utils'

const userStore = useUserStore()
const hasPerm = (perm) => userStore.hasPermission(perm)

const loading = ref(false)
const detailVisible = ref(false)
const currentOrder = ref(null)
const tableData = ref([])
const total = ref(0)

const queryForm = reactive({
  page: 1,
  per_page: 10,
  order_no: '',
  member_phone: '',
  status: null,
  date_range: []
})

const loadList = async () => {
  loading.value = true
  try {
    const params = { ...queryForm }
    if (params.date_range && params.date_range.length === 2) {
      params.start_date = params.date_range[0]
      params.end_date = params.date_range[1]
    }
    delete params.date_range
    const res = await orderApi.getList(params)
    tableData.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

const resetQuery = () => {
  queryForm.page = 1
  queryForm.order_no = ''
  queryForm.member_phone = ''
  queryForm.status = null
  queryForm.date_range = []
  loadList()
}

const viewDetail = async (row) => {
  try {
    const res = await orderApi.getById(row.id)
    currentOrder.value = res
    detailVisible.value = true
  } catch (e) {}
}

const updateStatus = async (row, status) => {
  try {
    await ElMessageBox.confirm(`确定将订单"${row.order_no}"标记为完成吗？`, '提示', { type: 'warning' })
    await orderApi.updateStatus(row.id, { status })
    ElMessage.success('操作成功')
    loadList()
  } catch (e) {}
}

const handleRefund = async (row) => {
  try {
    await ElMessageBox.confirm(`确定对订单"${row.order_no}"发起退款吗？退款后库存将恢复。`, '提示', { type: 'warning' })
    await orderApi.refund(row.id)
    ElMessage.success('退款成功')
    loadList()
  } catch (e) {}
}

const printOrder = () => {
  ElMessage.info('小票打印功能 - 可对接热敏打印机')
}

const handleSizeChange = (size) => {
  queryForm.per_page = size
  queryForm.page = 1
  loadList()
}

const handlePageChange = (page) => {
  queryForm.page = page
  loadList()
}

onMounted(() => {
  loadList()
})
</script>

<style scoped lang="scss">
.page-container {
  .card-header {
    .title {
      font-size: 16px;
      font-weight: 600;
    }
  }

  .query-form {
    margin-bottom: 20px;
  }

  .order-item {
    display: flex;
    justify-content: space-between;
    padding: 2px 0;

    .item-price {
      color: #f56c6c;
    }
  }

  .total-price {
    font-size: 16px;
    font-weight: 600;
    color: #f56c6c;
  }

  .discount-price {
    font-size: 12px;
    color: #67c23a;
  }

  .pagination {
    margin-top: 20px;
    justify-content: flex-end;
    display: flex;
  }

  .order-detail {
    .detail-section {
      margin-bottom: 20px;

      h4 {
        margin-bottom: 10px;
        font-size: 14px;
        font-weight: 600;
        color: #303133;
      }
    }

    .amount-detail {
      .amount-row {
        display: flex;
        justify-content: space-between;
        padding: 8px 0;
        border-bottom: 1px dashed #dcdfe6;

        &.total {
          font-size: 18px;
          font-weight: 600;
          color: #f56c6c;
          border-bottom: none;
        }

        .discount {
          color: #67c23a;
        }

        .points {
          color: #e6a23c;
        }
      }
    }
  }
}
</style>
