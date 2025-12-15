#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建计算工况模板文件
"""

import pandas as pd
import os

def create_calculation_template():
    """创建计算工况模板Excel文件"""
    
    # 创建数据
    data = []
    for i in range(93):  # 0到92秒
        if i == 0:
            current = 0  # 第一秒电流为0
        else:
            current = 53.865  # 其他时间电流为53.865A
        
        data.append({
            '时间[s]': i,
            '放电电流[A]': current
        })
    
    # 创建DataFrame
    df = pd.DataFrame(data)
    
    # 确保templates目录存在
    os.makedirs('templates', exist_ok=True)
    
    # 保存为Excel文件
    template_path = 'templates/calculation_conditions_template.xlsx'
    df.to_excel(template_path, index=False, sheet_name='计算工况')
    
    print(f"✅ 计算工况模板文件已创建: {template_path}")
    print(f"📊 数据点数量: {len(data)}")
    print(f"⏱️  时间范围: {data[0]['时间[s]']} - {data[-1]['时间[s]']} 秒")
    print(f"⚡ 电流范围: {min(item['放电电流[A]'] for item in data)} - {max(item['放电电流[A]'] for item in data)} A")
    
    return template_path

if __name__ == "__main__":
    create_calculation_template()
