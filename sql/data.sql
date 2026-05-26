-- =====================================================
-- 超市商场管理系统 测试数据
-- 执行前请先执行 init.sql 创建表结构
-- 注意：如果使用 flask init_db 初始化，则不需要执行此文件
--       flask init_db 会自动创建角色、权限、管理员用户、会员等级
-- =====================================================

USE supermarket;

SET FOREIGN_KEY_CHECKS = 0;

-- =====================================================
-- 1. 权限数据
-- =====================================================
INSERT INTO `permissions` (`name`, `code`, `description`) VALUES
('查看用户', 'user:view', '查看用户列表'),
('创建用户', 'user:create', '创建新用户'),
('编辑用户', 'user:edit', '编辑用户信息'),
('删除用户', 'user:delete', '删除用户'),
('查看商品', 'product:view', '查看商品列表'),
('创建商品', 'product:create', '创建新商品'),
('编辑商品', 'product:edit', '编辑商品信息'),
('删除商品', 'product:delete', '删除商品'),
('查看订单', 'order:view', '查看订单列表'),
('创建订单', 'order:create', '创建新订单'),
('编辑订单', 'order:edit', '编辑订单状态'),
('退款订单', 'order:refund', '订单退款'),
('收银', 'cashier:operate', '收银台操作'),
('库存管理', 'inventory:manage', '管理库存'),
('查看统计', 'statistics:view', '查看统计数据'),
('会员管理', 'member:manage', '管理会员');

-- =====================================================
-- 2. 角色数据
-- =====================================================
INSERT INTO `roles` (`name`, `code`, `description`) VALUES
('超级管理员', 'super_admin', '拥有所有权限'),
('店长', 'store_manager', '管理门店日常运营'),
('收银员', 'cashier', '收银和订单处理'),
('仓库管理员', 'warehouse', '管理库存和商品');

-- =====================================================
-- 3. 角色权限关联
-- =====================================================
-- 超级管理员 - 所有权限
INSERT INTO `role_permissions` (`role_id`, `permission_id`)
SELECT 1, id FROM `permissions`;

-- 店长
INSERT INTO `role_permissions` (`role_id`, `permission_id`) VALUES
(2, 5), (2, 7), (2, 9), (2, 11), (2, 12), (2, 13), (2, 14), (2, 15), (2, 16);

-- 收银员
INSERT INTO `role_permissions` (`role_id`, `permission_id`) VALUES
(3, 5), (3, 9), (3, 10), (3, 13), (3, 16);

-- 仓库管理员
INSERT INTO `role_permissions` (`role_id`, `permission_id`) VALUES
(4, 5), (4, 6), (4, 7), (4, 14);

-- =====================================================
-- 4. 用户（员工）数据
-- =====================================================
-- 密码都是 123456，已通过 bcrypt 加密
INSERT INTO `users` (`username`, `email`, `phone`, `password_hash`, `real_name`, `status`) VALUES
('admin', 'admin@supermarket.com', '13800138000', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYGyMmxBqCx9yW', '超级管理员', 1),
('manager', 'manager@supermarket.com', '13800138001', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYGyMmxBqCx9yW', '张店长', 1),
('cashier', 'cashier@supermarket.com', '13800138002', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYGyMmxBqCx9yW', '李收银员', 1),
('warehouse', 'warehouse@supermarket.com', '13800138003', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYGyMmxBqCx9yW', '王库管', 1);

-- 用户角色关联
INSERT INTO `user_roles` (`user_id`, `role_id`) VALUES
(1, 1),
(2, 2),
(3, 3),
(4, 4);

-- =====================================================
-- 5. 会员等级数据
-- =====================================================
INSERT INTO `member_levels` (`name`, `code`, `min_points`, `discount`, `description`) VALUES
('普通会员', 'normal', 0, 100.00, '注册即可成为普通会员'),
('银卡会员', 'silver', 1000, 95.00, '累计1000积分升级'),
('金卡会员', 'gold', 5000, 90.00, '累计5000积分升级'),
('钻石会员', 'diamond', 20000, 85.00, '累计20000积分升级');

-- =====================================================
-- 6. 商品分类数据
-- =====================================================
INSERT INTO `categories` (`id`, `name`, `code`, `parent_id`, `level`, `sort`, `description`) VALUES
(1, '食品饮料', 'food', NULL, 1, 1, '食品饮料大类'),
(2, '休闲零食', 'food_snack', 1, 2, 1, '休闲零食类'),
(3, '饮料冲调', 'food_drink', 1, 2, 2, '饮料冲调类'),
(4, '粮油调味', 'food_grain', 1, 2, 3, '粮油调味类'),
(5, '日用百货', 'daily', NULL, 1, 2, '日用百货大类'),
(6, '个人洗护', 'daily_personal', 5, 2, 1, '个人洗护类'),
(7, '家居清洁', 'daily_home', 5, 2, 2, '家居清洁类'),
(8, '生鲜果蔬', 'fresh', NULL, 1, 3, '生鲜果蔬大类'),
(9, '水果', 'fresh_fruit', 8, 2, 1, '水果类'),
(10, '蔬菜', 'fresh_veg', 8, 2, 2, '蔬菜类');

-- =====================================================
-- 7. 商品数据
-- =====================================================
INSERT INTO `products` (`product_code`, `barcode`, `name`, `category_id`, `price`, `member_price`, `cost_price`, `stock`, `warning_stock`, `unit`, `spec`, `description`, `is_hot`, `is_new`, `sort`) VALUES
('P20240001', '6901234567890', '乐事薯片原味', 2, 9.90, 8.90, 5.50, 100, 20, '袋', '104g', '经典原味薯片，香脆可口', 1, 0, 1),
('P20240002', '6901234567891', '可口可乐', 3, 3.50, 3.20, 2.00, 200, 50, '瓶', '500ml', '经典可口可乐', 1, 0, 2),
('P20240003', '6901234567892', '农夫山泉矿泉水', 3, 2.00, 1.80, 1.00, 500, 100, '瓶', '550ml', '天然矿泉水', 0, 0, 3),
('P20240004', '6901234567893', '康师傅红烧牛肉面', 2, 5.50, 5.00, 3.00, 150, 30, '桶', '117g', '经典红烧牛肉味', 1, 0, 4),
('P20240005', '6901234567894', '金龙鱼调和油', 4, 59.90, 54.90, 40.00, 80, 15, '桶', '5L', '食用调和油', 0, 1, 5),
('P20240006', '6901234567895', '海天酱油', 4, 12.90, 11.90, 7.00, 120, 25, '瓶', '500ml', '生抽酱油', 0, 0, 6),
('P20240007', '6901234567896', '舒肤佳香皂', 6, 6.90, 6.50, 3.50, 90, 20, '块', '115g', '纯白清香型', 0, 0, 7),
('P20240008', '6901234567897', '蓝月亮洗衣液', 7, 29.90, 27.90, 18.00, 60, 15, '瓶', '2kg', '深层洁净护理', 1, 0, 8),
('P20240009', '6901234567898', '红富士苹果', 9, 8.90, 7.90, 4.50, 200, 30, '斤', '500g', '新鲜红富士苹果', 1, 1, 9),
('P20240010', '6901234567899', '西红柿', 10, 4.50, 4.00, 2.00, 150, 25, '斤', '500g', '新鲜西红柿', 0, 1, 10),
('P20240011', '6901234567900', '奥利奥饼干', 2, 14.90, 13.90, 8.00, 110, 20, '盒', '388g', '巧克力味夹心饼干', 0, 0, 11),
('P20240012', '6901234567901', '旺旺雪饼', 2, 7.90, 7.50, 4.00, 130, 25, '袋', '258g', '香脆雪饼', 0, 0, 12),
('P20240013', '6901234567902', '蒙牛纯牛奶', 3, 65.00, 60.00, 45.00, 80, 20, '箱', '250ml*24', '纯牛奶整箱', 1, 0, 13),
('P20240014', '6901234567903', '雀巢咖啡', 3, 45.90, 42.90, 28.00, 70, 15, '盒', '1.5kg', '1+2原味速溶咖啡', 0, 0, 14),
('P20240015', '6901234567904', '香蕉', 9, 5.90, 5.50, 3.00, 180, 30, '斤', '500g', '新鲜进口香蕉', 0, 0, 15),
('P20240016', '6901234567905', '士力架巧克力', 2, 12.90, 11.90, 7.00, 100, 20, '条', '51g*4', '花生夹心巧克力', 0, 0, 16),
('P20240017', '6901234567906', '脉动饮料', 3, 5.50, 5.00, 3.00, 150, 30, '瓶', '600ml', '维生素饮料', 0, 0, 17),
('P20240018', '6901234567907', '心相印抽纸', 7, 15.90, 14.90, 9.00, 80, 15, '提', '3层*100抽*6包', '软抽纸面巾', 0, 0, 18),
('P20240019', '6901234567908', '云南白药牙膏', 6, 28.90, 26.90, 16.00, 120, 20, '支', '180g', '薄荷清爽型', 1, 0, 19),
('P20240020', '6901234567909', '黄瓜', 10, 3.50, 3.20, 1.80, 200, 30, '斤', '500g', '新鲜黄瓜', 0, 0, 20);

-- =====================================================
-- 8. 会员测试数据
-- =====================================================
INSERT INTO `members` (`member_no`, `name`, `phone`, `password_hash`, `gender`, `birthday`, `points`, `balance`, `level_id`) VALUES
('M20240001', '张三', '13900000001', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYGyMmxBqCx9yW', 1, '1990-01-15', 1500, 200.00, 2),
('M20240002', '李四', '13900000002', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYGyMmxBqCx9yW', 2, '1995-05-20', 8000, 500.00, 3),
('M20240003', '王五', '13900000003', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYGyMmxBqCx9yW', 1, '1988-08-10', 500, 100.00, 1),
('M20240004', '赵六', '13900000004', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYGyMmxBqCx9yW', 2, '1992-03-25', 25000, 1000.00, 4),
('M20240005', '孙七', '13900000005', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYGyMmxBqCx9yW', 0, NULL, 300, 50.00, 1),
('M20240006', '周八', '13900000006', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYGyMmxBqCx9yW', 1, '1993-07-12', 2000, 300.00, 2),
('M20240007', '吴九', '13900000007', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewYGyMmxBqCx9yW', 2, '1997-11-30', 15000, 800.00, 3);

-- =====================================================
-- 9. 创建测试订单
-- =====================================================
-- 订单1: 已完成订单
INSERT INTO `orders` (`order_no`, `user_id`, `member_id`, `total_amount`, `discount_amount`, `actual_amount`, `points_earned`, `status`, `payment_method`, `payment_time`) VALUES
('SO202401010001', 1, 1, 35.20, 2.00, 33.20, 33, 'completed', 'wechat', '2024-01-01 10:30:00');

INSERT INTO `order_items` (`order_id`, `product_id`, `product_name`, `product_code`, `price`, `quantity`, `subtotal`, `discount`) VALUES
(1, 1, '乐事薯片原味', 'P20240001', 8.90, 2, 17.80, 2.00),
(1, 2, '可口可乐', 'P20240002', 3.20, 3, 9.60, 0),
(1, 4, '康师傅红烧牛肉面', 'P20240004', 5.00, 1, 5.00, 0);

-- 库存日志
INSERT INTO `inventory_logs` (`product_id`, `operator_id`, `type`, `quantity`, `stock_before`, `stock_after`, `reference_no`) VALUES
(1, 1, 'order', -2, 102, 100, 'SO202401010001'),
(2, 1, 'order', -3, 203, 200, 'SO202401010001'),
(4, 1, 'order', -1, 151, 150, 'SO202401010001');

-- 会员交易记录
INSERT INTO `member_transactions` (`member_id`, `order_id`, `type`, `amount`, `points`, `balance_before`, `balance_after`, `description`) VALUES
(1, 1, 'consume', 33.20, 0, 233.20, 200.00, '消费购物'),
(1, 1, 'points', 0, 33, 1467, 1500, '消费获得积分');

-- 订单2: 已支付订单
INSERT INTO `orders` (`order_no`, `user_id`, `member_id`, `total_amount`, `discount_amount`, `actual_amount`, `points_earned`, `status`, `payment_method`, `payment_time`) VALUES
('SO202401010002', 2, 2, 129.80, 12.98, 116.82, 117, 'paid', 'alipay', '2024-01-01 14:20:00');

INSERT INTO `order_items` (`order_id`, `product_id`, `product_name`, `product_code`, `price`, `quantity`, `subtotal`, `discount`) VALUES
(2, 5, '金龙鱼调和油', 'P20240005', 54.90, 1, 54.90, 5.49),
(2, 8, '蓝月亮洗衣液', 'P20240008', 27.90, 2, 55.80, 5.58),
(2, 6, '海天酱油', 'P20240006', 11.90, 1, 11.90, 1.19);

-- 库存日志
INSERT INTO `inventory_logs` (`product_id`, `operator_id`, `type`, `quantity`, `stock_before`, `stock_after`, `reference_no`) VALUES
(5, 2, 'order', -1, 81, 80, 'SO202401010002'),
(8, 2, 'order', -2, 62, 60, 'SO202401010002'),
(6, 2, 'order', -1, 121, 120, 'SO202401010002');

-- 会员交易记录
INSERT INTO `member_transactions` (`member_id`, `order_id`, `type`, `amount`, `points`, `balance_before`, `balance_after`, `description`) VALUES
(2, 2, 'consume', 116.82, 0, 616.82, 500.00, '消费购物'),
(2, 2, 'points', 0, 117, 7883, 8000, '消费获得积分');

-- 订单3: 待支付订单
INSERT INTO `orders` (`order_no`, `user_id`, `member_id`, `total_amount`, `discount_amount`, `actual_amount`, `status`) VALUES
('SO202401020001', 1, NULL, 26.70, 0, 26.70, 'pending');

INSERT INTO `order_items` (`order_id`, `product_id`, `product_name`, `product_code`, `price`, `quantity`, `subtotal`, `discount`) VALUES
(3, 9, '红富士苹果', 'P20240009', 8.90, 2, 17.80, 0),
(3, 10, '西红柿', 'P20240010', 4.50, 1, 4.50, 0),
(3, 15, '香蕉', 'P20240015', 5.90, 1, 4.40, 0);

-- =====================================================
-- 10. 入库日志
-- =====================================================
INSERT INTO `inventory_logs` (`product_id`, `operator_id`, `type`, `quantity`, `stock_before`, `stock_after`, `unit_price`, `total_amount`, `reference_no`, `remark`) VALUES
(1, 4, 'in', 50, 50, 100, 5.50, 275.00, 'RK20240101001', '采购入库'),
(2, 4, 'in', 100, 100, 200, 2.00, 200.00, 'RK20240101001', '采购入库'),
(3, 4, 'in', 200, 300, 500, 1.00, 200.00, 'RK20240101002', '采购入库'),
(4, 4, 'in', 80, 70, 150, 3.00, 240.00, 'RK20240101002', '采购入库'),
(9, 4, 'in', 150, 50, 200, 4.50, 675.00, 'RK20240102001', '生鲜采购');

SET FOREIGN_KEY_CHECKS = 1;

-- =====================================================
-- 测试账号说明:
-- 1. 超级管理员: admin / admin123
-- 2. 店长: manager / 123456
-- 3. 收银员: cashier / 123456
-- 4. 仓库管理员: warehouse / 123456
-- 5. 会员测试账号: 手机号 13900000001 ~ 13900000007, 密码都是 123456
-- =====================================================
