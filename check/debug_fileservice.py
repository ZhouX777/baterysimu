#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试FileService初始化
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def debug_fileservice_init():
    """调试FileService初始化过程"""
    
    print("🔍 调试FileService初始化")
    print("=" * 50)
    
    # 手动导入和初始化
    try:
        from app.services.file_service import FileService
        print("✅ 成功导入FileService")
        
        # 创建实例
        print("🔧 创建FileService实例...")
        file_service = FileService()
        print("✅ FileService实例创建成功")
        
        # 检查属性
        print(f"📋 template_parameters类型: {type(file_service.template_parameters)}")
        print(f"📋 template_parameters长度: {len(file_service.template_parameters)}")
        
        if hasattr(file_service, 'template_parameters'):
            print("✅ 有template_parameters属性")
            if file_service.template_parameters:
                print("参数列表:")
                for name, info in file_service.template_parameters.items():
                    print(f"  • {name}: {info}")
            else:
                print("❌ template_parameters为空")
        else:
            print("❌ 没有template_parameters属性")
            
        # 手动调用加载方法
        print("\n🔧 手动调用_load_template_parameters...")
        try:
            manual_params = file_service._load_template_parameters()
            print(f"📋 手动加载结果长度: {len(manual_params)}")
            if manual_params:
                print("手动加载的参数:")
                for name, info in manual_params.items():
                    print(f"  • {name}: {info}")
        except Exception as e:
            print(f"❌ 手动加载异常: {e}")
            import traceback
            traceback.print_exc()
            
    except Exception as e:
        print(f"❌ 导入或初始化异常: {e}")
        import traceback
        traceback.print_exc()

def debug_template_file_access():
    """调试模板文件访问"""
    
    print("\n🔍 调试模板文件访问")
    print("=" * 50)
    
    template_path = 'templates/design_template.txt'
    
    # 检查文件存在性
    print(f"📁 当前工作目录: {os.getcwd()}")
    print(f"📄 模板文件路径: {template_path}")
    print(f"📄 绝对路径: {os.path.abspath(template_path)}")
    print(f"📄 文件存在: {os.path.exists(template_path)}")
    
    if os.path.exists(template_path):
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                content = f.read()
            print(f"📄 文件大小: {len(content)} 字符")
            print(f"📄 文件行数: {len(content.splitlines())}")
            
            # 显示前几行
            lines = content.splitlines()
            print("📄 文件前5行:")
            for i, line in enumerate(lines[:5], 1):
                print(f"  {i}: {repr(line)}")
                
        except Exception as e:
            print(f"❌ 读取文件异常: {e}")
    else:
        print("❌ 模板文件不存在")
        
        # 列出templates目录内容
        templates_dir = 'templates'
        if os.path.exists(templates_dir):
            print(f"📁 {templates_dir} 目录内容:")
            for item in os.listdir(templates_dir):
                print(f"  • {item}")
        else:
            print(f"❌ {templates_dir} 目录不存在")

if __name__ == "__main__":
    debug_template_file_access()
    debug_fileservice_init()
