#!/usr/bin/env python3
"""
创建优化的测试Excel文件来验证新的导入功能
"""

import pandas as pd
import os

def create_test_excel():
    """创建测试Excel文件"""
    print("🔧 创建测试Excel文件...")
    
    # 测试数据 - 按照新的格式（参数描述 + 数值表达式）
    test_data = [
        {
            '参数描述': 'Width of the battery cell',
            '数值表达式': '0.15 m'
        },
        {
            '参数描述': 'Height of the battery cell', 
            '数值表达式': '0.12 m'
        },
        {
            '参数描述': 'Thickness of the battery cell',
            '数值表达式': '0.008 m'
        },
        {
            '参数描述': 'Nominal capacity of the cell',
            '数值表达式': '5000 mAh'
        },
        {
            '参数描述': 'Negative electrode collector thickness',
            '数值表达式': '10e-6 m'
        },
        {
            '参数描述': 'Positive electrode collector thickness', 
            '数值表达式': '15e-6 m'
        },
        {
            '参数描述': 'Electrode coating thickness',
            '数值表达式': '50e-6 m'
        },
        {
            '参数描述': 'Electrode porosity',
            '数值表达式': '0.4'  # 无量纲数据
        },
        {
            '参数描述': 'Electrolyte conductivity',
            '数值表达式': '1.2 S/m'
        },
        {
            '参数描述': 'Initial temperature',
            '数值表达式': '25°C'
        }
    ]
    
    # 创建DataFrame
    df = pd.DataFrame(test_data)
    
    # 保存为Excel文件
    filename = '设计输入表_优化测试文件.xlsx'
    df.to_excel(filename, index=False, engine='openpyxl')
    
    print(f"✅ 测试Excel文件已创建: {filename}")
    print(f"📊 包含 {len(test_data)} 个测试参数")
    
    # 显示文件内容
    print("\n📋 文件内容预览:")
    for i, row in enumerate(test_data, 1):
        print(f"  {i}. {row['参数描述']} → {row['数值表达式']}")
    
    return filename

def create_english_test_excel():
    """创建英文版测试Excel文件"""
    print("\n🔧 创建英文版测试Excel文件...")
    
    # 英文测试数据
    test_data_en = [
        {
            'Parameter Description': 'Width of the battery cell',
            'Value Expression': '0.15 m'
        },
        {
            'Parameter Description': 'Height of the battery cell', 
            'Value Expression': '0.12 m'
        },
        {
            'Parameter Description': 'Thickness of the battery cell',
            'Value Expression': '0.008 m'
        },
        {
            'Parameter Description': 'Nominal capacity of the cell',
            'Value Expression': '5000 mAh'
        },
        {
            'Parameter Description': 'Negative electrode collector thickness',
            'Value Expression': '10e-6 m'
        },
        {
            'Parameter Description': 'Positive electrode collector thickness', 
            'Value Expression': '15e-6 m'
        },
        {
            'Parameter Description': 'Electrode coating thickness',
            'Value Expression': '50e-6 m'
        },
        {
            'Parameter Description': 'Electrode porosity',
            'Value Expression': '0.4'  # Dimensionless
        },
        {
            'Parameter Description': 'Electrolyte conductivity',
            'Value Expression': '1.2 S/m'
        },
        {
            'Parameter Description': 'Initial temperature',
            'Value Expression': '25°C'
        }
    ]
    
    # 创建DataFrame
    df_en = pd.DataFrame(test_data_en)
    
    # 保存为Excel文件
    filename_en = 'Design_Input_Table_Optimized_Test_EN.xlsx'
    df_en.to_excel(filename_en, index=False, engine='openpyxl')
    
    print(f"✅ 英文测试Excel文件已创建: {filename_en}")
    print(f"📊 包含 {len(test_data_en)} 个测试参数")
    
    return filename_en

def create_error_test_excel():
    """创建包含错误的测试Excel文件"""
    print("\n🔧 创建错误测试Excel文件...")
    
    # 包含各种错误的测试数据
    error_test_data = [
        {
            '参数描述': 'Width of the battery cell',
            '数值表达式': '0.15 m'  # 正确
        },
        {
            '参数描述': 'Unknown parameter description',  # 无法匹配的参数
            '数值表达式': '100 mm'
        },
        {
            '参数描述': 'Height of the battery cell',
            '数值表达式': 'invalid_value m'  # 无效数值
        },
        {
            '参数描述': 'Thickness of the battery cell',
            '数值表达式': '0.008 m'  # 正确
        },
        {
            '参数描述': 'Nominal capacity of the cell',
            '数值表达式': 'abc mAh'  # 无效数值
        },
        {
            '参数描述': 'Electrode porosity',
            '数值表达式': '0.4'  # 正确，无量纲
        }
    ]
    
    # 创建DataFrame
    df_error = pd.DataFrame(error_test_data)
    
    # 保存为Excel文件
    filename_error = '设计输入表_错误测试文件.xlsx'
    df_error.to_excel(filename_error, index=False, engine='openpyxl')
    
    print(f"✅ 错误测试Excel文件已创建: {filename_error}")
    print(f"📊 包含 {len(error_test_data)} 个测试参数（其中包含错误）")
    
    return filename_error

if __name__ == "__main__":
    try:
        print("🚀 开始创建测试Excel文件...")
        
        # 创建中文版测试文件
        cn_file = create_test_excel()
        
        # 创建英文版测试文件
        en_file = create_english_test_excel()
        
        # 创建错误测试文件
        error_file = create_error_test_excel()
        
        print(f"\n🎯 所有测试文件创建完成！")
        print(f"📁 文件列表:")
        print(f"  1. {cn_file} - 中文版正确测试文件")
        print(f"  2. {en_file} - 英文版正确测试文件")
        print(f"  3. {error_file} - 错误测试文件")
        
        print(f"\n💡 使用方法:")
        print(f"  1. 启动应用: python run.py")
        print(f"  2. 登录并进入设计输入表界面")
        print(f"  3. 上传这些Excel文件测试导入功能")
        print(f"  4. 验证导入结果和错误处理")
        
    except Exception as e:
        print(f"❌ 创建测试文件失败: {e}")
        import traceback
        traceback.print_exc()
