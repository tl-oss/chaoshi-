from flask import request
from app import db
from app.models import User, Role
from app.utils import success_response, error_response, paginate_response, permission_required
from app.api import user_bp


@user_bp.route('', methods=['GET'])
@permission_required('user:view')
def get_users():
    """
    获取用户列表
    ---
    tags:
      - 用户管理
    summary: 获取用户列表
    parameters:
      - name: page
        in: query
        type: integer
        description: 页码
      - name: per_page
        in: query
        type: integer
        description: 每页数量
      - name: keyword
        in: query
        type: string
        description: 搜索关键词
      - name: status
        in: query
        type: integer
        description: 状态
    security:
      - Bearer: []
    responses:
      200:
        description: 获取成功
    """
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    keyword = request.args.get('keyword', '')
    status = request.args.get('status')

    query = User.query
    if keyword:
        query = query.filter(
            (User.username.like(f'%{keyword}%')) |
            (User.real_name.like(f'%{keyword}%')) |
            (User.phone.like(f'%{keyword}%')) |
            (User.email.like(f'%{keyword}%'))
        )
    if status:
        query = query.filter(User.status == int(status))

    query = query.order_by(User.id.desc())
    data = paginate_response(query, page, per_page)
    data['items'] = [user.to_dict(include_roles=True) for user in data['items']]
    return success_response(data)


@user_bp.route('/<int:user_id>', methods=['GET'])
@permission_required('user:view')
def get_user(user_id):
    """
    获取用户详情
    ---
    tags:
      - 用户管理
    summary: 获取用户详情
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
        description: 用户ID
    security:
      - Bearer: []
    responses:
      200:
        description: 获取成功
    """
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在')
    return success_response(user.to_dict(include_roles=True))


@user_bp.route('', methods=['POST'])
@permission_required('user:create')
def create_user():
    """
    创建用户
    ---
    tags:
      - 用户管理
    summary: 创建新用户
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
            password:
              type: string
            real_name:
              type: string
            phone:
              type: string
            email:
              type: string
            role_ids:
              type: array
              items:
                type: integer
    security:
      - Bearer: []
    responses:
      200:
        description: 创建成功
    """
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    real_name = data.get('real_name')
    phone = data.get('phone')
    email = data.get('email')
    role_ids = data.get('role_ids', [])

    if not username or not password:
        return error_response('用户名和密码不能为空')

    if User.query.filter_by(username=username).first():
        return error_response('用户名已存在')

    if phone and User.query.filter_by(phone=phone).first():
        return error_response('手机号已存在')

    if email and User.query.filter_by(email=email).first():
        return error_response('邮箱已存在')

    user = User(
        username=username,
        real_name=real_name,
        phone=phone,
        email=email,
        status=1
    )
    user.password = password

    if role_ids:
        roles = Role.query.filter(Role.id.in_(role_ids)).all()
        user.roles = roles

    db.session.add(user)
    db.session.commit()
    return success_response(user.to_dict(), '创建成功')


@user_bp.route('/<int:user_id>', methods=['PUT'])
@permission_required('user:edit')
def update_user(user_id):
    """
    更新用户
    ---
    tags:
      - 用户管理
    summary: 更新用户信息
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
      - name: body
        in: body
        required: true
        schema:
          type: object
    security:
      - Bearer: []
    responses:
      200:
        description: 更新成功
    """
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在')

    data = request.get_json()

    if 'username' in data and data['username'] != user.username:
        if User.query.filter_by(username=data['username']).first():
            return error_response('用户名已存在')
        user.username = data['username']

    if 'password' in data and data['password']:
        user.password = data['password']

    if 'phone' in data and data['phone'] != user.phone:
        if User.query.filter_by(phone=data['phone']).first():
            return error_response('手机号已存在')
        user.phone = data['phone']

    if 'email' in data and data['email'] != user.email:
        if User.query.filter_by(email=data['email']).first():
            return error_response('邮箱已存在')
        user.email = data['email']

    if 'real_name' in data:
        user.real_name = data['real_name']

    if 'status' in data:
        user.status = data['status']

    if 'role_ids' in data:
        roles = Role.query.filter(Role.id.in_(data['role_ids'])).all()
        user.roles = roles

    db.session.commit()
    return success_response(user.to_dict(), '更新成功')


@user_bp.route('/<int:user_id>', methods=['DELETE'])
@permission_required('user:delete')
def delete_user(user_id):
    """
    删除用户
    ---
    tags:
      - 用户管理
    summary: 删除用户
    parameters:
      - name: user_id
        in: path
        type: integer
        required: true
    security:
      - Bearer: []
    responses:
      200:
        description: 删除成功
    """
    user = User.query.get(user_id)
    if not user:
        return error_response('用户不存在')

    if user.username == 'admin':
        return error_response('不能删除超级管理员')

    db.session.delete(user)
    db.session.commit()
    return success_response(None, '删除成功')


@user_bp.route('/roles', methods=['GET'])
@permission_required('user:view')
def get_roles():
    """
    获取角色列表
    ---
    tags:
      - 用户管理
    summary: 获取所有角色
    security:
      - Bearer: []
    responses:
      200:
        description: 获取成功
    """
    roles = Role.query.all()
    return success_response([role.to_dict(include_permissions=True) for role in roles])
