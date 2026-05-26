import os
import io
import pandas as pd
from flask import request, current_app
from sqlalchemy import or_
from app import db
from app.models import Product, Category, InventoryLog
from app.utils import success_response, error_response, paginate_response, permission_required, generate_product_code
from app.api import product_bp


@product_bp.route('', methods=['GET'])
@permission_required('product:view')
def get_products():
    """
    获取商品列表
    ---
    tags:
      - 商品管理
    summary: 获取商品列表
    parameters:
      - name: page
        in: query
        type: integer
      - name: per_page
        in: query
        type: integer
      - name: keyword
        in: query
        type: string
      - name: category_id
        in: query
        type: integer
      - name: status
        in: query
        type: integer
      - name: is_hot
        in: query
        type: integer
      - name: is_new
        in: query
        type: integer
    security:
      - Bearer: []
    responses:
      200:
        description: 获取成功
    """
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    keyword = request.args.get('keyword', '')
    category_id = request.args.get('category_id')
    status = request.args.get('status')
    is_hot = request.args.get('is_hot')
    is_new = request.args.get('is_new')
    barcode = request.args.get('barcode')

    query = Product.query.filter(Product.status == 1)

    if keyword:
        query = query.filter(
            or_(
                Product.name.like(f'%{keyword}%'),
                Product.product_code.like(f'%{keyword}%'),
                Product.barcode.like(f'%{keyword}%')
            )
        )
    if barcode:
        query = query.filter(Product.barcode == barcode)
    if category_id:
        cat_ids = [int(category_id)]
        children = Category.query.filter_by(parent_id=int(category_id)).all()
        cat_ids.extend([c.id for c in children])
        query = query.filter(Product.category_id.in_(cat_ids))
    if status:
        query = query.filter(Product.status == int(status))
    if is_hot:
        query = query.filter(Product.is_hot == int(is_hot))
    if is_new:
        query = query.filter(Product.is_new == int(is_new))

    query = query.order_by(Product.sort.asc(), Product.id.desc())
    data = paginate_response(query, page, per_page)
    data['items'] = [p.to_dict(include_category=True) for p in data['items']]
    return success_response(data)


@product_bp.route('/all', methods=['GET'])
@permission_required('product:view')
def get_all_products():
    products = Product.query.filter_by(status=1).order_by(Product.name).all()
    return success_response([p.to_dict() for p in products])


@product_bp.route('/<int:product_id>', methods=['GET'])
@permission_required('product:view')
def get_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return error_response('商品不存在')
    return success_response(product.to_dict(include_category=True))


@product_bp.route('', methods=['POST'])
@permission_required('product:create')
def create_product():
    data = request.get_json()

    if not data.get('name') or not data.get('price'):
        return error_response('商品名称和价格不能为空')

    product_code = data.get('product_code') or generate_product_code()

    if Product.query.filter_by(product_code=product_code).first():
        return error_response('商品编号已存在')

    if data.get('barcode') and Product.query.filter_by(barcode=data.get('barcode')).first():
        return error_response('条形码已存在')

    product = Product(
        product_code=product_code,
        barcode=data.get('barcode'),
        name=data.get('name'),
        category_id=data.get('category_id'),
        image=data.get('image'),
        images=data.get('images'),
        price=float(data.get('price')),
        member_price=float(data.get('member_price')) if data.get('member_price') else None,
        cost_price=float(data.get('cost_price')) if data.get('cost_price') else None,
        stock=int(data.get('stock', 0)),
        warning_stock=int(data.get('warning_stock', 10)),
        unit=data.get('unit', '件'),
        spec=data.get('spec'),
        description=data.get('description'),
        status=int(data.get('status', 1)),
        is_hot=int(data.get('is_hot', 0)),
        is_new=int(data.get('is_new', 0)),
        sort=int(data.get('sort', 0))
    )

    db.session.add(product)
    db.session.commit()

    if product.stock > 0:
        log = InventoryLog(
            product_id=product.id,
            operator_id=request.current_user.id,
            type='in',
            quantity=product.stock,
            stock_before=0,
            stock_after=product.stock,
            remark='初始库存'
        )
        db.session.add(log)
        db.session.commit()

    return success_response(product.to_dict(), '创建成功')


@product_bp.route('/<int:product_id>', methods=['PUT'])
@permission_required('product:edit')
def update_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return error_response('商品不存在')

    data = request.get_json()

    if 'product_code' in data and data['product_code'] != product.product_code:
        if Product.query.filter_by(product_code=data['product_code']).first():
            return error_response('商品编号已存在')
        product.product_code = data['product_code']

    if 'barcode' in data and data['barcode'] != product.barcode:
        if data['barcode'] and Product.query.filter_by(barcode=data['barcode']).first():
            return error_response('条形码已存在')
        product.barcode = data['barcode']

    update_fields = ['name', 'category_id', 'image', 'images', 'price', 'member_price',
                     'cost_price', 'warning_stock', 'unit', 'spec', 'description',
                     'status', 'is_hot', 'is_new', 'sort']
    for field in update_fields:
        if field in data:
            setattr(product, field, data[field] if data[field] else None)

    db.session.commit()
    return success_response(product.to_dict(), '更新成功')


@product_bp.route('/<int:product_id>', methods=['DELETE'])
@permission_required('product:delete')
def delete_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return error_response('商品不存在')

    product.status = 0
    db.session.commit()
    return success_response(None, '删除成功')


@product_bp.route('/import', methods=['POST'])
@permission_required('product:create')
def import_products():
    if 'file' not in request.files:
        return error_response('请上传文件')

    file = request.files['file']
    if file.filename == '':
        return error_response('请选择文件')

    ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''
    if ext not in current_app.config['ALLOWED_EXCEL_EXTENSIONS']:
        return error_response('只支持Excel文件')

    try:
        df = pd.read_excel(file)
        success_count = 0
        error_count = 0
        errors = []

        for index, row in df.iterrows():
            try:
                product_code = str(row.get('商品编号', '')).strip() or generate_product_code()
                name = str(row.get('商品名称', '')).strip()
                price = float(row.get('价格', 0))
                stock = int(row.get('库存', 0))

                if not name or price <= 0:
                    error_count += 1
                    errors.append(f'第{index+2}行: 商品名称或价格无效')
                    continue

                if Product.query.filter_by(product_code=product_code).first():
                    error_count += 1
                    errors.append(f'第{index+2}行: 商品编号已存在')
                    continue

                product = Product(
                    product_code=product_code,
                    barcode=str(row.get('条形码', '')).strip() or None,
                    name=name,
                    price=price,
                    member_price=float(row.get('会员价', 0)) if row.get('会员价') else None,
                    stock=stock,
                    unit=str(row.get('单位', '件')).strip(),
                    spec=str(row.get('规格', '')).strip() or None,
                    description=str(row.get('描述', '')).strip() or None,
                    status=1
                )
                db.session.add(product)
                success_count += 1
            except Exception as e:
                error_count += 1
                errors.append(f'第{index+2}行: {str(e)}')

        db.session.commit()
        return success_response({
            'success_count': success_count,
            'error_count': error_count,
            'errors': errors
        }, '导入完成')
    except Exception as e:
        db.session.rollback()
        return error_response(f'导入失败: {str(e)}')


@product_bp.route('/low-stock', methods=['GET'])
@permission_required('product:view')
def get_low_stock_products():
    products = Product.query.filter(
        Product.stock <= Product.warning_stock,
        Product.status == 1
    ).order_by(Product.stock.asc()).all()
    return success_response([p.to_dict(include_category=True) for p in products])
