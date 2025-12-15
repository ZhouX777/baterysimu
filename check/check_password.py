#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查密码哈希
"""

import hashlib

def check_password():
    """检查密码哈希"""
    
    print("🔐 检查密码哈希")
    print("=" * 50)
    
    # 现有的密码哈希
    existing_hash = "240be518fabd2724ddb6f04eeb1da5967448d7e831c08c8fa822809f74c720a9"
    
    # 测试不同的密码
    test_passwords = ['password', 'admin', '123456', 'admin123', 'password123']
    
    for password in test_passwords:
        hash_value = hashlib.sha256(password.encode()).hexdigest()
        print(f"密码 '{password}': {hash_value}")
        if hash_value == existing_hash:
            print(f"✅ 找到匹配的密码: {password}")
            return password
    
    print("❌ 没有找到匹配的密码")
    return None

def main():
    """主函数"""
    
    print("🚀 密码检查")
    print("=" * 60)
    
    # 检查密码
    correct_password = check_password()
    
    if correct_password:
        print(f"\n✅ 正确的密码是: {correct_password}")
        print("\n💡 您可以使用以下凭据登录:")
        print("  用户名: admin")
        print(f"  密码: {correct_password}")
    else:
        print("\n❌ 无法确定正确的密码")
        print("\n💡 建议重新创建用户或重置密码")

if __name__ == "__main__":
    main()
