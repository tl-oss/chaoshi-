from flask import Flask, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from app.config import config

db = SQLAlchemy()
jwt = JWTManager()


def create_app(config_name='default'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    CORS(app, resources={r"/api/*": {"origins": app.config['CORS_ORIGINS']}})

    db.init_app(app)
    jwt.init_app(app)

    app.config['SWAGGER'] = {
        "title": "超市商场管理系统 API",
        "description": "Python 超市商场管理系统 RESTful API 文档",
        "version": "1.0.0",
        "termsOfService": "",
        "securityDefinitions": {
            "Bearer": {
                "type": "apiKey",
                "name": "Authorization",
                "in": "header",
                "description": "JWT Authorization header using the Bearer scheme. Example: 'Bearer {token}'"
            }
        },
        "security": [{"Bearer": []}],
        "swagger_ui": True,
        "specs_route": "/apidocs/"
    }

    try:
        from flasgger import Swagger
        Swagger(app)
    except Exception as e:
        app.logger.info(f"Flasgger 初始化失败: {e}")

    @app.route('/api/health')
    def health_check():
        return jsonify({
            'code': 200,
            'message': 'success',
            'data': {
                'status': 'ok',
                'service': 'supermarket-management-system'
            }
        })

    @jwt.expired_token_loader
    def expired_token_callback(jwt_header, jwt_payload):
        return jsonify({
            'code': 401,
            'message': 'Token已过期',
            'data': None
        }), 401

    @jwt.invalid_token_loader
    def invalid_token_callback(error):
        return jsonify({
            'code': 401,
            'message': '无效的Token',
            'data': None
        }), 401

    @jwt.unauthorized_loader
    def missing_token_callback(error):
        return jsonify({
            'code': 401,
            'message': '缺少Token',
            'data': None
        }), 401

    from app.api.auth import auth_bp
    from app.api.user import user_bp
    from app.api.product import product_bp
    from app.api.category import category_bp
    from app.api.order import order_bp
    from app.api.member import member_bp
    from app.api.inventory import inventory_bp
    from app.api.statistics import statistics_bp
    from app.api.cashier import cashier_bp
    from app.api.upload import upload_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(user_bp, url_prefix='/api/users')
    app.register_blueprint(product_bp, url_prefix='/api/products')
    app.register_blueprint(category_bp, url_prefix='/api/categories')
    app.register_blueprint(order_bp, url_prefix='/api/orders')
    app.register_blueprint(member_bp, url_prefix='/api/members')
    app.register_blueprint(inventory_bp, url_prefix='/api/inventory')
    app.register_blueprint(statistics_bp, url_prefix='/api/statistics')
    app.register_blueprint(cashier_bp, url_prefix='/api/cashier')
    app.register_blueprint(upload_bp, url_prefix='/api/upload')

    return app
