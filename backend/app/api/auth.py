from datetime import datetime
from flask import request, jsonify, current_app
from flask_jwt_extended import create_access_token, create_refresh_token, jwt_required, get_jwt_identity
from app import db
from app.models import User
from app.utils import success_response, error_response, login_required, generate_captcha
from app.api import auth_bp

_captcha_cache = {}


@auth_bp.route('/captcha', methods=['GET'])
def get_captcha():
    """
    获取图形验证码
    ---
    tags:
      - 认证
    summary: 获取图形验证码
    responses:
      200:
        description: 成功获取验证码
    """
    import uuid
    code, image = generate_captcha()
    key = str(uuid.uuid4())
    _captcha_cache[key] = {
        'code': code.lower(),
        'expire': datetime.now().timestamp() + 300
    }
    current_app.logger.debug(f'生成验证码: key={key}, code={code}')
    return success_response({
        'captcha_key': key,
        'captcha_image': image
    })


def _verify_captcha(key, code):
    if not key or not code:
        return False
    captcha = _captcha_cache.get(key)
    if not captcha:
        current_app.logger.warning(f'验证码key不存在: {key}')
        return False
    if captcha['expire'] < datetime.now().timestamp():
        del _captcha_cache[key]
        current_app.logger.warning(f'验证码已过期: {key}')
        return False
    if captcha['code'] != code.lower():
        current_app.logger.warning(f'验证码不匹配: 期望={captcha["code"]}, 实际={code.lower()}')
        return False
    del _captcha_cache[key]
    return True


@auth_bp.route('/login', methods=['POST'])
def login():
    """
    用户登录
    ---
    tags:
      - 认证
    summary: 用户登录
    parameters:
      - name: body
        in: body
        required: true
        schema:
          type: object
          properties:
            username:
              type: string
              description: 用户名
            password:
              type: string
              description: 密码
            captcha_key:
              type: string
              description: 验证码key
            captcha_code:
              type: string
              description: 验证码
    responses:
      200:
        description: 登录成功
    """
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    captcha_key = data.get('captcha_key', '')
    captcha_code = data.get('captcha_code', '')

    current_app.logger.info(f'登录请求: username={username}, has_captcha_key={bool(captcha_key)}, captcha_code={captcha_code}')

    if not username or not password:
        current_app.logger.warning('登录失败: 用户名或密码为空')
        return error_response('用户名和密码不能为空')

    skip_captcha = current_app.config.get('SKIP_CAPTCHA', False)
    if not skip_captcha and not _verify_captcha(captcha_key, captcha_code):
        return error_response('验证码错误或已过期')

    user = User.query.filter(
        (User.username == username) |
        (User.phone == username) |
        (User.email == username)
    ).first()

    if not user:
        current_app.logger.warning(f'登录失败: 用户不存在 - {username}')
        return error_response('用户不存在')

    if not user.verify_password(password):
        current_app.logger.warning(f'登录失败: 密码错误 - {username}')
        return error_response('密码错误')

    if user.status != 1:
        current_app.logger.warning(f'登录失败: 账号已禁用 - {username}')
        return error_response('账号已被禁用')

    user.last_login_at = datetime.now()
    user.last_login_ip = request.remote_addr
    db.session.commit()

    access_token = create_access_token(identity=user.id)
    refresh_token = create_refresh_token(identity=user.id)

    user_dict = user.to_dict(include_roles=True)
    current_app.logger.info(f'登录成功: {username}, roles={[r.get("code") for r in user_dict.get("roles", [])]}')

    return success_response({
        'access_token': access_token,
        'refresh_token': refresh_token,
        'user': user_dict
    }, '登录成功')


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    """
    用户登出
    ---
    tags:
      - 认证
    summary: 用户登出
    security:
      - Bearer: []
    responses:
      200:
        description: 登出成功
    """
    return success_response(None, '登出成功')


@auth_bp.route('/refresh', methods=['POST'])
@jwt_required(refresh=True)
def refresh_token():
    """
    刷新Token
    ---
    tags:
      - 认证
    summary: 刷新访问令牌
    security:
      - Bearer: []
    responses:
      200:
        description: 刷新成功
    """
    current_user_id = get_jwt_identity()
    access_token = create_access_token(identity=current_user_id)
    return success_response({
        'access_token': access_token
    })


@auth_bp.route('/userinfo', methods=['GET'])
@login_required
def get_userinfo():
    """
    获取当前用户信息
    ---
    tags:
      - 认证
    summary: 获取当前登录用户信息
    security:
      - Bearer: []
    responses:
      200:
        description: 获取成功
    """
    user = request.current_user
    return success_response(user.to_dict(include_roles=True))
