#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试模板参数加载
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.file_service import FileService

def debug_template_loading():
    """调试模板参数加载"""
    
    print("🔍 调试模板参数加载")
    print("=" * 50)
    
    # 检查模板文件是否存在
    template_path = 'templates/design_template.txt'
    if os.path.exists(template_path):
        print(f"✅ 模板文件存在: {template_path}")
        
        # 读取文件内容
        with open(template_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        print(f"📄 文件行数: {len(lines)}")
        print("文件内容:")
        for i, line in enumerate(lines, 1):
            print(f"  {i:2d}: {repr(line)}")
    else:
        print(f"❌ 模板文件不存在: {template_path}")
        return
    
    print("\n" + "=" * 50)
    
    # 测试FileService加载
    file_service = FileService()
    template_params = file_service.template_parameters
    
    print(f"📋 FileService加载的参数数量: {len(template_params)}")
    
    if template_params:
        print("加载的参数:")
        for name, info in template_params.items():
            print(f"  • {name}: {info}")
    else:
        print("❌ 没有加载任何参数")
        
        # 手动测试加载逻辑
        print("\n🔧 手动测试加载逻辑")
        print("-" * 30)
        
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            for line_num, line in enumerate(lines, 1):
                line = line.strip()
                print(f"行{line_num}: {repr(line)}")
                
                if line and not line.startswith('#'):
                    parts = line.split('\t')
                    print(f"  分割结果: {parts} (长度: {len(parts)})")
                    
                    if len(parts) >= 3:
                        param_name = parts[0].strip()
                        expression = parts[1].strip()
                        description = parts[2].strip()
                        
                        print(f"  参数名: {repr(param_name)}")
                        print(f"  表达式: {repr(expression)}")
                        print(f"  描述: {repr(description)}")
                        
                        # 测试表达式解析
                        try:
                            value, unit = file_service._parse_value_expression(expression)
                            print(f"  解析结果: 值={value}, 单位={repr(unit)}")
                        except Exception as e:
                            print(f"  解析错误: {e}")
                    else:
                        print(f"  ❌ 列数不足: {len(parts)} < 3")
                print()
                        
        except Exception as e:
            print(f"❌ 手动测试异常: {e}")

if __name__ == "__main__":
    debug_template_loading()
