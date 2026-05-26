import requests

print('=' * 50)
print('API 接口测试')
print('=' * 50)

# 1. 测试健康检查
print('\n1️⃣  测试健康检查接口...')
r = requests.get('http://localhost:5000/api/health')
data = r.json()
print(f'   状态码: {r.status_code}')
print(f'   响应: {data}')
assert data['code'] == 200
print('   ✅ 健康检查通过')

# 2. 测试验证码接口
print('\n2️⃣  测试验证码接口...')
r = requests.get('http://localhost:5000/api/auth/captcha')
data = r.json()
print(f'   状态码: {r.status_code}')
print(f'   Captcha key: {data["data"]["captcha_key"]}')
print(f'   图片长度: {len(data["data"]["captcha_image"])}')
assert data['code'] == 200
print('   ✅ 验证码接口通过')

# 3. 测试登录接口（错误验证码）
print('\n3️⃣  测试登录接口（错误验证码）...')
captcha_key = data['data']['captcha_key']
login_data = {
    'username': 'admin',
    'password': 'admin123',
    'captcha_code': 'wrong',
    'captcha_key': captcha_key
}
r = requests.post('http://localhost:5000/api/auth/login', json=login_data)
result = r.json()
print(f'   状态码: {r.status_code}')
print(f'   响应 code: {result["code"]}')
print(f'   响应消息: {result["message"]}')
assert result['code'] == 400
print('   ✅ 登录接口（错误验证码）通过')

# 4. 测试获取会员等级（不需要登录）
print('\n4️⃣  测试获取会员等级接口...')
r = requests.get('http://localhost:5000/api/members/levels')
data = r.json()
print(f'   状态码: {r.status_code}')
print(f'   会员等级数量: {len(data["data"])}')
assert data['code'] == 200
assert len(data['data']) == 4
print('   ✅ 会员等级接口通过')

print('\n' + '=' * 50)
print('🎉 所有测试通过！')
print('=' * 50)
