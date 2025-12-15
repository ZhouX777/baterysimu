import os
import json
import pandas as pd
import re
from io import BytesIO
from flask import send_file, current_app, make_response
from werkzeug.utils import secure_filename
from typing import Tuple, Dict, Any, Optional
from ..models.battery import BatteryModel


class FileService:
    """优化的文件服务类 - 支持按流程图导入Excel"""

    def __init__(self):
        self.allowed_extensions = {'xlsx', 'xls', 'csv', 'json'}
        # 加载设计参数模板作为参考
        self.template_parameters = self._load_template_parameters()

    def _load_template_parameters(self) -> Dict[str, Dict]:
        """加载模板参数作为匹配参考 - 要求①：内存中表对象按照默认地址的模板初始化"""
        template_params = {}
        try:
            template_path = 'templates/design_template.txt'
            if os.path.exists(template_path):
                with open(template_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()

                for line in lines:
                    line = line.strip()
                    if line and not line.startswith('#'):
                        parts = line.split('\t')
                        if len(parts) >= 3:
                            param_name = parts[0].strip()
                            expression = parts[1].strip()
                            description = parts[2].strip()

                            # 解析表达式获取值和单位
                            value, unit = self._parse_value_expression(expression)

                            template_params[param_name] = {
                                'name': param_name,
                                'default_value': str(value) if value is not None else expression,
                                'unit': unit.strip('[]') if unit else '',
                                'description': description
                            }
        except Exception as e:
            import traceback
            print(f"Warning: Failed to load template parameters: {e}")
            print(f"Traceback: {traceback.format_exc()}")

        return template_params

    def _allowed_file(self, filename: str) -> bool:
        """检查文件扩展名是否允许"""
        return '.' in filename and \
               filename.rsplit('.', 1)[1].lower() in self.allowed_extensions

    def _ensure_upload_dir(self):
        """确保上传目录存在"""
        upload_dir = current_app.config.get('UPLOAD_FOLDER', 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        return upload_dir

    def import_design_excel(self, file, model: BatteryModel) -> Tuple[bool, str]:
        """
        优化的设计参数Excel导入功能 - 按照流程图实现
        要求①：内存中表对象按照默认地址的模板初始化，名称字段不可更改，值和单位字段可更改
        要求②：文件格式需为.xls或.xlsx
        要求③：根据描述文本字符串去匹配内存中表对象的名称字段
        要求④：表达式中的值，分隔开单位后，须能转换为数值类型
        要求⑤：对于表达式为无量纲数的数据，单位字段保留空
        """
        try:
            # 步骤1: 文件格式检查
            if not file or file.filename == '':
                return False, "错误：文件格式不正确 - 未选择文件"

            # 要求②：检查文件扩展名（只允许.xls或.xlsx）
            if not file.filename.lower().endswith(('.xlsx', '.xls')):
                return False, "错误：文件格式不正确 - 请上传.xls或.xlsx格式的Excel文件"

            # 步骤2: 提取表达式和描述文本，数据处理
            try:
                df = pd.read_excel(file, engine='openpyxl' if file.filename.endswith('.xlsx') else 'xlrd')
            except Exception as e:
                return False, f"错误：文件格式不正确 - 无法读取Excel文件: {str(e)}"

            # 验证Excel列结构（支持多种列名格式）
            # 新格式：名称、表达式、描述
            new_format_cn = ['名称', '表达式', '描述']
            new_format_en = ['Name', 'Expression', 'Description']
            # 旧格式：参数描述、数值表达式
            old_format_cn = ['参数描述', '数值表达式']
            old_format_en = ['Parameter Description', 'Value Expression']

            if all(col in df.columns for col in new_format_cn):
                # 新格式：直接使用名称匹配
                name_col, value_col, desc_col = new_format_cn
                use_name_matching = True
            elif all(col in df.columns for col in new_format_en):
                # 新格式英文版
                name_col, value_col, desc_col = new_format_en
                use_name_matching = True
            elif all(col in df.columns for col in old_format_cn):
                # 旧格式：使用描述匹配
                desc_col, value_col = old_format_cn
                name_col = None
                use_name_matching = False
            elif all(col in df.columns for col in old_format_en):
                # 旧格式英文版
                desc_col, value_col = old_format_en
                name_col = None
                use_name_matching = False
            else:
                return False, f"错误：文件格式不正确 - Excel文件需要包含列：'名称'、'表达式'、'描述'（新格式）或'参数描述'、'数值表达式'（旧格式）"

            # 步骤3: 处理后数据格式检查，是否正确
            imported_count = 0
            error_rows = []

            for index, row in df.iterrows():
                try:
                    value_expression = str(row[value_col]).strip() if pd.notna(row[value_col]) else ''

                    if use_name_matching:
                        # 新格式：直接使用名称匹配
                        param_name = str(row[name_col]).strip() if pd.notna(row[name_col]) else ''
                        if not param_name or not value_expression:
                            continue

                        # 直接匹配参数名称
                        if param_name not in self.template_parameters:
                            error_rows.append(f"行{index+2}: 参数名称 '{param_name}' 不存在于模板中")
                            continue
                        matched_param = param_name
                    else:
                        # 旧格式：使用描述匹配
                        description = str(row[desc_col]).strip() if pd.notna(row[desc_col]) else ''
                        if not description or not value_expression:
                            continue

                        # 要求③：根据描述文本字符串去匹配内存中表对象的名称字段
                        matched_param = self._match_parameter_by_description(description)
                        if not matched_param:
                            error_rows.append(f"行{index+2}: 无法匹配参数描述 '{description}'")
                            continue

                    # 要求④⑤：表达式中的值，分隔开单位后，须能转换为数值类型；无量纲数据单位字段保留空
                    parsed_value, parsed_unit = self._parse_value_expression(value_expression)
                    if parsed_value is None:
                        error_rows.append(f"行{index+2}: 数值表达式 '{value_expression}' 无法转换为数值")
                        continue

                    # 步骤4: 将数据赋值给内存中表对象，并显示
                    # 要求①：名称字段不可更改，值和单位字段可更改
                    param_name = matched_param if isinstance(matched_param, str) else matched_param['name']
                    model.update_design_parameter(param_name, str(parsed_value), parsed_unit)
                    imported_count += 1

                except Exception as e:
                    error_rows.append(f"行{index+2}: 处理错误 - {str(e)}")
                    continue

            # 生成结果消息
            if imported_count > 0:
                message = f"成功导入 {imported_count} 个参数"
                if error_rows:
                    message += f"\n警告：{len(error_rows)} 行数据存在问题：\n" + "\n".join(error_rows[:5])
                    if len(error_rows) > 5:
                        message += f"\n... 还有 {len(error_rows)-5} 个错误"
                return True, message
            else:
                error_msg = "错误：请检查数据格式 - 没有成功导入任何参数"
                if error_rows:
                    error_msg += "\n详细错误：\n" + "\n".join(error_rows[:5])
                return False, error_msg

        except Exception as e:
            return False, f"导入失败：{str(e)}"

    def _match_parameter_by_description(self, description: str) -> Dict:
        """要求③：根据描述文本字符串去匹配内存中表对象的名称字段"""
        description_lower = description.lower()

        # 直接匹配参数名称
        for param_name, param_info in self.template_parameters.items():
            if param_name.lower() == description_lower:
                return param_info

        # 匹配描述文本
        for param_name, param_info in self.template_parameters.items():
            param_desc = param_info.get('description', '').lower()
            if param_desc and param_desc in description_lower:
                return param_info

        # 关键词匹配映射表
        keyword_mapping = {
            # 中文关键词 - 精确匹配
            '电池宽度': 'Cell Width',
            '电池高度': 'Cell Height',
            '电池厚度': 'Cell Thickness',
            '电池标称容量': 'Cell Nominal Capacity',
            '负极集流体厚度': 'Negative Electrode Collector Thickness',
            '正极集流体厚度': 'Positive Electrode Collector Thickness',
            '电极涂层厚度': 'Positive Electrode Coating Thickness',  # 默认映射到正极涂层
            '电极孔隙率': 'Positive Electrode Porosity',  # 默认映射到正极孔隙率
            '电解液电导率': 'Electrolyte Conductivity',
            '初始温度': 'Initial Temperature',
            # 中文关键词 - 部分匹配
            '宽度': 'Cell Width',
            '高度': 'Cell Height',
            '厚度': 'Cell Thickness',
            '容量': 'Cell Nominal Capacity',
            '负极': 'Negative Electrode Collector Thickness',
            '正极': 'Positive Electrode Collector Thickness',
            '涂层': 'Positive Electrode Coating Thickness',
            '孔隙率': 'Positive Electrode Porosity',
            '电导率': 'Electrolyte Conductivity',
            '温度': 'Initial Temperature',
            # 英文关键词
            'width': 'Cell Width',
            'height': 'Cell Height',
            'thickness': 'Cell Thickness',
            'capacity': 'Cell Nominal Capacity',
            'negative': 'Negative Electrode Collector Thickness',
            'positive': 'Positive Electrode Collector Thickness',
            'coating': 'Positive Electrode Coating Thickness',
            'porosity': 'Positive Electrode Porosity',
            'conductivity': 'Electrolyte Conductivity',
            'temperature': 'Initial Temperature'
        }

        for keyword, param_name in keyword_mapping.items():
            if keyword in description_lower and param_name in self.template_parameters:
                return self.template_parameters[param_name]

        return None

    def _parse_value_expression(self, expression: str) -> Tuple[float, str]:
        """
        要求④⑤：解析数值表达式，分离数值和单位
        表达式中的值，分隔开单位后，须能转换为数值类型
        对于表达式为无量纲数的数据，单位字段保留空

        支持格式：
        - "0.1 m" → (0.1, "m")
        - "10e-6 m" → (1e-5, "m")
        - "0.5" → (0.5, "")
        - "25°C" → (25, "°C")
        - "3.7 V" → (3.7, "V")
        - "1000 mAh" → (1000, "mAh")
        """
        try:
            expression = expression.strip()

            # 正则表达式匹配数值和单位
            # 匹配科学计数法、小数、整数，后面可能跟单位
            pattern = r'^([+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?)\s*(.*)$'
            match = re.match(pattern, expression)

            if match:
                value_str = match.group(1)
                unit_str = match.group(2).strip()

                # 转换数值
                try:
                    value = float(value_str)
                except ValueError:
                    return None, ""

                # 处理单位（要求⑤：无量纲数据单位字段保留空）
                if not unit_str or unit_str == '-' or unit_str.lower() in ['dimensionless', '无量纲', 'none']:
                    unit_str = ""

                return value, unit_str
            else:
                # 尝试直接转换为数值（无单位）
                try:
                    value = float(expression)
                    return value, ""
                except ValueError:
                    return None, ""

        except Exception:
            return None, ""

    def export_design_excel(self, model: BatteryModel) -> Any:
        """导出设计参数为Excel文件 - 使用新的三列格式（名称|表达式|描述）"""
        try:
            # 准备数据 - 按照模板参数顺序导出
            data = []

            # 定义参数顺序（与模板文件一致）
            param_order = [
                'L_nec', 'L_neg', 'L_sep', 'L_pos', 'L_pec',
                'W_cell', 'H_cell', 'n_layer', 'Q_cell',
                'PD_pos', 'PD_neg', 'Pos_loading', 'Neg_loading',
                'Q_pos_perg_Cycle', 'Q_neg_perg_Cycle', 'epsl_sep'
            ]

            for param_name in param_order:
                # 获取参数信息
                param_data = model.design_parameters.get(param_name, {})
                param_info = self.template_parameters.get(param_name, {})

                # 获取当前值和单位
                value = param_data.get('value', param_info.get('default_value', ''))
                unit = param_data.get('unit', param_info.get('unit', ''))
                description = param_info.get('description', param_name)

                # 构建表达式（值[单位]格式）
                if unit and unit.strip() and not unit.startswith('[') and not any(char in unit for char in ['负极', '正极', '隔膜', '电芯', '材料', '层数', '容量', '密度', '比例', '孔隙率']):
                    # 有效的单位（不包含中文描述）
                    clean_unit = unit.strip('[]')  # 移除可能存在的方括号
                    expression = f"{value}[{clean_unit}]"
                else:
                    # 无量纲参数或单位包含描述信息
                    expression = str(value)

                data.append({
                    '名称': param_name,
                    '表达式': expression,
                    '描述': description
                })

            if not data:
                # 如果没有数据，使用模板默认值
                data = [
                    {'名称': 'L_nec', '表达式': '6[um]', '描述': '负极集流体厚度'},
                    {'名称': 'L_neg', '表达式': '146[um]', '描述': '负极材料厚度'},
                    {'名称': 'L_sep', '表达式': '12[um]', '描述': '隔膜厚度'},
                    {'名称': 'L_pos', '表达式': '162[um]', '描述': '正极材料厚度'},
                    {'名称': 'L_pec', '表达式': '14[um]', '描述': '正极集流体厚度'},
                    {'名称': 'W_cell', '表达式': '200[mm]', '描述': '电芯宽度(正极极片宽度)'},
                    {'名称': 'H_cell', '表达式': '100[mm]', '描述': '电芯高度(正极极片高度)'},
                    {'名称': 'n_layer', '表达式': '24', '描述': '正极集流体层数'},
                    {'名称': 'Q_cell', '表达式': '53.865[Ah]', '描述': '电芯标称容量'},
                    {'名称': 'PD_pos', '表达式': '2.5[g/cm³]', '描述': '正极材料压实密度'},
                    {'名称': 'PD_neg', '表达式': '1.304[g/cm³]', '描述': '负极材料压实密度'},
                    {'名称': 'Pos_loading', '表达式': '0.97', '描述': '正极材料活性物质比例'},
                    {'名称': 'Neg_loading', '表达式': '0.97', '描述': '负极材料活性物质比例'},
                    {'名称': 'Q_pos_perg_Cycle', '表达式': '170[mAh/g]', '描述': '正极循环克容量'},
                    {'名称': 'Q_neg_perg_Cycle', '表达式': '372[mAh/g]', '描述': '负极循环克容量'},
                    {'名称': 'epsl_sep', '表达式': '0.38', '描述': '隔膜孔隙率'}
                ]

            # 创建DataFrame
            df = pd.DataFrame(data)

            # 创建Excel文件
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='设计输入表', index=False)

                # 格式化工作表
                worksheet = writer.sheets['设计输入表']

                # 设置列宽
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width

            output.seek(0)

            # 创建响应
            response = make_response(output.getvalue())
            response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            # 使用URL编码的中文文件名，兼容各种浏览器
            from urllib.parse import quote
            filename_encoded = quote('设计输入表.xlsx', safe='')
            response.headers['Content-Disposition'] = f'attachment; filename*=UTF-8\'\'{filename_encoded}'

            return response

        except Exception as e:
            return f"导出失败：{str(e)}", 500

    def save_uploaded_file(self, file) -> Tuple[bool, str, Optional[str]]:
        """保存上传的文件"""
        if not file or file.filename == '':
            return False, "No file selected", None

        if not self._allowed_file(file.filename):
            return False, "File type not allowed", None

        try:
            upload_dir = self._ensure_upload_dir()
            filename = secure_filename(file.filename)

            # 避免文件名冲突
            base_name, ext = os.path.splitext(filename)
            counter = 1
            while os.path.exists(os.path.join(upload_dir, filename)):
                filename = f"{base_name}_{counter}{ext}"
                counter += 1

            file_path = os.path.join(upload_dir, filename)
            file.save(file_path)

            return True, "File uploaded successfully", file_path

        except Exception as e:
            return False, f"Error saving file: {str(e)}", None

    def export_materials_template(self) -> Any:
        """导出材料数据模板"""
        try:
            # 创建材料模板数据
            template_data = [
                {
                    'Material ID': 'anode_example',
                    'Name': 'Example Anode Material',
                    'Category': 'anode',
                    'Property Name': 'Specific Capacity',
                    'Property Value': 372.0,
                    'Property Unit': 'mAh/g',
                    'Property Description': 'Theoretical specific capacity',
                    'Material Description': 'Example anode material',
                    'Manufacturer': 'Example Corp'
                },
                {
                    'Material ID': 'anode_example',
                    'Name': 'Example Anode Material',
                    'Category': 'anode',
                    'Property Name': 'Density',
                    'Property Value': 2.26,
                    'Property Unit': 'g/cm³',
                    'Property Description': 'Material density',
                    'Material Description': 'Example anode material',
                    'Manufacturer': 'Example Corp'
                }
            ]

            df = pd.DataFrame(template_data)

            # 创建Excel文件
            output = BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, sheet_name='Materials Template', index=False)

                # 添加说明工作表
                instructions = pd.DataFrame({
                    'Instructions': [
                        '1. Fill in the material data in the "Materials Template" sheet',
                        '2. Each row represents one property of a material',
                        '3. Materials with multiple properties should have multiple rows with the same Material ID',
                        '4. Category must be one of: anode, cathode, electrolyte, separator',
                        '5. Save the file and upload it to import materials',
                        '',
                        'Required Columns:',
                        '- Material ID: Unique identifier for the material',
                        '- Name: Display name of the material',
                        '- Category: Material category (anode/cathode/electrolyte/separator)',
                        '- Property Name: Name of the material property',
                        '- Property Value: Numeric value of the property',
                        '- Property Unit: Unit of measurement',
                        '- Property Description: Description of the property',
                        '- Material Description: Overall description of the material',
                        '- Manufacturer: Material manufacturer (optional)'
                    ]
                })
                instructions.to_excel(writer, sheet_name='Instructions', index=False)

            output.seek(0)

            return send_file(
                output,
                as_attachment=True,
                download_name='materials_template.xlsx',
                mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )

        except Exception as e:
            raise Exception(f"Error creating materials template: {str(e)}")

    def export_model_json(self, model: BatteryModel) -> Any:
        """导出模型为JSON文件"""
        try:
            model_data = model.to_dict()

            output = BytesIO()
            json_str = json.dumps(model_data, indent=2, ensure_ascii=False)
            output.write(json_str.encode('utf-8'))
            output.seek(0)

            return send_file(
                output,
                as_attachment=True,
                download_name='battery_model.json',
                mimetype='application/json'
            )

        except Exception as e:
            raise Exception(f"Error creating JSON file: {str(e)}")

    def import_model_json(self, file, model: BatteryModel) -> Tuple[bool, str]:
        """从JSON文件导入模型"""
        if not file or file.filename == '':
            return False, "No file selected"

        if not file.filename.endswith('.json'):
            return False, "File must be a JSON file"

        try:
            data = json.load(file)
            model.from_dict(data)
            return True, "Model imported successfully"

        except json.JSONDecodeError:
            return False, "Invalid JSON file format"
        except Exception as e:
            return False, f"Error importing model: {str(e)}"