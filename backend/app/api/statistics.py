from datetime import datetime, timedelta
from flask import request
from sqlalchemy import func, case
from app import db
from app.models import Order, OrderItem, Product, Member, InventoryLog
from app.utils import success_response, permission_required
from app.api import statistics_bp


@statistics_bp.route('/overview', methods=['GET'])
@permission_required('statistics:view')
def get_overview():
    today = datetime.now().date()
    today_start = datetime.combine(today, datetime.min.time())

    today_orders = Order.query.filter(
        Order.created_at >= today_start,
        Order.status.in_(['paid', 'completed'])
    ).count()

    today_sales = db.session.query(
        func.sum(Order.actual_amount)
    ).filter(
        Order.created_at >= today_start,
        Order.status.in_(['paid', 'completed'])
    ).scalar() or 0

    total_products = Product.query.filter_by(status=1).count()
    total_members = Member.query.filter_by(status=1).count()

    month_start = datetime(today.year, today.month, 1)
    month_orders = Order.query.filter(
        Order.created_at >= month_start,
        Order.status.in_(['paid', 'completed'])
    ).count()

    month_sales = db.session.query(
        func.sum(Order.actual_amount)
    ).filter(
        Order.created_at >= month_start,
        Order.status.in_(['paid', 'completed'])
    ).scalar() or 0

    low_stock_count = Product.query.filter(
        Product.stock <= Product.warning_stock,
        Product.status == 1
    ).count()

    return success_response({
        'today_orders': today_orders,
        'today_sales': float(today_sales),
        'month_orders': month_orders,
        'month_sales': float(month_sales),
        'total_products': total_products,
        'total_members': total_members,
        'low_stock_count': low_stock_count
    })


@statistics_bp.route('/sales-trend', methods=['GET'])
@permission_required('statistics:view')
def get_sales_trend():
    period = request.args.get('period', 'day')
    days = int(request.args.get('days', 7))

    end_date = datetime.now().date() + timedelta(days=1)
    start_date = end_date - timedelta(days=days)

    date_format = func.date_format(Order.created_at, '%Y-%m-%d')
    if period == 'month':
        date_format = func.date_format(Order.created_at, '%Y-%m')
    elif period == 'year':
        date_format = func.date_format(Order.created_at, '%Y')

    sales_data = db.session.query(
        date_format.label('date'),
        func.sum(Order.actual_amount).label('amount'),
        func.count(Order.id).label('count')
    ).filter(
        Order.created_at >= start_date,
        Order.created_at < end_date,
        Order.status.in_(['paid', 'completed'])
    ).group_by('date').order_by('date').all()

    return success_response([{
        'date': row.date,
        'amount': float(row.amount or 0),
        'count': row.count or 0
    } for row in sales_data])


@statistics_bp.route('/hot-products', methods=['GET'])
@permission_required('statistics:view')
def get_hot_products():
    limit = int(request.args.get('limit', 10))

    hot_products = db.session.query(
        Product.id,
        Product.name,
        Product.image,
        func.sum(OrderItem.quantity).label('quantity'),
        func.sum(OrderItem.subtotal).label('amount')
    ).join(OrderItem, OrderItem.product_id == Product.id
    ).join(Order, Order.id == OrderItem.order_id
    ).filter(
        Order.status.in_(['paid', 'completed'])
    ).group_by(Product.id
    ).order_by(func.sum(OrderItem.quantity).desc()
    ).limit(limit).all()

    return success_response([{
        'id': p.id,
        'name': p.name,
        'image': p.image,
        'quantity': p.quantity or 0,
        'amount': float(p.amount or 0)
    } for p in hot_products])


@statistics_bp.route('/sales-by-category', methods=['GET'])
@permission_required('statistics:view')
def get_sales_by_category():
    from app.models import Category

    sales_by_category = db.session.query(
        Category.id,
        Category.name,
        func.sum(OrderItem.subtotal).label('amount')
    ).join(Product, Product.category_id == Category.id
    ).join(OrderItem, OrderItem.product_id == Product.id
    ).join(Order, Order.id == OrderItem.order_id
    ).filter(
        Order.status.in_(['paid', 'completed'])
    ).group_by(Category.id
    ).order_by(func.sum(OrderItem.subtotal).desc()).all()

    total = sum(float(row.amount or 0) for row in sales_by_category)

    return success_response([{
        'id': c.id,
        'name': c.name,
        'amount': float(c.amount or 0),
        'percentage': round(float(c.amount or 0) / total * 100 if total > 0 else 0, 2)
    } for c in sales_by_category])


@statistics_bp.route('/member-growth', methods=['GET'])
@permission_required('statistics:view')
def get_member_growth():
    days = int(request.args.get('days', 7))
    end_date = datetime.now().date() + timedelta(days=1)
    start_date = end_date - timedelta(days=days)

    growth_data = db.session.query(
        func.date_format(Member.created_at, '%Y-%m-%d').label('date'),
        func.count(Member.id).label('count')
    ).filter(
        Member.created_at >= start_date,
        Member.created_at < end_date
    ).group_by('date').order_by('date').all()

    total_members = Member.query.filter_by(status=1).count()

    return success_response({
        'total': total_members,
        'data': [{
            'date': row.date,
            'count': row.count or 0
        } for row in growth_data]
    })


@statistics_bp.route('/payment-methods', methods=['GET'])
@permission_required('statistics:view')
def get_payment_methods():
    payment_data = db.session.query(
        Order.payment_method,
        func.sum(Order.actual_amount).label('amount'),
        func.count(Order.id).label('count')
    ).filter(
        Order.status.in_(['paid', 'completed']),
        Order.payment_method.isnot(None)
    ).group_by(Order.payment_method).all()

    payment_map = {
        'cash': '现金',
        'wechat': '微信支付',
        'alipay': '支付宝',
        'balance': '余额支付'
    }

    return success_response([{
        'method': p.payment_method,
        'name': payment_map.get(p.payment_method, p.payment_method),
        'amount': float(p.amount or 0),
        'count': p.count or 0
    } for p in payment_data])
