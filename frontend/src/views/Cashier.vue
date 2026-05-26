<template>
  <div class="cashier-container">
    <div class="left-panel">
      <el-card class="product-panel">
        <template #header>
          <div class="panel-header">
            <span>商品列表</span>
            <el-input
              v-model="searchKeyword"
              placeholder="扫码/搜索商品"
              size="small"
              style="width: 200px"
              clearable
              @keyup.enter="searchProduct"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </div>
        </template>

        <div class="product-list">
          <div
            v-for="product in products"
            :key="product.id"
            class="product-item"
            @click="addToCart(product)"
          >
            <el-image :src="product.image" class="product-img" fit="cover">
              <template #error>
                <div class="img-placeholder">
                  <el-icon :size="24"><Goods /></el-icon>
                </div>
              </template>
            </el-image>
            <div class="product-info">
              <p class="product-name">{{ product.name }}</p>
              <p class="product-price">
                <span class="vip" v-if="product.vip_price">¥{{ product.vip_price }}</span>
                <span :class="{ 'line-through': product.vip_price }">¥{{ product.price }}</span>
              </p>
              <p class="product-stock">库存: {{ product.stock }}</p>
            </div>
          </div>
        </div>

        <el-empty v-if="products.length === 0" description="暂无商品" />
      </el-card>
    </div>

    <div class="right-panel">
      <el-card class="member-card">
        <el-form :inline="true" class="member-form">
          <el-form-item label="会员">
            <el-input
              v-model="memberPhone"
              placeholder="请输入会员手机号"
              size="small"
              style="width: 180px"
              clearable
              @keyup.enter="searchMember"
            />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" size="small" @click="searchMember">查询</el-button>
            <el-button size="small" @click="clearMember" v-if="currentMember">清除</el-button>
          </el-form-item>
        </el-form>

        <div v-if="currentMember" class="member-info">
          <el-avatar>{{ currentMember.name.charAt(0) }}</el-avatar>
          <div class="member-detail">
            <p class="member-name">
              {{ currentMember.name }}
              <el-tag size="small" type="success">{{ currentMember.level_name }}</el-tag>
            </p>
            <p class="member-balance">
              余额: ¥{{ currentMember.balance || 0 }} | 积分: {{ currentMember.points || 0 }}
            </p>
          </div>
        </div>
      </el-card>

      <el-card class="cart-card">
        <template #header>
          <div class="cart-header">
            <span>购物车 ({{ cartItems.length }})</span>
            <el-button size="small" @click="clearCart" type="danger" plain>清空</el-button>
          </div>
        </template>

        <div class="cart-list" v-if="cartItems.length > 0">
          <div v-for="item in cartItems" :key="item.id" class="cart-item">
            <div class="item-info">
              <p class="item-name">{{ item.name }}</p>
              <p class="item-price">
                <span>¥{{ item.price }} x {{ item.quantity }}</span>
                <span class="item-subtotal">¥{{ (item.price * item.quantity).toFixed(2) }}</span>
              </p>
            </div>
            <div class="item-actions">
              <el-button size="small" circle @click="updateQuantity(item, -1)" :disabled="item.quantity <= 1">
                <el-icon><Minus /></el-icon>
              </el-button>
              <span class="item-qty">{{ item.quantity }}</span>
              <el-button size="small" circle @click="updateQuantity(item, 1)" :disabled="item.quantity >= item.stock">
                <el-icon><Plus /></el-icon>
              </el-button>
              <el-button size="small" type="danger" circle @click="removeFromCart(item)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
          </div>
        </div>

        <el-empty v-else description="购物车为空" />
      </el-card>

      <el-card class="payment-card">
        <div class="payment-info">
          <div class="amount-row">
            <span>商品总数</span>
            <span>{{ totalQuantity }} 件</span>
          </div>
          <div class="amount-row">
            <span>商品总额</span>
            <span>¥{{ totalAmount.toFixed(2) }}</span>
          </div>
          <div class="amount-row" v-if="discountAmount > 0">
            <span>会员折扣</span>
            <span class="discount">-¥{{ discountAmount.toFixed(2) }}</span>
          </div>
          <div class="amount-row total">
            <span>应收金额</span>
            <span class="pay-amount">¥{{ payAmount.toFixed(2) }}</span>
          </div>
        </div>

        <div class="payment-methods">
          <el-radio-group v-model="paymentMethod" size="large">
            <el-radio-button value="cash">现金</el-radio-button>
            <el-radio-button value="wechat">微信</el-radio-button>
            <el-radio-button value="alipay">支付宝</el-radio-button>
            <el-radio-button value="balance" :disabled="!currentMember || currentMember.balance < payAmount">
              余额
            </el-radio-button>
          </el-radio-group>
        </div>

        <div class="payment-actions">
          <el-button
            type="primary"
            size="large"
            :disabled="cartItems.length === 0"
            @click="handlePay"
            class="pay-btn"
          >
            结算 ¥{{ payAmount.toFixed(2) }}
          </el-button>
        </div>
      </el-card>
    </div>

    <el-dialog v-model="payDialogVisible" title="收银结算" width="400px" :close-on-click-modal="false">
      <div v-if="orderResult" class="pay-result">
        <el-result icon="success" title="支付成功" :sub-title="`订单号：${orderResult.order_no}`">
          <template #extra>
            <div class="result-detail">
              <p>实收金额：<strong>¥{{ orderResult.pay_amount }}</strong></p>
              <p>支付方式：{{ getPaymentText(orderResult.payment_method) }}</p>
              <p v-if="orderResult.points_earned > 0">获得积分：<span class="points">+{{ orderResult.points_earned }}</span></p>
            </div>
          </template>
        </el-result>
      </div>
      <template #footer>
        <el-button @click="printOrder">打印小票</el-button>
        <el-button type="primary" @click="newOrder">新订单</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Search, Plus, Minus, Delete, Goods } from '@element-plus/icons-vue'
import { cashierApi, productApi } from '@/api'
import { getPaymentText } from '@/utils'

const searchKeyword = ref('')
const memberPhone = ref('')
const paymentMethod = ref('cash')
const payDialogVisible = ref(false)
const orderResult = ref(null)
const products = ref([])
const currentMember = ref(null)
const cartItems = ref([])

const totalQuantity = computed(() => cartItems.value.reduce((sum, item) => sum + item.quantity, 0))
const totalAmount = computed(() => cartItems.value.reduce((sum, item) => sum + item.price * item.quantity, 0))

const discountAmount = computed(() => {
  if (!currentMember.value) return 0
  const memberPrice = cartItems.value.reduce((sum, item) => {
    const price = item.vip_price || item.price
    return sum + price * item.quantity
  }, 0)
  return totalAmount.value - memberPrice
})

const payAmount = computed(() => totalAmount.value - discountAmount.value)

const loadProducts = async () => {
  try {
    const res = await productApi.getAll({ status: 1 })
    products.value = res.slice(0, 50)
  } catch (e) {}
}

const searchProduct = async () => {
  if (!searchKeyword.value) {
    loadProducts()
    return
  }
  try {
    const res = await cashierApi.searchProducts({ keyword: searchKeyword.value })
    if (res.length === 1) {
      addToCart(res[0])
      searchKeyword.value = ''
    } else {
      products.value = res
    }
  } catch (e) {}
}

const searchMember = async () => {
  if (!memberPhone.value) return
  try {
    const res = await cashierApi.getMemberByPhone(memberPhone.value)
    currentMember.value = res
    ElMessage.success(`欢迎会员：${res.name}`)
  } catch (e) {
    ElMessage.error('未找到该会员')
  }
}

const clearMember = () => {
  currentMember.value = null
  memberPhone.value = ''
}

const addToCart = (product) => {
  if (product.stock <= 0) {
    ElMessage.warning('该商品库存不足')
    return
  }
  const existing = cartItems.value.find(item => item.id === product.id)
  if (existing) {
    if (existing.quantity >= product.stock) {
      ElMessage.warning('已达最大库存')
      return
    }
    existing.quantity++
  } else {
    const price = currentMember.value && product.vip_price ? product.vip_price : product.price
    cartItems.value.push({
      ...product,
      price,
      quantity: 1
    })
  }
}

const updateQuantity = (item, delta) => {
  const newQty = item.quantity + delta
  if (newQty < 1) return
  if (newQty > item.stock) {
    ElMessage.warning('已达最大库存')
    return
  }
  item.quantity = newQty
}

const removeFromCart = (item) => {
  const index = cartItems.value.findIndex(i => i.id === item.id)
  if (index > -1) cartItems.value.splice(index, 1)
}

const clearCart = () => {
  cartItems.value = []
}

const handlePay = async () => {
  if (cartItems.value.length === 0) return

  const orderData = {
    items: cartItems.value.map(item => ({
      product_id: item.id,
      quantity: item.quantity,
      price: item.price
    })),
    member_id: currentMember.value?.id,
    payment_method: paymentMethod.value,
    total_amount: totalAmount.value,
    discount_amount: discountAmount.value,
    pay_amount: payAmount.value
  }

  try {
    const res = await cashierApi.pay(orderData)
    orderResult.value = res
    payDialogVisible.value = true
  } catch (e) {}
}

const printOrder = () => {
  ElMessage.info('小票打印功能 - 可对接热敏打印机')
}

const newOrder = () => {
  cartItems.value = []
  currentMember.value = null
  memberPhone.value = ''
  paymentMethod.value = 'cash'
  orderResult.value = null
  payDialogVisible.value = false
  loadProducts()
}

onMounted(() => {
  loadProducts()
})
</script>

<style scoped lang="scss">
.cashier-container {
  display: flex;
  gap: 20px;
  height: calc(100vh - 100px);

  .left-panel {
    flex: 1;
    min-width: 0;

    .product-panel {
      height: 100%;

      :deep(.el-card__body) {
        height: calc(100% - 57px);
        overflow-y: auto;
      }

      .panel-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
      }

      .product-list {
        display: grid;
        grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
        gap: 12px;

        .product-item {
          border: 1px solid #ebeef5;
          border-radius: 8px;
          padding: 10px;
          cursor: pointer;
          transition: all 0.3s;

          &:hover {
            border-color: #409eff;
            box-shadow: 0 2px 12px rgba(64, 158, 255, 0.2);
            transform: translateY(-2px);
          }

          .product-img {
            width: 100%;
            height: 100px;
            border-radius: 6px;
            margin-bottom: 8px;
          }

          .img-placeholder {
            width: 100%;
            height: 100px;
            background: #f5f7fa;
            display: flex;
            align-items: center;
            justify-content: center;
            color: #c0c4cc;
            border-radius: 6px;
            margin-bottom: 8px;
          }

          .product-info {
            .product-name {
              font-size: 13px;
              color: #303133;
              margin-bottom: 4px;
              overflow: hidden;
              text-overflow: ellipsis;
              white-space: nowrap;
            }

            .product-price {
              font-size: 14px;
              font-weight: 600;
              color: #f56c6c;
              margin-bottom: 2px;

              .vip {
                margin-right: 4px;
              }

              .line-through {
                text-decoration: line-through;
                color: #909399;
                font-size: 12px;
              }
            }

            .product-stock {
              font-size: 11px;
              color: #909399;
            }
          }
        }
      }
    }
  }

  .right-panel {
    width: 420px;
    display: flex;
    flex-direction: column;
    gap: 16px;

    .member-card {
      .member-form {
        margin-bottom: 12px;

        :deep(.el-form-item) {
          margin-bottom: 0;
        }
      }

      .member-info {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 10px;
        background: #f0f9eb;
        border-radius: 6px;

        .member-detail {
          .member-name {
            font-size: 14px;
            font-weight: 600;
            margin-bottom: 4px;
          }

          .member-balance {
            font-size: 12px;
            color: #67c23a;
          }
        }
      }
    }

    .cart-card {
      flex: 1;
      min-height: 0;

      :deep(.el-card__body) {
        height: calc(100% - 57px);
        overflow-y: auto;
      }

      .cart-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
      }

      .cart-list {
        .cart-item {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 12px 0;
          border-bottom: 1px solid #ebeef5;

          .item-info {
            flex: 1;

            .item-name {
              font-size: 14px;
              margin-bottom: 4px;
            }

            .item-price {
              font-size: 12px;
              color: #909399;
              display: flex;
              justify-content: space-between;

              .item-subtotal {
                color: #f56c6c;
                font-weight: 600;
              }
            }
          }

          .item-actions {
            display: flex;
            align-items: center;
            gap: 6px;

            .item-qty {
              min-width: 24px;
              text-align: center;
              font-weight: 600;
            }
          }
        }
      }
    }

    .payment-card {
      .payment-info {
        margin-bottom: 16px;

        .amount-row {
          display: flex;
          justify-content: space-between;
          padding: 6px 0;
          font-size: 14px;

          &.total {
            border-top: 1px solid #ebeef5;
            padding-top: 12px;
            margin-top: 6px;
            font-size: 16px;

            .pay-amount {
              color: #f56c6c;
              font-size: 24px;
              font-weight: 700;
            }
          }

          .discount {
            color: #67c23a;
          }
        }
      }

      .payment-methods {
        margin-bottom: 16px;

        :deep(.el-radio-group) {
          display: flex;
          width: 100%;

          .el-radio-button {
            flex: 1;
          }
        }
      }

      .pay-btn {
        width: 100%;
        font-size: 18px;
        letter-spacing: 4px;
      }
    }
  }

  .pay-result {
    .result-detail {
      text-align: center;
      font-size: 14px;

      p {
        margin: 8px 0;
      }

      .points {
        color: #e6a23c;
        font-weight: 600;
      }
    }
  }
}
</style>
