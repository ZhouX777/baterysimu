#!/usr/bin/env python3
# -*- coding: utf-8 -*-

try:
    import pandas as pd
    
    # 读取CSV文件
    df = pd.read_csv('设计输入表_测试文件.csv', encoding='utf-8')
    
    # 保存为Excel文件
    output_file = '设计输入表_测试文件.xlsx'
    df.to_excel(output_file, index=False, sheet_name='设计输入表')
    
    print(f"✅ 成功创建Excel文件: {output_file}")
    print("\n📋 文件内容:")
    print(df.to_string(index=False))
    
    # 同时创建英文版本
    df_en = df.copy()
    df_en.columns = ['Parameter', 'Value', 'Unit']
    output_file_en = '设计输入表_测试文件_英文版.xlsx'
    df_en.to_excel(output_file_en, index=False, sheet_name='Design Parameters')
    
    print(f"\n✅ 成功创建英文版Excel文件: {output_file_en}")
    
except ImportError:
    print("❌ 需要安装pandas和openpyxl库")
    print("请运行: pip install pandas openpyxl")
except Exception as e:
    print(f"❌ 创建Excel文件时出错: {e}")
