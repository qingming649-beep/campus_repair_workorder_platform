import requests
import json
import time

BASE_URL = 'http://127.0.0.1:5000/api'

class TestResult:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.errors = []
    
    def add_success(self, test_name, response):
        self.passed += 1
        print(f"✓ {test_name}")
        print(f"  状态码: {response.status_code}")
        print()
    
    def add_failure(self, test_name, response, expected_status=None):
        self.failed += 1
        error_msg = f"✗ {test_name}"
        if expected_status:
            error_msg += f" (期望状态码: {expected_status}, 实际: {response.status_code})"
        else:
            error_msg += f" (状态码: {response.status_code})"
        
        try:
            error_data = response.json()
            error_msg += f"\n  响应: {json.dumps(error_data, ensure_ascii=False)}"
        except:
            error_msg += f"\n  响应: {response.text}"
        
        self.errors.append(error_msg)
        print(error_msg)
        print()
    
    def add_error(self, test_name, error):
        self.failed += 1
        error_msg = f"✗ {test_name} - 异常: {str(error)}"
        self.errors.append(error_msg)
        print(error_msg)
        print()
    
    def summary(self):
        print("="*60)
        print("测试汇总")
        print("="*60)
        print(f"通过: {self.passed}, 失败: {self.failed}")
        if self.errors:
            print("\n失败详情:")
            for error in self.errors:
                print(f"  - {error}")
        print("="*60)
        return self.failed == 0

def test_auth_flow(result):
    print("\n" + "="*60)
    print("1. 认证流程测试")
    print("="*60)
    
    # 测试1: 注册新用户
    print("\n--- 测试1: 注册新用户 ---")
    register_data = {
        "username": "test_student_001",
        "password": "123456",
        "name": "测试学生",
        "phone": "13800138010",
        "role": "student"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
        if response.status_code == 201:
            result.add_success("注册新用户", response)
            new_user_id = response.json().get('user', {}).get('id')
        else:
            result.add_failure("注册新用户", response, 201)
            return None, None
    except Exception as e:
        result.add_error("注册新用户", e)
        return None, None
    
    # 测试2: 登录
    print("\n--- 测试2: 用户登录 ---")
    login_data = {
        "username": "test_student_001",
        "password": "123456"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            result.add_success("用户登录", response)
            student_token = response.json().get('access_token')
            student_headers = {'Authorization': f'Bearer {student_token}'}
        else:
            result.add_failure("用户登录", response, 200)
            return None, None
    except Exception as e:
        result.add_error("用户登录", e)
        return None, None
    
    # 测试3: 获取当前用户信息
    print("\n--- 测试3: 获取当前用户信息 ---")
    try:
        response = requests.get(f"{BASE_URL}/auth/me", headers=student_headers)
        if response.status_code == 200:
            result.add_success("获取当前用户信息", response)
        else:
            result.add_failure("获取当前用户信息", response, 200)
    except Exception as e:
        result.add_error("获取当前用户信息", e)
    
    return student_headers, new_user_id

def test_workorder_flow(result, student_headers):
    print("\n" + "="*60)
    print("2. 工单流程测试")
    print("="*60)
    
    # 测试4: 创建工单
    print("\n--- 测试4: 创建工单 ---")
    workorder_data = {
        "title": "测试宿舍报修",
        "description": "5号楼203宿舍空调不制冷，需要维修",
        "repair_type": "dormitory",
        "location": "5号楼203宿舍",
        "contact_phone": "13800138010"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/workorders", json=workorder_data, headers=student_headers)
        if response.status_code == 201:
            result.add_success("创建工单", response)
            workorder_id = response.json().get('work_order', {}).get('id')
            print(f"  创建的工单ID: {workorder_id}")
        else:
            result.add_failure("创建工单", response, 201)
            return None
    except Exception as e:
        result.add_error("创建工单", e)
        return None
    
    # 测试5: 查询工单列表
    print("\n--- 测试5: 查询工单列表 ---")
    try:
        response = requests.get(f"{BASE_URL}/workorders", headers=student_headers)
        if response.status_code == 200:
            result.add_success("查询工单列表", response)
            workorders = response.json().get('work_orders', [])
            print(f"  返回工单数量: {len(workorders)}")
        else:
            result.add_failure("查询工单列表", response, 200)
    except Exception as e:
        result.add_error("查询工单列表", e)
    
    # 测试6: 查询工单详情
    print("\n--- 测试6: 查询工单详情 ---")
    if workorder_id:
        try:
            response = requests.get(f"{BASE_URL}/workorders/{workorder_id}", headers=student_headers)
            if response.status_code == 200:
                result.add_success("查询工单详情", response)
            else:
                result.add_failure("查询工单详情", response, 200)
        except Exception as e:
            result.add_error("查询工单详情", e)
    
    # 测试7: 更新工单
    print("\n--- 测试7: 更新工单 ---")
    update_data = {
        "title": "测试宿舍报修 - 更新",
        "description": "5号楼203宿舍空调不制冷，需要紧急维修"
    }
    
    try:
        response = requests.put(f"{BASE_URL}/workorders/{workorder_id}", json=update_data, headers=student_headers)
        if response.status_code == 200:
            result.add_success("更新工单", response)
        else:
            result.add_failure("更新工单", response, 200)
    except Exception as e:
        result.add_error("更新工单", e)
    
    return workorder_id

def test_maintenance_flow(result):
    print("\n" + "="*60)
    print("3. 维修员流程测试")
    print("="*60)
    
    # 先登录维修员
    print("\n--- 登录维修员 ---")
    login_data = {
        "username": "maintenance1",
        "password": "123456"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            maintenance_token = response.json().get('access_token')
            maintenance_headers = {'Authorization': f'Bearer {maintenance_token}'}
            print("  维修员登录成功")
        else:
            result.add_failure("维修员登录", response, 200)
            return None, None
    except Exception as e:
        result.add_error("维修员登录", e)
        return None, None
    
    # 测试8: 维修员查询工单
    print("\n--- 测试8: 维修员查询工单 ---")
    try:
        response = requests.get(f"{BASE_URL}/workorders?status=pending", headers=maintenance_headers)
        if response.status_code == 200:
            result.add_success("维修员查询工单", response)
            workorders = response.json().get('work_orders', [])
            pending_workorder_id = None
            for wo in workorders:
                if wo['status'] == 'pending':
                    pending_workorder_id = wo['id']
                    break
            print(f"  找到的待处理工单ID: {pending_workorder_id}")
        else:
            result.add_failure("维修员查询工单", response, 200)
            return maintenance_headers, None
    except Exception as e:
        result.add_error("维修员查询工单", e)
        return maintenance_headers, None
    
    return maintenance_headers, pending_workorder_id

def test_status_transition(result, maintenance_headers, workorder_id):
    print("\n" + "="*60)
    print("4. 状态流转测试")
    print("="*60)
    
    if not workorder_id:
        print("  没有可测试的工单，跳过状态流转测试")
        return
    
    # 测试9: 接单 (pending -> accepted)
    print("\n--- 测试9: 维修员接单 (pending -> accepted) ---")
    status_data = {
        "status": "accepted",
        "remark": "已接单，准备前往维修"
    }
    
    try:
        response = requests.put(f"{BASE_URL}/workorders/{workorder_id}/status", json=status_data, headers=maintenance_headers)
        if response.status_code == 200:
            result.add_success("维修员接单", response)
        else:
            result.add_failure("维修员接单", response, 200)
            return
    except Exception as e:
        result.add_error("维修员接单", e)
        return
    
    # 测试10: 开始处理 (accepted -> processing)
    print("\n--- 测试10: 开始处理 (accepted -> processing) ---")
    status_data = {
        "status": "processing",
        "remark": "开始检查故障"
    }
    
    try:
        response = requests.put(f"{BASE_URL}/workorders/{workorder_id}/status", json=status_data, headers=maintenance_headers)
        if response.status_code == 200:
            result.add_success("开始处理", response)
        else:
            result.add_failure("开始处理", response, 200)
            return
    except Exception as e:
        result.add_error("开始处理", e)
        return
    
    # 测试11: 完成工单 (processing -> completed)
    print("\n--- 测试11: 完成工单 (processing -> completed) ---")
    status_data = {
        "status": "completed",
        "remark": "维修完成，已恢复正常"
    }
    
    try:
        response = requests.put(f"{BASE_URL}/workorders/{workorder_id}/status", json=status_data, headers=maintenance_headers)
        if response.status_code == 200:
            result.add_success("完成工单", response)
        else:
            result.add_failure("完成工单", response, 200)
            return
    except Exception as e:
        result.add_error("完成工单", e)
        return

def test_admin_stats(result):
    print("\n" + "="*60)
    print("5. 管理员统计测试")
    print("="*60)
    
    # 先登录管理员
    print("\n--- 登录管理员 ---")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            admin_token = response.json().get('access_token')
            admin_headers = {'Authorization': f'Bearer {admin_token}'}
            print("  管理员登录成功")
        else:
            result.add_failure("管理员登录", response, 200)
            return None
    except Exception as e:
        result.add_error("管理员登录", e)
        return None
    
    # 测试12: 管理员查看统计
    print("\n--- 测试12: 管理员查看统计 ---")
    try:
        response = requests.get(f"{BASE_URL}/stats", headers=admin_headers)
        if response.status_code == 200:
            result.add_success("管理员查看统计", response)
            stats = response.json()
            print(f"  总工单数: {stats.get('total_orders')}")
            print(f"  状态统计: {stats.get('status_stats')}")
            print(f"  类型统计: {stats.get('type_stats')}")
        else:
            result.add_failure("管理员查看统计", response, 200)
    except Exception as e:
        result.add_error("管理员查看统计", e)
    
    # 测试13: 管理员查看用户列表
    print("\n--- 测试13: 管理员查看用户列表 ---")
    try:
        response = requests.get(f"{BASE_URL}/users", headers=admin_headers)
        if response.status_code == 200:
            result.add_success("管理员查看用户列表", response)
            users = response.json().get('users', [])
            print(f"  用户数量: {len(users)}")
        else:
            result.add_failure("管理员查看用户列表", response, 200)
    except Exception as e:
        result.add_error("管理员查看用户列表", e)
    
    return admin_headers

def test_failure_scenarios(result, student_headers, admin_headers):
    print("\n" + "="*60)
    print("6. 失败场景测试")
    print("="*60)
    
    # 测试14: 手机号格式错误
    print("\n--- 测试14: 手机号格式错误 ---")
    invalid_phone_data = {
        "title": "测试工单",
        "description": "测试描述",
        "repair_type": "dormitory",
        "location": "测试位置",
        "contact_phone": "12345"  # 无效手机号
    }
    
    try:
        response = requests.post(f"{BASE_URL}/workorders", json=invalid_phone_data, headers=student_headers)
        if response.status_code == 400:
            result.add_success("手机号格式错误验证", response)
            print(f"  响应: {response.json()}")
        else:
            result.add_failure("手机号格式错误验证", response, 400)
    except Exception as e:
        result.add_error("手机号格式错误验证", e)
    
    # 测试15: 报修类型不在范围内
    print("\n--- 测试15: 报修类型不在范围内 ---")
    invalid_type_data = {
        "title": "测试工单",
        "description": "测试描述",
        "repair_type": "invalid_type",  # 无效类型
        "location": "测试位置",
        "contact_phone": "13800138010"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/workorders", json=invalid_type_data, headers=student_headers)
        if response.status_code == 400:
            result.add_success("报修类型验证", response)
            print(f"  响应: {response.json()}")
        else:
            result.add_failure("报修类型验证", response, 400)
    except Exception as e:
        result.add_error("报修类型验证", e)
    
    # 测试16: 学生越权改状态
    print("\n--- 测试16: 学生越权改状态 ---")
    # 先获取一个工单
    try:
        response = requests.get(f"{BASE_URL}/workorders", headers=student_headers)
        workorders = response.json().get('work_orders', [])
        if workorders:
            workorder_id = workorders[0]['id']
            status_data = {
                "status": "accepted",
                "remark": "学生尝试接单"
            }
            
            try:
                response = requests.put(f"{BASE_URL}/workorders/{workorder_id}/status", json=status_data, headers=student_headers)
                if response.status_code == 403:
                    result.add_success("学生越权改状态验证", response)
                    print(f"  响应: {response.json()}")
                else:
                    result.add_failure("学生越权改状态验证", response, 403)
            except Exception as e:
                result.add_error("学生越权改状态验证", e)
        else:
            print("  没有可用的工单进行测试")
    except Exception as e:
        result.add_error("获取工单列表", e)
    
    # 测试17: 状态从待处理直接跳到已完成 (非法流转)
    print("\n--- 测试17: 非法状态流转 (pending -> completed) ---")
    # 先登录维修员
    login_data = {
        "username": "maintenance1",
        "password": "123456"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        maintenance_token = response.json().get('access_token')
        maintenance_headers = {'Authorization': f'Bearer {maintenance_token}'}
        
        # 获取一个待处理的工单
        response = requests.get(f"{BASE_URL}/workorders?status=pending", headers=maintenance_headers)
        workorders = response.json().get('work_orders', [])
        
        if workorders:
            pending_workorder_id = workorders[0]['id']
            print(f"  使用工单ID: {pending_workorder_id}")
            
            # 尝试直接从 pending 跳到 completed
            status_data = {
                "status": "completed",
                "remark": "尝试直接完成工单"
            }
            
            try:
                response = requests.put(f"{BASE_URL}/workorders/{pending_workorder_id}/status", json=status_data, headers=maintenance_headers)
                if response.status_code == 400:
                    result.add_success("非法状态流转验证", response)
                    print(f"  响应: {response.json()}")
                else:
                    result.add_failure("非法状态流转验证", response, 400)
            except Exception as e:
                result.add_error("非法状态流转验证", e)
        else:
            print("  没有待处理的工单进行测试")
    except Exception as e:
        result.add_error("维修员登录或获取工单", e)
    
    # 测试18: 学生访问统计接口
    print("\n--- 测试18: 学生访问统计接口 (越权) ---")
    try:
        response = requests.get(f"{BASE_URL}/stats", headers=student_headers)
        if response.status_code == 403:
            result.add_success("学生越权访问统计接口验证", response)
            print(f"  响应: {response.json()}")
        else:
            result.add_failure("学生越权访问统计接口验证", response, 403)
    except Exception as e:
        result.add_error("学生越权访问统计接口验证", e)

def main():
    print("="*60)
    print("校园报修工单系统 API 测试")
    print("="*60)
    
    result = TestResult()
    
    # 等待服务器启动
    print("\n等待服务器响应...")
    for i in range(10):
        try:
            response = requests.get(f"{BASE_URL}/auth/me")
            if response.status_code in [200, 401]:
                print("服务器已就绪")
                break
        except:
            pass
        time.sleep(1)
    else:
        print("警告: 服务器可能未启动，请确保 run.py 正在运行")
        return False
    
    # 测试1-3: 认证流程
    student_headers, new_user_id = test_auth_flow(result)
    
    # 测试4-7: 工单流程
    workorder_id = None
    if student_headers:
        workorder_id = test_workorder_flow(result, student_headers)
    
    # 测试8: 维修员流程
    maintenance_headers = None
    pending_workorder_id = None
    try:
        maintenance_headers, pending_workorder_id = test_maintenance_flow(result)
    except Exception as e:
        print(f"维修员流程测试异常: {e}")
    
    # 测试9-11: 状态流转
    if maintenance_headers:
        test_status_transition(result, maintenance_headers, pending_workorder_id)
    
    # 测试12-13: 管理员统计
    admin_headers = test_admin_stats(result)
    
    # 测试14-18: 失败场景
    if student_headers and admin_headers:
        test_failure_scenarios(result, student_headers, admin_headers)
    
    # 输出汇总
    return result.summary()

if __name__ == '__main__':
    success = main()
    exit(0 if success else 1)
