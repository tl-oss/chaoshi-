<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="title">员工管理</span>
          <div class="actions">
            <el-button type="primary" @click="openDialog()" :icon="Plus" v-if="hasPerm('user:edit')">新增员工</el-button>
          </div>
        </div>
      </template>

      <el-form :model="queryForm" inline class="query-form">
        <el-form-item label="用户名">
          <el-input v-model="queryForm.keyword" placeholder="请输入用户名/手机号" clearable @keyup.enter="loadList" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="queryForm.role_id" placeholder="全部" clearable style="width: 150px">
            <el-option v-for="role in roles" :key="role.id" :label="role.name" :value="role.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="queryForm.status" placeholder="全部" clearable style="width: 120px">
            <el-option label="启用" :value="1" />
            <el-option label="禁用" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadList" :icon="Search">搜索</el-button>
          <el-button @click="resetQuery" :icon="Refresh">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="username" label="用户名" width="120" />
        <el-table-column prop="real_name" label="真实姓名" width="100" />
        <el-table-column prop="phone" label="手机号" width="130" />
        <el-table-column prop="email" label="邮箱" min-width="150" />
        <el-table-column label="角色" width="150">
          <template #default="{ row }">
            <el-tag
              v-for="role in row.roles"
              :key="role.id"
              size="small"
              :type="role.code === 'super_admin' ? 'danger' : role.code === 'manager' ? 'warning' : 'primary'"
              style="margin-right: 4px"
            >
              {{ role.name }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
              {{ row.status === 1 ? '启用' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openDialog(row)" v-if="hasPerm('user:edit')">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)" v-if="hasPerm('user:edit')">删除</el-button>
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

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑员工' : '新增员工'" width="550px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="用户名" prop="username">
              <el-input v-model="form.username" :disabled="!!form.id" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="真实姓名" prop="real_name">
              <el-input v-model="form.real_name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="密码" prop="password" v-if="!form.id">
              <el-input v-model="form.password" type="password" show-password />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="确认密码" prop="confirmPassword" v-if="!form.id">
              <el-input v-model="form.confirmPassword" type="password" show-password />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="手机号" prop="phone">
              <el-input v-model="form.phone" maxlength="11" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="电子邮箱" prop="email">
              <el-input v-model="form.email" />
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="分配角色" prop="role_ids">
              <el-select v-model="form.role_ids" multiple placeholder="请选择角色" style="width: 100%">
                <el-option
                  v-for="role in roles"
                  :key="role.id"
                  :label="role.name"
                  :value="role.id"
                  :disabled="role.code === 'super_admin' && !isSuperAdmin"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态" prop="status">
              <el-radio-group v-model="form.status">
                <el-radio :value="1">启用</el-radio>
                <el-radio :value="0">禁用</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
        </el-row>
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
import { Plus, Search, Refresh } from '@element-plus/icons-vue'
import { userApi } from '@/api'
import { useUserStore } from '@/store/user'
import { formatDate } from '@/utils'

const userStore = useUserStore()
const hasPerm = (perm) => userStore.hasPermission(perm)
const isSuperAdmin = computed(() => userStore.hasRole('super_admin'))

const loading = ref(false)
const dialogVisible = ref(false)
const formRef = ref()
const tableData = ref([])
const roles = ref([])
const total = ref(0)

const queryForm = reactive({
  page: 1,
  per_page: 10,
  keyword: '',
  role_id: null,
  status: null
})

const form = reactive({
  id: null,
  username: '',
  real_name: '',
  password: '',
  confirmPassword: '',
  phone: '',
  email: '',
  role_ids: [],
  status: 1
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== form.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  real_name: [{ required: true, message: '请输入真实姓名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  confirmPassword: [
    { required: true, message: '请确认密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ],
  phone: [
    { required: true, message: '请输入手机号', trigger: 'blur' },
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ],
  email: [{ type: 'email', message: '请输入正确的邮箱', trigger: 'blur' }],
  role_ids: [{ required: true, message: '请选择角色', trigger: 'change' }]
}

const loadRoles = async () => {
  try {
    const res = await userApi.getRoles()
    roles.value = res
  } catch (e) {}
}

const loadList = async () => {
  loading.value = true
  try {
    const res = await userApi.getList(queryForm)
    tableData.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

const resetQuery = () => {
  queryForm.page = 1
  queryForm.keyword = ''
  queryForm.role_id = null
  queryForm.status = null
  loadList()
}

const openDialog = (row = null) => {
  Object.assign(form, {
    id: null,
    username: '',
    real_name: '',
    password: '',
    confirmPassword: '',
    phone: '',
    email: '',
    role_ids: [],
    status: 1
  })
  if (row) {
    Object.assign(form, {
      ...row,
      role_ids: row.roles?.map(r => r.id) || []
    })
  }
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  const submitData = { ...form }
  delete submitData.confirmPassword

  try {
    if (form.id) {
      await userApi.update(form.id, submitData)
      ElMessage.success('修改成功')
    } else {
      await userApi.create(submitData)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadList()
  } catch (e) {}
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除员工"${row.username}"吗？`, '提示', { type: 'warning' })
    await userApi.delete(row.id)
    ElMessage.success('删除成功')
    loadList()
  } catch (e) {}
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
  loadRoles()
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

  .pagination {
    margin-top: 20px;
    justify-content: flex-end;
    display: flex;
  }
}
</style>
