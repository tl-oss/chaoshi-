<template>
  <div class="statistics-container">
    <el-row :gutter="20">
      <el-col :span="6" v-for="card in statCards" :key="card.key">
        <el-card class="stat-card" :body-style="{ padding: '20px' }">
          <div class="stat-content">
            <div class="stat-info">
              <p class="stat-label">{{ card.label }}</p>
              <p class="stat-value">
                <span v-if="card.prefix">{{ card.prefix }}</span>
                {{ card.value || 0 }}
                <span v-if="card.suffix">{{ card.suffix }}</span>
              </p>
              <p class="stat-trend" :class="card.trendType">
                <el-icon><TrendCharts /></el-icon>
                {{ card.trend }}
              </p>
            </div>
            <div class="stat-icon" :style="{ background: card.color }">
              <el-icon :size="36"><component :is="card.icon" /></el-icon>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="16">
        <el-card class="chart-card">
          <template #header>
            <span class="card-title">销售趋势</span>
            <el-radio-group v-model="salesPeriod" size="small" @change="loadSalesTrend">
              <el-radio-button value="7">近7天</el-radio-button>
              <el-radio-button value="30">近30天</el-radio-button>
              <el-radio-button value="90">近90天</el-radio-button>
            </el-radio-group>
          </template>
          <div ref="salesChartRef" class="chart"></div>
        </el-card>
      </el-col>

      <el-col :span="8">
        <el-card class="chart-card">
          <template #header>
            <span class="card-title">热销商品 TOP10</span>
          </template>
          <div ref="hotChartRef" class="chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span class="card-title">分类销售占比</span>
          </template>
          <div ref="categoryChartRef" class="chart"></div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card class="chart-card">
          <template #header>
            <span class="card-title">支付方式统计</span>
          </template>
          <div ref="paymentChartRef" class="chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" class="chart-row">
      <el-col :span="24">
        <el-card class="chart-card">
          <template #header>
            <span class="card-title">会员增长趋势</span>
            <el-radio-group v-model="memberPeriod" size="small" @change="loadMemberGrowth">
              <el-radio-button value="month">按月</el-radio-button>
              <el-radio-button value="week">按周</el-radio-button>
            </el-radio-group>
          </template>
          <div ref="memberChartRef" class="chart"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, onMounted, shallowRef } from 'vue'
import * as echarts from 'echarts'
import {
  Money, Goods, User, ShoppingCart, TrendCharts
} from '@element-plus/icons-vue'
import { statisticsApi } from '@/api'
import { formatMoney } from '@/utils'

const overview = ref({})
const salesPeriod = ref('7')
const memberPeriod = ref('month')

const salesChartRef = ref()
const hotChartRef = ref()
const categoryChartRef = ref()
const paymentChartRef = ref()
const memberChartRef = ref()

const salesChart = shallowRef()
const hotChart = shallowRef()
const categoryChart = shallowRef()
const paymentChart = shallowRef()
const memberChart = shallowRef()

const statCards = ref([
  { key: 'sales', label: '今日销售额', value: 0, prefix: '¥', icon: Money, color: '#409eff', trend: '+12.5%', trendType: 'up' },
  { key: 'orders', label: '今日订单数', value: 0, suffix: '单', icon: ShoppingCart, color: '#67c23a', trend: '+8.2%', trendType: 'up' },
  { key: 'members', label: '会员总数', value: 0, suffix: '人', icon: User, color: '#e6a23c', trend: '+15', trendType: 'up' },
  { key: 'products', label: '商品总数', value: 0, suffix: '种', icon: Goods, color: '#f56c6c', trend: '+5', trendType: 'up' }
])

const loadOverview = async () => {
  try {
    const res = await statisticsApi.getOverview()
    overview.value = res
    statCards.value[0].value = formatMoney(res.today_sales)
    statCards.value[1].value = res.today_orders
    statCards.value[2].value = res.total_members
    statCards.value[3].value = res.total_products
  } catch (e) {}
}

const loadSalesTrend = async () => {
  try {
    const res = await statisticsApi.getSalesTrend({ days: salesPeriod.value })
    const option = {
      tooltip: { trigger: 'axis' },
      legend: { data: ['销售额', '订单数'] },
      grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
      xAxis: { type: 'category', data: res.map(r => r.date) },
      yAxis: [
        { type: 'value', name: '销售额(元)' },
        { type: 'value', name: '订单数' }
      ],
      series: [{
        name: '销售额',
        type: 'line',
        smooth: true,
        areaStyle: {},
        data: res.map(r => r.amount),
        itemStyle: { color: '#409eff' }
      }, {
        name: '订单数',
        type: 'bar',
        yAxisIndex: 1,
        data: res.map(r => r.orders),
        itemStyle: { color: '#67c23a' }
      }]
    }
    salesChart.value?.setOption(option)
  } catch (e) {}
}

const loadHotProducts = async () => {
  try {
    const res = await statisticsApi.getHotProducts({ limit: 10 })
    const option = {
      tooltip: { trigger: 'axis' },
      grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
      xAxis: { type: 'value' },
      yAxis: { type: 'category', data: res.map(r => r.name).reverse() },
      series: [{
        type: 'bar',
        data: res.map(r => r.sales).reverse(),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#83bff6' },
            { offset: 1, color: '#409eff' }
          ])
        }
      }]
    }
    hotChart.value?.setOption(option)
  } catch (e) {}
}

const loadSalesByCategory = async () => {
  try {
    const res = await statisticsApi.getSalesByCategory()
    const option = {
      tooltip: { trigger: 'item', formatter: '{b}: ¥{c} ({d}%)' },
      legend: { orient: 'vertical', left: 'left' },
      series: [{
        type: 'pie',
        radius: ['40%', '70%'],
        avoidLabelOverlap: false,
        itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
        label: { show: false, position: 'center' },
        emphasis: { label: { show: true, fontSize: 20, fontWeight: 'bold' } },
        labelLine: { show: false },
        data: res.map(r => ({ name: r.name, value: r.amount }))
      }]
    }
    categoryChart.value?.setOption(option)
  } catch (e) {}
}

const loadPaymentMethods = async () => {
  try {
    const res = await statisticsApi.getPaymentMethods()
    const option = {
      tooltip: { trigger: 'item', formatter: '{b}: {c}单 ({d}%)' },
      legend: { bottom: 0 },
      series: [{
        type: 'pie',
        radius: '50%',
        data: res.map(r => ({ name: r.name, value: r.count })),
        emphasis: { itemStyle: { shadowBlur: 10, shadowOffsetX: 0, shadowColor: 'rgba(0, 0, 0, 0.5)' } }
      }]
    }
    paymentChart.value?.setOption(option)
  } catch (e) {}
}

const loadMemberGrowth = async () => {
  try {
    const res = await statisticsApi.getMemberGrowth({ period: memberPeriod.value })
    const option = {
      tooltip: { trigger: 'axis' },
      grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
      xAxis: { type: 'category', data: res.map(r => r.period) },
      yAxis: { type: 'value' },
      series: [{
        name: '新增会员',
        type: 'bar',
        data: res.map(r => r.count),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
            { offset: 0, color: '#f0c78a' },
            { offset: 1, color: '#e6a23c' }
          ])
        }
      }]
    }
    memberChart.value?.setOption(option)
  } catch (e) {}
}

const loadAll = async () => {
  await Promise.all([
    loadOverview(),
    loadSalesTrend(),
    loadHotProducts(),
    loadSalesByCategory(),
    loadPaymentMethods(),
    loadMemberGrowth()
  ])
}

onMounted(() => {
  if (salesChartRef.value) salesChart.value = echarts.init(salesChartRef.value)
  if (hotChartRef.value) hotChart.value = echarts.init(hotChartRef.value)
  if (categoryChartRef.value) categoryChart.value = echarts.init(categoryChartRef.value)
  if (paymentChartRef.value) paymentChart.value = echarts.init(paymentChartRef.value)
  if (memberChartRef.value) memberChart.value = echarts.init(memberChartRef.value)

  window.addEventListener('resize', () => {
    salesChart.value?.resize()
    hotChart.value?.resize()
    categoryChart.value?.resize()
    paymentChart.value?.resize()
    memberChart.value?.resize()
  })

  loadAll()
})
</script>

<style scoped lang="scss">
.statistics-container {
  .stat-card {
    margin-bottom: 20px;

    .stat-content {
      display: flex;
      justify-content: space-between;
      align-items: center;

      .stat-info {
        .stat-label {
          font-size: 14px;
          color: #909399;
          margin-bottom: 8px;
        }

        .stat-value {
          font-size: 28px;
          font-weight: 600;
          color: #303133;
          margin-bottom: 8px;
        }

        .stat-trend {
          font-size: 12px;
          display: flex;
          align-items: center;
          gap: 4px;

          &.up { color: #67c23a; }
          &.down { color: #f56c6c; }
        }
      }

      .stat-icon {
        width: 60px;
        height: 60px;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
      }
    }
  }

  .chart-row {
    .chart-card {
      .card-title {
        font-size: 16px;
        font-weight: 600;
      }

      :deep(.el-card__header) {
        display: flex;
        justify-content: space-between;
        align-items: center;
      }

      .chart {
        height: 320px;
      }
    }
  }
}
</style>
