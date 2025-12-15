import json
import os
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict


@dataclass
class MaterialProperty:
    """材料属性"""
    name: str
    value: float
    unit: str
    description: str = ""


@dataclass
class Material:
    """材料模型"""
    id: str
    name: str
    category: str  # 'anode', 'cathode', 'electrolyte', 'separator'
    properties: Dict[str, MaterialProperty]
    description: str = ""
    manufacturer: str = ""

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'id': self.id,
            'name': self.name,
            'category': self.category,
            'properties': {k: asdict(v) for k, v in self.properties.items()},
            'description': self.description,
            'manufacturer': self.manufacturer
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Material':
        """从字典创建材料对象"""
        properties = {}
        for k, v in data.get('properties', {}).items():
            properties[k] = MaterialProperty(**v)

        return cls(
            id=data['id'],
            name=data['name'],
            category=data['category'],
            properties=properties,
            description=data.get('description', ''),
            manufacturer=data.get('manufacturer', '')
        )


class MaterialsManager:
    """材料管理器"""

    def __init__(self, data_file: str = 'data/materials.json'):
        self.data_file = data_file
        self._ensure_data_file()
        self._materials_cache = None

    def _ensure_data_file(self):
        """确保数据文件存在"""
        os.makedirs(os.path.dirname(self.data_file), exist_ok=True)
        if not os.path.exists(self.data_file):
            # 创建默认材料数据
            default_materials = self._create_default_materials()
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(default_materials, f, indent=2, ensure_ascii=False)

    def _create_default_materials(self) -> Dict[str, Any]:
        """创建默认材料数据"""
        return {
            "anode_graphite": {
                "id": "anode_graphite",
                "name": "Graphite",
                "category": "anode",
                "properties": {
                    "specific_capacity": {
                        "name": "Specific Capacity",
                        "value": 372.0,
                        "unit": "mAh/g",
                        "description": "Theoretical specific capacity"
                    },
                    "density": {
                        "name": "Density",
                        "value": 2.26,
                        "unit": "g/cm³",
                        "description": "Material density"
                    },
                    "potential": {
                        "name": "Potential vs Li/Li+",
                        "value": 0.1,
                        "unit": "V",
                        "description": "Average potential"
                    }
                },
                "description": "Standard graphite anode material",
                "manufacturer": "Generic"
            },
            "cathode_nmc": {
                "id": "cathode_nmc",
                "name": "NMC (LiNi0.8Mn0.1Co0.1O2)",
                "category": "cathode",
                "properties": {
                    "specific_capacity": {
                        "name": "Specific Capacity",
                        "value": 200.0,
                        "unit": "mAh/g",
                        "description": "Practical specific capacity"
                    },
                    "density": {
                        "name": "Density",
                        "value": 4.7,
                        "unit": "g/cm³",
                        "description": "Material density"
                    },
                    "potential": {
                        "name": "Potential vs Li/Li+",
                        "value": 3.8,
                        "unit": "V",
                        "description": "Average potential"
                    }
                },
                "description": "High energy density cathode material",
                "manufacturer": "Generic"
            },
            "electrolyte_lipo": {
                "id": "electrolyte_lipo",
                "name": "LiPF6 in EC/DMC",
                "category": "electrolyte",
                "properties": {
                    "conductivity": {
                        "name": "Ionic Conductivity",
                        "value": 10.0,
                        "unit": "mS/cm",
                        "description": "Ionic conductivity at 25°C"
                    },
                    "density": {
                        "name": "Density",
                        "value": 1.2,
                        "unit": "g/cm³",
                        "description": "Electrolyte density"
                    }
                },
                "description": "Standard liquid electrolyte",
                "manufacturer": "Generic"
            },
            "separator_pe": {
                "id": "separator_pe",
                "name": "Polyethylene Separator",
                "category": "separator",
                "properties": {
                    "thickness": {
                        "name": "Thickness",
                        "value": 20.0,
                        "unit": "μm",
                        "description": "Separator thickness"
                    },
                    "porosity": {
                        "name": "Porosity",
                        "value": 40.0,
                        "unit": "%",
                        "description": "Separator porosity"
                    },
                    "density": {
                        "name": "Density",
                        "value": 0.95,
                        "unit": "g/cm³",
                        "description": "Material density"
                    }
                },
                "description": "Standard PE separator",
                "manufacturer": "Generic"
            }
        }

    def _load_materials(self) -> Dict[str, Material]:
        """加载材料数据"""
        if self._materials_cache is None:
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                self._materials_cache = {
                    k: Material.from_dict(v) for k, v in data.items()
                }
            except (FileNotFoundError, json.JSONDecodeError):
                self._materials_cache = {}
        return self._materials_cache

    def get_all_materials(self) -> Dict[str, Material]:
        """获取所有材料"""
        return self._load_materials()

    def get_materials_by_category(self, category: str) -> Dict[str, Material]:
        """根据类别获取材料"""
        materials = self._load_materials()
        return {k: v for k, v in materials.items() if v.category == category}

    def get_material(self, material_id: str) -> Optional[Material]:
        """获取单个材料"""
        materials = self._load_materials()
        return materials.get(material_id)

    def get_categories(self) -> List[str]:
        """获取所有材料类别"""
        return ['anode', 'cathode', 'electrolyte', 'separator']

    def search_materials(self, query: str, category: str = None) -> Dict[str, Material]:
        """搜索材料"""
        materials = self._load_materials()
        results = {}

        query = query.lower()
        for k, material in materials.items():
            if category and material.category != category:
                continue

            if (query in material.name.lower() or
                query in material.description.lower() or
                query in material.manufacturer.lower()):
                results[k] = material

        return results