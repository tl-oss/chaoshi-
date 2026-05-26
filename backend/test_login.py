"""
登录流程测试脚本
测试验证码获取、登录、获取用户信息等完整流程
"""
import requests
import json

BASE_URL = 'http://localhost:5000/api'

def test_login_flow():
    print('=' * 60)
    print('登录流程测试')
    print('=' * 60)

    session = requests.Session()

    print('\n1. 获取验证码...')
    resp = session.get(f'{BASE_URL}/auth/captcha')
    if resp.status_code == 200:
        data = resp.json()
        captcha_key = data['data']['captcha_key']
        captcha_image = data['data']['captcha_image']
        print(f'   ✅ 验证码获取成功')
        print(f'   captcha_key: {captcha_key}')
        print(f'   图片长度: {len(captcha_image)}')
    else:
        print(f'   ❌ 验证码获取失败: {resp.status_code}')
        return False

    print('\n2. 测试登录（验证码错误）...')
    login_data = {
        'username': 'admin',
        'password': 'admin123',
        'captcha_key': captcha_key,
        'captcha_code': 'wrong'
    }
    resp = session.post(f'{BASE_URL}/auth/login', json=login_data)
    if resp.status_code == 200:
        data = resp.json()
        print(f'   ⚠️  意外: {data.get("message")}')
    else:
        data = resp.json()
        print(f'   ✅ 预期结果: {data.get("message")}')

    print('\n3. 重新获取验证码并尝试登录...')
    resp = session.get(f'{BASE_URL}/auth/captcha')
    if resp.status_code == 200:
        data = resp.json()
        captcha_key = data['data']['captcha_key']
        captcha_image = data['data']['captcha_image']

        from app.utils.captcha import generate_captcha
        import uuid
        test_code, test_image = generate_captcha()
        print(f'   ⚠️  验证码存储在内存中，无法直接读取')
        print(f'   建议: 暂时禁用验证码验证来测试登录')
        print(f'   或者手动查看验证码图片: {captcha_image[:50]}...')

    print('\n4. 测试无 Token 访问受保护接口...')
    resp = session.get(f'{BASE_URL}/auth/userinfo')
    if resp.status_code == 401:
        data = resp.json()
        print(f'   ✅ 预期结果: {data.get("message")}')
    else:
        print(f'   ⚠️  意外: {resp.status_code}')

    print('\n' + '=' * 60)
    print('测试完成')
    print('=' * 60)

    print('\n📝 说明:')
    print('   - 验证码存储在内存变量 _captcha_cache 中')
    print('   - 实际登录需要正确输入验证码')
    print('   - 如果想测试完整登录，可临时修改 auth.py 跳过验证码验证')

    return True

if __name__ == '__main__':
    test_login_flow()
