from flask import request
from app import db
from app.models import Category
from app.utils import success_response, error_response, permission_required
from app.api import category_bp


def _build_category_tree(categories, parent_id=None):
    tree = []
    for cat in categories:
        if cat.parent_id == parent_id:
            children = _build_category_tree(categories, cat.id)
            cat_dict = cat.to_dict()
            if children:
                cat_dict['children'] = children
            tree.append(cat_dict)
    return tree


@category_bp.route('/tree', methods=['GET'])
@permission_required('product:view')
def get_category_tree():
    categories = Category.query.filter_by(status=1).order_by(Category.sort.asc(), Category.id.asc()).all()
    tree = _build_category_tree(categories)
    return success_response(tree)


@category_bp.route('', methods=['GET'])
@permission_required('product:view')
def get_categories():
    parent_id = request.args.get('parent_id')
    keyword = request.args.get('keyword', '')

    query = Category.query
    if parent_id is not None:
        if parent_id == '0':
            query = query.filter(Category.parent_id.is_(None))
        else:
            query = query.filter(Category.parent_id == int(parent_id))
    if keyword:
        query = query.filter(Category.name.like(f'%{keyword}%'))

    categories = query.order_by(Category.sort.asc(), Category.id.asc()).all()
    return success_response([cat.to_dict() for cat in categories])


@category_bp.route('/<int:category_id>', methods=['GET'])
@permission_required('product:view')
def get_category(category_id):
    category = Category.query.get(category_id)
    if not category:
        return error_response('分类不存在')
    return success_response(category.to_dict())


@category_bp.route('', methods=['POST'])
@permission_required('product:create')
def create_category():
    data = request.get_json()
    name = data.get('name')
    code = data.get('code')

    if not name or not code:
        return error_response('分类名称和编码不能为空')

    if Category.query.filter_by(code=code).first():
        return error_response('分类编码已存在')

    parent_id = data.get('parent_id')
    level = 1
    if parent_id:
        parent = Category.query.get(parent_id)
        if not parent:
            return error_response('父分类不存在')
        level = parent.level + 1

    category = Category(
        name=name,
        code=code,
        parent_id=parent_id,
        level=level,
        sort=int(data.get('sort', 0)),
        icon=data.get('icon'),
        description=data.get('description'),
        status=int(data.get('status', 1))
    )

    db.session.add(category)
    db.session.commit()
    return success_response(category.to_dict(), '创建成功')


@category_bp.route('/<int:category_id>', methods=['PUT'])
@permission_required('product:edit')
def update_category(category_id):
    category = Category.query.get(category_id)
    if not category:
        return error_response('分类不存在')

    data = request.get_json()

    if 'code' in data and data['code'] != category.code:
        if Category.query.filter_by(code=data['code']).first():
            return error_response('分类编码已存在')
        category.code = data['code']

    if 'name' in data:
        category.name = data['name']

    if 'parent_id' in data:
        new_parent_id = data['parent_id']
        if new_parent_id == category.id:
            return error_response('不能将自己设为父分类')
        if new_parent_id:
            parent = Category.query.get(new_parent_id)
            if not parent:
                return error_response('父分类不存在')
            category.parent_id = new_parent_id
            category.level = parent.level + 1
        else:
            category.parent_id = None
            category.level = 1

    update_fields = ['sort', 'icon', 'description', 'status']
    for field in update_fields:
        if field in data:
            setattr(category, field, data[field])

    db.session.commit()
    return success_response(category.to_dict(), '更新成功')


@category_bp.route('/<int:category_id>', methods=['DELETE'])
@permission_required('product:delete')
def delete_category(category_id):
    category = Category.query.get(category_id)
    if not category:
        return error_response('分类不存在')

    children = Category.query.filter_by(parent_id=category_id).first()
    if children:
        return error_response('请先删除子分类')

    if category.products.count() > 0:
        return error_response('该分类下还有商品，不能删除')

    db.session.delete(category)
    db.session.commit()
    return success_response(None, '删除成功')
