from flask import request
from app import db
from app.models import Product, Member, Order, OrderItem, InventoryLog, MemberTransaction
from app.utils import success_response, error_response, permission_required, generate_order_no
from app.api import cashier_bp
from datetime import datetime


@cashier_bp.route('/product/<barcode>', methods=['GET'])
@permission_required('cashier:operate')
def get_product_by_barcode(barcode):
    product = Product.query.filter_by(barcode=barcode, status=1).first()
    if not product:
        return error_response('商品不存在')
    return success_response(product.to_dict(include_category=True))


@cashier_bp.route('/products/search', methods=['GET'])
@permission_required('cashier:operate')
def search_products():
    keyword = request.args.get('keyword', '')
    if not keyword:
        return success_response([])

    from sqlalchemy import or_
    products = Product.query.filter(
        or_(
            Product.name.like(f'%{keyword}%'),
            Product.product_code.like(f'%{keyword}%'),
            Product.barcode.like(f'%{keyword}%')
        ),
        Product.status == 1
    ).limit(20).all()

    return success_response([p.to_dict() for p in products])


@cashier_bp.route('/member/<phone>', methods=['GET'])
@permission_required('cashier:operate')
def get_member_by_phone(phone):
    member = Member.query.filter_by(phone=phone, status=1).first()
    if not member:
        return error_response('会员不存在')
    return success_response(member.to_dict(include_level=True))


@cashier_bp.route('/pay', methods=['POST'])
@permission_required('cashier:operate')
def checkout():
    data = request.get_json()
    items = data.get('items', [])
    member_id = data.get('member_id')
    payment_method = data.get('payment_method', 'cash')
    remark = data.get('remark')

    if not items:
        return error_response('请选择商品')

    if not payment_method:
        return error_response('请选择支付方式')

    order_no = generate_order_no()
    total_amount = 0
    discount_amount = 0
    member = None
    discount_rate = 1.0

    if member_id:
        member = Member.query.get(member_id)
        if not member or member.status != 1:
            return error_response('会员不存在或已禁用')
        if member.level:
            discount_rate = float(member.level.discount) / 100

    order_items = []
    for item in items:
        product = Product.query.get(item['product_id'])
        if not product or product.status != 1:
            return error_response(f"商品不存在或已下架")
        if product.stock < item['quantity']:
            return error_response(f"商品 {product.name} 库存不足")

        price = product.price
        if member and product.member_price:
            price = product.member_price
        elif member:
            price = round(price * discount_rate, 2)

        subtotal = round(price * item['quantity'], 2)
        original_subtotal = round(product.price * item['quantity'], 2)
        item_discount = round(original_subtotal - subtotal, 2)

        total_amount += original_subtotal
        discount_amount += item_discount

        order_items.append({
            'product_id': product.id,
            'product_name': product.name,
            'product_code': product.product_code,
            'product_image': product.image,
            'price': price,
            'quantity': item['quantity'],
            'subtotal': subtotal,
            'discount': item_discount
        })

    actual_amount = round(total_amount - discount_amount, 2)
    points_earned = int(actual_amount)

    order = Order(
        order_no=order_no,
        user_id=request.current_user.id,
        member_id=member_id,
        total_amount=total_amount,
        discount_amount=discount_amount,
        actual_amount=actual_amount,
        points_earned=points_earned,
        status='paid',
        payment_method=payment_method,
        payment_time=datetime.now(),
        remark=remark
    )
    db.session.add(order)
    db.session.flush()

    for oi in order_items:
        order_item = OrderItem(order_id=order.id, **oi)
        db.session.add(order_item)

        product = Product.query.get(oi['product_id'])
        stock_before = product.stock
        product.stock -= oi['quantity']

        log = InventoryLog(
            product_id=product.id,
            operator_id=request.current_user.id,
            type='order',
            quantity=-oi['quantity'],
            stock_before=stock_before,
            stock_after=product.stock,
            reference_no=order_no,
            remark='收银台销售'
        )
        db.session.add(log)

    if member:
        balance_before = member.balance
        if payment_method == 'balance':
            if float(member.balance) < actual_amount:
                db.session.rollback()
                return error_response('余额不足')
            member.balance = round(float(member.balance) - actual_amount, 2)

        member.points += points_earned
        member.update_level()

        if payment_method == 'balance':
            trans = MemberTransaction(
                member_id=member.id,
                order_id=order.id,
                type='consume',
                amount=actual_amount,
                balance_before=float(balance_before),
                balance_after=float(member.balance),
                description='收银台消费'
            )
            db.session.add(trans)

        point_trans = MemberTransaction(
            member_id=member.id,
            order_id=order.id,
            type='points',
            points=points_earned,
            description='消费获得积分'
        )
        db.session.add(point_trans)

    db.session.commit()

    return success_response({
        'order': order.to_dict(include_items=True),
        'member': member.to_dict(include_level=True) if member else None
    }, '支付成功')


@cashier_bp.route('/today-orders', methods=['GET'])
@permission_required('cashier:operate')
def get_today_orders():
    today = datetime.now().date()
    today_start = datetime.combine(today, datetime.min.time())

    orders = Order.query.filter(
        Order.created_at >= today_start,
        Order.user_id == request.current_user.id
    ).order_by(Order.id.desc()).limit(50).all()

    return success_response([o.to_dict(include_items=True) for o in orders])
