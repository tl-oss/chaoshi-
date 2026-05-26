from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

user_roles = db.Table(
    'user_roles',
    db.Column('user_id', db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    db.Column('role_id', db.Integer, db.ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
    comment='用户角色关联表'
)

role_permissions = db.Table(
    'role_permissions',
    db.Column('role_id', db.Integer, db.ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True),
    db.Column('permission_id', db.Integer, db.ForeignKey('permissions.id', ondelete='CASCADE'), primary_key=True),
    comment='角色权限关联表'
)


class Permission(db.Model):
    __tablename__ = 'permissions'
    __table_args__ = {'comment': '权限表'}

    id = db.Column(db.Integer, primary_key=True, comment='权限ID')
    name = db.Column(db.String(50), unique=True, nullable=False, comment='权限名称')
    code = db.Column(db.String(100), unique=True, nullable=False, comment='权限标识')
    description = db.Column(db.String(255), comment='权限描述')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'description': self.description
        }


class Role(db.Model):
    __tablename__ = 'roles'
    __table_args__ = {'comment': '角色表'}

    id = db.Column(db.Integer, primary_key=True, comment='角色ID')
    name = db.Column(db.String(50), unique=True, nullable=False, comment='角色名称')
    code = db.Column(db.String(100), unique=True, nullable=False, comment='角色标识')
    description = db.Column(db.String(255), comment='角色描述')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    permissions = db.relationship('Permission', secondary=role_permissions, backref='roles', lazy='dynamic')
    users = db.relationship('User', secondary=user_roles, backref='roles', lazy='dynamic')

    def to_dict(self, include_permissions=False):
        data = {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'description': self.description
        }
        if include_permissions:
            data['permissions'] = [p.to_dict() for p in self.permissions]
        return data

    @staticmethod
    def init_roles():
        roles_data = [
            {'name': '超级管理员', 'code': 'super_admin', 'description': '拥有所有权限'},
            {'name': '店长', 'code': 'store_manager', 'description': '管理门店日常运营'},
            {'name': '收银员', 'code': 'cashier', 'description': '收银和订单处理'},
            {'name': '仓库管理员', 'code': 'warehouse', 'description': '管理库存和商品'}
        ]

        permissions_data = [
            {'name': '查看用户', 'code': 'user:view', 'description': '查看用户列表'},
            {'name': '创建用户', 'code': 'user:create', 'description': '创建新用户'},
            {'name': '编辑用户', 'code': 'user:edit', 'description': '编辑用户信息'},
            {'name': '删除用户', 'code': 'user:delete', 'description': '删除用户'},
            {'name': '查看商品', 'code': 'product:view', 'description': '查看商品列表'},
            {'name': '创建商品', 'code': 'product:create', 'description': '创建新商品'},
            {'name': '编辑商品', 'code': 'product:edit', 'description': '编辑商品信息'},
            {'name': '删除商品', 'code': 'product:delete', 'description': '删除商品'},
            {'name': '查看订单', 'code': 'order:view', 'description': '查看订单列表'},
            {'name': '创建订单', 'code': 'order:create', 'description': '创建新订单'},
            {'name': '编辑订单', 'code': 'order:edit', 'description': '编辑订单状态'},
            {'name': '退款订单', 'code': 'order:refund', 'description': '订单退款'},
            {'name': '收银', 'code': 'cashier:operate', 'description': '收银台操作'},
            {'name': '库存管理', 'code': 'inventory:manage', 'description': '管理库存'},
            {'name': '查看统计', 'code': 'statistics:view', 'description': '查看统计数据'},
            {'name': '会员管理', 'code': 'member:manage', 'description': '管理会员'}
        ]

        for p_data in permissions_data:
            if not Permission.query.filter_by(code=p_data['code']).first():
                permission = Permission(**p_data)
                db.session.add(permission)
        db.session.commit()

        role_permissions_map = {
            'super_admin': [p['code'] for p in permissions_data],
            'store_manager': ['user:view', 'product:view', 'product:edit', 'order:view', 'order:edit',
                              'order:refund', 'inventory:manage', 'statistics:view', 'member:manage'],
            'cashier': ['product:view', 'order:view', 'order:create', 'cashier:operate', 'member:manage'],
            'warehouse': ['product:view', 'product:create', 'product:edit', 'inventory:manage']
        }

        for r_data in roles_data:
            role = Role.query.filter_by(code=r_data['code']).first()
            if not role:
                role = Role(**r_data)
                db.session.add(role)
                db.session.flush()

            perms = role_permissions_map.get(r_data['code'], [])
            for p_code in perms:
                perm = Permission.query.filter_by(code=p_code).first()
                if perm and perm not in role.permissions:
                    role.permissions.append(perm)
        db.session.commit()


class User(db.Model):
    __tablename__ = 'users'
    __table_args__ = {'comment': '用户表'}

    id = db.Column(db.Integer, primary_key=True, comment='用户ID')
    username = db.Column(db.String(50), unique=True, nullable=False, index=True, comment='用户名')
    email = db.Column(db.String(100), unique=True, index=True, comment='邮箱')
    phone = db.Column(db.String(20), unique=True, index=True, comment='手机号')
    password_hash = db.Column(db.String(255), nullable=False, comment='密码哈希')
    real_name = db.Column(db.String(50), comment='真实姓名')
    avatar = db.Column(db.String(255), comment='头像URL')
    status = db.Column(db.Integer, default=1, comment='状态: 1-启用, 0-禁用')
    last_login_at = db.Column(db.DateTime, comment='最后登录时间')
    last_login_ip = db.Column(db.String(50), comment='最后登录IP')
    created_at = db.Column(db.DateTime, default=datetime.now, index=True, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    orders = db.relationship('Order', backref='user', lazy='dynamic')
    inventory_logs = db.relationship('InventoryLog', backref='operator', lazy='dynamic')

    @property
    def password(self):
        raise AttributeError('password is not a readable attribute')

    @password.setter
    def password(self, password):
        self.password_hash = generate_password_hash(password)

    def verify_password(self, password):
        return check_password_hash(self.password_hash, password)

    def has_role(self, role_code):
        return self.roles.filter_by(code=role_code).first() is not None

    def has_permission(self, permission_code):
        for role in self.roles:
            if role.permissions.filter_by(code=permission_code).first():
                return True
        return False

    def to_dict(self, include_roles=False):
        data = {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'phone': self.phone,
            'real_name': self.real_name,
            'avatar': self.avatar,
            'status': self.status,
            'last_login_at': self.last_login_at.strftime('%Y-%m-%d %H:%M:%S') if self.last_login_at else None,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        if include_roles:
            data['roles'] = [r.to_dict() for r in self.roles]
            data['permissions'] = list(set(
                [p.code for role in self.roles for p in role.permissions]
            ))
        return data

    @staticmethod
    def init_admin():
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@supermarket.com',
                phone='13800138000',
                real_name='超级管理员',
                status=1
            )
            admin.password = 'admin123'
            db.session.add(admin)

            super_admin_role = Role.query.filter_by(code='super_admin').first()
            if super_admin_role:
                admin.roles.append(super_admin_role)

        manager = User.query.filter_by(username='manager').first()
        if not manager:
            manager = User(
                username='manager',
                email='manager@supermarket.com',
                phone='13800138001',
                real_name='张店长',
                status=1
            )
            manager.password = '123456'
            db.session.add(manager)

            manager_role = Role.query.filter_by(code='store_manager').first()
            if manager_role:
                manager.roles.append(manager_role)

        cashier = User.query.filter_by(username='cashier').first()
        if not cashier:
            cashier = User(
                username='cashier',
                email='cashier@supermarket.com',
                phone='13800138002',
                real_name='李收银员',
                status=1
            )
            cashier.password = '123456'
            db.session.add(cashier)

            cashier_role = Role.query.filter_by(code='cashier').first()
            if cashier_role:
                cashier.roles.append(cashier_role)

        warehouse = User.query.filter_by(username='warehouse').first()
        if not warehouse:
            warehouse = User(
                username='warehouse',
                email='warehouse@supermarket.com',
                phone='13800138003',
                real_name='王库管',
                status=1
            )
            warehouse.password = '123456'
            db.session.add(warehouse)

            warehouse_role = Role.query.filter_by(code='warehouse').first()
            if warehouse_role:
                warehouse.roles.append(warehouse_role)

        db.session.commit()
