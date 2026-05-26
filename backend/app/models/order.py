from datetime import datetime
from app import db


class Order(db.Model):
    __tablename__ = 'orders'
    __table_args__ = {'comment': '订单表'}

    id = db.Column(db.Integer, primary_key=True, comment='订单ID')
    order_no = db.Column(db.String(50), unique=True, nullable=False, index=True, comment='订单编号')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), comment='操作员工ID')
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), comment='会员ID')
    total_amount = db.Column(db.Numeric(10, 2), nullable=False, comment='订单总金额')
    discount_amount = db.Column(db.Numeric(10, 2), default=0, comment='优惠金额')
    actual_amount = db.Column(db.Numeric(10, 2), nullable=False, comment='实付金额')
    points_used = db.Column(db.Integer, default=0, comment='使用积分')
    points_earned = db.Column(db.Integer, default=0, comment='获得积分')
    status = db.Column(db.String(20), default='pending', comment='订单状态: pending-待支付, paid-已支付, completed-已完成, refunded-已退款')
    payment_method = db.Column(db.String(20), comment='支付方式: cash-现金, wechat-微信, alipay-支付宝, balance-余额')
    payment_time = db.Column(db.DateTime, comment='支付时间')
    remark = db.Column(db.String(255), comment='备注')
    created_at = db.Column(db.DateTime, default=datetime.now, index=True, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    order_items = db.relationship('OrderItem', backref='order', cascade='all, delete-orphan', lazy='dynamic')

    def to_dict(self, include_items=False, include_user=False, include_member=False):
        status_map = {
            'pending': '待支付',
            'paid': '已支付',
            'completed': '已完成',
            'refunded': '已退款'
        }
        payment_map = {
            'cash': '现金',
            'wechat': '微信支付',
            'alipay': '支付宝',
            'balance': '余额支付'
        }
        data = {
            'id': self.id,
            'order_no': self.order_no,
            'user_id': self.user_id,
            'member_id': self.member_id,
            'total_amount': float(self.total_amount) if self.total_amount else 0,
            'discount_amount': float(self.discount_amount) if self.discount_amount else 0,
            'actual_amount': float(self.actual_amount) if self.actual_amount else 0,
            'points_used': self.points_used,
            'points_earned': self.points_earned,
            'status': self.status,
            'status_text': status_map.get(self.status, self.status),
            'payment_method': self.payment_method,
            'payment_method_text': payment_map.get(self.payment_method, self.payment_method) if self.payment_method else '',
            'payment_time': self.payment_time.strftime('%Y-%m-%d %H:%M:%S') if self.payment_time else None,
            'remark': self.remark,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        if include_items:
            data['items'] = [item.to_dict() for item in self.order_items]
        if include_user and self.user:
            data['user'] = self.user.to_dict()
        if include_member and self.member:
            data['member'] = self.member.to_dict()
        return data


class OrderItem(db.Model):
    __tablename__ = 'order_items'
    __table_args__ = {'comment': '订单详情表'}

    id = db.Column(db.Integer, primary_key=True, comment='明细ID')
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False, index=True, comment='订单ID')
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False, comment='商品ID')
    product_name = db.Column(db.String(200), nullable=False, comment='商品名称')
    product_code = db.Column(db.String(50), comment='商品编码')
    product_image = db.Column(db.String(255), comment='商品图片')
    price = db.Column(db.Numeric(10, 2), nullable=False, comment='单价')
    quantity = db.Column(db.Integer, nullable=False, comment='数量')
    subtotal = db.Column(db.Numeric(10, 2), nullable=False, comment='小计')
    discount = db.Column(db.Numeric(10, 2), default=0, comment='折扣金额')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')

    def to_dict(self):
        return {
            'id': self.id,
            'order_id': self.order_id,
            'product_id': self.product_id,
            'product_name': self.product_name,
            'product_code': self.product_code,
            'product_image': self.product_image,
            'price': float(self.price) if self.price else 0,
            'quantity': self.quantity,
            'subtotal': float(self.subtotal) if self.subtotal else 0,
            'discount': float(self.discount) if self.discount else 0
        }
