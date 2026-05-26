from functools import wraps
from flask import request
from flask_jwt_extended import get_jwt_identity, verify_jwt_in_request
from app.models import User
from app.utils.response import error_response


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user_id = get_jwt_identity()
            user = User.query.get(current_user_id)
            if not user:
                return error_response('用户不存在', 401)
            if user.status != 1:
                return error_response('账号已被禁用', 401)
            request.current_user = user
            return fn(*args, **kwargs)
        except Exception as e:
            return error_response('请先登录', 401)
    return wrapper


def permission_required(permission_code):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
                current_user_id = get_jwt_identity()
                user = User.query.get(current_user_id)
                if not user:
                    return error_response('用户不存在', 401)
                if user.status != 1:
                    return error_response('账号已被禁用', 401)
                if not user.has_role('super_admin') and not user.has_permission(permission_code):
                    return error_response('没有权限访问', 403)
                request.current_user = user
                return fn(*args, **kwargs)
            except Exception as e:
                return error_response('请先登录', 401)
        return wrapper
    return decorator


def role_required(role_code):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            try:
                verify_jwt_in_request()
                current_user_id = get_jwt_identity()
                user = User.query.get(current_user_id)
                if not user:
                    return error_response('用户不存在', 401)
                if user.status != 1:
                    return error_response('账号已被禁用', 401)
                if not user.has_role(role_code) and not user.has_role('super_admin'):
                    return error_response('没有权限访问', 403)
                request.current_user = user
                return fn(*args, **kwargs)
            except Exception as e:
                return error_response('请先登录', 401)
        return wrapper
    return decorator
