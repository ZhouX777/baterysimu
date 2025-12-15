import json
from typing import Dict, Any, Tuple


class ValidationService:
    def __init__(self):
        self.rules = self._load_validation_rules()

    def _load_validation_rules(self) -> Dict[str, Any]:
        """加载验证规则"""
        # 从文件或数据库加载规则
        return {
            'Negative Electrode Collector Thickness': {
                'min': 1, 'max': 50, 'units': ['μm', 'um']
            },
            'Cell Width': {
                'min': 50, 'max': 500, 'units': ['mm']
            },
            # ... 其他规则
        }

    def validate_parameter(self, param: str, value: str, unit: str) -> Tuple[bool, str]:
        """验证单个参数"""
        if param not in self.rules:
            return True, ""  # 无规则则通过

        rule = self.rules[param]

        try:
            num_value = float(value)
        except ValueError:
            return False, "Value must be a number"

        if num_value < rule['min'] or num_value > rule['max']:
            return False, f"Value must be between {rule['min']} and {rule['max']}"

        if unit not in rule['units']:
            return False, f"Unit must be one of: {', '.join(rule['units'])}"

        return True, ""

    def validate_profile_info(self, profile_info: Dict[str, Any]) -> Tuple[bool, str]:
        """验证计算配置信息"""
        try:
            soc = float(profile_info.get('initial_soc', 0))
            temp = float(profile_info.get('initial_temp', 25))
            v_max = float(profile_info.get('v_max', 4.2))
            v_min = float(profile_info.get('v_min', 2.8))

            if not (0 <= soc <= 1):
                return False, "Initial SOC must be between 0 and 1"
            if not (-25 <= temp <= 50):
                return False, "Temperature must be between -25°C and 50°C"
            if not (2 <= v_min < v_max <= 5):
                return False, "Voltage limits invalid"

            return True, ""
        except (ValueError, TypeError):
            return False, "Invalid numeric values"
