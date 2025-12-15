#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import pandas as pd
import math

# 创建计算工况测试数据
def create_conditions_data():
    """创建一个典型的充放电循环工况"""
    
    # 时间点和对应的电流值
    time_points = []
    current_values = []
    
    # 第一阶段：恒流充电 (0-30s, 50A)
    for t in range(0, 31, 5):
        time_points.append(t)
        current_values.append(50)
    
    # 第二阶段：静置 (30-60s, 0A)
    for t in range(35, 61, 5):
        time_points.append(t)
        current_values.append(0)
    
    # 第三阶段：恒流放电 (60-120s, -50A)
    for t in range(65, 121, 5):
        time_points.append(t)
        current_values.append(-50)
    
    # 第四阶段：静置 (120-150s, 0A)
    for t in range(125, 151, 5):
        time_points.append(t)
        current_values.append(0)
    
    # 第五阶段：再次充电 (150-200s, 50A)
    for t in range(155, 201, 5):
        time_points.append(t)
        current_values.append(50)
    
    return time_points, current_values

def create_complex_conditions():
    """创建复杂的工况数据"""
    time_points = []
    current_values = []
    
    # 模拟实际使用场景的复杂电流曲线
    base_time = 0
    
    # 启动阶段：高电流
    for i in range(5):
        time_points.append(base_time + i * 2)
        current_values.append(80 - i * 10)
    base_time += 10
    
    # 正常运行：中等电流
    for i in range(20):
        time_points.append(base_time + i * 3)
        current_values.append(30 + 10 * math.sin(i * 0.3))
    base_time += 60
    
    # 制动回收：负电流
    for i in range(8):
        time_points.append(base_time + i * 2)
        current_values.append(-20 - i * 5)
    base_time += 16
    
    # 静置
    for i in range(10):
        time_points.append(base_time + i * 5)
        current_values.append(0)
    
    return time_points, current_values

try:
    # 创建基本工况数据
    time_basic, current_basic = create_conditions_data()
    
    df_basic = pd.DataFrame({
        '时间[s]': time_basic,
        '电流[A]': current_basic
    })
    
    # 保存基本工况文件
    basic_file = '计算工况_基本循环.xlsx'
    df_basic.to_excel(basic_file, index=False, sheet_name='计算工况')
    
    print(f"✅ 基本工况文件已创建: {basic_file}")
    print(f"📊 数据点数量: {len(df_basic)}")
    print("\n📋 基本工况数据预览:")
    print(df_basic.head(10).to_string(index=False))
    
    # 创建复杂工况数据
    time_complex, current_complex = create_complex_conditions()
    
    df_complex = pd.DataFrame({
        '时间[s]': time_complex,
        '电流[A]': [round(c, 1) for c in current_complex]
    })
    
    # 保存复杂工况文件
    complex_file = '计算工况_复杂场景.xlsx'
    df_complex.to_excel(complex_file, index=False, sheet_name='计算工况')
    
    print(f"\n✅ 复杂工况文件已创建: {complex_file}")
    print(f"📊 数据点数量: {len(df_complex)}")
    print("\n📋 复杂工况数据预览:")
    print(df_complex.head(10).to_string(index=False))
    
    # 创建英文版本
    df_basic_en = df_basic.copy()
    df_basic_en.columns = ['Time[s]', 'Current[A]']
    
    basic_file_en = '计算工况_基本循环_英文版.xlsx'
    df_basic_en.to_excel(basic_file_en, index=False, sheet_name='Working Conditions')
    
    print(f"\n✅ 英文版工况文件已创建: {basic_file_en}")
    
    # 统计信息
    print(f"\n📈 基本工况统计:")
    print(f"   时间范围: {min(time_basic)}s - {max(time_basic)}s")
    print(f"   电流范围: {min(current_basic)}A - {max(current_basic)}A")
    print(f"   充电时间: {sum(1 for c in current_basic if c > 0) * 5}s")
    print(f"   放电时间: {sum(1 for c in current_basic if c < 0) * 5}s")
    print(f"   静置时间: {sum(1 for c in current_basic if c == 0) * 5}s")
    
    print(f"\n📈 复杂工况统计:")
    print(f"   时间范围: {min(time_complex)}s - {max(time_complex)}s")
    print(f"   电流范围: {min(current_complex):.1f}A - {max(current_complex):.1f}A")
    
    print(f"\n🔧 使用方法:")
    print("1. 在浏览器中打开 http://localhost:5000/conditions")
    print("2. 点击'导入'按钮")
    print("3. 选择刚创建的Excel文件")
    print("4. 观察数据表格和图表显示")
    print("5. 设置计算条件后点击'计算'按钮")
    
except Exception as e:
    print(f"❌ 创建文件时出错: {e}")
    print("请确保已安装pandas和openpyxl库")
