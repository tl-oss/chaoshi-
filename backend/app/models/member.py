from datetime import datetime
from app import db


class MemberLevel(db.Model):
    __tablename__ = 'member_levels'
    __table_args__ = {'comment': '会员等级表'}

    id = db.Column(db.Integer, primary_key=True, comment='等级ID')
    name = db.Column(db.String(50), unique=True, nullable=False, comment='等级名称')
    code = db.Column(db.String(50), unique=True, nullable=False, comment='等级编码')
    min_points = db.Column(db.Integer, default=0, comment='最低积分')
    discount = db.Column(db.Numeric(5, 2), default=100, comment='折扣率(%)')
    description = db.Column(db.String(255), comment='等级描述')
    created_at = db.Column(db.DateTime, default=datetime.now, comment='创建时间')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'min_points': self.min_points,
            'discount': float(self.discount) if self.discount else 100,
            'description': self.description
        }

    @staticmethod
    def init_levels():
        levels = [
            {'name': '普通会员', 'code': 'normal', 'min_points': 0, 'discount': 100, 'description': '注册即可成为普通会员'},
            {'name': '银卡会员', 'code': 'silver', 'min_points': 1000, 'discount': 95, 'description': '累计1000积分升级'},
            {'name': '金卡会员', 'code': 'gold', 'min_points': 5000, 'discount': 90, 'description': '累计5000积分升级'},
            {'name': '钻石会员', 'code': 'diamond', 'min_points': 20000, 'discount': 85, 'description': '累计20000积分升级'}
        ]
        for level_data in levels:
            if not MemberLevel.query.filter_by(code=level_data['code']).first():
                level = MemberLevel(**level_data)
                db.session.add(level)
        db.session.commit()


class Member(db.Model):
    __tablename__ = 'members'
    __table_args__ = {'comment': '会员表'}

    id = db.Column(db.Integer, primary_key=True, comment='会员ID')
    member_no = db.Column(db.String(50), unique=True, nullable=False, index=True, comment='会员编号')
    name = db.Column(db.String(50), nullable=False, comment='会员姓名')
    phone = db.Column(db.String(20), unique=True, nullable=False, index=True, comment='手机号')
    password_hash = db.Column(db.String(255), comment='密码哈希')
    gender = db.Column(db.Integer, default=0, comment='性别: 0-未知, 1-男, 2-女')
    birthday = db.Column(db.Date, comment='生日')
    email = db.Column(db.String(100), comment='邮箱')
    avatar = db.Column(db.String(255), comment='头像')
    points = db.Column(db.Integer, default=0, comment='积分')
    balance = db.Column(db.Numeric(10, 2), default=0, comment='余额')
    level_id = db.Column(db.Integer, db.ForeignKey('member_levels.id'), default=1, comment='等级ID')
    status = db.Column(db.Integer, default=1, comment='状态: 1-正常, 0-禁用')
    remark = db.Column(db.String(255), comment='备注')
    created_at = db.Column(db.DateTime, default=datetime.now, index=True, comment='创建时间')
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    level = db.relationship('MemberLevel', backref='members')
    orders = db.relationship('Order', backref='member', lazy='dynamic')
    transactions = db.relationship('MemberTransaction', backref='member', lazy='dynamic')

    @property
    def password(self):
        raise AttributeError('password is not a readable attribute')

    @password.setter
    def password(self, password):
        if password:
            from werkzeug.security import generate_password_hash
            self.password_hash = generate_password_hash(password)

    def verify_password(self, password):
        if not self.password_hash:
            return False
        from werkzeug.security import check_password_hash
        return check_password_hash(self.password_hash, password)

    def update_level(self):
        levels = MemberLevel.query.order_by(MemberLevel.min_points.desc()).all()
        for level in levels:
            if self.points >= level.min_points:
                if self.level_id != level.id:
                    self.level_id = level.id
                    db.session.commit()
                break

    def to_dict(self, include_level=False):
        data = {
            'id': self.id,
            'member_no': self.member_no,
            'name': self.name,
            'phone': self.phone,
            'gender': self.gender,
            'birthday': self.birthday.strftime('%Y-%m-%d') if self.birthday else None,
            'email': self.email,
            'avatar': self.avatar,
            'points': self.points,
            'balance': float(self.balance) if self.balance else 0,
            'level_id': self.level_id,
            'status': self.status,
            'remark': self.remark,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
        if include_level and self.level:
            data['level'] = self.level.to_dict()
        return data


class MemberTransaction(db.Model):
    __tablename__ = 'member_transactions'
    __table_args__ = {'comment': '会员交易记录表'}

    id = db.Column(db.Integer, primary_key=True, comment='记录ID')
    member_id = db.Column(db.Integer, db.ForeignKey('members.id'), nullable=False, index=True, comment='会员ID')
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), comment='关联订单ID')
    type = db.Column(db.String(20), nullable=False, comment='类型: recharge-充值, consume-消费, points-积分, refund-退款')
    amount = db.Column(db.Numeric(10, 2), default=0, comment='金额')
    points = db.Column(db.Integer, default=0, comment='积分变动')
    balance_before = db.Column(db.Numeric(10, 2), default=0, comment='变动前余额')
    balance_after = db.Column(db.Numeric(10, 2), default=0, comment='变动后余额')
    description = db.Column(db.String(255), comment='描述')
    created_at = db.Column(db.DateTime, default=datetime.now, index=True, comment='创建时间')

    def to_dict(self):
        type_map = {
            'recharge': '充值',
            'consume': '消费',
            'points': '积分',
            'refund': '退款'
        }
        return {
            'id': self.id,
            'member_id': self.member_id,
            'order_id': self.order_id,
            'type': self.type,
            'type_text': type_map.get(self.type, self.type),
            'amount': float(self.amount) if self.amount else 0,
            'points': self.points,
            'balance_before': float(self.balance_before) if self.balance_before else 0,
            'balance_after': float(self.balance_after) if self.balance_after else 0,
            'description': self.description,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S')
        }
