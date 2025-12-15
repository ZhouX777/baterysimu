#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查模板文件结构
"""

import pandas as pd
import os

def check_template_file():
    """检查模板文件结构"""
    
    print("🔍 检查模板文件结构")
    print("=" * 40)
    
    template_path = "app/static/templates/calculation_conditions_template.xlsx"
    
    if not os.path.exists(template_path):
        print(f"❌ 模板文件不存在: {template_path}")
        return False
    
    try:
        # 读取Excel文件
        df = pd.read_excel(template_path)
        
        print(f"✅ 成功读取模板文件")
        print(f"📊 数据形状: {df.shape}")
        print(f"📋 列名: {list(df.columns)}")
        print(f"📈 数据类型:")
        for col in df.columns:
            print(f"   {col}: {df[col].dtype}")
        
        print(f"\n📋 前10行数据:")
        print(df.head(10))
        
        print(f"\n📋 最后5行数据:")
        print(df.tail(5))
        
        # 检查是否有空值
        print(f"\n🔍 空值检查:")
        for col in df.columns:
            null_count = df[col].isnull().sum()
            print(f"   {col}: {null_count} 个空值")
        
        # 检查数据范围
        if len(df.columns) >= 2:
            time_col = df.columns[0]
            current_col = df.columns[1]
            
            print(f"\n📊 数据范围:")
            print(f"   {time_col}: {df[time_col].min()} - {df[time_col].max()}")
            print(f"   {current_col}: {df[current_col].min()} - {df[current_col].max()}")
        
        return True
        
    except Exception as e:
        print(f"❌ 读取模板文件失败: {str(e)}")
        return False

if __name__ == "__main__":
    check_template_file()
