from datetime import datetime
from app import db


class Category(db.Model):
    __tablename__ = 'categories'
    __table_args__ = {'comment': '商品分类表'}

    id = db.Column(db.Integer, primary_key=True, comment='分类ID')
    name = db.Column(db.String(100), nullable=False, comment='分类名称')
    code = db.Column(db.String(50), unique=True, nullable=False, comment='分类编码')
    parent_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True, comment='父分类ID')
    level = db.Column(db.Integer, default=1, comment='层级')
    sort = db.Column(db.Integer, default=0, comment='排序')
    icon = db.Column(db.String(255), comment='分类图标')
    description = db.Column(db.String(255), comment='分类描述')
    status = db.Column(db.Integer, default=1, comment='状态: 1-启用, 0-禁用')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    parent = db.relationship('Category', remote_side=[id], backref='children', lazy='joined')
    products = db.relationship('Product', backref='category', lazy='dynamic')

    def to_dict(self, include_children=False):
        data = {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'parent_id': self.parent_id,
            'level': self.level,
            'sort': self.sort,
            'icon': self.icon,
            'description': self.description,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        if include_children:
            data['children'] = [child.to_dict(include_children=True) for child in self.children]
        return data


class Product(db.Model):
    __tablename__ = 'products'
    __table_args__ = {'comment': '商品表'}

    id = db.Column(db.Integer, primary_key=True, comment='商品ID')
    product_code = db.Column(db.String(50), unique=True, nullable=False, index=True, comment='商品编号')
    barcode = db.Column(db.String(50), unique=True, index=True, comment='条形码')
    name = db.Column(db.String(200), nullable=False, index=True, comment='商品名称')
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), index=True, comment='分类ID')
    image = db.Column(db.String(255), comment='商品图片')
    images = db.Column(db.Text, comment='商品图片列表(JSON)')
    price = db.Column(db.Numeric(10, 2), nullable=False, comment='商品价格')
    member_price = db.Column(db.Numeric(10, 2), comment='会员价')
    cost_price = db.Column(db.Numeric(10, 2), comment='成本价')
    stock = db.Column(db.Integer, default=0, comment='库存数量')
    warning_stock = db.Column(db.Integer, default=10, comment='预警库存')
    unit = db.Column(db.String(20), default='件', comment='单位')
    spec = db.Column(db.String(100), comment='规格')
    description = db.Column(db.Text, comment='商品描述')
    status = db.Column(db.Integer, default=1, comment='状态: 1-上架, 0-下架')
    is_hot = db.Column(db.Integer, default=0, comment='是否热销: 1-是, 0-否')
    is_new = db.Column(db.Integer, default=0, comment='是否新品: 1-是, 0-否')
    sort = db.Column(db.Integer, default=0, comment='排序')
    created_at = db.Column(db.DateTime, default=datetime.now, index=True, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    order_items = db.relationship('OrderItem', backref='product', lazy='dynamic')
    inventory_logs = db.relationship('InventoryLog', backref='product', lazy='dynamic')

    def to_dict(self, include_category=False):
        data = {
            'id': self.id,
            'product_code': self.product_code,
            'barcode': self.barcode,
            'name': self.name,
            'category_id': self.category_id,
            'image': self.image,
            'images': self.images,
            'price': float(self.price) if self.price else 0,
            'member_price': float(self.member_price) if self.member_price else None,
            'cost_price': float(self.cost_price) if self.cost_price else None,
            'stock': self.stock,
            'warning_stock': self.warning_stock,
            'unit': self.unit,
            'spec': self.spec,
            'description': self.description,
            'status': self.status,
            'is_hot': self.is_hot,
            'is_new': self.is_new,
            'sort': self.sort,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        if include_category and self.category:
            data['category'] = self.category.to_dict()
        return data
