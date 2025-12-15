#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建测试用户
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def create_test_user():
    """创建测试用户"""
    
    print("👤 创建测试用户")
    print("=" * 50)
    
    try:
        from app.models.user import UserManager
        
        user_manager = UserManager()
        
        # 创建测试用户
        username = 'admin'
        email = 'admin@test.com'
        password = 'password'
        
        print(f"创建用户: {username}")
        print(f"邮箱: {email}")
        print(f"密码: {password}")
        
        try:
            user = user_manager.create_user(username, email, password)
            if user:
                print(f"✅ 用户创建成功")
                print(f"  用户ID: {user.user_id}")
                print(f"  用户名: {user.username}")
                print(f"  邮箱: {user.email}")
                print(f"  创建时间: {user.created_at}")
                return True
            else:
                print("❌ 用户创建失败")
                return False
        except ValueError as e:
            if "already exists" in str(e):
                print(f"✅ 用户已存在: {username}")
                
                # 验证用户登录
                user = user_manager.authenticate_user(username, password)
                if user:
                    print(f"✅ 用户认证成功")
                    print(f"  用户ID: {user.user_id}")
                    print(f"  用户名: {user.username}")
                    return True
                else:
                    print(f"❌ 用户认证失败")
                    return False
            else:
                print(f"❌ 用户创建失败: {e}")
                return False
                
    except Exception as e:
        print(f"❌ 异常: {e}")
        import traceback
        traceback.print_exc()
        return False

def main():
    """主函数"""
    
    print("🚀 创建测试用户")
    print("=" * 60)
    
    # 创建测试用户
    success = create_test_user()
    
    # 总结
    print("\n" + "=" * 60)
    print("🎯 结果总结")
    print("=" * 60)
    
    if success:
        print("✅ 测试用户准备完成")
        print("\n💡 现在您可以使用以下凭据登录:")
        print("  用户名: admin")
        print("  密码: password")
        print("\n🔗 访问地址: http://localhost:5000")
    else:
        print("❌ 测试用户创建失败")

if __name__ == "__main__":
    main()
