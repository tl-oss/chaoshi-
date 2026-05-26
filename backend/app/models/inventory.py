from datetime import datetime
from app import db


class InventoryLog(db.Model):
    __tablename__ = 'inventory_logs'
    __table_args__ = {'comment': '库存日志表'}

    id = db.Column(db.Integer, primary_key=True, comment='日志ID')
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False, index=True, comment='商品ID')
    operator_id = db.Column(db.Integer, db.ForeignKey('users.id'), comment='操作人ID')
    type = db.Column(db.String(20), nullable=False, comment='类型: in-入库, out-出库, adjust-调整, order-订单出库')
    quantity = db.Column(db.Integer, nullable=False, comment='数量(正数增加,负数减少)')
    stock_before = db.Column(db.Integer, nullable=False, comment='变动前库存')
    stock_after = db.Column(db.Integer, nullable=False, comment='变动后库存')
    unit_price = db.Column(db.Numeric(10, 2), comment='单价')
    total_amount = db.Column(db.Numeric(10, 2), comment='总金额')
    reference_no = db.Column(db.String(50), comment='关联单号')
    remark = db.Column(db.String(255), comment='备注')
    created_at = db.Column(db.DateTime, default=datetime.now, index=True, comment='创建时间')

    def to_dict(self, include_product=False, include_operator=False):
        type_map = {
            'in': '入库',
            'out': '出库',
            'adjust': '调整',
            'order': '订单出库'
        }
        data = {
            'id': self.id,
            'product_id': self.product_id,
            'operator_id': self.operator_id,
            'type': self.type,
            'type_text': type_map.get(self.type, self.type),
            'quantity': self.quantity,
            'stock_before': self.stock_before,
            'stock_after': self.stock_after,
            'unit_price': float(self.unit_price) if self.unit_price else 0,
            'total_amount': float(self.total_amount) if self.total_amount else 0,
            'reference_no': self.reference_no,
            'remark': self.remark,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        if include_product and self.product:
            data['product'] = self.product.to_dict()
        if include_operator and self.operator:
            data['operator'] = self.operator.to_dict()
        return data
