import json
import os
import uuid
import shutil
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path


class BatteryModel:
    """电池模型类 - 每个用户都有独立的实例"""

    def __init__(self, user_id: str = None):
        self.user_id = user_id
        self.model_id = str(uuid.uuid4())
        self.created_at = datetime.now().isoformat()
        self.updated_at = datetime.now().isoformat()

        # 核心数据
        self.design_parameters = {}
        self.selected_materials = {}
        self.calculation_profile = []
        self.profile_info = {}
        self.calculation_conditions = {}
        self.jobs = []

        # 材料对象
        self.pos_material = None  # 正极材料对象
        self.sep_material = None  # 隔膜材料对象
        self.neg_material = None  # 负极材料对象

        # 初始化默认模板
        self._initialize_from_templates()

    def _initialize_from_templates(self):
        """使用默认模板文件初始化Model对象"""
        try:
            # 加载设计参数模板
            design_template_path = Path('templates/design_template.txt')
            if design_template_path.exists():
                self._load_design_template(design_template_path)

            # 加载材料模板
            materials_template_path = Path('templates/materials_template.txt')
            if materials_template_path.exists():
                self._load_materials_template(materials_template_path)

            # 加载计算条件模板
            conditions_template_path = Path('templates/conditions_template.txt')
            if conditions_template_path.exists():
                self._load_conditions_template(conditions_template_path)

        except Exception as e:
            print(f"Warning: Failed to load templates: {e}")
            # 使用默认值
            self._set_default_values()

    def _load_design_template(self, template_path: Path):
        """加载设计参数模板"""
        with open(template_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                parts = line.split('\t')
                if len(parts) >= 3:
                    param_name = parts[0].strip()
                    default_value = parts[1].strip()
                    unit = parts[2].strip()
                    self.design_parameters[param_name] = {
                        'value': default_value,
                        'unit': unit,
                        'source': 'template'
                    }

    def _load_materials_template(self, template_path: Path):
        """加载材料模板"""
        with open(template_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        current_category = None
        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                if line.startswith('[') and line.endswith(']'):
                    current_category = line[1:-1].lower()
                elif current_category and '\t' in line:
                    parts = line.split('\t')
                    if len(parts) >= 2:
                        material_id = parts[0].strip()
                        material_name = parts[1].strip()
                        self.selected_materials[current_category] = {
                            'id': material_id,
                            'name': material_name,
                            'source': 'template'
                        }

    def _load_conditions_template(self, template_path: Path):
        """加载计算条件模板"""
        with open(template_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                parts = line.split('\t')
                if len(parts) >= 2:
                    condition_name = parts[0].strip()
                    default_value = parts[1].strip()
                    self.calculation_conditions[condition_name] = {
                        'value': default_value,
                        'source': 'template'
                    }

    def _set_default_values(self):
        """设置默认值（当模板文件不存在时）"""
        # 默认设计参数
        self.design_parameters = {
            'Cell Width': {'value': '0.1', 'unit': 'm', 'source': 'default'},
            'Cell Height': {'value': '0.1', 'unit': 'm', 'source': 'default'},
            'Cell Nominal Capacity': {'value': '10', 'unit': 'Ah', 'source': 'default'},
            'Negative Electrode Collector Thickness': {'value': '10e-6', 'unit': 'm', 'source': 'default'},
            'Positive Electrode Collector Thickness': {'value': '15e-6', 'unit': 'm', 'source': 'default'},
        }

        # 默认计算条件
        self.calculation_conditions = {
            'Initial SOC': {'value': '50', 'source': 'default'},
            'Initial Temperature': {'value': '25', 'source': 'default'},
            'Upper Voltage Limit': {'value': '4.2', 'source': 'default'},
            'Lower Voltage Limit': {'value': '2.8', 'source': 'default'},
        }

    def update_design_parameter(self, param: str, value: str, unit: str = None):
        """更新设计参数"""
        if param not in self.design_parameters:
            self.design_parameters[param] = {}

        self.design_parameters[param]['value'] = value
        if unit:
            self.design_parameters[param]['unit'] = unit
        self.design_parameters[param]['source'] = 'user_input'
        self._update_timestamp()

    def update_material_selection(self, category: str, material_id: str, material_name: str):
        """更新材料选择"""
        self.selected_materials[category] = {
            'id': material_id,
            'name': material_name,
            'source': 'user_selection'
        }
        self._update_timestamp()

    def update_calculation_profile(self, profile_data: List[List], profile_info: Dict = None):
        """更新计算工况"""
        self.calculation_profile = profile_data
        if profile_info:
            self.profile_info = profile_info
        self._update_timestamp()

    def update_calculation_conditions(self, conditions: Dict):
        """更新计算条件"""
        for key, value in conditions.items():
            if key not in self.calculation_conditions:
                self.calculation_conditions[key] = {}
            self.calculation_conditions[key]['value'] = value
            self.calculation_conditions[key]['source'] = 'user_input'
        self._update_timestamp()

    def _update_timestamp(self):
        """更新时间戳"""
        self.updated_at = datetime.now().isoformat()

    def get_available_parameters(self) -> List[str]:
        """获取可用参数列表"""
        return list(self.design_parameters.keys())

    def to_dict(self) -> Dict[str, Any]:
        """转换为字典格式"""
        return {
            'user_id': self.user_id,
            'model_id': self.model_id,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'design': self.design_parameters,
            'materials': self.selected_materials,
            'profile': self.calculation_profile,
            'profileinfo': self.profile_info,
            'conditions': self.calculation_conditions,
            'jobs': self.jobs
        }

    def from_dict(self, data: Dict[str, Any]):
        """从字典加载数据"""
        self.user_id = data.get('user_id', self.user_id)
        self.model_id = data.get('model_id', self.model_id)
        self.created_at = data.get('created_at', self.created_at)
        self.updated_at = data.get('updated_at', self.updated_at)
        self.design_parameters = data.get('design', {})
        self.selected_materials = data.get('materials', {})
        self.calculation_profile = data.get('profile', [])
        self.profile_info = data.get('profileinfo', {})
        self.calculation_conditions = data.get('conditions', {})
        self.jobs = data.get('jobs', [])

    def validate_calculation_parameters(self) -> Dict[str, Any]:
        """验证计算参数的完整性"""
        errors = []
        warnings = []

        # 检查工况数据
        if not self.calculation_profile or len(self.calculation_profile) == 0:
            errors.append("缺少计算工况数据")

        # 检查初始条件
        required_fields = {
            'initialSOC': (0, 1, "初始SOC"),
            'initialTemp': (-25, 50, "初始温度"),
            'upperVoltage': (2, 5, "上限电压"),
            'lowerVoltage': (2, 5, "下限电压")
        }

        for field, (min_val, max_val, desc) in required_fields.items():
            value = self.profile_info.get(field) if self.profile_info else None
            if value is None:
                errors.append(f"缺少{desc}")
            elif not isinstance(value, (int, float)):
                errors.append(f"{desc}必须为数值")
            elif value < min_val or value > max_val:
                errors.append(f"{desc}超出合理范围({min_val}-{max_val})")

        # 检查电压范围关系
        if self.profile_info:
            upper_v = self.profile_info.get('upperVoltage')
            lower_v = self.profile_info.get('lowerVoltage')
            if upper_v is not None and lower_v is not None:
                if lower_v >= upper_v:
                    errors.append("下限电压必须小于上限电压")

        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'warnings': warnings
        }

    def create_calculation_job(self) -> str:
        """创建计算任务并序列化为txt文件"""
        job_id = str(uuid.uuid4())
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        job_dir = Path(f'jobs/{self.user_id}/{job_id}_{timestamp}')

        # 创建任务目录
        job_dir.mkdir(parents=True, exist_ok=True)

        # 按照图片结构序列化各个组件
        self._serialize_material_components(job_dir)
        self._serialize_other_components(job_dir)

        # 创建任务记录
        job_info = {
            'id': job_id,
            'timestamp': timestamp,
            'directory': str(job_dir),
            'status': 'created',
            'created_at': datetime.now().isoformat()
        }

        self.jobs.append(job_info)
        self._update_timestamp()

        return job_id

    def _serialize_material_components(self, job_dir: Path):
        """序列化材料组件为多个txt文件"""
        # 正极材料 (pos_material)
        if 'cathode' in self.selected_materials:
            self._serialize_pos_material(job_dir)

        # 隔膜材料 (sep_material)
        if 'separator' in self.selected_materials:
            self._serialize_sep_material(job_dir)

        # 负极材料 (neg_material)
        if 'anode' in self.selected_materials:
            self._serialize_neg_material(job_dir)

    def _serialize_pos_material(self, job_dir: Path):
        """序列化正极材料为多个txt文件"""
        pos_material = self.selected_materials.get('cathode', {})
        material_id = pos_material.get('id', 'pos_001')

        # pos_material.txt - 主材料信息
        with open(job_dir / 'pos_material.txt', 'w', encoding='utf-8') as f:
            f.write(f"# Positive Electrode Material\n")
            f.write(f"Material_ID\t{material_id}\n")
            f.write(f"Material_Name\t{pos_material.get('name', 'Unknown')}\n")
            f.write(f"Category\tcathode\n")

        # K_pos.txt - 正极反应动力学参数
        with open(job_dir / 'K_pos.txt', 'w', encoding='utf-8') as f:
            f.write("# Positive Electrode Kinetic Parameters\n")
            f.write("k0\t1e-5\tA/m²\tExchange current density\n")
            f.write("alpha_a\t0.5\t-\tAnodic transfer coefficient\n")
            f.write("alpha_c\t0.5\t-\tCathodic transfer coefficient\n")

        # Ds_pos.txt - 正极扩散系数
        with open(job_dir / 'Ds_pos.txt', 'w', encoding='utf-8') as f:
            f.write("# Positive Electrode Diffusion Coefficient\n")
            f.write("Ds\t1e-14\tm²/s\tSolid diffusion coefficient\n")
            f.write("Temperature_dependence\tArrhenius\t-\tTemperature dependence\n")

        # Eeq_pos.txt - 正极平衡电位
        with open(job_dir / 'Eeq_pos.txt', 'w', encoding='utf-8') as f:
            f.write("# Positive Electrode Equilibrium Potential\n")
            f.write("SOC\tPotential[V]\n")
            # 示例数据
            soc_values = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
            pot_values = [3.2, 3.3, 3.4, 3.5, 3.6, 3.7, 3.8, 3.9, 4.0, 4.1, 4.2]
            for soc, pot in zip(soc_values, pot_values):
                f.write(f"{soc}\t{pot}\n")

        # dEeq_pos.txt - 正极平衡电位温度系数
        with open(job_dir / 'dEeq_pos.txt', 'w', encoding='utf-8') as f:
            f.write("# Positive Electrode Equilibrium Potential Temperature Coefficient\n")
            f.write("SOC\tdE/dT[V/K]\n")
            for soc in soc_values:
                f.write(f"{soc}\t-0.0001\n")

        # Ea_kpos.txt - 正极反应活化能
        with open(job_dir / 'Ea_kpos.txt', 'w', encoding='utf-8') as f:
            f.write("# Positive Electrode Reaction Activation Energy\n")
            f.write("Ea\t35000\tJ/mol\tActivation energy\n")

        # Ea_dspos.txt - 正极扩散活化能
        with open(job_dir / 'Ea_dspos.txt', 'w', encoding='utf-8') as f:
            f.write("# Positive Electrode Diffusion Activation Energy\n")
            f.write("Ea_ds\t20000\tJ/mol\tDiffusion activation energy\n")

    def _serialize_sep_material(self, job_dir: Path):
        """序列化隔膜材料为多个txt文件"""
        sep_material = self.selected_materials.get('separator', {})
        material_id = sep_material.get('id', 'sep_001')

        # sep_material.txt - 隔膜材料信息
        with open(job_dir / 'sep_material.txt', 'w', encoding='utf-8') as f:
            f.write(f"# Separator Material\n")
            f.write(f"Material_ID\t{material_id}\n")
            f.write(f"Material_Name\t{sep_material.get('name', 'Unknown')}\n")
            f.write(f"Category\tseparator\n")

        # Sigma_el.txt - 电解液电导率
        with open(job_dir / 'Sigma_el.txt', 'w', encoding='utf-8') as f:
            f.write("# Electrolyte Conductivity\n")
            f.write("Temperature[K]\tConductivity[S/m]\n")
            temps = [273, 283, 293, 303, 313, 323]
            conductivities = [0.8, 0.9, 1.0, 1.1, 1.2, 1.3]
            for temp, cond in zip(temps, conductivities):
                f.write(f"{temp}\t{cond}\n")

        # trNum.txt - 传递数
        with open(job_dir / 'trNum.txt', 'w', encoding='utf-8') as f:
            f.write("# Transport Number\n")
            f.write("t_plus\t0.363\t-\tLi+ transport number\n")

        # fol.txt - 活度系数
        with open(job_dir / 'fol.txt', 'w', encoding='utf-8') as f:
            f.write("# Activity Coefficient\n")
            f.write("Concentration[mol/m³]\tActivity_Coefficient\n")
            concs = [500, 750, 1000, 1250, 1500]
            activities = [0.65, 0.68, 0.70, 0.72, 0.75]
            for conc, act in zip(concs, activities):
                f.write(f"{conc}\t{act}\n")

        # Dl.txt - 扩散系数
        with open(job_dir / 'Dl.txt', 'w', encoding='utf-8') as f:
            f.write("# Liquid Diffusion Coefficient\n")
            f.write("Temperature[K]\tDiffusion_Coefficient[m²/s]\n")
            for temp in temps:
                diff_coeff = 2e-10 * (temp / 298.15) ** 1.5
                f.write(f"{temp}\t{diff_coeff:.2e}\n")

    def _serialize_neg_material(self, job_dir: Path):
        """序列化负极材料为多个txt文件"""
        neg_material = self.selected_materials.get('anode', {})
        material_id = neg_material.get('id', 'neg_001')

        # neg_material.txt - 负极材料信息
        with open(job_dir / 'neg_material.txt', 'w', encoding='utf-8') as f:
            f.write(f"# Negative Electrode Material\n")
            f.write(f"Material_ID\t{material_id}\n")
            f.write(f"Material_Name\t{neg_material.get('name', 'Unknown')}\n")
            f.write(f"Category\tanode\n")

        # K_neg.txt - 负极反应动力学参数
        with open(job_dir / 'K_neg.txt', 'w', encoding='utf-8') as f:
            f.write("# Negative Electrode Kinetic Parameters\n")
            f.write("k0\t5e-6\tA/m²\tExchange current density\n")
            f.write("alpha_a\t0.5\t-\tAnodic transfer coefficient\n")
            f.write("alpha_c\t0.5\t-\tCathodic transfer coefficient\n")

        # Ds_neg.txt - 负极扩散系数
        with open(job_dir / 'Ds_neg.txt', 'w', encoding='utf-8') as f:
            f.write("# Negative Electrode Diffusion Coefficient\n")
            f.write("Ds\t3.9e-14\tm²/s\tSolid diffusion coefficient\n")
            f.write("Temperature_dependence\tArrhenius\t-\tTemperature dependence\n")

        # Eeq_neg.txt - 负极平衡电位
        with open(job_dir / 'Eeq_neg.txt', 'w', encoding='utf-8') as f:
            f.write("# Negative Electrode Equilibrium Potential\n")
            f.write("SOC\tPotential[V]\n")
            # 示例数据
            soc_values = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
            pot_values = [0.05, 0.08, 0.10, 0.12, 0.14, 0.16, 0.18, 0.20, 0.22, 0.25, 0.30]
            for soc, pot in zip(soc_values, pot_values):
                f.write(f"{soc}\t{pot}\n")

        # dEeq_neg.txt - 负极平衡电位温度系数
        with open(job_dir / 'dEeq_neg.txt', 'w', encoding='utf-8') as f:
            f.write("# Negative Electrode Equilibrium Potential Temperature Coefficient\n")
            f.write("SOC\tdE/dT[V/K]\n")
            for soc in soc_values:
                f.write(f"{soc}\t0.0001\n")

        # Ea_kneg.txt - 负极反应活化能
        with open(job_dir / 'Ea_kneg.txt', 'w', encoding='utf-8') as f:
            f.write("# Negative Electrode Reaction Activation Energy\n")
            f.write("Ea\t30000\tJ/mol\tActivation energy\n")

        # Ea_dsneg.txt - 负极扩散活化能
        with open(job_dir / 'Ea_dsneg.txt', 'w', encoding='utf-8') as f:
            f.write("# Negative Electrode Diffusion Activation Energy\n")
            f.write("Ea_ds\t18000\tJ/mol\tDiffusion activation energy\n")

    def _serialize_other_components(self, job_dir: Path):
        """序列化其他组件为txt文件"""
        # peo_material.txt - 电解质材料
        electrolyte_material = self.selected_materials.get('electrolyte', {})
        with open(job_dir / 'peo_material.txt', 'w', encoding='utf-8') as f:
            f.write("# Electrolyte Material\n")
            f.write(f"Material_ID\t{electrolyte_material.get('id', 'elec_001')}\n")
            f.write(f"Material_Name\t{electrolyte_material.get('name', 'Unknown')}\n")
            f.write(f"Category\telectrolyte\n")

        # nec_material.txt - 负极集流体材料
        with open(job_dir / 'nec_material.txt', 'w', encoding='utf-8') as f:
            f.write("# Negative Electrode Collector Material\n")
            f.write("Material_ID\tcu_collector\n")
            f.write("Material_Name\tCopper Foil\n")
            f.write("Category\tcollector\n")
            f.write("Conductivity\t5.96e7\tS/m\tElectrical conductivity\n")

        # profileinfo.txt - 工况信息
        with open(job_dir / 'profileinfo.txt', 'w', encoding='utf-8') as f:
            f.write("# Profile Information\n")
            for key, value in self.profile_info.items():
                f.write(f"{key}\t{value}\n")

        # profile_1.txt - 计算工况数据
        with open(job_dir / 'profile_1.txt', 'w', encoding='utf-8') as f:
            f.write("# Calculation Profile\n")
            if self.calculation_profile:
                # 写入数据头
                if len(self.calculation_profile) > 0:
                    num_cols = len(self.calculation_profile[0])
                    if num_cols >= 2:
                        f.write("Time[s]\tCurrent[A]")
                        if num_cols > 2:
                            for i in range(2, num_cols):
                                f.write(f"\tColumn_{i+1}")
                        f.write("\n")

                # 写入数据
                for row in self.calculation_profile:
                    f.write("\t".join(map(str, row)) + "\n")

        # design_info.txt - 设计参数信息
        with open(job_dir / 'design_info.txt', 'w', encoding='utf-8') as f:
            f.write("# Design Parameters\n")
            f.write("# Parameter_Name\tValue\tUnit\tSource\n")
            for param_name, param_data in self.design_parameters.items():
                value = param_data.get('value', '')
                unit = param_data.get('unit', '')
                source = param_data.get('source', 'unknown')
                f.write(f"{param_name}\t{value}\t{unit}\t{source}\n")

            # 添加计算条件
            f.write("\n# Calculation Conditions\n")
            for condition_name, condition_data in self.calculation_conditions.items():
                value = condition_data.get('value', '')
                source = condition_data.get('source', 'unknown')
                f.write(f"{condition_name}\t{value}\t-\t{source}\n")
