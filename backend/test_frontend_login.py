import requests
import json

BASE_URL = 'http://localhost:3000/api'
session = requests.Session()

print('=' * 60)
print('通过前端代理测试完整登录流程')
print('=' * 60)

print('\n1. 通过前端代理获取验证码...')
resp = session.get(f'{BASE_URL}/auth/captcha')
if resp.status_code == 200:
    data = resp.json()['data']
    captcha_key = data['captcha_key']
    print(f'   ✅ 验证码获取成功')
    print(f'   captcha_key: {captcha_key}')
else:
    print(f'   ❌ 验证码获取失败: {resp.status_code}')
    exit(1)

print('\n2. 通过前端代理登录（跳过验证码）...')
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
    user = data['user']
    print(f'   用户名: {user["username"]}')
    print(f'   角色: {[r["code"] for r in user["roles"]]}')
    print(f'   权限数量: {len(user["permissions"])}')
    
    token = data['access_token']
    
    print('\n3. 通过前端代理获取用户信息...')
    headers = {'Authorization': f'Bearer {token}'}
    resp = session.get(f'{BASE_URL}/auth/userinfo', headers=headers)
    if resp.status_code == 200:
        user_data = resp.json()['data']
        print('   ✅ 获取用户信息成功!')
        print(f'   用户名: {user_data["username"]}')
        print(f'   角色: {[r["code"] for r in user_data["roles"]]}')
        print(f'   权限数量: {len(user_data["permissions"])}')
    else:
        print(f'   ❌ 获取用户信息失败: {resp.status_code}')
    
    print('\n4. 测试权限检查...')
    test_permissions = ['product:view', 'order:view', 'user:view', 'nonexistent']
    for perm in test_permissions:
        has = perm in user_data.get('permissions', [])
        status = '✅' if has else '❌'
        print(f'   {status} {perm}: {"有权限" if has else "无权限"}')
    
    print('\n5. 测试登出...')
    resp = session.post(f'{BASE_URL}/auth/logout', headers=headers)
    if resp.status_code == 200:
        print('   ✅ 登出成功!')
    else:
        print(f'   ⚠️  登出状态: {resp.status_code} (可能需要认证)')
    
    print('\n6. 测试登出后访问受保护接口...')
    resp = session.get(f'{BASE_URL}/auth/userinfo', headers=headers)
    if resp.status_code == 401:
        print('   ✅ 预期结果: 401 未授权')
    else:
        print(f'   ⚠️  意外状态: {resp.status_code}')
else:
    print(f'   ❌ 登录失败: {resp.json()}')

print('\n' + '=' * 60)
print('测试完成!')
print('=' * 60)
