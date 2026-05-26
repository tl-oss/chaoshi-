from datetime import datetime
from flask import request
from sqlalchemy import func
from app import db
from app.models import InventoryLog, Product
from app.utils import success_response, error_response, paginate_response, permission_required
from app.api import inventory_bp


@inventory_bp.route('/logs', methods=['GET'])
@permission_required('inventory:manage')
def get_inventory_logs():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    product_id = request.args.get('product_id')
    log_type = request.args.get('type')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    query = InventoryLog.query

    if product_id:
        query = query.filter_by(product_id=int(product_id))
    if log_type:
        query = query.filter_by(type=log_type)
    if start_date:
        query = query.filter(InventoryLog.created_at >= datetime.strptime(start_date, '%Y-%m-%d'))
    if end_date:
        query = query.filter(InventoryLog.created_at <= datetime.strptime(end_date, '%Y-%m-%d 23:59:59'))

    query = query.order_by(InventoryLog.id.desc())
    data = paginate_response(query, page, per_page)
    data['items'] = [log.to_dict(include_product=True, include_operator=True) for log in data['items']]
    return success_response(data)


@inventory_bp.route('/in', methods=['POST'])
@permission_required('inventory:manage')
def stock_in():
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = int(data.get('quantity', 0))
    unit_price = float(data.get('unit_price', 0))
    remark = data.get('remark', '')
    reference_no = data.get('reference_no')

    if not product_id or quantity <= 0:
        return error_response('商品ID和数量不能为空')

    product = Product.query.get(product_id)
    if not product:
        return error_response('商品不存在')

    stock_before = product.stock
    product.stock += quantity
    total_amount = round(quantity * unit_price, 2)

    log = InventoryLog(
        product_id=product_id,
        operator_id=request.current_user.id,
        type='in',
        quantity=quantity,
        stock_before=stock_before,
        stock_after=product.stock,
        unit_price=unit_price,
        total_amount=total_amount,
        reference_no=reference_no,
        remark=remark or '采购入库'
    )

    db.session.add(log)
    db.session.commit()

    return success_response({
        'log': log.to_dict(include_product=True),
        'product': product.to_dict()
    }, '入库成功')


@inventory_bp.route('/out', methods=['POST'])
@permission_required('inventory:manage')
def stock_out():
    data = request.get_json()
    product_id = data.get('product_id')
    quantity = int(data.get('quantity', 0))
    remark = data.get('remark', '')
    reference_no = data.get('reference_no')

    if not product_id or quantity <= 0:
        return error_response('商品ID和数量不能为空')

    product = Product.query.get(product_id)
    if not product:
        return error_response('商品不存在')

    if product.stock < quantity:
        return error_response('库存不足')

    stock_before = product.stock
    product.stock -= quantity

    log = InventoryLog(
        product_id=product_id,
        operator_id=request.current_user.id,
        type='out',
        quantity=-quantity,
        stock_before=stock_before,
        stock_after=product.stock,
        reference_no=reference_no,
        remark=remark or '出库'
    )

    db.session.add(log)
    db.session.commit()

    return success_response({
        'log': log.to_dict(include_product=True),
        'product': product.to_dict()
    }, '出库成功')


@inventory_bp.route('/adjust', methods=['POST'])
@permission_required('inventory:manage')
def stock_adjust():
    data = request.get_json()
    product_id = data.get('product_id')
    new_stock = int(data.get('new_stock', 0))
    remark = data.get('remark', '')

    if not product_id or new_stock < 0:
        return error_response('商品ID和新库存不能为空')

    product = Product.query.get(product_id)
    if not product:
        return error_response('商品不存在')

    stock_before = product.stock
    quantity = new_stock - stock_before
    product.stock = new_stock

    log = InventoryLog(
        product_id=product_id,
        operator_id=request.current_user.id,
        type='adjust',
        quantity=quantity,
        stock_before=stock_before,
        stock_after=product.stock,
        remark=remark or '库存调整'
    )

    db.session.add(log)
    db.session.commit()

    return success_response({
        'log': log.to_dict(include_product=True),
        'product': product.to_dict()
    }, '调整成功')


@inventory_bp.route('/statistics', methods=['GET'])
@permission_required('inventory:manage')
def get_inventory_statistics():
    total_products = Product.query.filter_by(status=1).count()
    low_stock_products = Product.query.filter(
        Product.stock <= Product.warning_stock,
        Product.status == 1
    ).count()
    total_stock_value = db.session.query(
        func.sum(Product.stock * Product.cost_price)
    ).filter(Product.status == 1).scalar() or 0

    today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_in = db.session.query(
        func.sum(InventoryLog.total_amount)
    ).filter(
        InventoryLog.type == 'in',
        InventoryLog.created_at >= today_start
    ).scalar() or 0

    today_out = db.session.query(
        func.sum(InventoryLog.quantity * Product.price)
    ).join(Product).filter(
        InventoryLog.type == 'order',
        InventoryLog.created_at >= today_start
    ).scalar() or 0

    return success_response({
        'total_products': total_products,
        'low_stock_products': low_stock_products,
        'total_stock_value': float(total_stock_value),
        'today_in_amount': float(today_in),
        'today_out_amount': float(today_out)
    })
