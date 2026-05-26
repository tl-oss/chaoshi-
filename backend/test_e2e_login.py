import requests
import json
import sys

BASE_URL = 'http://localhost:5000/api'

def test_e2e_login():
    print('=' * 70)
    print('完整登录流程端到端测试')
    print('=' * 70)
    
    session = requests.Session()
    passed = 0
    failed = 0
    
    # Test 1: 健康检查
    print('\n[1/6] 健康检查...')
    try:
        resp = session.get(f'{BASE_URL}/health')
        if resp.status_code == 200 and resp.json()['code'] == 200:
            print('   ✅ 健康检查通过')
            passed += 1
        else:
            print(f'   ❌ 健康检查失败: {resp.status_code}')
            failed += 1
    except Exception as e:
        print(f'   ❌ 健康检查异常: {e}')
        failed += 1
    
    # Test 2: 获取验证码
    print('\n[2/6] 获取验证码...')
    captcha_key = None
    try:
        resp = session.get(f'{BASE_URL}/auth/captcha')
        if resp.status_code == 200:
            data = resp.json()
            if data['code'] == 200 and 'captcha_key' in data['data']:
                captcha_key = data['data']['captcha_key']
                print(f'   ✅ 验证码获取成功 (key: {captcha_key[:8]}...)')
                passed += 1
            else:
                print(f'   ❌ 验证码格式错误: {data}')
                failed += 1
        else:
            print(f'   ❌ 验证码获取失败: {resp.status_code}')
            failed += 1
    except Exception as e:
        print(f'   ❌ 验证码获取异常: {e}')
        failed += 1
    
    # Test 3: 登录（跳过验证码 - 需要 SKIP_CAPTCHA=true）
    print('\n[3/6] 用户登录...')
    token = None
    user_data = None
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
                user_data = result['data']['user']
                print(f'   ✅ 登录成功!')
                print(f'   用户: {user_data["username"]}')
                print(f'   角色: {[r["code"] for r in user_data["roles"]]}')
                print(f'   权限数: {len(user_data["permissions"])}')
                passed += 1
            elif result['code'] == 400 and '验证码' in str(result.get('message', '')):
                print(f'   ⚠️  登录被验证码拦截 (需要 SKIP_CAPTCHA=true)')
                print(f'   响应: {result["message"]}')
                print(f'   提示: 请设置环境变量 SKIP_CAPTCHA=true 后重启后端')
                failed += 1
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
    print('\n[4/6] 获取用户信息...')
    if token:
        headers = {'Authorization': f'Bearer {token}'}
        try:
            resp = session.get(f'{BASE_URL}/auth/userinfo', headers=headers)
            result = resp.json()
            if resp.status_code == 200 and result['code'] == 200:
                info = result['data']
                print(f'   ✅ 获取用户信息成功')
                print(f'   用户名: {info["username"]}')
                print(f'   真实姓名: {info["real_name"]}')
                print(f'   角色数: {len(info["roles"])}')
                print(f'   权限数: {len(info["permissions"])}')
                passed += 1
            else:
                print(f'   ❌ 获取用户信息失败: {result}')
                failed += 1
        except Exception as e:
            print(f'   ❌ 获取用户信息异常: {e}')
            failed += 1
    else:
        print('   ❌ 跳过获取用户信息测试 (无token)')
        failed += 1
    
    # Test 5: 无Token访问受保护接口
    print('\n[5/6] 无Token访问测试...')
    try:
        resp = session.get(f'{BASE_URL}/auth/userinfo')
        result = resp.json()
        if resp.status_code == 401 and result['code'] == 401:
            print(f'   ✅ 预期结果: 401未授权 ({result["message"]})')
            passed += 1
        else:
            print(f'   ❌ 意外结果: {resp.status_code} - {result}')
            failed += 1
    except Exception as e:
        print(f'   ❌ 测试异常: {e}')
        failed += 1
    
    # Test 6: 登出
    print('\n[6/6] 用户登出...')
    if token:
        headers = {'Authorization': f'Bearer {token}'}
        try:
            resp = session.post(f'{BASE_URL}/auth/logout', headers=headers)
            result = resp.json()
            if resp.status_code == 200 and result['code'] == 200:
                print(f'   ✅ 登出成功')
                passed += 1
            else:
                print(f'   ❌ 登出失败: {result}')
                failed += 1
        except Exception as e:
            print(f'   ❌ 登出异常: {e}')
            failed += 1
    else:
        print('   ❌ 跳过登出测试 (无token)')
        failed += 1
    
    # Summary
    print('\n' + '=' * 70)
    print(f'测试结果: {passed} 通过, {failed} 失败')
    print('=' * 70)
    
    if failed > 0:
        print('\n⚠️  有测试失败，请检查:')
        print('   1. 后端服务是否运行在 http://localhost:5000')
        print('   2. 数据库是否已初始化 (python init_all.py)')
        print('   3. 环境变量 SKIP_CAPTCHA 是否设置为 true')
        print('   4. 测试账号 admin/admin123 是否存在')
        return False
    else:
        print('\n🎉 所有测试通过! 登录流程正常工作。')
        return True

if __name__ == '__main__':
    success = test_e2e_login()
    sys.exit(0 if success else 1)
