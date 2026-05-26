# API 接口文档

## 接口规范

### 基础信息
- **Base URL**: `http://localhost:5000/api`
- **数据格式**: `application/json`
- **认证方式**: `Bearer Token` (JWT)

### 统一响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": {}
}
```

### 状态码说明

| 状态码 | 说明 |
|--------|------|
| 200 | 请求成功 |
| 400 | 参数错误 |
| 401 | 未认证 / Token 无效 |
| 403 | 无权限访问 |
| 404 | 资源不存在 |
| 500 | 服务器内部错误 |

### Token 认证

需要认证的接口需在请求头中携带：

```
Authorization: Bearer <your-token>
```

---

## 1. 认证模块

### 1.1 获取验证码

**GET** `/api/auth/captcha`

获取登录图形验证码。

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "captcha_key": "abc123xyz",
    "captcha_image": "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAGQAAAAo..."
  }
}
```

---

### 1.2 用户登录

**POST** `/api/auth/login`

用户登录获取 Token。

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| username | string | 是 | 用户名/手机号 |
| password | string | 是 | 密码 |
| captcha_code | string | 是 | 验证码 |
| captcha_key | string | 是 | 验证码 key |

**请求示例**:
```json
{
  "username": "admin",
  "password": "admin123",
  "captcha_code": "1234",
  "captcha_key": "abc123xyz"
}
```

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
    "user": {
      "id": 1,
      "username": "admin",
      "real_name": "超级管理员",
      "phone": "13800138000",
      "avatar": null,
      "roles": [
        {
          "id": 1,
          "name": "超级管理员",
          "code": "super_admin"
        }
      ],
      "permissions": ["*"]
    }
  }
}
```

---

### 1.3 用户登出

**POST** `/api/auth/logout`

**需要认证**: 是

**响应示例**:
```json
{
  "code": 200,
  "message": "登出成功",
  "data": null
}
```

---

### 1.4 获取当前用户信息

**GET** `/api/auth/userinfo`

**需要认证**: 是

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "username": "admin",
    "real_name": "超级管理员",
    "phone": "13800138000",
    "email": "admin@example.com",
    "avatar": null,
    "status": 1,
    "roles": [{"id": 1, "name": "超级管理员", "code": "super_admin"}],
    "permissions": ["*"],
    "created_at": "2024-01-01 00:00:00"
  }
}
```

---

### 1.5 刷新 Token

**POST** `/api/auth/refresh`

**需要认证**: 是

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
  }
}
```

---

## 2. 用户管理模块

### 2.1 获取用户列表

**GET** `/api/users`

**需要认证**: 是

**权限**: `user:view`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| page | int | 否 | 页码，默认 1 |
| per_page | int | 否 | 每页条数，默认 10 |
| keyword | string | 否 | 搜索关键词（用户名/手机号/姓名） |
| role_id | int | 否 | 角色 ID |
| status | int | 否 | 状态：1启用 0禁用 |

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1,
        "username": "admin",
        "real_name": "超级管理员",
        "phone": "13800138000",
        "email": "admin@example.com",
        "status": 1,
        "roles": [{"id": 1, "name": "超级管理员", "code": "super_admin"}],
        "created_at": "2024-01-01 00:00:00"
      }
    ],
    "total": 10,
    "page": 1,
    "per_page": 10,
    "pages": 1
  }
}
```

---

### 2.2 获取用户详情

**GET** `/api/users/:id`

**需要认证**: 是

**权限**: `user:view`

---

### 2.3 新增用户

**POST** `/api/users`

**需要认证**: 是

**权限**: `user:edit`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| username | string | 是 | 用户名 |
| real_name | string | 是 | 真实姓名 |
| password | string | 是 | 密码 |
| phone | string | 是 | 手机号 |
| email | string | 否 | 邮箱 |
| role_ids | array | 是 | 角色 ID 数组 |
| status | int | 否 | 状态，默认 1 |

---

### 2.4 编辑用户

**PUT** `/api/users/:id`

**需要认证**: 是

**权限**: `user:edit`

---

### 2.5 删除用户

**DELETE** `/api/users/:id`

**需要认证**: 是

**权限**: `user:edit`

---

### 2.6 获取角色列表

**GET** `/api/users/roles`

**需要认证**: 是

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {"id": 1, "name": "超级管理员", "code": "super_admin"},
    {"id": 2, "name": "店长", "code": "manager"},
    {"id": 3, "name": "收银员", "code": "cashier"},
    {"id": 4, "name": "仓库管理员", "code": "warehouse"}
  ]
}
```

---

## 3. 商品管理模块

### 3.1 获取商品列表（分页）

**GET** `/api/products`

**需要认证**: 是

**权限**: `product:view`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| page | int | 否 | 页码 |
| per_page | int | 否 | 每页条数 |
| keyword | string | 否 | 搜索关键词 |
| category_id | int | 否 | 分类 ID |
| status | int | 否 | 状态：1在售 0下架 |

---

### 3.2 获取所有商品（不分页）

**GET** `/api/products/all`

**需要认证**: 是

**权限**: `product:view`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | string | 否 | 搜索关键词 |
| status | int | 否 | 状态：1在售 0下架 |

---

### 3.3 获取商品详情

**GET** `/api/products/:id`

**需要认证**: 是

**权限**: `product:view`

---

### 3.4 新增商品

**POST** `/api/products`

**需要认证**: 是

**权限**: `product:edit`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| name | string | 是 | 商品名称 |
| category_id | int | 是 | 分类 ID |
| price | decimal | 是 | 商品价格 |
| vip_price | decimal | 否 | 会员价格 |
| stock | int | 是 | 库存数量 |
| warning_stock | int | 否 | 预警库存，默认 10 |
| image | string | 否 | 图片 URL |
| description | string | 否 | 商品描述 |
| status | int | 否 | 状态，默认 1 |

---

### 3.5 编辑商品

**PUT** `/api/products/:id`

**需要认证**: 是

**权限**: `product:edit`

---

### 3.6 删除商品

**DELETE** `/api/products/:id`

**需要认证**: 是

**权限**: `product:edit`

---

### 3.7 批量导入商品

**POST** `/api/products/import`

**需要认证**: 是

**权限**: `product:edit`

**Content-Type**: `multipart/form-data`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| file | file | 是 | Excel 文件（.xlsx/.xls） |

**Excel 模板字段**:
| 列名 | 类型 | 必填 | 说明 |
|------|------|------|------|
| 商品名称 | string | 是 | |
| 商品分类 | string | 是 | 分类名称 |
| 商品价格 | decimal | 是 | |
| 会员价格 | decimal | 否 | |
| 库存数量 | int | 是 | |
| 预警库存 | int | 否 | 默认 10 |
| 商品描述 | string | 否 | |
| 商品条码 | string | 否 | 自动生成 |

---

### 3.8 获取库存预警商品

**GET** `/api/products/low-stock`

**需要认证**: 是

**权限**: `product:view`

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "product_code": "P000001",
      "name": "可口可乐 330ml",
      "category_name": "饮料",
      "stock": 5,
      "warning_stock": 10,
      "price": 3.00
    }
  ]
}
```

---

## 4. 分类管理模块

### 4.1 获取分类树

**GET** `/api/categories/tree`

**需要认证**: 是

**权限**: `product:view`

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "name": "食品",
      "parent_id": null,
      "sort": 1,
      "status": 1,
      "children": [
        {
          "id": 3,
          "name": "休闲零食",
          "parent_id": 1,
          "sort": 1,
          "status": 1,
          "children": []
        }
      ]
    },
    {
      "id": 2,
      "name": "饮料",
      "parent_id": null,
      "sort": 2,
      "status": 1,
      "children": []
    }
  ]
}
```

---

### 4.2 新增分类

**POST** `/api/categories`

**需要认证**: 是

**权限**: `product:edit`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| name | string | 是 | 分类名称 |
| parent_id | int | 否 | 父分类 ID |
| sort | int | 否 | 排序，默认 0 |
| status | int | 否 | 状态，默认 1 |

---

### 4.3 编辑分类

**PUT** `/api/categories/:id`

**需要认证**: 是

**权限**: `product:edit`

---

### 4.4 删除分类

**DELETE** `/api/categories/:id`

**需要认证**: 是

**权限**: `product:edit`

> **注意**: 删除分类会同时删除所有子分类

---

## 5. 订单管理模块

### 5.1 获取订单列表

**GET** `/api/orders`

**需要认证**: 是

**权限**: `order:view`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| page | int | 否 | 页码 |
| per_page | int | 否 | 每页条数 |
| order_no | string | 否 | 订单编号 |
| member_phone | string | 否 | 会员手机号 |
| status | string | 否 | 订单状态 |
| start_date | string | 否 | 开始日期 |
| end_date | string | 否 | 结束日期 |

**订单状态**:
- `pending` - 待支付
- `paid` - 已支付
- `completed` - 已完成
- `refunded` - 已退款

---

### 5.2 获取订单详情

**GET** `/api/orders/:id`

**需要认证**: 是

**权限**: `order:view`

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1,
    "order_no": "SO20240101ABC1",
    "member_id": 1,
    "member_name": "张三",
    "member_phone": "13800138001",
    "total_amount": 100.00,
    "discount_amount": 10.00,
    "points_deducted": 0,
    "pay_amount": 90.00,
    "payment_method": "wechat",
    "status": "paid",
    "points_earned": 9,
    "cashier_id": 1,
    "cashier_name": "收银员A",
    "created_at": "2024-01-01 12:00:00",
    "items": [
      {
        "id": 1,
        "product_id": 1,
        "product_name": "可口可乐 330ml",
        "price": 3.00,
        "quantity": 2,
        "subtotal": 6.00
      }
    ]
  }
}
```

---

### 5.3 创建订单

**POST** `/api/orders`

**需要认证**: 是

**权限**: `order:edit`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| items | array | 是 | 商品列表 |
| member_id | int | 否 | 会员 ID |
| payment_method | string | 是 | 支付方式 |
| total_amount | decimal | 是 | 商品总额 |
| discount_amount | decimal | 否 | 优惠金额 |
| pay_amount | decimal | 是 | 实付金额 |

**支付方式**:
- `cash` - 现金
- `wechat` - 微信支付
- `alipay` - 支付宝
- `balance` - 余额支付

**items 结构**:
```json
[
  {
    "product_id": 1,
    "quantity": 2,
    "price": 3.00
  }
]
```

---

### 5.4 更新订单状态

**PUT** `/api/orders/:id/status`

**需要认证**: 是

**权限**: `order:edit`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| status | string | 是 | 新状态 |

---

### 5.5 订单退款

**POST** `/api/orders/:id/refund`

**需要认证**: 是

**权限**: `order:edit`

> **注意**: 退款会自动回滚库存、积分、余额

---

## 6. 会员管理模块

### 6.1 获取会员等级列表

**GET** `/api/members/levels`

**需要认证**: 是

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {"id": 1, "name": "普通会员", "discount": 1.00, "min_points": 0},
    {"id": 2, "name": "银卡会员", "discount": 0.95, "min_points": 1000},
    {"id": 3, "name": "金卡会员", "discount": 0.90, "min_points": 5000},
    {"id": 4, "name": "钻石会员", "discount": 0.85, "min_points": 20000}
  ]
}
```

---

### 6.2 获取会员列表

**GET** `/api/members`

**需要认证**: 是

**权限**: `member:manage`

---

### 6.3 获取会员详情

**GET** `/api/members/:id`

**需要认证**: 是

**权限**: `member:manage`

---

### 6.4 根据手机号查询会员

**GET** `/api/members/phone/:phone`

**需要认证**: 是

**权限**: `member:manage`

---

### 6.5 新增会员

**POST** `/api/members`

**需要认证**: 是

**权限**: `member:manage`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| name | string | 是 | 会员姓名 |
| phone | string | 是 | 手机号 |
| gender | int | 否 | 性别：0未知 1男 2女 |
| level_id | int | 否 | 等级 ID，默认 1 |
| email | string | 否 | 邮箱 |
| address | string | 否 | 地址 |

---

### 6.6 编辑会员

**PUT** `/api/members/:id`

**需要认证**: 是

**权限**: `member:manage`

---

### 6.7 删除会员

**DELETE** `/api/members/:id`

**需要认证**: 是

**权限**: `member:manage`

---

### 6.8 会员充值

**POST** `/api/members/:id/recharge`

**需要认证**: 是

**权限**: `member:manage`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| amount | decimal | 是 | 充值金额 |
| points | int | 否 | 赠送积分 |
| remark | string | 否 | 备注 |

---

### 6.9 获取会员交易记录

**GET** `/api/members/:id/transactions`

**需要认证**: 是

**权限**: `member:manage`

**交易类型**:
- `recharge` - 充值
- `consume` - 消费
- `adjust` - 调整

---

## 7. 库存管理模块

### 7.1 获取库存日志

**GET** `/api/inventory/logs`

**需要认证**: 是

**权限**: `inventory:manage`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| page | int | 否 | 页码 |
| per_page | int | 否 | 每页条数 |
| type | string | 否 | 操作类型 |
| keyword | string | 否 | 商品名称搜索 |

**操作类型**:
- `in` - 入库
- `out` - 出库
- `adjust` - 调整
- `order` - 订单出库

---

### 7.2 商品入库

**POST** `/api/inventory/in`

**需要认证**: 是

**权限**: `inventory:manage`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| product_id | int | 是 | 商品 ID |
| quantity | int | 是 | 入库数量 |
| remark | string | 否 | 备注 |

---

### 7.3 商品出库

**POST** `/api/inventory/out`

**需要认证**: 是

**权限**: `inventory:manage`

**请求参数**: 同上

---

### 7.4 库存调整

**POST** `/api/inventory/adjust`

**需要认证**: 是

**权限**: `inventory:manage`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| product_id | int | 是 | 商品 ID |
| quantity | int | 是 | 调整数量（正数增加，负数减少） |
| remark | string | 否 | 备注 |

---

### 7.5 获取库存统计

**GET** `/api/inventory/statistics`

**需要认证**: 是

**权限**: `inventory:manage`

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total_products": 100,
    "total_stock": 10000,
    "total_value": 50000.00,
    "low_stock": 15
  }
}
```

---

## 8. 数据统计模块

### 8.1 获取概览数据

**GET** `/api/statistics/overview`

**需要认证**: 是

**权限**: `statistics:view`

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "today_sales": 12580.50,
    "today_orders": 156,
    "total_members": 520,
    "total_products": 100
  }
}
```

---

### 8.2 销售趋势

**GET** `/api/statistics/sales-trend`

**需要认证**: 是

**权限**: `statistics:view`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| days | int | 否 | 天数，默认 7 |

**响应示例**:
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {"date": "01-01", "amount": 12580.50, "orders": 156},
    {"date": "01-02", "amount": 13200.00, "orders": 168}
  ]
}
```

---

### 8.3 热销商品排行

**GET** `/api/statistics/hot-products`

**需要认证**: 是

**权限**: `statistics:view`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| limit | int | 否 | 数量，默认 10 |
| days | int | 否 | 统计天数，默认 30 |

---

### 8.4 分类销售占比

**GET** `/api/statistics/sales-by-category`

**需要认证**: 是

**权限**: `statistics:view`

---

### 8.5 会员增长趋势

**GET** `/api/statistics/member-growth`

**需要认证**: 是

**权限**: `statistics:view`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| period | string | 否 | month/week，默认 month |
| months | int | 否 | 统计月数，默认 6 |

---

### 8.6 支付方式统计

**GET** `/api/statistics/payment-methods`

**需要认证**: 是

**权限**: `statistics:view`

---

## 9. 收银模块

### 9.1 扫码查询商品

**GET** `/api/cashier/product/:barcode`

**需要认证**: 是

**权限**: `cashier:operate`

**路径参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| barcode | string | 是 | 商品编号/条码 |

---

### 9.2 搜索商品

**GET** `/api/cashier/products/search`

**需要认证**: 是

**权限**: `cashier:operate`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| keyword | string | 是 | 搜索关键词 |

---

### 9.3 查询会员

**GET** `/api/cashier/member/:phone`

**需要认证**: 是

**权限**: `cashier:operate`

---

### 9.4 收银结算

**POST** `/api/cashier/pay`

**需要认证**: 是

**权限**: `cashier:operate`

**请求参数**: 同 [创建订单](#53-创建订单)

> **注意**: 此接口会自动扣减库存、记录日志、累计积分、扣款

---

### 9.5 获取今日订单

**GET** `/api/cashier/today-orders`

**需要认证**: 是

**权限**: `cashier:operate`

---

## 10. 文件上传模块

### 10.1 上传图片

**POST** `/api/upload/image`

**需要认证**: 是

**Content-Type**: `multipart/form-data`

**请求参数**:
| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| file | file | 是 | 图片文件（jpg/png，最大 2MB） |

**响应示例**:
```json
{
  "code": 200,
  "message": "上传成功",
  "data": {
    "url": "/uploads/20240101/abc123.jpg",
    "filename": "abc123.jpg",
    "size": 102400
  }
}
```

---

### 10.2 上传 Excel

**POST** `/api/upload/excel`

**需要认证**: 是

**Content-Type**: `multipart/form-data`

---

## 附录：权限说明

### 权限编码表

| 权限编码 | 说明 |
|----------|------|
| `*` | 所有权限（超级管理员） |
| `user:view` | 查看员工 |
| `user:edit` | 编辑员工 |
| `product:view` | 查看商品 |
| `product:edit` | 编辑商品 |
| `order:view` | 查看订单 |
| `order:edit` | 编辑订单 |
| `member:manage` | 会员管理 |
| `inventory:manage` | 库存管理 |
| `statistics:view` | 数据统计 |
| `cashier:operate` | 收银操作 |

### 角色权限分配

| 角色 | 权限 |
|------|------|
| 超级管理员 | `*` |
| 店长 | `user:view`, `product:*`, `order:*`, `member:manage`, `inventory:manage`, `statistics:view`, `cashier:operate` |
| 收银员 | `cashier:operate`, `order:view`, `product:view`, `member:manage` |
| 仓库管理员 | `inventory:manage`, `product:view`, `statistics:view` |

---

## 错误响应示例

```json
{
  "code": 400,
  "message": "参数错误",
  "data": {
    "errors": {
      "username": ["用户名不能为空"],
      "password": ["密码长度不能小于6位"]
    }
  }
}
```

```json
{
  "code": 401,
  "message": "Token 已过期，请重新登录",
  "data": null
}
```

```json
{
  "code": 403,
  "message": "权限不足",
  "data": null
}
```

```json
{
  "code": 404,
  "message": "资源不存在",
  "data": null
}
```
