# Python 超市商场管理系统

一个完整的前后端分离超市商场管理系统，采用 Python Flask + Vue3 + Element Plus 技术栈，支持管理员后台、收银员系统、会员管理三大核心模块。

---

## 📋 目录

- [项目简介](#项目简介)
- [技术栈](#技术栈)
- [功能特性](#功能特性)
- [项目结构](#项目结构)
- [数据库设计](#数据库设计)
- [快速开始](#快速开始)
  - [环境要求](#环境要求)
  - [本地部署](#本地部署)
  - [Docker 部署](#docker-部署)
- [API 文档](#api-文档)
- [测试账号](#测试账号)
- [项目演示](#项目演示)
- [毕业设计答辩思路](#毕业设计答辩思路)
- [后续优化方向](#后续优化方向)
- [常见问题](#常见问题)

---

## 🎯 项目简介

本项目是一个功能完整的超市商场管理系统，采用前后端分离架构，包含：

- **管理员后台**：商品管理、分类管理、订单管理、会员管理、库存管理、数据统计、员工管理
- **收银员系统**：商品扫码、购物车、会员查询、多种支付方式、小票打印
- **会员系统**：会员注册、积分累计、余额充值、会员折扣、消费记录

适合 Python 初学者和进阶学习者练习，也可作为毕业设计项目。

---

## 🛠️ 技术栈

### 后端
- **Python 3.12** - 编程语言
- **Flask 3.0** - Web 框架
- **Flask-SQLAlchemy 3.1.1** - ORM 框架
- **Flask-JWT-Extended 4.6.0** - JWT 认证
- **Flasgger** - Swagger API 文档
- **MySQL 8.0+** - 关系型数据库
- **Redis 7+** - 缓存（可选）
- **Gunicorn** - WSGI 服务器

### 前端
- **Vue 3.4** - 前端框架
- **Vite 5.0** - 构建工具
- **Element Plus 2.4** - UI 组件库
- **Pinia** - 状态管理
- **Vue Router 4** - 路由管理
- **Axios** - HTTP 客户端
- **ECharts 5.4** - 图表可视化
- **NProgress** - 进度条

### 其他
- **Docker** - 容器化部署
- **Nginx** - 反向代理

---

## ✨ 功能特性

### 1. 管理员后台
- ✅ JWT 登录认证 + 图形验证码
- ✅ RBAC 权限管理（超级管理员/店长/收银员/仓库管理员）
- ✅ 商品管理（CRUD、批量导入 Excel、图片上传、会员价）
- ✅ 分类管理（树形结构、排序）
- ✅ 库存管理（入库/出库/调整、库存预警、库存日志）
- ✅ 订单管理（创建/查询/状态更新/退款、打印小票）
- ✅ 会员管理（注册/充值/积分/折扣/交易记录）
- ✅ 员工管理（新增/删除/角色分配）
- ✅ 数据统计（销售额/热销商品/日/月/年报表/ECharts 图表）

### 2. 收银系统
- ✅ 商品扫码/搜索
- ✅ 购物车（增删改查）
- ✅ 会员查询（自动折扣）
- ✅ 多种支付方式（现金/微信/支付宝/余额）
- ✅ 小票打印

### 3. 数据统计
- ✅ 今日概览（销售额/订单数/会员数/商品数）
- ✅ 销售趋势图（7天/30天/90天）
- ✅ 热销商品排行 TOP10
- ✅ 分类销售占比（饼图）
- ✅ 支付方式统计（饼图）
- ✅ 会员增长趋势（柱状图）

---

## 📁 项目结构

```
supermarket-system/
├── backend/                    # 后端项目
│   ├── app/                    # 应用核心
│   │   ├── __init__.py         # 应用工厂
│   │   ├── config.py           # 配置文件
│   │   ├── models/             # 数据模型
│   │   │   ├── __init__.py
│   │   │   ├── user.py         # 用户/角色/权限
│   │   │   ├── product.py      # 商品/分类
│   │   │   ├── order.py        # 订单/订单详情
│   │   │   ├── member.py       # 会员/等级/交易
│   │   │   └── inventory.py    # 库存日志
│   │   ├── api/                # API 接口
│   │   │   ├── __init__.py
│   │   │   ├── auth.py         # 认证接口
│   │   │   ├── user.py         # 用户接口
│   │   │   ├── product.py      # 商品接口
│   │   │   ├── category.py     # 分类接口
│   │   │   ├── order.py        # 订单接口
│   │   │   ├── member.py       # 会员接口
│   │   │   ├── inventory.py    # 库存接口
│   │   │   ├── statistics.py   # 统计接口
│   │   │   ├── cashier.py      # 收银接口
│   │   │   └── upload.py       # 上传接口
│   │   └── utils/              # 工具函数
│   │       ├── response.py     # 统一响应
│   │       ├── decorators.py   # 装饰器
│   │       └── captcha.py      # 验证码
│   ├── app.py                  # 应用入口
│   ├── requirements.txt        # Python 依赖
│   └── .env                    # 环境变量
├── frontend/                   # 前端项目
│   ├── src/
│   │   ├── api/                # API 请求
│   │   ├── assets/             # 静态资源
│   │   ├── components/         # 公共组件
│   │   ├── router/             # 路由配置
│   │   ├── store/              # Pinia 状态
│   │   ├── utils/              # 工具函数
│   │   ├── views/              # 页面组件
│   │   ├── App.vue
│   │   └── main.js
│   ├── package.json
│   └── vite.config.js
├── sql/                        # 数据库脚本
│   ├── init.sql                # 建表脚本
│   └── data.sql                # 测试数据
├── docker/                     # Docker 配置
│   ├── Dockerfile.backend
│   ├── Dockerfile.frontend
│   └── nginx.conf
├── uploads/                    # 上传文件目录
├── docker-compose.yml          # Docker Compose
├── .env.example                # 环境变量示例
└── README.md                   # 项目说明
```

---

## 🗄️ 数据库设计

### ER 图

```
┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│    users    │       │    roles    │       │ permissions │
├─────────────┤       ├─────────────┤       ├─────────────┤
│ id (PK)     │◄───┐  │ id (PK)     │◄───┐  │ id (PK)     │
│ username    │    │  │ name        │    │  │ name        │
│ password    │    │  │ code        │    │  │ code        │
│ real_name   │    │  └─────────────┘    │  └─────────────┘
│ phone       │    │                     │
│ status      │    │                     │
└─────────────┘    │                     │
       │           │                     │
       ▼           │                     │
┌─────────────┐    │                     │
│  user_roles │    │                     │
├─────────────┤    │                     │
│ user_id (FK)├────┘                     │
│ role_id (FK)│                          │
└─────────────┘                          │
                                          │
                                          ▼
                                ┌─────────────┐
                                │role_permssn │
                                ├─────────────┤
                                │ role_id (FK)│
                                │ perm_id (FK)├────┐
                                └─────────────┘    │
                                                   │
┌─────────────┐       ┌─────────────┐             │
│ categories  │       │  products   │             │
├─────────────┤       ├─────────────┤             │
│ id (PK)     │◄──────│ id (PK)     │             │
│ name        │       │ product_code│             │
│ parent_id   │       │ category_id │             │
│ sort        │       │ name        │             │
│ status      │       │ price       │             │
└─────────────┘       │ vip_price   │             │
                      │ stock       │             │
                      │ status      │             │
                      └─────────────┘             │
                              │                   │
                              ▼                   │
                      ┌─────────────┐             │
                      │    orders   │             │
                      ├─────────────┤             │
                      │ id (PK)     │             │
                      │ order_no    │             │
                      │ member_id   ├──────┐      │
                      │ total_amount│      │      │
                      │ status      │      │      │
                      │ pay_method  │      │      │
                      └─────────────┘      │      │
                              │             │      │
                              ▼             │      │
                      ┌─────────────┐       │      │
                      │ order_items │       │      │
                      ├─────────────┤       │      │
                      │ id (PK)     │       │      │
                      │ order_id    ├───────┘      │
                      │ product_id  ├──────────────┘
                      │ quantity    │
                      │ price       │
                      └─────────────┘

┌─────────────┐       ┌─────────────┐       ┌─────────────┐
│   members   │       │member_levels│       │member_trans │
├─────────────┤       ├─────────────┤       ├─────────────┤
│ id (PK)     │◄──────│ id (PK)     │       │ id (PK)     │
│ member_no   │       │ name        │       │ member_id   ├──────┐
│ name        │       │ discount    │       │ type        │      │
│ phone       │       │ min_points  │       │ amount      │      │
│ level_id    │       └─────────────┘       │ points      │      │
│ points      │                             │ created_at  │      │
│ balance     │                             └─────────────┘      │
└─────────────┘                                                    │
        ▲                                                          │
        │                                                          │
        └──────────────────────────────────────────────────────────┘

┌─────────────┐
│inventory_log│
├─────────────┤
│ id (PK)     │
│ product_id  ├──────────┐
│ type        │          │
│ quantity    │          │
│ created_at  │          │
└─────────────┘          │
        ▲                │
        │                │
        └────────────────┘
```

### 核心表说明

| 表名 | 说明 | 核心字段 |
|------|------|----------|
| users | 员工表 | username, password, real_name, phone, status |
| roles | 角色表 | name, code, description |
| permissions | 权限表 | name, code, description |
| user_roles | 用户角色中间表 | user_id, role_id |
| role_permissions | 角色权限中间表 | role_id, permission_id |
| categories | 商品分类表 | name, parent_id, sort, status |
| products | 商品表 | product_code, name, category_id, price, vip_price, stock, warning_stock, status |
| orders | 订单表 | order_no, member_id, total_amount, discount_amount, pay_amount, status, payment_method |
| order_items | 订单明细表 | order_id, product_id, quantity, price, subtotal |
| member_levels | 会员等级表 | name, discount, min_points |
| members | 会员表 | member_no, name, phone, level_id, points, balance |
| member_transactions | 会员交易表 | member_id, type, amount, points, remark |
| inventory_logs | 库存日志表 | product_id, type, quantity, stock_before, stock_after, remark |

### 索引优化
- `users(username)` - 唯一索引，用于登录查询
- `users(phone)` - 索引，用于手机号查询
- `products(product_code)` - 唯一索引，用于扫码查询
- `products(name)` - 索引，用于商品搜索
- `orders(order_no)` - 唯一索引，用于订单查询
- `orders(member_id)` - 索引，会员订单查询
- `orders(created_at)` - 索引，时间范围查询
- `members(phone)` - 唯一索引，会员查询
- `inventory_logs(product_id)` - 索引，商品库存历史
- `inventory_logs(created_at)` - 索引，时间范围查询

---

## 🚀 快速开始

### 环境要求

- **Python** >= 3.12
- **Node.js** >= 18.0
- **MySQL** >= 8.0
- **Redis** >= 7.0（可选）

### 本地部署

#### 1. 克隆项目

```bash
git clone <your-repo-url>
cd 商场
```

#### 2. 数据库准备

创建 MySQL 数据库：

```sql
CREATE DATABASE supermarket CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

导入数据库脚本：

```bash
# Windows 下使用 MySQL 命令行
mysql -u root -p supermarket < sql/init.sql
mysql -u root -p supermarket < sql/data.sql
```

或使用 Navicat、DBeaver 等工具直接执行 SQL 文件。

#### 3. 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac

# 安装依赖
pip install -r requirements.txt

# 复制并配置环境变量
copy .env.example .env
# 编辑 .env 文件，修改数据库连接信息

# 方式一：完整初始化（推荐，包含所有测试数据）
python init_all.py

# 方式二：基础初始化（仅基础数据，无测试商品/订单）
python init_db.py

# 方式三：通过 SQL 文件导入
# 先执行 sql/init.sql 创建表结构
# 再执行 sql/data.sql 插入测试数据

# 启动后端服务
python app.py
```

后端服务将运行在 `http://localhost:5000`

API 文档地址：`http://localhost:5000/apidocs`

#### 4. 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端服务将运行在 `http://localhost:5173`

### Docker 部署

#### 一键启动

```bash
# 复制环境变量
copy .env.example .env

# 启动所有服务
docker-compose up -d --build
```

#### 查看服务状态

```bash
docker-compose ps
```

#### 停止服务

```bash
docker-compose down
```

#### 查看日志

```bash
docker-compose logs -f backend
docker-compose logs -f frontend
```

部署成功后：
- 前端：`http://localhost`
- 后端：`http://localhost:5000`
- API 文档：`http://localhost/apidocs`

---

## 📖 API 文档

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
| 200 | 成功 |
| 400 | 参数错误 |
| 401 | 未认证 |
| 403 | 无权限 |
| 404 | 资源不存在 |
| 500 | 服务器错误 |

### 核心接口列表

#### 认证模块
| 方法 | 接口 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/auth/captcha` | 获取验证码 | - |
| POST | `/api/auth/login` | 登录 | - |
| POST | `/api/auth/logout` | 登出 | 已登录 |
| GET | `/api/auth/userinfo` | 获取用户信息 | 已登录 |

#### 商品模块
| 方法 | 接口 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/products` | 商品列表（分页） | product:view |
| GET | `/api/products/all` | 所有商品 | product:view |
| GET | `/api/products/:id` | 商品详情 | product:view |
| POST | `/api/products` | 新增商品 | product:edit |
| PUT | `/api/products/:id` | 编辑商品 | product:edit |
| DELETE | `/api/products/:id` | 删除商品 | product:edit |
| POST | `/api/products/import` | 批量导入 | product:edit |
| GET | `/api/products/low-stock` | 库存预警 | product:view |

#### 分类模块
| 方法 | 接口 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/categories/tree` | 分类树 | product:view |
| POST | `/api/categories` | 新增分类 | product:edit |
| PUT | `/api/categories/:id` | 编辑分类 | product:edit |
| DELETE | `/api/categories/:id` | 删除分类 | product:edit |

#### 订单模块
| 方法 | 接口 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/orders` | 订单列表（分页） | order:view |
| GET | `/api/orders/:id` | 订单详情 | order:view |
| POST | `/api/orders` | 创建订单 | order:edit |
| PUT | `/api/orders/:id/status` | 更新状态 | order:edit |
| POST | `/api/orders/:id/refund` | 订单退款 | order:edit |

#### 收银模块
| 方法 | 接口 | 说明 | 权限 |
|------|------|------|------|
| GET | `/api/cashier/product/:barcode` | 扫码查商品 | cashier:operate |
| GET | `/api/cashier/products/search` | 搜索商品 | cashier:operate |
| GET | `/api/cashier/member/:phone` | 查询会员 | cashier:operate |
| POST | `/api/cashier/pay` | 收银结算 | cashier:operate |
| GET | `/api/cashier/today-orders` | 今日订单 | cashier:operate |

完整 API 文档请访问 Swagger UI：`http://localhost:5000/apidocs`

---

## 👤 测试账号

| 用户名 | 密码 | 角色 | 权限 |
|--------|------|------|------|
| admin | admin123 | 超级管理员 | 所有权限 |
| cashier | 123456 | 收银员 | 收银、查看订单 |
| manager | 123456 | 店长 | 除权限分配外的所有权限 |
| warehouse | 123456 | 仓库管理员 | 库存管理、商品查看 |

---

## 🎬 项目演示

### 页面展示

1. **登录页**
   - 渐变紫色背景，毛玻璃登录框
   - 用户名/密码/验证码输入
   - 记住密码功能

2. **首页 Dashboard**
   - 4个统计卡片（今日销售额/订单数/会员数/商品数）
   - 销售趋势折线图（7天/30天/90天切换）
   - 热销商品横向柱状图 TOP5
   - 分类销售环形饼图
   - 支付方式饼图
   - 会员增长柱状图

3. **商品管理**
   - 关键词/分类/状态多条件搜索
   - 商品列表（图片预览、价格显示、库存预警标红）
   - 新增/编辑弹窗（含图片上传、会员价设置）
   - Excel 批量导入功能

4. **收银台**
   - 左侧商品列表（点击添加购物车）
   - 扫码/搜索快速添加商品
   - 右侧会员查询、购物车、金额计算
   - 4种支付方式选择（现金/微信/支付宝/余额）
   - 支付成功弹窗，支持打印小票和新订单

5. **库存管理**
   - 统计概览卡片
   - 库存日志列表（入库/出库/调整/订单出库）
   - 库存预警列表（低于预警值的商品）
   - 入库/出库/调整操作弹窗

---

## 🎓 毕业设计答辩思路

### 1. 项目背景与意义
- 零售业信息化趋势
- 传统超市管理痛点：人工记账易出错、库存混乱、会员管理难
- 本系统解决的问题：数字化管理、提高效率、数据驱动决策

### 2. 技术选型理由
- **Flask**：轻量灵活，适合中小型项目，学习曲线平缓
- **Vue3 + Element Plus**：主流前端技术栈，组件丰富，开发效率高
- **MySQL**：关系型数据库，适合事务性业务场景
- **JWT**：无状态认证，便于前后端分离和分布式部署
- **Docker**：解决环境一致性问题，部署便捷

### 3. 核心亮点功能
- **RBAC 权限模型**：灵活的角色权限管理，支持多角色多权限
- **完整订单流程**：从下单到退款的完整逆向流程，事务保证数据一致性
- **会员体系**：4级会员等级，自动升级，会员价+折扣双重优惠
- **库存预警**：实时监控库存，低于阈值自动预警
- **收银系统**：支持扫码枪、多种支付方式，适合真实收银场景

### 4. 系统架构设计
- 前后端分离架构说明
- 数据库 ER 图讲解（重点讲表关系和约束）
- API 设计规范（RESTful、统一响应、状态码）

### 5. 遇到的问题与解决方案
- **问题1**：并发下单导致库存超卖
  - **解决**：数据库行锁 + 事务 + 库存校验
- **问题2**：订单退款数据一致性
  - **解决**：使用数据库事务，回滚库存、积分、余额
- **问题3**：大数据量查询慢
  - **解决**：合理设计索引，分页查询

### 6. 扩展方向（答辩加分项）
- 接入 AI 智能推荐商品（基于用户购买历史）
- 增加 OCR 扫码识别（使用 PaddleOCR）
- WebSocket 实时通知（新订单、库存预警）
- Redis 缓存热门数据
- 移动端小程序

### 7. 个人收获
- 掌握了完整的前后端分离开发流程
- 理解了数据库设计的重要性
- 学会了如何设计和实现 RESTful API
- 提升了问题排查和调试能力

---

## 🔮 后续优化方向

### 功能扩展
- [ ] 用户端小程序/H5
- [ ] 购物车本地持久化
- [ ] 小票打印对接真实热敏打印机
- [ ] 扫码枪硬件对接
- [ ] AI 智能推荐商品
- [ ] OCR 商品识别
- [ ] WebSocket 实时通知

### 性能优化
- [ ] Redis 缓存热门商品、分类数据
- [ ] 数据库读写分离
- [ ] 接口限流防刷
- [ ] 图片 CDN 加速
- [ ] 前端懒加载和代码分割

### 运维部署
- [ ] Jenkins CI/CD 自动化部署
- [ ] ELK 日志收集
- [ ] Prometheus + Grafana 监控
- [ ] 定时任务（每日统计报表、会员生日祝福）
- [ ] 数据备份策略

### 安全加固
- [ ] 接口签名校验
- [ ] SQL 注入防护
- [ ] XSS 攻击防护
- [ ] 操作日志审计
- [ ] 敏感数据脱敏

---

## ❓ 常见问题

### Q1: 后端启动报错 `ModuleNotFoundError: No module named 'flask'`
A: 确保已激活虚拟环境并安装了依赖：
```bash
cd backend
venv\Scripts\activate
pip install -r requirements.txt
```

### Q2: 数据库连接失败
A: 检查 `.env` 文件中的数据库配置，确保 MySQL 服务已启动，数据库和用户已创建。

### Q3: 验证码不显示
A: 确保安装了 Pillow 库：`pip install Pillow`

### Q4: 前端请求后端跨域
A: 后端已配置 CORS，开发环境使用 Vite 代理（`vite.config.js` 中已配置）。

### Q5: Docker 启动后无法访问
A: 检查端口是否被占用，使用 `docker-compose ps` 查看服务状态，`docker-compose logs` 查看错误日志。

---

## 📄 开源协议

MIT License

---

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

---

## 📞 联系方式

如有问题，请通过以下方式联系：
- 提交 Issue
- 发送邮件

---

**如果这个项目对你有帮助，别忘了给个 Star ⭐ 哦！**
