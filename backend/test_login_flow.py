import requests
import json

BASE_URL = 'http://localhost:5000/api'
session = requests.Session()

print('1. 获取验证码...')
resp = session.get(f'{BASE_URL}/auth/captcha')
captcha_key = resp.json()['data']['captcha_key']
print(f'   captcha_key: {captcha_key}')

print('2. 登录测试（跳过验证码）...')
login_data = {
    'username': 'admin',
    'password': 'admin123',
    'captcha_key': captcha_key,
    'captcha_code': 'any'
}
resp = session.post(f'{BASE_URL}/auth/login', json=login_data)
print(f'   状态码: {resp.status_code}')

if resp.status_code == 200:
    data = resp.json()['data']
    print('   ✅ 登录成功!')
    print(f'   access_token: {data["access_token"][:50]}...')
    user_json = json.dumps(data['user'], ensure_ascii=False, indent=2)
    print(f'   user: {user_json[:500]}')
    
    token = data['access_token']
    print()
    print('3. 获取用户信息...')
    headers = {'Authorization': f'Bearer {token}'}
    resp = session.get(f'{BASE_URL}/auth/userinfo', headers=headers)
    if resp.status_code == 200:
        user_data = resp.json()['data']
        print('   ✅ 获取用户信息成功!')
        print(f'   用户名: {user_data["username"]}')
        roles = [r["code"] for r in user_data["roles"]]
        print(f'   角色: {roles}')
        print(f'   权限数量: {len(user_data["permissions"])}')
        print(f'   权限: {user_data["permissions"][:5]}...')
    else:
        print(f'   ❌ 获取用户信息失败: {resp.status_code}')
        print(f'   响应: {resp.json()}')
else:
    print(f'   ❌ 登录失败: {resp.json()}')

print()
print('=' * 60)
print('测试完成!')
