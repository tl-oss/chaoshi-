"""
完整数据库初始化脚本（包含测试数据）
直接运行: python init_all.py

包含:
- 数据库表结构
- 角色权限
- 会员等级
- 4个测试员工账号
- 10个分类 + 20个商品
- 7个测试会员
- 3个测试订单
- 库存日志
- 会员交易记录
"""
from datetime import datetime, date
from app import create_app, db
from app.models import (
    User, Role, Permission, MemberLevel, Member,
    Category, Product, Order, OrderItem,
    InventoryLog, MemberTransaction
)
from app.utils.captcha import generate_product_code, generate_member_no, generate_order_no
from werkzeug.security import generate_password_hash


def init_all():
    app = create_app('development')
    with app.app_context():
        print('=' * 60)
        print('超市商场管理系统 - 完整数据库初始化')
        print('=' * 60)

        print('\n1️⃣  删除旧表并创建新表...')
        db.drop_all()
        db.create_all()
        print('    ✅ 表结构创建完成')

        print('\n2️⃣  初始化角色和权限...')
        Role.init_roles()
        print('    ✅ 角色权限初始化完成 (4种角色, 16种权限)')

        print('\n3️⃣  初始化会员等级...')
        MemberLevel.init_levels()
        print('    ✅ 会员等级初始化完成 (4个等级)')

        print('\n4️⃣  初始化员工账号...')
        User.init_admin()
        print('    ✅ 员工账号初始化完成 (4个账号)')

        print('\n5️⃣  初始化商品分类...')
        categories_data = [
            {'id': 1, 'name': '食品饮料', 'code': 'food', 'parent_id': None, 'level': 1, 'sort': 1, 'description': '食品饮料大类'},
            {'id': 2, 'name': '休闲零食', 'code': 'food_snack', 'parent_id': 1, 'level': 2, 'sort': 1, 'description': '休闲零食类'},
            {'id': 3, 'name': '饮料冲调', 'code': 'food_drink', 'parent_id': 1, 'level': 2, 'sort': 2, 'description': '饮料冲调类'},
            {'id': 4, 'name': '粮油调味', 'code': 'food_grain', 'parent_id': 1, 'level': 2, 'sort': 3, 'description': '粮油调味类'},
            {'id': 5, 'name': '日用百货', 'code': 'daily', 'parent_id': None, 'level': 1, 'sort': 2, 'description': '日用百货大类'},
            {'id': 6, 'name': '个人洗护', 'code': 'daily_personal', 'parent_id': 5, 'level': 2, 'sort': 1, 'description': '个人洗护类'},
            {'id': 7, 'name': '家居清洁', 'code': 'daily_home', 'parent_id': 5, 'level': 2, 'sort': 2, 'description': '家居清洁类'},
            {'id': 8, 'name': '生鲜果蔬', 'code': 'fresh', 'parent_id': None, 'level': 1, 'sort': 3, 'description': '生鲜果蔬大类'},
            {'id': 9, 'name': '水果', 'code': 'fresh_fruit', 'parent_id': 8, 'level': 2, 'sort': 1, 'description': '水果类'},
            {'id': 10, 'name': '蔬菜', 'code': 'fresh_veg', 'parent_id': 8, 'level': 2, 'sort': 2, 'description': '蔬菜类'},
        ]
        for cat_data in categories_data:
            category = Category(**cat_data)
            db.session.add(category)
        db.session.commit()
        print('    ✅ 商品分类初始化完成 (10个分类)')

        print('\n6️⃣  初始化商品数据...')
        password_hash = generate_password_hash('123456')
        products_data = [
            {'name': '乐事薯片原味', 'category_id': 2, 'price': 9.90, 'member_price': 8.90, 'cost_price': 5.50, 'stock': 100, 'warning_stock': 20, 'unit': '袋', 'spec': '104g', 'description': '经典原味薯片，香脆可口', 'is_hot': 1, 'is_new': 0, 'sort': 1},
            {'name': '可口可乐', 'category_id': 3, 'price': 3.50, 'member_price': 3.20, 'cost_price': 2.00, 'stock': 200, 'warning_stock': 50, 'unit': '瓶', 'spec': '500ml', 'description': '经典可口可乐', 'is_hot': 1, 'is_new': 0, 'sort': 2},
            {'name': '农夫山泉矿泉水', 'category_id': 3, 'price': 2.00, 'member_price': 1.80, 'cost_price': 1.00, 'stock': 500, 'warning_stock': 100, 'unit': '瓶', 'spec': '550ml', 'description': '天然矿泉水', 'is_hot': 0, 'is_new': 0, 'sort': 3},
            {'name': '康师傅红烧牛肉面', 'category_id': 2, 'price': 5.50, 'member_price': 5.00, 'cost_price': 3.00, 'stock': 150, 'warning_stock': 30, 'unit': '桶', 'spec': '117g', 'description': '经典红烧牛肉味', 'is_hot': 1, 'is_new': 0, 'sort': 4},
            {'name': '金龙鱼调和油', 'category_id': 4, 'price': 59.90, 'member_price': 54.90, 'cost_price': 40.00, 'stock': 80, 'warning_stock': 15, 'unit': '桶', 'spec': '5L', 'description': '食用调和油', 'is_hot': 0, 'is_new': 1, 'sort': 5},
            {'name': '海天酱油', 'category_id': 4, 'price': 12.90, 'member_price': 11.90, 'cost_price': 7.00, 'stock': 120, 'warning_stock': 25, 'unit': '瓶', 'spec': '500ml', 'description': '生抽酱油', 'is_hot': 0, 'is_new': 0, 'sort': 6},
            {'name': '舒肤佳香皂', 'category_id': 6, 'price': 6.90, 'member_price': 6.50, 'cost_price': 3.50, 'stock': 90, 'warning_stock': 20, 'unit': '块', 'spec': '115g', 'description': '纯白清香型', 'is_hot': 0, 'is_new': 0, 'sort': 7},
            {'name': '蓝月亮洗衣液', 'category_id': 7, 'price': 29.90, 'member_price': 27.90, 'cost_price': 18.00, 'stock': 60, 'warning_stock': 15, 'unit': '瓶', 'spec': '2kg', 'description': '深层洁净护理', 'is_hot': 1, 'is_new': 0, 'sort': 8},
            {'name': '红富士苹果', 'category_id': 9, 'price': 8.90, 'member_price': 7.90, 'cost_price': 4.50, 'stock': 200, 'warning_stock': 30, 'unit': '斤', 'spec': '500g', 'description': '新鲜红富士苹果', 'is_hot': 1, 'is_new': 1, 'sort': 9},
            {'name': '西红柿', 'category_id': 10, 'price': 4.50, 'member_price': 4.00, 'cost_price': 2.00, 'stock': 150, 'warning_stock': 25, 'unit': '斤', 'spec': '500g', 'description': '新鲜西红柿', 'is_hot': 0, 'is_new': 1, 'sort': 10},
            {'name': '奥利奥饼干', 'category_id': 2, 'price': 14.90, 'member_price': 13.90, 'cost_price': 8.00, 'stock': 110, 'warning_stock': 20, 'unit': '盒', 'spec': '388g', 'description': '巧克力味夹心饼干', 'is_hot': 0, 'is_new': 0, 'sort': 11},
            {'name': '旺旺雪饼', 'category_id': 2, 'price': 7.90, 'member_price': 7.50, 'cost_price': 4.00, 'stock': 130, 'warning_stock': 25, 'unit': '袋', 'spec': '258g', 'description': '香脆雪饼', 'is_hot': 0, 'is_new': 0, 'sort': 12},
            {'name': '蒙牛纯牛奶', 'category_id': 3, 'price': 65.00, 'member_price': 60.00, 'cost_price': 45.00, 'stock': 80, 'warning_stock': 20, 'unit': '箱', 'spec': '250ml*24', 'description': '纯牛奶整箱', 'is_hot': 1, 'is_new': 0, 'sort': 13},
            {'name': '雀巢咖啡', 'category_id': 3, 'price': 45.90, 'member_price': 42.90, 'cost_price': 28.00, 'stock': 70, 'warning_stock': 15, 'unit': '盒', 'spec': '1.5kg', 'description': '1+2原味速溶咖啡', 'is_hot': 0, 'is_new': 0, 'sort': 14},
            {'name': '香蕉', 'category_id': 9, 'price': 5.90, 'member_price': 5.50, 'cost_price': 3.00, 'stock': 180, 'warning_stock': 30, 'unit': '斤', 'spec': '500g', 'description': '新鲜进口香蕉', 'is_hot': 0, 'is_new': 0, 'sort': 15},
            {'name': '士力架巧克力', 'category_id': 2, 'price': 12.90, 'member_price': 11.90, 'cost_price': 7.00, 'stock': 100, 'warning_stock': 20, 'unit': '条', 'spec': '51g*4', 'description': '花生夹心巧克力', 'is_hot': 0, 'is_new': 0, 'sort': 16},
            {'name': '脉动饮料', 'category_id': 3, 'price': 5.50, 'member_price': 5.00, 'cost_price': 3.00, 'stock': 150, 'warning_stock': 30, 'unit': '瓶', 'spec': '600ml', 'description': '维生素饮料', 'is_hot': 0, 'is_new': 0, 'sort': 17},
            {'name': '心相印抽纸', 'category_id': 7, 'price': 15.90, 'member_price': 14.90, 'cost_price': 9.00, 'stock': 80, 'warning_stock': 15, 'unit': '提', 'spec': '3层*100抽*6包', 'description': '软抽纸面巾', 'is_hot': 0, 'is_new': 0, 'sort': 18},
            {'name': '云南白药牙膏', 'category_id': 6, 'price': 28.90, 'member_price': 26.90, 'cost_price': 16.00, 'stock': 120, 'warning_stock': 20, 'unit': '支', 'spec': '180g', 'description': '薄荷清爽型', 'is_hot': 1, 'is_new': 0, 'sort': 19},
            {'name': '黄瓜', 'category_id': 10, 'price': 3.50, 'member_price': 3.20, 'cost_price': 1.80, 'stock': 200, 'warning_stock': 30, 'unit': '斤', 'spec': '500g', 'description': '新鲜黄瓜', 'is_hot': 0, 'is_new': 0, 'sort': 20},
        ]
        barcode_start = 6901234567890
        for i, prod_data in enumerate(products_data):
            product = Product(
                product_code=generate_product_code(),
                barcode=str(barcode_start + i),
                **prod_data
            )
            db.session.add(product)
        db.session.commit()
        print('    ✅ 商品数据初始化完成 (20个商品)')

        print('\n7️⃣  初始化会员数据...')
        members_data = [
            {'name': '张三', 'phone': '13900000001', 'gender': 1, 'birthday': date(1990, 1, 15), 'points': 1500, 'balance': 200.00, 'level_id': 2},
            {'name': '李四', 'phone': '13900000002', 'gender': 2, 'birthday': date(1995, 5, 20), 'points': 8000, 'balance': 500.00, 'level_id': 3},
            {'name': '王五', 'phone': '13900000003', 'gender': 1, 'birthday': date(1988, 8, 10), 'points': 500, 'balance': 100.00, 'level_id': 1},
            {'name': '赵六', 'phone': '13900000004', 'gender': 2, 'birthday': date(1992, 3, 25), 'points': 25000, 'balance': 1000.00, 'level_id': 4},
            {'name': '孙七', 'phone': '13900000005', 'gender': 0, 'birthday': None, 'points': 300, 'balance': 50.00, 'level_id': 1},
            {'name': '周八', 'phone': '13900000006', 'gender': 1, 'birthday': date(1993, 7, 12), 'points': 2000, 'balance': 300.00, 'level_id': 2},
            {'name': '吴九', 'phone': '13900000007', 'gender': 2, 'birthday': date(1997, 11, 30), 'points': 15000, 'balance': 800.00, 'level_id': 3},
        ]
        for mem_data in members_data:
            member = Member(
                member_no=generate_member_no(),
                password_hash=password_hash,
                **mem_data
            )
            db.session.add(member)
        db.session.commit()
        print('    ✅ 会员数据初始化完成 (7个会员)')

        print('\n8️⃣  初始化测试订单...')

        order1 = Order(
            order_no=generate_order_no(),
            user_id=1,
            member_id=1,
            total_amount=35.20,
            discount_amount=2.00,
            actual_amount=33.20,
            points_earned=33,
            status='completed',
            payment_method='wechat',
            payment_time=datetime(2024, 1, 1, 10, 30, 0)
        )
        db.session.add(order1)
        db.session.flush()

        items1 = [
            {'product_id': 1, 'price': 8.90, 'quantity': 2, 'discount': 2.00},
            {'product_id': 2, 'price': 3.20, 'quantity': 3, 'discount': 0},
            {'product_id': 4, 'price': 5.00, 'quantity': 1, 'discount': 0},
        ]
        for item_data in items1:
            product = Product.query.get(item_data['product_id'])
            subtotal = item_data['price'] * item_data['quantity']
            order_item = OrderItem(
                order_id=order1.id,
                product_id=product.id,
                product_name=product.name,
                product_code=product.product_code,
                product_image=product.image,
                price=item_data['price'],
                quantity=item_data['quantity'],
                subtotal=subtotal,
                discount=item_data['discount']
            )
            db.session.add(order_item)

            log = InventoryLog(
                product_id=product.id,
                operator_id=1,
                type='order',
                quantity=-item_data['quantity'],
                stock_before=product.stock + item_data['quantity'],
                stock_after=product.stock,
                reference_no=order1.order_no
            )
            db.session.add(log)

        trans1 = MemberTransaction(
            member_id=1,
            order_id=order1.id,
            type='consume',
            amount=33.20,
            points=0,
            balance_before=233.20,
            balance_after=200.00,
            description='消费购物'
        )
        trans2 = MemberTransaction(
            member_id=1,
            order_id=order1.id,
            type='points',
            amount=0,
            points=33,
            balance_before=1467,
            balance_after=1500,
            description='消费获得积分'
        )
        db.session.add(trans1)
        db.session.add(trans2)

        order2 = Order(
            order_no=generate_order_no(),
            user_id=2,
            member_id=2,
            total_amount=129.80,
            discount_amount=12.98,
            actual_amount=116.82,
            points_earned=117,
            status='paid',
            payment_method='alipay',
            payment_time=datetime(2024, 1, 1, 14, 20, 0)
        )
        db.session.add(order2)
        db.session.flush()

        items2 = [
            {'product_id': 5, 'price': 54.90, 'quantity': 1, 'discount': 5.49},
            {'product_id': 8, 'price': 27.90, 'quantity': 2, 'discount': 5.58},
            {'product_id': 6, 'price': 11.90, 'quantity': 1, 'discount': 1.19},
        ]
        for item_data in items2:
            product = Product.query.get(item_data['product_id'])
            subtotal = item_data['price'] * item_data['quantity']
            order_item = OrderItem(
                order_id=order2.id,
                product_id=product.id,
                product_name=product.name,
                product_code=product.product_code,
                product_image=product.image,
                price=item_data['price'],
                quantity=item_data['quantity'],
                subtotal=subtotal,
                discount=item_data['discount']
            )
            db.session.add(order_item)

            log = InventoryLog(
                product_id=product.id,
                operator_id=2,
                type='order',
                quantity=-item_data['quantity'],
                stock_before=product.stock + item_data['quantity'],
                stock_after=product.stock,
                reference_no=order2.order_no
            )
            db.session.add(log)

        trans3 = MemberTransaction(
            member_id=2,
            order_id=order2.id,
            type='consume',
            amount=116.82,
            points=0,
            balance_before=616.82,
            balance_after=500.00,
            description='消费购物'
        )
        trans4 = MemberTransaction(
            member_id=2,
            order_id=order2.id,
            type='points',
            amount=0,
            points=117,
            balance_before=7883,
            balance_after=8000,
            description='消费获得积分'
        )
        db.session.add(trans3)
        db.session.add(trans4)

        order3 = Order(
            order_no=generate_order_no(),
            user_id=1,
            member_id=None,
            total_amount=26.70,
            discount_amount=0,
            actual_amount=26.70,
            status='pending'
        )
        db.session.add(order3)
        db.session.flush()

        items3 = [
            {'product_id': 9, 'price': 8.90, 'quantity': 2, 'discount': 0},
            {'product_id': 10, 'price': 4.50, 'quantity': 1, 'discount': 0},
            {'product_id': 15, 'price': 4.40, 'quantity': 1, 'discount': 0},
        ]
        for item_data in items3:
            product = Product.query.get(item_data['product_id'])
            subtotal = item_data['price'] * item_data['quantity']
            order_item = OrderItem(
                order_id=order3.id,
                product_id=product.id,
                product_name=product.name,
                product_code=product.product_code,
                product_image=product.image,
                price=item_data['price'],
                quantity=item_data['quantity'],
                subtotal=subtotal,
                discount=item_data['discount']
            )
            db.session.add(order_item)

        db.session.commit()
        print('    ✅ 测试订单初始化完成 (3个订单)')

        print('\n9️⃣  初始化入库日志...')
        stock_ops = [
            {'product_id': 1, 'quantity': 50, 'price': 5.50, 'remark': '采购入库'},
            {'product_id': 2, 'quantity': 100, 'price': 2.00, 'remark': '采购入库'},
            {'product_id': 3, 'quantity': 200, 'price': 1.00, 'remark': '采购入库'},
            {'product_id': 4, 'quantity': 80, 'price': 3.00, 'remark': '采购入库'},
            {'product_id': 9, 'quantity': 150, 'price': 4.50, 'remark': '生鲜采购'},
        ]
        ref_no = 1
        for op in stock_ops:
            product = Product.query.get(op['product_id'])
            log = InventoryLog(
                product_id=op['product_id'],
                operator_id=4,
                type='in',
                quantity=op['quantity'],
                stock_before=product.stock - op['quantity'],
                stock_after=product.stock,
                unit_price=op['price'],
                total_amount=op['quantity'] * op['price'],
                reference_no=f'RK202401{ref_no:04d}',
                remark=op['remark']
            )
            db.session.add(log)
            ref_no += 1
        db.session.commit()
        print('    ✅ 入库日志初始化完成 (5条记录)')

        print('\n' + '=' * 60)
        print('🎉 数据库初始化完成！')
        print('=' * 60)
        print('\n📊 数据统计:')
        print(f'   - 员工账号: {User.query.count()} 个')
        print(f'   - 角色: {Role.query.count()} 个')
        print(f'   - 权限: {Permission.query.count()} 个')
        print(f'   - 会员等级: {MemberLevel.query.count()} 个')
        print(f'   - 会员: {Member.query.count()} 个')
        print(f'   - 商品分类: {Category.query.count()} 个')
        print(f'   - 商品: {Product.query.count()} 个')
        print(f'   - 订单: {Order.query.count()} 个')
        print(f'   - 订单明细: {OrderItem.query.count()} 条')
        print(f'   - 库存日志: {InventoryLog.query.count()} 条')
        print(f'   - 会员交易: {MemberTransaction.query.count()} 条')
        print('\n🔑 测试账号:')
        print('   - 超级管理员: admin / admin123')
        print('   - 店长: manager / 123456')
        print('   - 收银员: cashier / 123456')
        print('   - 仓库管理员: warehouse / 123456')
        print('   - 会员测试: 手机号 13900000001~13900000007 / 123456')
        print('\n🚀 启动服务: python app.py')
        print('📖 访问地址: http://localhost:5000')
        print('=' * 60)


if __name__ == '__main__':
    init_all()
