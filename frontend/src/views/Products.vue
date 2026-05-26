<template>
  <div class="page-container">
    <el-card>
      <template #header>
        <div class="card-header">
          <span class="title">商品管理</span>
          <div class="actions">
            <el-button type="primary" @click="openDialog()" :icon="Plus" v-if="hasPerm('product:edit')">新增商品</el-button>
            <el-button type="success" @click="importDialogVisible = true" :icon="Upload" v-if="hasPerm('product:edit')">批量导入</el-button>
          </div>
        </div>
      </template>

      <el-form :model="queryForm" inline class="query-form">
        <el-form-item label="商品名称">
          <el-input v-model="queryForm.keyword" placeholder="请输入关键词" clearable @keyup.enter="loadList" />
        </el-form-item>
        <el-form-item label="商品分类">
          <el-tree-select
            v-model="queryForm.category_id"
            :data="categoryTree"
            check-strictly
            :props="{ label: 'name', value: 'id', children: 'children' }"
            placeholder="请选择分类"
            clearable
          />
        </el-form-item>
        <el-form-item label="商品状态">
          <el-select v-model="queryForm.status" placeholder="全部" clearable style="width: 120px">
            <el-option label="在售" :value="1" />
            <el-option label="下架" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadList" :icon="Search">搜索</el-button>
          <el-button @click="resetQuery" :icon="Refresh">重置</el-button>
        </el-form-item>
      </el-form>

      <el-table :data="tableData" v-loading="loading" stripe>
        <el-table-column prop="product_code" label="商品编号" width="120" />
        <el-table-column prop="name" label="商品名称" min-width="150">
          <template #default="{ row }">
            <div class="product-cell">
              <el-image :src="row.image" :preview-src-list="[row.image]" class="product-img" v-if="row.image" />
              <span>{{ row.name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="category_name" label="分类" width="100" />
        <el-table-column label="价格" width="100">
          <template #default="{ row }">
            <div class="price-info">
              <span class="vip-price" v-if="row.vip_price">¥{{ row.vip_price }}</span>
              <span class="normal-price" :class="{ 'has-vip': row.vip_price }">¥{{ row.price }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="stock" label="库存" width="80">
          <template #default="{ row }">
            <el-tag v-if="row.stock <= row.warning_stock" type="danger" size="small">{{ row.stock }}</el-tag>
            <span v-else>{{ row.stock }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="warning_stock" label="预警值" width="80" />
        <el-table-column prop="status" label="状态" width="80">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'info'" size="small">
              {{ row.status === 1 ? '在售' : '下架' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="160">
          <template #default="{ row }">{{ formatDate(row.created_at) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="openDialog(row)" v-if="hasPerm('product:edit')">编辑</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)" v-if="hasPerm('product:edit')">删除</el-button>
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

    <el-dialog v-model="dialogVisible" :title="form.id ? '编辑商品' : '新增商品'" width="600px">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="商品名称" prop="name">
              <el-input v-model="form.name" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="商品分类" prop="category_id">
              <el-tree-select
                v-model="form.category_id"
                :data="categoryTree"
                check-strictly
                :props="{ label: 'name', value: 'id', children: 'children' }"
                placeholder="请选择分类"
              />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="商品价格" prop="price">
              <el-input-number v-model="form.price" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="会员价格" prop="vip_price">
              <el-input-number v-model="form.vip_price" :min="0" :precision="2" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="库存数量" prop="stock">
              <el-input-number v-model="form.stock" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="预警库存" prop="warning_stock">
              <el-input-number v-model="form.warning_stock" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="商品图片">
              <el-upload
                :action="uploadAction"
                :headers="uploadHeaders"
                list-type="picture-card"
                :limit="1"
                :on-success="handleUploadSuccess"
                :before-upload="beforeUpload"
                accept="image/*"
              >
                <el-icon><Plus /></el-icon>
                <template #tip>只能上传 jpg/png 文件，且不超过 2MB</template>
              </el-upload>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="商品状态" prop="status">
              <el-radio-group v-model="form.status">
                <el-radio :value="1">在售</el-radio>
                <el-radio :value="0">下架</el-radio>
              </el-radio-group>
            </el-form-item>
          </el-col>
          <el-col :span="24">
            <el-form-item label="商品描述" prop="description">
              <el-input v-model="form.description" type="textarea" :rows="3" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="importDialogVisible" title="批量导入商品" width="400px">
      <el-upload
        :action="uploadExcelAction"
        :headers="uploadHeaders"
        :on-success="handleImportSuccess"
        :before-upload="beforeExcelUpload"
        accept=".xlsx,.xls"
        drag
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">
          将 Excel 文件拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            只能上传 xlsx/xls 文件
          </div>
        </template>
      </el-upload>
      <template #footer>
        <el-button @click="importDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, Refresh, Upload, UploadFilled } from '@element-plus/icons-vue'
import { productApi, categoryApi, uploadApi } from '@/api'
import { useUserStore } from '@/store/user'
import { formatDate } from '@/utils'
import Cookies from 'js-cookie'

const userStore = useUserStore()
const hasPerm = (perm) => userStore.hasPermission(perm)

const loading = ref(false)
const dialogVisible = ref(false)
const importDialogVisible = ref(false)
const formRef = ref()
const tableData = ref([])
const categoryTree = ref([])
const total = ref(0)

const queryForm = reactive({
  page: 1,
  per_page: 10,
  keyword: '',
  category_id: null,
  status: null
})

const form = reactive({
  id: null,
  name: '',
  category_id: null,
  price: 0,
  vip_price: null,
  stock: 0,
  warning_stock: 10,
  status: 1,
  description: '',
  image: ''
})

const rules = {
  name: [{ required: true, message: '请输入商品名称', trigger: 'blur' }],
  category_id: [{ required: true, message: '请选择商品分类', trigger: 'change' }],
  price: [{ required: true, message: '请输入商品价格', trigger: 'blur' }],
  stock: [{ required: true, message: '请输入库存数量', trigger: 'blur' }]
}

const uploadAction = 'http://localhost:5000/api/upload/image'
const uploadExcelAction = 'http://localhost:5000/api/products/import'
const uploadHeaders = {
  Authorization: `Bearer ${Cookies.get('token') || ''}`
}

const loadCategories = async () => {
  try {
    const res = await categoryApi.getTree()
    categoryTree.value = res
  } catch (e) {}
}

const loadList = async () => {
  loading.value = true
  try {
    const res = await productApi.getList(queryForm)
    tableData.value = res.items
    total.value = res.total
  } finally {
    loading.value = false
  }
}

const resetQuery = () => {
  queryForm.page = 1
  queryForm.keyword = ''
  queryForm.category_id = null
  queryForm.status = null
  loadList()
}

const openDialog = (row = null) => {
  Object.assign(form, {
    id: null,
    name: '',
    category_id: null,
    price: 0,
    vip_price: null,
    stock: 0,
    warning_stock: 10,
    status: 1,
    description: '',
    image: ''
  })
  if (row) {
    Object.assign(form, { ...row })
  }
  dialogVisible.value = true
}

const beforeUpload = (file) => {
  const isImg = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2
  if (!isImg) ElMessage.error('只能上传图片文件!')
  if (!isLt2M) ElMessage.error('图片大小不能超过 2MB!')
  return isImg && isLt2M
}

const handleUploadSuccess = (res) => {
  if (res.url) {
    form.image = res.url
    ElMessage.success('上传成功')
  }
}

const beforeExcelUpload = (file) => {
  const isExcel = file.name.endsWith('.xlsx') || file.name.endsWith('.xls')
  if (!isExcel) ElMessage.error('只能上传 Excel 文件!')
  return isExcel
}

const handleImportSuccess = (res) => {
  ElMessage.success(`成功导入 ${res.imported} 条商品`)
  importDialogVisible.value = false
  loadList()
}

const handleSubmit = async () => {
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return

  try {
    if (form.id) {
      await productApi.update(form.id, form)
      ElMessage.success('修改成功')
    } else {
      await productApi.create(form)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    loadList()
  } catch (e) {}
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`确定删除商品"${row.name}"吗？`, '提示', { type: 'warning' })
    await productApi.delete(row.id)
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
  loadCategories()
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

  .product-cell {
    display: flex;
    align-items: center;
    gap: 8px;

    .product-img {
      width: 40px;
      height: 40px;
      border-radius: 4px;
    }
  }

  .price-info {
    .vip-price {
      color: #f56c6c;
      font-weight: 600;
      margin-right: 6px;
    }

    .normal-price {
      &.has-vip {
        text-decoration: line-through;
        color: #909399;
        font-size: 12px;
      }
    }
  }

  .pagination {
    margin-top: 20px;
    justify-content: flex-end;
    display: flex;
  }
}
</style>
