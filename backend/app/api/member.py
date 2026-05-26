from flask import request
from app import db
from app.models import Member, MemberLevel, MemberTransaction
from app.utils import success_response, error_response, paginate_response, permission_required, generate_member_no
from app.api import member_bp


@member_bp.route('/levels', methods=['GET'])
@permission_required('member:manage')
def get_levels():
    levels = MemberLevel.query.order_by(MemberLevel.min_points.asc()).all()
    return success_response([l.to_dict() for l in levels])


@member_bp.route('', methods=['GET'])
@permission_required('member:manage')
def get_members():
    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    keyword = request.args.get('keyword', '')
    status = request.args.get('status')
    level_id = request.args.get('level_id')

    query = Member.query

    if keyword:
        query = query.filter(
            (Member.name.like(f'%{keyword}%')) |
            (Member.phone.like(f'%{keyword}%')) |
            (Member.member_no.like(f'%{keyword}%'))
        )
    if status:
        query = query.filter(Member.status == int(status))
    if level_id:
        query = query.filter(Member.level_id == int(level_id))

    query = query.order_by(Member.id.desc())
    data = paginate_response(query, page, per_page)
    data['items'] = [m.to_dict(include_level=True) for m in data['items']]
    return success_response(data)


@member_bp.route('/all', methods=['GET'])
@permission_required('member:manage')
def get_all_members():
    keyword = request.args.get('keyword', '')
    query = Member.query.filter_by(status=1)
    if keyword:
        query = query.filter(
            (Member.name.like(f'%{keyword}%')) |
            (Member.phone.like(f'%{keyword}%'))
        )
    members = query.order_by(Member.name).all()
    return success_response([m.to_dict(include_level=True) for m in members])


@member_bp.route('/<int:member_id>', methods=['GET'])
@permission_required('member:manage')
def get_member(member_id):
    member = Member.query.get(member_id)
    if not member:
        return error_response('会员不存在')
    return success_response(member.to_dict(include_level=True))


@member_bp.route('/phone/<phone>', methods=['GET'])
@permission_required('member:manage')
def get_member_by_phone(phone):
    member = Member.query.filter_by(phone=phone).first()
    if not member:
        return error_response('会员不存在')
    return success_response(member.to_dict(include_level=True))


@member_bp.route('', methods=['POST'])
@permission_required('member:manage')
def create_member():
    data = request.get_json()
    name = data.get('name')
    phone = data.get('phone')

    if not name or not phone:
        return error_response('姓名和手机号不能为空')

    if Member.query.filter_by(phone=phone).first():
        return error_response('手机号已注册')

    member_no = data.get('member_no') or generate_member_no()
    if Member.query.filter_by(member_no=member_no).first():
        return error_response('会员编号已存在')

    member = Member(
        member_no=member_no,
        name=name,
        phone=phone,
        gender=int(data.get('gender', 0)),
        birthday=data.get('birthday'),
        email=data.get('email'),
        status=int(data.get('status', 1)),
        remark=data.get('remark')
    )

    if data.get('password'):
        member.password = data.get('password')

    db.session.add(member)
    db.session.commit()

    if float(data.get('balance', 0)) > 0:
        amount = float(data.get('balance'))
        member.balance = amount
        trans = MemberTransaction(
            member_id=member.id,
            type='recharge',
            amount=amount,
            balance_before=0,
            balance_after=amount,
            description='开户充值'
        )
        db.session.add(trans)
        db.session.commit()

    return success_response(member.to_dict(include_level=True), '创建成功')


@member_bp.route('/<int:member_id>', methods=['PUT'])
@permission_required('member:manage')
def update_member(member_id):
    member = Member.query.get(member_id)
    if not member:
        return error_response('会员不存在')

    data = request.get_json()

    if 'phone' in data and data['phone'] != member.phone:
        if Member.query.filter_by(phone=data['phone']).first():
            return error_response('手机号已存在')
        member.phone = data['phone']

    update_fields = ['name', 'gender', 'birthday', 'email', 'avatar', 'status', 'remark']
    for field in update_fields:
        if field in data:
            setattr(member, field, data[field])

    if data.get('password'):
        member.password = data.get('password')

    db.session.commit()
    return success_response(member.to_dict(include_level=True), '更新成功')


@member_bp.route('/<int:member_id>', methods=['DELETE'])
@permission_required('member:manage')
def delete_member(member_id):
    member = Member.query.get(member_id)
    if not member:
        return error_response('会员不存在')

    member.status = 0
    db.session.commit()
    return success_response(None, '删除成功')


@member_bp.route('/<int:member_id>/recharge', methods=['POST'])
@permission_required('member:manage')
def recharge(member_id):
    member = Member.query.get(member_id)
    if not member:
        return error_response('会员不存在')

    data = request.get_json()
    amount = float(data.get('amount', 0))
    if amount <= 0:
        return error_response('充值金额必须大于0')

    balance_before = float(member.balance)
    member.balance = round(balance_before + amount, 2)

    trans = MemberTransaction(
        member_id=member.id,
        type='recharge',
        amount=amount,
        balance_before=balance_before,
        balance_after=float(member.balance),
        description=data.get('description', '余额充值')
    )
    db.session.add(trans)
    db.session.commit()

    return success_response({
        'member': member.to_dict(include_level=True),
        'transaction': trans.to_dict()
    }, '充值成功')


@member_bp.route('/<int:member_id>/transactions', methods=['GET'])
@permission_required('member:manage')
def get_member_transactions(member_id):
    member = Member.query.get(member_id)
    if not member:
        return error_response('会员不存在')

    page = int(request.args.get('page', 1))
    per_page = int(request.args.get('per_page', 10))
    trans_type = request.args.get('type')

    query = MemberTransaction.query.filter_by(member_id=member_id)
    if trans_type:
        query = query.filter_by(type=trans_type)

    query = query.order_by(MemberTransaction.id.desc())
    data = paginate_response(query, page, per_page)
    return success_response(data)
