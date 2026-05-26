"""
数据库初始化脚本
直接运行: python init_db.py
"""
from app import create_app, db
from app.models import User, Role, Permission, MemberLevel


def init_database():
    app = create_app('development')
    with app.app_context():
        print('=' * 50)
        print('开始初始化数据库...')
        print('=' * 50)

        print('\n1. 删除旧表...')
        db.drop_all()
        print('   ✅ 删除完成')

        print('\n2. 创建新表...')
        db.create_all()
        print('   ✅ 创建完成')

        print('\n3. 初始化角色和权限...')
        Role.init_roles()
        print('   ✅ 角色权限初始化完成')

        print('\n4. 初始化会员等级...')
        MemberLevel.init_levels()
        print('   ✅ 会员等级初始化完成')

        print('\n5. 初始化管理员用户...')
        User.init_admin()
        print('   ✅ 管理员用户初始化完成')

        print('\n' + '=' * 50)
        print('✅ 数据库初始化成功！')
        print('=' * 50)
        print('\n测试账号:')
        print('  - 超级管理员: admin / admin123')
        print('  - 店长: manager / 123456')
        print('  - 收银员: cashier / 123456')
        print('  - 仓库管理员: warehouse / 123456')


if __name__ == '__main__':
    init_database()
