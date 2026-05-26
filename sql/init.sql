-- =====================================================
-- 超市商场管理系统 数据库设计
-- 数据库: MySQL 8.0+
-- 字符集: utf8mb4
-- =====================================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS supermarket DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE supermarket;

-- =====================================================
-- ER图说明:
--
-- ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
-- │   users     │       │    roles    │       │ permissions │
-- │  (员工表)   │       │  (角色表)   │       │  (权限表)   │
-- └──────┬──────┘       └──────┬──────┘       └──────┬──────┘
--        │                    │                    │
--        └─────────┬──────────┘                    │
--                  │                               │
--          ┌───────┴───────┐              ┌──────┴──────┐
--          │  user_roles   │              │ role_perms  │
--          │ (用户角色关联)│              │(角色权限关联)│
--          └───────────────┘              └─────────────┘
--
-- ┌─────────────┐       ┌─────────────┐       ┌─────────────┐
-- │ categories  │┐      │  products   │       │   members   │
-- │  (分类表)   ││      │  (商品表)   │       │  (会员表)   │
-- └──────┬──────┘│      └──────┬──────┘       └──────┬──────┘
--        │      ││             │                    │
--        └──────┘│             │                    │
--                │             ├────────────────────┘
--                │             │
--                │       ┌─────┴──────┐
--                │       │order_items │
--                │       │(订单明细表) │
--                │       └─────┬──────┘
--                │             │
--                │       ┌─────┴──────┐
--                └──────►│   orders    │
--                        │  (订单表)   │
--                        └─────┬──────┘
--                              │
--                              └────────────────────┐
--                                                   │
-- ┌─────────────┐       ┌─────────────┐       ┌──────┴──────┐
-- │  member_    │       │  member_    │       │ inventory_  │
-- │   levels    │       │transactions │       │    logs     │
-- │ (会员等级)  │       │(会员交易表) │       │ (库存日志)  │
-- └─────────────┘       └─────────────┘       └─────────────┘
--
-- 关系说明:
-- 1. users - user_roles - roles: 多对多 (用户-角色)
-- 2. roles - role_perms - permissions: 多对多 (角色-权限)
-- 3. categories 自关联: 分类树结构 (一对多)
-- 4. categories -> products: 一对多 (一个分类多个商品)
-- 5. members -> member_levels: 多对一 (多个会员一个等级)
-- 6. users -> orders: 一对多 (一个员工处理多个订单)
-- 7. members -> orders: 一对多 (一个会员多个订单)
-- 8. orders -> order_items: 一对多 (一个订单多个明细)
-- 9. products -> order_items: 一对多 (一个商品在多个订单明细中)
-- 10. products -> inventory_logs: 一对多 (一个商品多条库存日志)
-- 11. users -> inventory_logs: 一对多 (一个操作人多条日志)
-- =====================================================

SET FOREIGN_KEY_CHECKS = 0;

-- =====================================================
-- 1. 权限表
-- =====================================================
DROP TABLE IF EXISTS `permissions`;
CREATE TABLE `permissions` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '权限ID',
  `name` VARCHAR(50) NOT NULL COMMENT '权限名称',
  `code` VARCHAR(100) NOT NULL COMMENT '权限标识',
  `description` VARCHAR(255) DEFAULT NULL COMMENT '权限描述',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_permission_code` (`code`),
  KEY `idx_permission_name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='权限表';

-- =====================================================
-- 2. 角色表
-- =====================================================
DROP TABLE IF EXISTS `roles`;
CREATE TABLE `roles` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '角色ID',
  `name` VARCHAR(50) NOT NULL COMMENT '角色名称',
  `code` VARCHAR(100) NOT NULL COMMENT '角色标识',
  `description` VARCHAR(255) DEFAULT NULL COMMENT '角色描述',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_role_code` (`code`),
  UNIQUE KEY `uk_role_name` (`name`),
  KEY `idx_role_code` (`code`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='角色表';

-- =====================================================
-- 3. 角色权限关联表
-- =====================================================
DROP TABLE IF EXISTS `role_permissions`;
CREATE TABLE `role_permissions` (
  `role_id` INT NOT NULL COMMENT '角色ID',
  `permission_id` INT NOT NULL COMMENT '权限ID',
  PRIMARY KEY (`role_id`, `permission_id`),
  KEY `fk_role_perm_permission` (`permission_id`),
  CONSTRAINT `fk_role_perm_role` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_role_perm_permission` FOREIGN KEY (`permission_id`) REFERENCES `permissions` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='角色权限关联表';

-- =====================================================
-- 4. 用户表 (员工表)
-- =====================================================
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '用户ID',
  `username` VARCHAR(50) NOT NULL COMMENT '用户名',
  `email` VARCHAR(100) DEFAULT NULL COMMENT '邮箱',
  `phone` VARCHAR(20) DEFAULT NULL COMMENT '手机号',
  `password_hash` VARCHAR(255) NOT NULL COMMENT '密码哈希',
  `real_name` VARCHAR(50) DEFAULT NULL COMMENT '真实姓名',
  `avatar` VARCHAR(255) DEFAULT NULL COMMENT '头像URL',
  `status` TINYINT DEFAULT 1 COMMENT '状态: 1-启用, 0-禁用',
  `last_login_at` DATETIME DEFAULT NULL COMMENT '最后登录时间',
  `last_login_ip` VARCHAR(50) DEFAULT NULL COMMENT '最后登录IP',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_username` (`username`),
  UNIQUE KEY `uk_email` (`email`),
  UNIQUE KEY `uk_phone` (`phone`),
  KEY `idx_user_status` (`status`),
  KEY `idx_created_at` (`created_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- =====================================================
-- 5. 用户角色关联表
-- =====================================================
DROP TABLE IF EXISTS `user_roles`;
CREATE TABLE `user_roles` (
  `user_id` INT NOT NULL COMMENT '用户ID',
  `role_id` INT NOT NULL COMMENT '角色ID',
  PRIMARY KEY (`user_id`, `role_id`),
  KEY `fk_user_role_role` (`role_id`),
  CONSTRAINT `fk_user_role_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_user_role_role` FOREIGN KEY (`role_id`) REFERENCES `roles` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户角色关联表';

-- =====================================================
-- 6. 商品分类表
-- =====================================================
DROP TABLE IF EXISTS `categories`;
CREATE TABLE `categories` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '分类ID',
  `name` VARCHAR(100) NOT NULL COMMENT '分类名称',
  `code` VARCHAR(50) NOT NULL COMMENT '分类编码',
  `parent_id` INT DEFAULT NULL COMMENT '父分类ID',
  `level` INT DEFAULT 1 COMMENT '层级',
  `sort` INT DEFAULT 0 COMMENT '排序',
  `icon` VARCHAR(255) DEFAULT NULL COMMENT '分类图标',
  `description` VARCHAR(255) DEFAULT NULL COMMENT '分类描述',
  `status` TINYINT DEFAULT 1 COMMENT '状态: 1-启用, 0-禁用',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_category_code` (`code`),
  KEY `idx_category_parent` (`parent_id`),
  KEY `idx_category_level` (`level`),
  KEY `idx_category_status` (`status`),
  CONSTRAINT `fk_category_parent` FOREIGN KEY (`parent_id`) REFERENCES `categories` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='商品分类表';

-- =====================================================
-- 7. 商品表
-- =====================================================
DROP TABLE IF EXISTS `products`;
CREATE TABLE `products` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '商品ID',
  `product_code` VARCHAR(50) NOT NULL COMMENT '商品编号',
  `barcode` VARCHAR(50) DEFAULT NULL COMMENT '条形码',
  `name` VARCHAR(200) NOT NULL COMMENT '商品名称',
  `category_id` INT DEFAULT NULL COMMENT '分类ID',
  `image` VARCHAR(255) DEFAULT NULL COMMENT '商品图片',
  `images` TEXT DEFAULT NULL COMMENT '商品图片列表(JSON)',
  `price` DECIMAL(10,2) NOT NULL COMMENT '商品价格',
  `member_price` DECIMAL(10,2) DEFAULT NULL COMMENT '会员价',
  `cost_price` DECIMAL(10,2) DEFAULT NULL COMMENT '成本价',
  `stock` INT DEFAULT 0 COMMENT '库存数量',
  `warning_stock` INT DEFAULT 10 COMMENT '预警库存',
  `unit` VARCHAR(20) DEFAULT '件' COMMENT '单位',
  `spec` VARCHAR(100) DEFAULT NULL COMMENT '规格',
  `description` TEXT DEFAULT NULL COMMENT '商品描述',
  `status` TINYINT DEFAULT 1 COMMENT '状态: 1-上架, 0-下架',
  `is_hot` TINYINT DEFAULT 0 COMMENT '是否热销: 1-是, 0-否',
  `is_new` TINYINT DEFAULT 0 COMMENT '是否新品: 1-是, 0-否',
  `sort` INT DEFAULT 0 COMMENT '排序',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_product_code` (`product_code`),
  UNIQUE KEY `uk_barcode` (`barcode`),
  KEY `idx_product_name` (`name`),
  KEY `idx_product_category` (`category_id`),
  KEY `idx_product_status` (`status`),
  KEY `idx_product_created` (`created_at`),
  CONSTRAINT `fk_product_category` FOREIGN KEY (`category_id`) REFERENCES `categories` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='商品表';

-- =====================================================
-- 8. 会员等级表
-- =====================================================
DROP TABLE IF EXISTS `member_levels`;
CREATE TABLE `member_levels` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '等级ID',
  `name` VARCHAR(50) NOT NULL COMMENT '等级名称',
  `code` VARCHAR(50) NOT NULL COMMENT '等级编码',
  `min_points` INT DEFAULT 0 COMMENT '最低积分',
  `discount` DECIMAL(5,2) DEFAULT 100 COMMENT '折扣率(%)',
  `description` VARCHAR(255) DEFAULT NULL COMMENT '等级描述',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_level_code` (`code`),
  UNIQUE KEY `uk_level_name` (`name`),
  KEY `idx_level_points` (`min_points`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='会员等级表';

-- =====================================================
-- 9. 会员表
-- =====================================================
DROP TABLE IF EXISTS `members`;
CREATE TABLE `members` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '会员ID',
  `member_no` VARCHAR(50) NOT NULL COMMENT '会员编号',
  `name` VARCHAR(50) NOT NULL COMMENT '会员姓名',
  `phone` VARCHAR(20) NOT NULL COMMENT '手机号',
  `password_hash` VARCHAR(255) DEFAULT NULL COMMENT '密码哈希',
  `gender` TINYINT DEFAULT 0 COMMENT '性别: 0-未知, 1-男, 2-女',
  `birthday` DATE DEFAULT NULL COMMENT '生日',
  `email` VARCHAR(100) DEFAULT NULL COMMENT '邮箱',
  `avatar` VARCHAR(255) DEFAULT NULL COMMENT '头像',
  `points` INT DEFAULT 0 COMMENT '积分',
  `balance` DECIMAL(10,2) DEFAULT 0 COMMENT '余额',
  `level_id` INT DEFAULT 1 COMMENT '等级ID',
  `status` TINYINT DEFAULT 1 COMMENT '状态: 1-正常, 0-禁用',
  `remark` VARCHAR(255) DEFAULT NULL COMMENT '备注',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_member_no` (`member_no`),
  UNIQUE KEY `uk_member_phone` (`phone`),
  KEY `idx_member_level` (`level_id`),
  KEY `idx_member_status` (`status`),
  KEY `idx_member_created` (`created_at`),
  CONSTRAINT `fk_member_level` FOREIGN KEY (`level_id`) REFERENCES `member_levels` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='会员表';

-- =====================================================
-- 10. 订单表
-- =====================================================
DROP TABLE IF EXISTS `orders`;
CREATE TABLE `orders` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '订单ID',
  `order_no` VARCHAR(50) NOT NULL COMMENT '订单编号',
  `user_id` INT DEFAULT NULL COMMENT '操作员工ID',
  `member_id` INT DEFAULT NULL COMMENT '会员ID',
  `total_amount` DECIMAL(10,2) NOT NULL COMMENT '订单总金额',
  `discount_amount` DECIMAL(10,2) DEFAULT 0 COMMENT '优惠金额',
  `actual_amount` DECIMAL(10,2) NOT NULL COMMENT '实付金额',
  `points_used` INT DEFAULT 0 COMMENT '使用积分',
  `points_earned` INT DEFAULT 0 COMMENT '获得积分',
  `status` VARCHAR(20) DEFAULT 'pending' COMMENT '订单状态: pending-待支付, paid-已支付, completed-已完成, refunded-已退款',
  `payment_method` VARCHAR(20) DEFAULT NULL COMMENT '支付方式',
  `payment_time` DATETIME DEFAULT NULL COMMENT '支付时间',
  `remark` VARCHAR(255) DEFAULT NULL COMMENT '备注',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  `updated_at` DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_order_no` (`order_no`),
  KEY `idx_order_user` (`user_id`),
  KEY `idx_order_member` (`member_id`),
  KEY `idx_order_status` (`status`),
  KEY `idx_order_created` (`created_at`),
  CONSTRAINT `fk_order_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`),
  CONSTRAINT `fk_order_member` FOREIGN KEY (`member_id`) REFERENCES `members` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='订单表';

-- =====================================================
-- 11. 订单详情表
-- =====================================================
DROP TABLE IF EXISTS `order_items`;
CREATE TABLE `order_items` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '明细ID',
  `order_id` INT NOT NULL COMMENT '订单ID',
  `product_id` INT NOT NULL COMMENT '商品ID',
  `product_name` VARCHAR(200) NOT NULL COMMENT '商品名称',
  `product_code` VARCHAR(50) DEFAULT NULL COMMENT '商品编码',
  `product_image` VARCHAR(255) DEFAULT NULL COMMENT '商品图片',
  `price` DECIMAL(10,2) NOT NULL COMMENT '单价',
  `quantity` INT NOT NULL COMMENT '数量',
  `subtotal` DECIMAL(10,2) NOT NULL COMMENT '小计',
  `discount` DECIMAL(10,2) DEFAULT 0 COMMENT '折扣金额',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_order_item_order` (`order_id`),
  KEY `idx_order_item_product` (`product_id`),
  CONSTRAINT `fk_order_item_order` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_order_item_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='订单详情表';

-- =====================================================
-- 12. 会员交易记录表
-- =====================================================
DROP TABLE IF EXISTS `member_transactions`;
CREATE TABLE `member_transactions` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '记录ID',
  `member_id` INT NOT NULL COMMENT '会员ID',
  `order_id` INT DEFAULT NULL COMMENT '关联订单ID',
  `type` VARCHAR(20) NOT NULL COMMENT '类型: recharge-充值, consume-消费, points-积分, refund-退款',
  `amount` DECIMAL(10,2) DEFAULT 0 COMMENT '金额',
  `points` INT DEFAULT 0 COMMENT '积分变动',
  `balance_before` DECIMAL(10,2) DEFAULT 0 COMMENT '变动前余额',
  `balance_after` DECIMAL(10,2) DEFAULT 0 COMMENT '变动后余额',
  `description` VARCHAR(255) DEFAULT NULL COMMENT '描述',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_trans_member` (`member_id`),
  KEY `idx_trans_order` (`order_id`),
  KEY `idx_trans_type` (`type`),
  KEY `idx_trans_created` (`created_at`),
  CONSTRAINT `fk_trans_member` FOREIGN KEY (`member_id`) REFERENCES `members` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_trans_order` FOREIGN KEY (`order_id`) REFERENCES `orders` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='会员交易记录表';

-- =====================================================
-- 13. 库存日志表
-- =====================================================
DROP TABLE IF EXISTS `inventory_logs`;
CREATE TABLE `inventory_logs` (
  `id` INT NOT NULL AUTO_INCREMENT COMMENT '日志ID',
  `product_id` INT NOT NULL COMMENT '商品ID',
  `operator_id` INT DEFAULT NULL COMMENT '操作人ID',
  `type` VARCHAR(20) NOT NULL COMMENT '类型: in-入库, out-出库, adjust-调整, order-订单出库',
  `quantity` INT NOT NULL COMMENT '数量(正数增加,负数减少)',
  `stock_before` INT NOT NULL COMMENT '变动前库存',
  `stock_after` INT NOT NULL COMMENT '变动后库存',
  `unit_price` DECIMAL(10,2) DEFAULT NULL COMMENT '单价',
  `total_amount` DECIMAL(10,2) DEFAULT NULL COMMENT '总金额',
  `reference_no` VARCHAR(50) DEFAULT NULL COMMENT '关联单号',
  `remark` VARCHAR(255) DEFAULT NULL COMMENT '备注',
  `created_at` DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
  PRIMARY KEY (`id`),
  KEY `idx_log_product` (`product_id`),
  KEY `idx_log_operator` (`operator_id`),
  KEY `idx_log_type` (`type`),
  KEY `idx_log_created` (`created_at`),
  CONSTRAINT `fk_log_product` FOREIGN KEY (`product_id`) REFERENCES `products` (`id`) ON DELETE CASCADE,
  CONSTRAINT `fk_log_operator` FOREIGN KEY (`operator_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存日志表';

SET FOREIGN_KEY_CHECKS = 1;

-- =====================================================
-- 字段类型说明:
-- 1. 主键ID: INT AUTO_INCREMENT
-- 2. 金额字段: DECIMAL(10,2) - 精确计算,避免浮点数误差
-- 3. 状态字段: TINYINT - 节省空间
-- 4. 时间字段: DATETIME - 完整日期时间
-- 5. 字符串字段: VARCHAR - 变长字符串
-- 6. 大文本: TEXT - 商品描述等长文本
--
-- 索引优化:
-- 1. 主键索引: 自动创建
-- 2. 唯一索引: 保证业务唯一(用户名、手机号、订单号等)
-- 3. 普通索引: 频繁查询的字段(status、created_at、外键等)
-- 4. 前缀索引: 长字符串字段可考虑(本设计已使用合理长度)
--
-- 外键约束:
-- 1. 级联删除: 删除主表数据时自动删除关联表数据(如订单->订单明细)
-- 2. 置空: 删除主表数据时关联字段置空(如删除分类后商品分类ID置空)
-- 3. 无操作: 存在关联数据时不允许删除主表数据
-- =====================================================
