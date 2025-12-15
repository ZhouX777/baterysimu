#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
材料数据库管理类
基于文件系统的材料库，支持逐层访问和材料对象实例化
"""

import os
import pandas as pd
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
import re


@dataclass
class MaterialParameter:
    """材料参数类"""
    name: str
    expression: str
    description: str
    value: Optional[float] = None
    unit: Optional[str] = None
    
    def __post_init__(self):
        """解析表达式中的数值和单位"""
        if self.expression and '[' in self.expression and ']' in self.expression:
            # 解析 "数值[单位]" 格式
            match = re.match(r'^([^[]+)\[([^\]]+)\]$', self.expression.strip())
            if match:
                try:
                    self.value = float(match.group(1))
                    self.unit = match.group(2)
                except ValueError:
                    # 如果不是纯数值，保持原表达式
                    pass
        else:
            # 尝试解析纯数值
            try:
                self.value = float(self.expression)
                self.unit = None
            except ValueError:
                # 保持原表达式（可能是公式）
                pass


@dataclass
class Material:
    """材料对象类"""
    material_type: str  # pos_material, sep_material, neg_material
    category: str       # LFP, NCM, Electrolyte, Carbon, Carbon+Si
    name: str          # 材料名称
    parameters: Dict[str, MaterialParameter]
    file_path: str
    
    def get_parameter(self, param_name: str) -> Optional[MaterialParameter]:
        """获取指定参数"""
        return self.parameters.get(param_name)
    
    def get_parameter_value(self, param_name: str) -> Optional[float]:
        """获取参数数值"""
        param = self.get_parameter(param_name)
        return param.value if param else None
    
    def get_parameter_expression(self, param_name: str) -> Optional[str]:
        """获取参数表达式"""
        param = self.get_parameter(param_name)
        return param.expression if param else None


class MaterialDatabase:
    """材料数据库类"""
    
    def __init__(self, base_path: str = "data/materials"):
        self.base_path = base_path
        self._ensure_base_path()
        self._material_structure = self._scan_material_structure()
    
    def _ensure_base_path(self):
        """确保基础路径存在"""
        os.makedirs(self.base_path, exist_ok=True)
    
    def _scan_material_structure(self) -> Dict[str, List[str]]:
        """扫描材料库结构"""
        structure = {}
        
        if not os.path.exists(self.base_path):
            return structure
        
        # 扫描材料类型目录
        for material_type in os.listdir(self.base_path):
            type_path = os.path.join(self.base_path, material_type)
            if os.path.isdir(type_path):
                categories = []
                
                # 扫描材料分类目录
                for category in os.listdir(type_path):
                    category_path = os.path.join(type_path, category)
                    if os.path.isdir(category_path):
                        # 检查是否有材料文件
                        material_file = os.path.join(category_path, f"{material_type}.txt")
                        if os.path.exists(material_file):
                            categories.append(category)
                
                if categories:
                    structure[material_type] = sorted(categories)
        
        return structure
    
    def get_material_types(self) -> List[str]:
        """获取所有材料类型"""
        return list(self._material_structure.keys())
    
    def get_categories(self, material_type: str) -> List[str]:
        """获取指定材料类型的所有分类"""
        return self._material_structure.get(material_type, [])
    
    def get_material_structure(self) -> Dict[str, List[str]]:
        """获取完整的材料库结构"""
        return self._material_structure.copy()
    
    def load_material(self, material_type: str, category: str) -> Optional[Material]:
        """加载指定的材料对象"""
        try:
            # 构建文件路径
            material_file = os.path.join(
                self.base_path, material_type, category, f"{material_type}.txt"
            )
            
            if not os.path.exists(material_file):
                return None
            
            # 读取材料文件
            parameters = self._parse_material_file(material_file)
            
            # 创建材料对象
            material = Material(
                material_type=material_type,
                category=category,
                name=f"{category}_{material_type}",
                parameters=parameters,
                file_path=material_file
            )
            
            return material
            
        except Exception as e:
            print(f"加载材料失败 {material_type}/{category}: {e}")
            return None
    
    def _parse_material_file(self, file_path: str) -> Dict[str, MaterialParameter]:
        """解析材料文件"""
        parameters = {}
        
        try:
            # 尝试读取为CSV格式
            df = pd.read_csv(file_path, sep='\t', encoding='utf-8')
            
            # 检查文件格式
            if '名称' in df.columns and '表达式' in df.columns and '描述' in df.columns:
                # 标准参数格式
                for _, row in df.iterrows():
                    param = MaterialParameter(
                        name=str(row['名称']),
                        expression=str(row['表达式']),
                        description=str(row['描述'])
                    )
                    parameters[param.name] = param
                    
            elif 'soc' in df.columns and 'dEeqdT' in df.columns:
                # 负极材料特殊格式
                # 将SOC-dEeqdT数据转换为参数格式
                soc_data = df['soc'].tolist()
                deeqdt_data = df['dEeqdT'].tolist()
                
                # 创建SOC数据参数
                param_soc = MaterialParameter(
                    name='soc_data',
                    expression=str(soc_data),
                    description='SOC数据点'
                )
                parameters['soc_data'] = param_soc
                
                # 创建dEeqdT数据参数
                param_deeqdt = MaterialParameter(
                    name='dEeqdT_data',
                    expression=str(deeqdt_data),
                    description='温度系数数据'
                )
                parameters['dEeqdT_data'] = param_deeqdt
                
                # 创建数据点数量参数
                param_count = MaterialParameter(
                    name='data_points',
                    expression=str(len(soc_data)),
                    description='数据点数量'
                )
                parameters['data_points'] = param_count
            
        except Exception as e:
            print(f"解析材料文件失败 {file_path}: {e}")
        
        return parameters
    
    def refresh_structure(self):
        """刷新材料库结构"""
        self._material_structure = self._scan_material_structure()
    
    def get_material_info(self, material_type: str, category: str) -> Dict[str, Any]:
        """获取材料信息摘要"""
        material = self.load_material(material_type, category)
        if not material:
            return {}
        
        info = {
            'material_type': material.material_type,
            'category': material.category,
            'name': material.name,
            'parameter_count': len(material.parameters),
            'parameters': {}
        }
        
        # 添加参数信息
        for param_name, param in material.parameters.items():
            info['parameters'][param_name] = {
                'expression': param.expression,
                'description': param.description,
                'value': param.value,
                'unit': param.unit
            }
        
        return info
    
    def search_materials(self, keyword: str) -> List[Dict[str, str]]:
        """搜索材料"""
        results = []
        
        for material_type, categories in self._material_structure.items():
            for category in categories:
                if keyword.lower() in category.lower() or keyword.lower() in material_type.lower():
                    results.append({
                        'material_type': material_type,
                        'category': category,
                        'name': f"{category}_{material_type}"
                    })
        
        return results


# 全局材料数据库实例
material_database = MaterialDatabase()
