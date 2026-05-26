import requests
import json
import sys

FRONTEND_PORT = 3001
BASE_URL = f'http://localhost:{FRONTEND_PORT}/api'

def test_proxy_login():
    print('=' * 70)
    print(f'通过前端代理({FRONTEND_PORT}端口)测试登录流程')
    print('=' * 70)
    
    session = requests.Session()
    passed = 0
    failed = 0
    
    # Test 1: 健康检查（通过前端代理）
    print(f'\n[1/5] 通过前端代理健康检查 (localhost:{FRONTEND_PORT})...')
    try:
        resp = session.get(f'{BASE_URL}/health')
        if resp.status_code == 200 and resp.json()['code'] == 200:
            print('   ✅ 健康检查通过 - 前端代理正常工作')
            passed += 1
        else:
            print(f'   ❌ 健康检查失败: {resp.status_code}')
            print(f'   响应: {resp.text[:200]}')
            failed += 1
    except Exception as e:
        print(f'   ❌ 健康检查异常: {e}')
        print(f'   提示: 请确保前端服务运行在端口 {FRONTEND_PORT}')
        failed += 1
    
    # Test 2: 获取验证码
    print('\n[2/5] 通过前端代理获取验证码...')
    captcha_key = None
    try:
        resp = session.get(f'{BASE_URL}/auth/captcha')
        if resp.status_code == 200:
            data = resp.json()
            if data['code'] == 200 and 'captcha_key' in data['data']:
                captcha_key = data['data']['captcha_key']
                print(f'   ✅ 验证码获取成功')
                passed += 1
            else:
                print(f'   ❌ 验证码格式错误')
                failed += 1
        else:
            print(f'   ❌ 验证码获取失败: {resp.status_code}')
            failed += 1
    except Exception as e:
        print(f'   ❌ 验证码获取异常: {e}')
        failed += 1
    
    # Test 3: 登录
    print('\n[3/5] 通过前端代理登录...')
    token = None
    if captcha_key:
        login_data = {
            'username': 'admin',
            'password': 'admin123',
            'captcha_key': captcha_key,
            'captcha_code': 'test'
        }
        try:
            resp = session.post(f'{BASE_URL}/auth/login', json=login_data)
            result = resp.json()
            if resp.status_code == 200 and result['code'] == 200:
                token = result['data']['access_token']
                user = result['data']['user']
                print(f'   ✅ 登录成功!')
                print(f'   用户: {user["username"]}')
                print(f'   角色: {[r["code"] for r in user["roles"]]}')
                passed += 1
            else:
                print(f'   ❌ 登录失败: {result}')
                failed += 1
        except Exception as e:
            print(f'   ❌ 登录异常: {e}')
            failed += 1
    else:
        print('   ❌ 跳过登录测试 (无验证码key)')
        failed += 1
    
    # Test 4: 获取用户信息
    print('\n[4/5] 通过前端代理获取用户信息...')
    if token:
        headers = {'Authorization': f'Bearer {token}'}
        try:
            resp = session.get(f'{BASE_URL}/auth/userinfo', headers=headers)
            result = resp.json()
            if resp.status_code == 200 and result['code'] == 200:
                print(f'   ✅ 获取用户信息成功')
                passed += 1
            else:
                print(f'   ❌ 获取用户信息失败: {result}')
                failed += 1
        except Exception as e:
            print(f'   ❌ 获取用户信息异常: {e}')
            failed += 1
    else:
        print('   ❌ 跳过测试 (无token)')
        failed += 1
    
    # Test 5: 无Token访问测试
    print('\n[5/5] 无Token访问受保护接口测试...')
    try:
        resp = session.get(f'{BASE_URL}/auth/userinfo')
        result = resp.json()
        if resp.status_code == 401 and result['code'] == 401:
            print(f'   ✅ 预期结果: 401未授权')
            passed += 1
        else:
            print(f'   ❌ 意外结果: {resp.status_code}')
            failed += 1
    except Exception as e:
        print(f'   ❌ 测试异常: {e}')
        failed += 1
    
    # Summary
    print('\n' + '=' * 70)
    print(f'测试结果: {passed} 通过, {failed} 失败')
    print('=' * 70)
    
    if failed > 0:
        print('\n⚠️  有测试失败！')
        print('\n可能的原因和解决方案:')
        print('1. 前端服务未运行:')
        print(f'   cd frontend && npm run dev')
        print('\n2. 后端服务未运行:')
        print('   cd backend && python app.py')
        print('\n3. 数据库未初始化:')
        print('   cd backend && python init_all.py')
        print('\n4. SKIP_CAPTCHA 未设置:')
        print('   在 .env 文件中设置 SKIP_CAPTCHA=true')
        print('   或临时运行: $env:SKIP_CAPTCHA="true"; python app.py')
        return False
    else:
        print(f'\n🎉 所有测试通过! 前端代理({FRONTEND_PORT}端口)到后端(5000端口)连接正常。')
        print(f'\n📝 浏览器访问: http://localhost:{FRONTEND_PORT}')
        return True

if __name__ == '__main__':
    success = test_proxy_login()
    sys.exit(0 if success else 1)
