#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
创建大量测试数据来展示滚动条效果
"""

import pandas as pd
import numpy as np

def create_large_test_data():
    """创建大量测试数据"""
    
    print("📊 创建大量测试数据来展示滚动条效果")
    print("=" * 50)
    
    # 创建500个数据点的复杂工况
    test_data = []
    
    print("🔄 生成复杂工况数据...")
    
    for i in range(500):
        time = i
        
        # 创建复杂的电流模式
        if i < 50:
            # 阶段1: 恒流放电 (0-49s, 60A)
            current = 60.0
        elif i < 100:
            # 阶段2: 线性减少 (50-99s, 60A -> 0A)
            current = 60.0 - (i - 50) * 1.2
        elif i < 150:
            # 阶段3: 休息 (100-149s, 0A)
            current = 0.0
        elif i < 200:
            # 阶段4: 恒流充电 (150-199s, -40A)
            current = -40.0
        elif i < 250:
            # 阶段5: 线性增加 (200-249s, -40A -> 0A)
            current = -40.0 + (i - 200) * 0.8
        elif i < 300:
            # 阶段6: 脉冲放电 (250-299s, 交替80A和0A)
            current = 80.0 if (i - 250) % 4 < 2 else 0.0
        elif i < 350:
            # 阶段7: 正弦波模式 (300-349s)
            current = 30.0 * np.sin((i - 300) * 0.2) + 20.0
        elif i < 400:
            # 阶段8: 阶梯放电 (350-399s)
            step = (i - 350) // 10
            current = 50.0 - step * 5.0
        elif i < 450:
            # 阶段9: 随机波动 (400-449s)
            base_current = 25.0
            noise = np.random.normal(0, 5)
            current = base_current + noise
        else:
            # 阶段10: 最终放电 (450-499s, 100A)
            current = 100.0
        
        test_data.append({
            '时间[s]': time,
            '放电电流[A]': round(current, 3)
        })
    
    # 保存为Excel文件
    df = pd.DataFrame(test_data)
    output_file = 'large_test_data.xlsx'
    df.to_excel(output_file, index=False)
    
    print(f"✅ 创建完成: {len(test_data)}个数据点")
    print(f"📁 文件保存: {output_file}")
    print(f"⏱️  时间范围: {test_data[0]['时间[s]']} - {test_data[-1]['时间[s]']}秒")
    print(f"⚡ 电流范围: {min(d['放电电流[A]'] for d in test_data):.3f} - {max(d['放电电流[A]'] for d in test_data):.3f}A")
    
    # 显示各阶段统计
    print("\n📋 各阶段数据统计:")
    stages = [
        (0, 49, "恒流放电", "60A"),
        (50, 99, "线性减少", "60A→0A"),
        (100, 149, "休息", "0A"),
        (150, 199, "恒流充电", "-40A"),
        (200, 249, "线性增加", "-40A→0A"),
        (250, 299, "脉冲放电", "80A/0A交替"),
        (300, 349, "正弦波", "20±30A"),
        (350, 399, "阶梯放电", "50A→0A"),
        (400, 449, "随机波动", "25±5A"),
        (450, 499, "最终放电", "100A")
    ]
    
    for start, end, name, desc in stages:
        stage_data = [d['放电电流[A]'] for d in test_data[start:end+1]]
        avg_current = sum(stage_data) / len(stage_data)
        print(f"   {name:8s} ({start:3d}-{end:3d}s): {desc:12s} 平均={avg_current:6.2f}A")
    
    print(f"\n🎯 使用方法:")
    print(f"   1. 访问 http://localhost:5000/conditions/")
    print(f"   2. 点击导入按钮")
    print(f"   3. 选择文件: {output_file}")
    print(f"   4. 查看左侧表格的滚动条效果")
    print(f"   5. 观察右侧图表的复杂工况曲线")
    
    return output_file

if __name__ == "__main__":
    create_large_test_data()
