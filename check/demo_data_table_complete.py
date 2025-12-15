#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
完整演示时间-电流数据表格显示功能
"""

import requests
import pandas as pd
import tempfile
import os

def demo_complete_data_table():
    """完整演示数据表格显示功能"""
    
    print("🎯 时间-电流数据提取及界面显示完整演示")
    print("=" * 60)
    
    base_url = "http://localhost:5000"
    
    # 1. 登录系统
    print("🔐 步骤1: 系统登录")
    session = requests.Session()
    login_data = {'username': 'admin', 'password': 'admin123'}
    
    login_response = session.post(f"{base_url}/auth/login", data=login_data)
    if login_response.status_code == 200:
        print("✅ 登录成功")
    else:
        print("❌ 登录失败")
        return False
    
    # 2. 使用标准模板文件
    print("\n📊 步骤2: 使用标准模板文件")
    template_path = "app/static/templates/calculation_conditions_template.xlsx"
    
    if os.path.exists(template_path):
        print(f"✅ 找到模板文件: {template_path}")
        
        # 读取模板文件信息
        template_df = pd.read_excel(template_path)
        print(f"📋 模板数据点: {len(template_df)}")
        print(f"📋 模板列名: {list(template_df.columns)}")
        print(f"⏱️  时间范围: {template_df.iloc[0, 0]} - {template_df.iloc[-1, 0]}秒")
        print(f"⚡ 电流范围: {template_df.iloc[:, 1].min()} - {template_df.iloc[:, 1].max()}A")
        
        # 上传模板文件
        with open(template_path, 'rb') as f:
            files = {'file': ('template.xlsx', f, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')}
            upload_response = session.post(f"{base_url}/conditions/import_excel", files=files)
        
        if upload_response.status_code == 200:
            result = upload_response.json()
            if result['status'] == 'success':
                print("✅ 模板文件导入成功")
                profile_jobid = result['profile_jobid']
            else:
                print(f"❌ 导入失败: {result['message']}")
                return False
        else:
            print(f"❌ 上传失败: {upload_response.status_code}")
            return False
    else:
        print(f"❌ 模板文件不存在: {template_path}")
        return False
    
    # 3. 验证数据提取
    print("\n📈 步骤3: 验证时间-电流数据提取")
    
    chart_response = session.get(f"{base_url}/conditions/get_chart_data")
    if chart_response.status_code == 200:
        chart_result = chart_response.json()
        if chart_result['status'] == 'success':
            chart_data = chart_result['chart_data']
            
            print("✅ 数据提取成功")
            print(f"📊 提取数据点: {chart_data['data_points']}")
            print(f"🆔 任务ID: {chart_data['profile_info']['profile_jobid'][:8]}...")
            
            time_data = chart_data['time']
            current_data = chart_data['current']
            
            print(f"⏱️  时间数据: {len(time_data)}个点")
            print(f"⚡ 电流数据: {len(current_data)}个点")
            
            # 验证数据结构
            print("\n📋 数据结构验证:")
            print(f"   - 时间数据类型: {type(time_data[0])}")
            print(f"   - 电流数据类型: {type(current_data[0])}")
            print(f"   - 数据完整性: {'✅ 通过' if len(time_data) == len(current_data) else '❌ 失败'}")
            
        else:
            print(f"❌ 数据提取失败: {chart_result['message']}")
            return False
    else:
        print(f"❌ 数据请求失败: {chart_response.status_code}")
        return False
    
    # 4. 展示数据样本
    print("\n📋 步骤4: 数据样本展示")
    
    print("   前10个数据点:")
    for i in range(min(10, len(time_data))):
        print(f"   {i+1:2d}. 时间: {time_data[i]:5.1f}s → 电流: {current_data[i]:7.3f}A")
    
    print("\n   中间10个数据点 (第40-49个):")
    start_idx = min(40, len(time_data) - 10)
    for i in range(start_idx, min(start_idx + 10, len(time_data))):
        print(f"   {i+1:2d}. 时间: {time_data[i]:5.1f}s → 电流: {current_data[i]:7.3f}A")
    
    print("\n   最后10个数据点:")
    start_idx = max(0, len(time_data) - 10)
    for i in range(start_idx, len(time_data)):
        print(f"   {i+1:2d}. 时间: {time_data[i]:5.1f}s → 电流: {current_data[i]:7.3f}A")
    
    # 5. 数据统计分析
    print("\n📊 步骤5: 数据统计分析")
    
    import statistics
    
    time_stats = {
        '最小值': min(time_data),
        '最大值': max(time_data),
        '平均值': statistics.mean(time_data),
        '中位数': statistics.median(time_data)
    }
    
    current_stats = {
        '最小值': min(current_data),
        '最大值': max(current_data),
        '平均值': statistics.mean(current_data),
        '中位数': statistics.median(current_data)
    }
    
    print("   时间数据统计:")
    for key, value in time_stats.items():
        print(f"   - {key}: {value:.3f}s")
    
    print("\n   电流数据统计:")
    for key, value in current_stats.items():
        print(f"   - {key}: {value:.3f}A")
    
    # 6. 界面功能说明
    print("\n🖥️  步骤6: 界面显示功能")
    
    print("   ✅ 数据信息卡片显示:")
    print("      - 数据点数量: 实时显示导入的数据点总数")
    print("      - 时间范围: 显示最小和最大时间值")
    print("      - 电流范围: 显示最小和最大电流值")
    print("      - 任务ID: 显示唯一的profile_jobid标识")
    
    print("\n   ✅ 数据表格功能:")
    print("      - 表格结构: 序号 | 时间(s) | 电流(A)")
    print("      - 显示控制: 可通过按钮显示/隐藏数据表格")
    print("      - 滚动查看: 支持表格内滚动查看大量数据")
    print("      - 数据导出: 支持导出CSV格式的时间-电流数据")
    
    print("\n   ✅ 图表可视化:")
    print("      - Chart.js绘图: 专业的时间-电流曲线图")
    print("      - 交互功能: 鼠标悬停查看具体数值")
    print("      - 坐标轴调整: 支持X/Y轴范围自定义")
    print("      - 实时更新: 导入数据后图表立即刷新")
    
    # 7. 操作流程说明
    print("\n🎛️  步骤7: 用户操作流程")
    
    print("   📤 数据导入:")
    print("      1. 点击文件选择框或拖拽Excel文件")
    print("      2. 系统自动验证文件格式(.xls/.xlsx)")
    print("      3. 解析时间列和电流列数据")
    print("      4. 生成唯一的profile_jobid")
    print("      5. 数据赋值给Model对象")
    
    print("\n   📊 数据查看:")
    print("      1. 查看数据信息卡片统计")
    print("      2. 点击'显示数据表'按钮")
    print("      3. 在表格中查看完整数据")
    print("      4. 使用滚动条浏览所有数据点")
    
    print("\n   📈 图表操作:")
    print("      1. 查看自动生成的时间-电流曲线")
    print("      2. 设置X轴时间显示范围")
    print("      3. 设置Y轴电流显示范围")
    print("      4. 点击重置按钮恢复默认范围")
    
    print("\n   💾 数据管理:")
    print("      1. 点击'导出数据'按钮下载CSV文件")
    print("      2. 点击'清除数据'按钮删除当前数据")
    print("      3. 点击'下载模板'获取标准格式文件")
    
    print("\n" + "=" * 60)
    print("🎉 时间-电流数据提取及界面显示演示完成！")
    
    print("\n✅ 已实现的核心功能:")
    print("   ① Excel文件导入 (.xls/.xlsx格式)")
    print("   ② 时间-电流数据完整提取")
    print("   ③ Model对象数据赋值 (profile_jobid)")
    print("   ④ 界面数据表格显示")
    print("   ⑤ Chart.js图表可视化")
    print("   ⑥ 坐标轴自定义调整")
    print("   ⑦ 数据导出和管理")
    
    print("\n🌐 Web界面特性:")
    print("   - 响应式设计，适配不同屏幕")
    print("   - 实时数据统计和状态显示")
    print("   - 交互式图表和表格操作")
    print("   - 用户友好的操作提示")
    print("   - 完整的数据管理功能")
    
    print(f"\n🚀 访问地址: http://localhost:5000/conditions/")
    print("   使用 admin/admin123 登录后即可体验完整功能")
    
    return True

if __name__ == "__main__":
    demo_complete_data_table()
