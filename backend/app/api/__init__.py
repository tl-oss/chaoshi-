from flask import Blueprint

auth_bp = Blueprint('auth', __name__)
user_bp = Blueprint('user', __name__)
product_bp = Blueprint('product', __name__)
category_bp = Blueprint('category', __name__)
order_bp = Blueprint('order', __name__)
member_bp = Blueprint('member', __name__)
inventory_bp = Blueprint('inventory', __name__)
statistics_bp = Blueprint('statistics', __name__)
cashier_bp = Blueprint('cashier', __name__)
upload_bp = Blueprint('upload', __name__)

from app.api import auth, user, product, category, order, member, inventory, statistics, cashier, upload

__all__ = [
    'auth_bp', 'user_bp', 'product_bp', 'category_bp',
    'order_bp', 'member_bp', 'inventory_bp', 'statistics_bp',
    'cashier_bp', 'upload_bp'
]
