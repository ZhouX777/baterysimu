#!/usr/bin/env python3
"""
调试Model对象数据
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models.model_manager import ModelManager

def debug_model_data():
    """调试Model对象数据"""
    print("🔍 调试Model对象数据...")
    
    model_manager = ModelManager()
    
    # 检查admin用户的数据
    user_id = "admin"
    model = model_manager.get_user_model(user_id)
    
    print(f"\n📋 用户 {user_id} 的设计参数:")
    print(f"总参数数量: {len(model.design_parameters)}")
    
    for param_name, param_data in model.design_parameters.items():
        value = param_data.get('value', '')
        unit = param_data.get('unit', '')
        source = param_data.get('source', 'template')
        print(f"   - {param_name}: {value} {unit} (来源: {source})")
    
    print(f"\n🔍 检查特定参数:")
    key_params = [
        'Cell Width',
        'Cell Height', 
        'Cell Nominal Capacity',
        'Negative Electrode Collector Thickness',
        'Initial Temperature',
        'Positive Electrode Coating Thickness',
        'Negative Electrode Coating Thickness',
        'Separator Thickness'
    ]
    
    for param in key_params:
        if param in model.design_parameters:
            data = model.design_parameters[param]
            print(f"   ✅ {param}: {data.get('value')} {data.get('unit')} (来源: {data.get('source', 'template')})")
        else:
            print(f"   ❌ {param}: 不存在")

if __name__ == "__main__":
    debug_model_data()
