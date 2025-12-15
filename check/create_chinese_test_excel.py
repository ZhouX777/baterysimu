#!/usr/bin/env python3
"""
创建中文版Excel测试文件
"""

import pandas as pd
import os

def create_chinese_excel():
    """创建中文版Excel测试文件"""
    print("📝 创建中文版Excel测试文件...")
    
    # 中文版测试数据
    chinese_data = {
        '参数描述': [
            '电池宽度',
            '电池高度', 
            '电池厚度',
            '电池标称容量',
            '负极集流体厚度',
            '正极集流体厚度',
            '电极涂层厚度',
            '电极孔隙率',
            '电解液电导率',
            '初始温度'
        ],
        '数值表达式': [
            '0.15 m',
            '0.12 m',
            '0.008 m', 
            '5000 mAh',
            '10e-6 m',
            '15e-6 m',
            '50e-6 m',
            '0.4',
            '1.2 S/m',
            '25°C'
        ]
    }
    
    # 创建DataFrame
    df = pd.DataFrame(chinese_data)
    
    # 保存为Excel文件
    filename = '设计输入表_中文版测试文件.xlsx'
    df.to_excel(filename, index=False, engine='openpyxl')
    
    print(f"✅ 已创建文件: {filename}")
    print(f"📊 包含 {len(df)} 个参数")
    
    # 显示文件内容
    print(f"\n📋 文件内容:")
    for i, row in df.iterrows():
        print(f"   {i+1}. {row['参数描述']}: {row['数值表达式']}")
    
    return filename

if __name__ == "__main__":
    create_chinese_excel()
