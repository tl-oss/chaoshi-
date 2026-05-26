<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="title">会员管理</span>
          <div class="actions">
            <el-button type="primary" @click="openDialog()" :icon="Plus" v-if="hasPerm('member:manage')">新增会员</el-button>
          </div>
        </div>
      </template>

      <el-form :model="queryForm" inline class="query-form">
        <el-form-item label="会员姓名">
          <el-input v-model="queryForm.keyword" placeholder="请输入姓名/手机号" clearable @keyup.enter="loadList" />
        </el-form-item>
        <el-form-item label="会员等级">
          <el-select v-model="queryForm.level_id" placeholder="全部" clearable style="width: 120px">
            <el-option v-for="level in levels" :key="level.id" :label="level.name" :value="level.id" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadList" :icon="Search">搜索</el-button>
          <el-button @click="resetQuery" :icon="Refresh">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="member_no" label="会员编号" width="120" />
        <el-table-column prop="name" label="姓名" width="100" />
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column label="等级" width="100">
          <template #default="{ row }">
            <el-tag :type="getLevelType(row.level_id)" size="small">{{ row.level_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="积分" width="100">
          <template #default="{ row }">
            <span class="points">{{ row.points || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column label="余额" width="100">
          <template #default="{ row }">
            <span class="balance">¥{{ row.balance || 0 }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="gender" label="性别" width="80">
          <template #default="{ row }">{{ getGenderText(row.gender) }}</template>
        </el-table-column>
        <el-table-column prop="created_at" label="注册时间" width="160">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openDialog(row)" v-if="hasPerm('member:manage')">编辑</el-button>
            <el-button size="small" type="success" @click="openRechargeDialog(row)" v-if="hasPerm('member:manage')">充值</el-button>
            <el-button size="small" @click="viewTransactions(row)">交易记录</el-button>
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

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑会员' : '新增会员'" width="500px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="会员姓名" prop="name">
              <el-input v-model="form.name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="手机号" prop="phone">
              <el-input v-model="form.phone" maxlength="11" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="性别" prop="gender">
              <el-radio-group v-model="form.gender">
                <el-radio :value="1">男</el-radio>
                <el-radio :value="2">女</el-radio>
                <el-radio :value="0">未知</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="会员等级" prop="level_id">
              <el-select v-model="form.level_id" style="width: 100%">
                <el-option v-for="level in levels" :key="level.id" :label="level.name" :value="level.id" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="电子邮箱">
              <el-input v-model="form.email" />
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="地址">
              <el-input v-model="form.address" type="textarea" :rows="2" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="rechargeVisible" title="会员充值" width="400px">
      <div v-if="currentMember" class="recharge-info">
        <p>当前会员：<strong>{{ currentMember.name }}</strong></p>
        <p>当前余额：<span class="balance">¥{{ currentMember.balance || 0 }}</span></p>
      </div>
      <el-form :model="rechargeForm" :rules="rechargeRules" ref="rechargeFormRef" label-width="80px">
        <el-form-item label="充值金额" prop="amount">
          <el-input-number v-model="rechargeForm.amount" :min="0" :precision="2" style="width: 100%" />
        </el-form-item>
        <el-form-item label="赠送积分" prop="points">
          <el-input-number v-model="rechargeForm.points" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="rechargeForm.remark" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="rechargeVisible = false">取消</el-button>
        <el-button type="primary" @click="handleRecharge">确认充值</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="transVisible" title="交易记录" width="700px">
      <el-table :data="transData" v-loading="transLoading" size="small">
        <el-table-column prop="type" label="类型" width="100">
          <template #default="{ row }">
            <el-tag :type="row.type === 'recharge' ? 'success' : row.type === 'consume' ? 'primary' : 'warning'" size="small">
              {{ row.type === 'recharge' ? '充值' : row.type === 'consume' ? '消费' : '调整' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="金额" width="120">
          <template #default="{ row }">
            <span :class="row.type === 'recharge' ? 'income' : 'expense'">
              {{ row.type === 'recharge' ? '+' : '-' }}¥{{ row.amount }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="points" label="积分" width="100">
          <template #default="{ row }">
            <span v-if="row.points !== 0" :class="row.points > 0 ? 'income' : 'expense'">
              {{ row.points > 0 ? '+' : '' }}{{ row.points }}
            </span>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="balance_after" label="余额后" width="100" />
        <el-table-column prop="points_after" label="积分后" width="100" />
        <el-table-column prop="remark" label="备注" min-width="150" />
        <el-table-column prop="created_at" label="时间" width="160">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
      </el-table>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, Refresh } from '@element-plus/icons-vue'
import { memberApi } from '@/api'
import { useUserStore } from '@/store/user'
import { formatDate, getGenderText } from '@/utils'

const userStore = useUserStore()
const hasPerm = (perm) => userStore.hasPermission(perm)

const loading = ref(false)
const dialogVisible = ref(false)
const rechargeVisible = ref(false)
const transVisible = ref(false)
const transLoading = ref(false)
const formRef = ref()
const rechargeFormRef = ref()
const tableData = ref([])
const transData = ref([])
const levels = ref([])
const total = ref(0)
const currentMember = ref(null)

const queryForm = reactive({
  page: 1,
  per_page: 10,
  keyword: '',
  level_id: null
})

const form = reactive({
  id: null,
  name: '',
  phone: '',
  gender: 0,
  level_id: 1,
  email: '',
  address: ''
})

const rechargeForm = reactive({
  amount: 0,
  points: 0,
  remark: ''
})

const rules = {
  name: [{ required: true, message: '请输入会员姓名', trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ]
}

const rechargeRules = {
  amount: [{ required: true, message: '请输入充值金额', trigger: 'blur' }]
}

const getLevelType = (id) => {
  const typeMap = { 1: 'info', 2: '', 3: 'warning', 4: 'success' }
  return typeMap[id] || 'info'
}

const loadLevels = async () => {
  try {
    const res = await memberApi.getLevels()
    levels.value = res
  } catch (e) {}
}

const loadList = async () => {
  loading.value = true
  try {
    const res = await memberApi.getList(queryForm)
    tableData.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

const resetQuery = () => {
  queryForm.page = 1
  queryForm.keyword = ''
  queryForm.level_id = null
  loadList()
}

const openDialog = (row = null) => {
  Object.assign(form, {
    id: null,
    name: '',
    phone: '',
    gender: 0,
    level_id: 1,
    email: '',
    address: ''
  })
  if (row) {
    Object.assign(form, { ...row })
  }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  try {
    if (form.id) {
      await memberApi.update(form.id, form)
      ElMessage.success('修改成功')
    } else {
      await memberApi.create(form)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadList()
  } catch (e) {}
}

const openRechargeDialog = (row) => {
  currentMember.value = row
  rechargeForm.amount = 0
  rechargeForm.points = 0
  rechargeForm.remark = ''
  rechargeVisible.value = true
}

const handleRecharge = async () => {
  if (!rechargeFormRef.value) return
  const valid = await rechargeFormRef.value.validate().catch(() => false)
  if (!valid) return

  try {
    await memberApi.recharge(currentMember.value.id, rechargeForm)
    ElMessage.success('充值成功')
    rechargeVisible.value = false
    loadList()
  } catch (e) {}
}

const viewTransactions = async (row) => {
  transLoading.value = true
  try {
    const res = await memberApi.getTransactions(row.id)
    transData.value = res.items || res
    transVisible.value = true
  } finally {
    transLoading.value = false
  }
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
  loadLevels()
  loadList()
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

  .query-form {
    margin-bottom: 20px;
  }

  .points {
    color: #e6a23c;
    font-weight: 600;
  }

  .balance {
    color: #67c23a;
    font-weight: 600;
  }

  .pagination {
    margin-top: 20px;
    justify-content: flex-end;
    display: flex;
  }

  .recharge-info {
    padding: 10px;
    background: #f5f7fa;
    border-radius: 4px;
    margin-bottom: 20px;

    p {
      margin: 5px 0;
    }

    .balance {
      color: #67c23a;
      font-size: 18px;
      font-weight: 600;
    }
  }

  .income {
    color: #67c23a;
    font-weight: 600;
  }

  .expense {
    color: #f56c6c;
    font-weight: 600;
  }
}
</style>
