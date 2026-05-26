from datetime import datetime
from flask import request
from sqlalchemy import or_, func
from app import db
from app.models import Order, OrderItem, Product, Member, InventoryLog
from app.utils import success_response, error_response, paginate_response, permission_required, generate_order_no
from app.api import order_bp


@order_bp.route('', methods=['GET'])
@permission_required('order:view')
def get_orders():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    keyword = request.args.get('keyword', '')
    status = request.args.get('status')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    payment_method = request.args.get('payment_method')

    query = Order.query

    if keyword:
        query = query.filter(
            or_(
                Order.order_no.like(f'%{keyword}%'),
                Member.name.like(f'%{keyword}%'),
                Member.phone.like(f'%{keyword}%')
            )
        )
    if status:
        query = query.filter(Order.status == status)
    if payment_method:
        query = query.filter(Order.payment_method == payment_method)
    if start_date:
        query = query.filter(Order.created_at >= datetime.strptime(start_date, '%Y-%m-%d'))
    if end_date:
        query = query.filter(Order.created_at <= datetime.strptime(end_date, '%Y-%m-%d 23:59:59'))

    query = query.order_by(Order.id.desc())
    data = paginate_response(query, page, per_page)
    data['items'] = [order.to_dict(include_items=True, include_member=True) for order in data['items']]
    return success_response(data)


@order_bp.route('/<int:order_id>', methods=['GET'])
@permission_required('order:view')
def get_order(order_id):
    order = Order.query.get(order_id)
    if not order:
        return error_response('订单不存在')
    return success_response(order.to_dict(include_items=True, include_user=True, include_member=True))


@order_bp.route('', methods=['POST'])
@permission_required('order:create')
def create_order():
    data = request.get_json()
    items = data.get('items', [])
    member_id = data.get('member_id')
    payment_method = data.get('payment_method')
    remark = data.get('remark')

    if not items:
        return error_response('请选择商品')

    order_no = generate_order_no()
    total_amount = 0
    discount_amount = 0
    member = None
    discount_rate = 1.0

    if member_id:
        member = Member.query.get(member_id)
        if not member:
            return error_response('会员不存在')
        if member.status != 1:
            return error_response('会员已被禁用')
        if member.level:
            discount_rate = float(member.level.discount) / 100

    order_items = []
    for item in items:
        product = Product.query.get(item['product_id'])
        if not product:
            return error_response(f"商品ID {item['product_id']} 不存在")
        if product.status != 1:
            return error_response(f"商品 {product.name} 已下架")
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
        status='pending',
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
            remark='订单出库'
        )
        db.session.add(log)

    if payment_method:
        order.status = 'paid'
        order.payment_method = payment_method
        order.payment_time = datetime.now()

        if member:
            balance_before = member.balance
            if payment_method == 'balance':
                if member.balance < actual_amount:
                    db.session.rollback()
                    return error_response('余额不足')
                member.balance = round(float(member.balance) - actual_amount, 2)

            member.points += points_earned
            member.update_level()

            from app.models import MemberTransaction
            if payment_method == 'balance':
                trans = MemberTransaction(
                    member_id=member.id,
                    order_id=order.id,
                    type='consume',
                    amount=actual_amount,
                    balance_before=float(balance_before),
                    balance_after=float(member.balance),
                    description='余额支付消费'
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
    return success_response(order.to_dict(include_items=True), '创建成功')


@order_bp.route('/<int:order_id>/status', methods=['PUT'])
@permission_required('order:edit')
def update_order_status(order_id):
    order = Order.query.get(order_id)
    if not order:
        return error_response('订单不存在')

    data = request.get_json()
    status = data.get('status')
    payment_method = data.get('payment_method')

    if status == 'paid' and order.status == 'pending':
        order.status = 'paid'
        order.payment_method = payment_method or 'cash'
        order.payment_time = datetime.now()

        if order.member_id:
            member = Member.query.get(order.member_id)
            if member:
                balance_before = member.balance
                if payment_method == 'balance':
                    if member.balance < order.actual_amount:
                        return error_response('余额不足')
                    member.balance = round(float(member.balance) - float(order.actual_amount), 2)

                    from app.models import MemberTransaction
                    trans = MemberTransaction(
                        member_id=member.id,
                        order_id=order.id,
                        type='consume',
                        amount=float(order.actual_amount),
                        balance_before=float(balance_before),
                        balance_after=float(member.balance),
                        description='余额支付消费'
                    )
                    db.session.add(trans)

                member.points += order.points_earned
                member.update_level()

                point_trans = MemberTransaction(
                    member_id=member.id,
                    order_id=order.id,
                    type='points',
                    points=order.points_earned,
                    description='消费获得积分'
                )
                db.session.add(point_trans)

    elif status == 'completed' and order.status == 'paid':
        order.status = 'completed'

    elif status == 'refunded' and order.status in ['paid', 'completed']:
        if order.status == 'refunded':
            return error_response('订单已退款')
        order.status = 'refunded'

        for item in order.order_items:
            product = Product.query.get(item.product_id)
            if product:
                stock_before = product.stock
                product.stock += item.quantity

                log = InventoryLog(
                    product_id=product.id,
                    operator_id=request.current_user.id,
                    type='in',
                    quantity=item.quantity,
                    stock_before=stock_before,
                    stock_after=product.stock,
                    reference_no=order.order_no,
                    remark='订单退款退货'
                )
                db.session.add(log)

        if order.member_id and order.points_earned > 0:
            member = Member.query.get(order.member_id)
            if member:
                member.points = max(0, member.points - order.points_earned)

                if order.payment_method == 'balance':
                    balance_before = member.balance
                    member.balance = round(float(member.balance) + float(order.actual_amount), 2)

                    from app.models import MemberTransaction
                    trans = MemberTransaction(
                        member_id=member.id,
                        order_id=order.id,
                        type='refund',
                        amount=float(order.actual_amount),
                        balance_before=float(balance_before),
                        balance_after=float(member.balance),
                        description='订单退款'
                    )
                    db.session.add(trans)

                point_trans = MemberTransaction(
                    member_id=member.id,
                    order_id=order.id,
                    type='points',
                    points=-order.points_earned,
                    description='订单退款扣除积分'
                )
                db.session.add(point_trans)

    else:
        return error_response('无效的状态变更')

    db.session.commit()
    return success_response(order.to_dict(include_items=True), '状态更新成功')


@order_bp.route('/<int:order_id>/refund', methods=['POST'])
@permission_required('order:refund')
def refund_order(order_id):
    return update_order_status(order_id)
