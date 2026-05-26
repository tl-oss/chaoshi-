import os
from flask import send_from_directory
from app import create_app, db
from app.models import User, Role, Permission, MemberLevel

app = create_app(os.getenv('FLASK_ENV', 'development'))


@app.route('/uploads/<path:filename>')
def uploaded_file(filename):
    return send_from_directory(os.path.join(app.root_path, '..', 'uploads'), filename)


@app.cli.command()
def init_db():
    db.drop_all()
    db.create_all()
    Role.init_roles()
    MemberLevel.init_levels()
    User.init_admin()
    print('数据库初始化完成！')


@app.cli.command()
def create_tables():
    db.create_all()
    print('数据表创建完成！')


@app.cli.command()
def drop_tables():
    db.drop_all()
    print('数据表删除完成！')


if __name__ == '__main__':
    app.run(
        host=os.getenv('HOST', '0.0.0.0'),
        port=int(os.getenv('PORT', 5000)),
        debug=app.config['DEBUG']
    )
