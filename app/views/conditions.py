from flask import Blueprint, request, session, render_template, jsonify, redirect, url_for, flash, make_response
from ..models.model_manager import model_manager
from ..models.battery import BatteryModel
from ..services.validation_service import ValidationService
from ..services.calculation_service import CalculationService
from ..utils.decorators import require_login
import pandas as pd
import io
import json
import uuid
from datetime import datetime

conditions_bp = Blueprint('conditions', __name__, url_prefix='/conditions')
validation_service = ValidationService()
calculation_service = CalculationService()


@conditions_bp.route('/')
@require_login
def conditions_config():
    """计算条件配置页面"""
    user_id = session.get('user_id')
    model = model_manager.get_user_model(user_id)

    # 默认配置信息
    default_profile_info = {
        'initial_soc': 0.5,
        'initial_temp': 25.0,
        'v_max': 4.2,
        'v_min': 2.8,
        'c_rate_charge': 1.0,
        'c_rate_discharge': 1.0,
        'cycles': 100,
        'temperature_profile': 'constant',
        'aging_model': 'calendar'
    }

    # 合并现有配置和默认配置
    profile_info = {**default_profile_info, **model.profile_info}

    return render_template('conditions/config.html',
                         profile_info=profile_info,
                         calculation_profile=model.calculation_profile)


@conditions_bp.route('/update_profile_info', methods=['POST'])
@require_login
def update_profile_info():
    """更新profile_info中的字段"""
    user_id = session.get('user_id')
    model = model_manager.get_user_model(user_id)

    data = request.get_json()
    field = data.get('field')
    value = data.get('value')

    # 验证字段名
    allowed_fields = ['initialSOC', 'initialTemp', 'upperVoltage', 'lowerVoltage']
    if field not in allowed_fields:
        return jsonify({'status': 'error', 'message': f'不允许的字段: {field}'}), 400

    # 更新字段
    if not hasattr(model, 'profile_info') or model.profile_info is None:
        model.profile_info = {}

    model.profile_info[field] = value
    model._update_timestamp()
    model_manager.save_user_model(user_id, model)

    return jsonify({'status': 'success', 'message': f'{field} 更新成功'})


@conditions_bp.route('/add_profile_step', methods=['POST'])
@require_login
def add_profile_step():
    """添加计算步骤"""
    data = request.json
    step_type = data.get('type')
    parameters = data.get('parameters', {})

    # 验证步骤类型
    valid_types = ['charge', 'discharge', 'rest', 'cv_charge', 'cc_discharge']
    if step_type not in valid_types:
        return jsonify({'status': 'error', 'message': 'Invalid step type'}), 400

    # 创建步骤
    step = {
        'type': step_type,
        'parameters': parameters,
        'id': len(session.get('model', {}).get('profile', [])) + 1
    }

    # 添加到模型
    model = BatteryModel()
    model.from_dict(session.get('model', {}))
    model.calculation_profile.append(step)
    session['model'] = model.to_dict()
    session.modified = True

    return jsonify({'status': 'success', 'step': step})


@conditions_bp.route('/remove_profile_step', methods=['POST'])
@require_login
def remove_profile_step():
    """移除计算步骤"""
    data = request.json
    step_id = data.get('step_id')

    if step_id is None:
        return jsonify({'status': 'error', 'message': 'Step ID required'}), 400

    # 从模型中移除步骤
    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    # 找到并移除步骤
    model.calculation_profile = [
        step for step in model.calculation_profile
        if step.get('id') != step_id
    ]

    session['model'] = model.to_dict()
    session.modified = True

    return jsonify({'status': 'success'})


@conditions_bp.route('/reorder_profile_steps', methods=['POST'])
@require_login
def reorder_profile_steps():
    """重新排序计算步骤"""
    data = request.json
    step_ids = data.get('step_ids', [])

    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    # 重新排序步骤
    old_profile = model.calculation_profile.copy()
    new_profile = []

    for step_id in step_ids:
        for step in old_profile:
            if step.get('id') == step_id:
                new_profile.append(step)
                break

    model.calculation_profile = new_profile
    session['model'] = model.to_dict()
    session.modified = True

    return jsonify({'status': 'success'})


@conditions_bp.route('/validate_profile', methods=['POST'])
@require_login
def validate_profile():
    """验证整个计算配置"""
    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    errors = []
    warnings = []

    # 验证配置信息
    is_valid, error_msg = validation_service.validate_profile_info(model.profile_info)
    if not is_valid:
        errors.append(f"Profile info: {error_msg}")

    # 验证计算步骤
    if not model.calculation_profile:
        warnings.append("No calculation steps defined")

    # 检查步骤的逻辑性
    for i, step in enumerate(model.calculation_profile):
        step_type = step.get('type')
        parameters = step.get('parameters', {})

        if step_type in ['charge', 'discharge']:
            if 'c_rate' not in parameters:
                errors.append(f"Step {i+1}: C-rate not specified")
            elif not isinstance(parameters['c_rate'], (int, float)) or parameters['c_rate'] <= 0:
                errors.append(f"Step {i+1}: Invalid C-rate")

        if step_type == 'rest':
            if 'duration' not in parameters:
                errors.append(f"Step {i+1}: Rest duration not specified")
            elif not isinstance(parameters['duration'], (int, float)) or parameters['duration'] <= 0:
                errors.append(f"Step {i+1}: Invalid rest duration")

    # 检查是否有充电和放电步骤的平衡
    charge_steps = sum(1 for step in model.calculation_profile if step.get('type') in ['charge', 'cv_charge'])
    discharge_steps = sum(1 for step in model.calculation_profile if step.get('type') in ['discharge', 'cc_discharge'])

    if charge_steps == 0:
        warnings.append("No charging steps defined")
    if discharge_steps == 0:
        warnings.append("No discharging steps defined")

    return jsonify({
        'status': 'success',
        'valid': len(errors) == 0,
        'errors': errors,
        'warnings': warnings
    })


@conditions_bp.route('/load_preset/<preset_name>')
@require_login
def load_preset(preset_name):
    """加载预设配置"""
    presets = {
        'basic_cycle': {
            'profile_info': {
                'initial_soc': 0.0,
                'initial_temp': 25.0,
                'v_max': 4.2,
                'v_min': 2.8,
                'c_rate_charge': 1.0,
                'c_rate_discharge': 1.0,
                'cycles': 1
            },
            'profile': [
                {'type': 'charge', 'parameters': {'c_rate': 1.0, 'end_condition': 'voltage'}, 'id': 1},
                {'type': 'rest', 'parameters': {'duration': 600}, 'id': 2},
                {'type': 'discharge', 'parameters': {'c_rate': 1.0, 'end_condition': 'voltage'}, 'id': 3},
                {'type': 'rest', 'parameters': {'duration': 600}, 'id': 4}
            ]
        },
        'capacity_test': {
            'profile_info': {
                'initial_soc': 1.0,
                'initial_temp': 25.0,
                'v_max': 4.2,
                'v_min': 2.8,
                'c_rate_charge': 0.5,
                'c_rate_discharge': 0.2,
                'cycles': 1
            },
            'profile': [
                {'type': 'discharge', 'parameters': {'c_rate': 0.2, 'end_condition': 'voltage'}, 'id': 1},
                {'type': 'rest', 'parameters': {'duration': 1800}, 'id': 2},
                {'type': 'charge', 'parameters': {'c_rate': 0.5, 'end_condition': 'voltage'}, 'id': 3},
                {'type': 'cv_charge', 'parameters': {'voltage': 4.2, 'end_current': 0.05}, 'id': 4}
            ]
        },
        'cycle_life': {
            'profile_info': {
                'initial_soc': 0.5,
                'initial_temp': 25.0,
                'v_max': 4.1,
                'v_min': 3.0,
                'c_rate_charge': 1.0,
                'c_rate_discharge': 1.0,
                'cycles': 1000
            },
            'profile': [
                {'type': 'charge', 'parameters': {'c_rate': 1.0, 'end_condition': 'voltage'}, 'id': 1},
                {'type': 'discharge', 'parameters': {'c_rate': 1.0, 'end_condition': 'voltage'}, 'id': 2}
            ]
        }
    }

    if preset_name not in presets:
        return jsonify({'status': 'error', 'message': 'Preset not found'}), 404

    # 加载预设到模型
    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    preset = presets[preset_name]
    model.profile_info.update(preset['profile_info'])
    model.calculation_profile = preset['profile']

    session['model'] = model.to_dict()
    session.modified = True

    return jsonify({'status': 'success', 'message': f'Preset "{preset_name}" loaded successfully'})


@conditions_bp.route('/import_excel', methods=['POST'])
@require_login
def import_conditions_excel():
    """导入计算工况Excel文件"""
    try:
        if 'file' not in request.files:
            return jsonify({'status': 'error', 'message': '未上传文件'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'status': 'error', 'message': '未选择文件'}), 400

        # 验证文件格式
        if not file.filename.lower().endswith(('.xlsx', '.xls')):
            return jsonify({'status': 'error', 'message': '文件类型必须为.xls或.xlsx'}), 400

        # 读取Excel文件
        df = pd.read_excel(file)

        # 验证列名 - 支持多种格式
        possible_time_cols = ['时间[s]', 'Time[s]', '时间', 'Time', 'time']
        possible_current_cols = ['放电电流[A]', '电流[A]', 'Current[A]', '放电电流', '电流', 'Current', 'current']

        time_col = None
        current_col = None

        # 查找时间列
        for col in df.columns:
            if col in possible_time_cols:
                time_col = col
                break

        # 查找电流列
        for col in df.columns:
            if col in possible_current_cols:
                current_col = col
                break

        if not time_col or not current_col:
            return jsonify({
                'status': 'error',
                'message': '文件格式错误：请确保包含时间列（时间[s]）和电流列（放电电流[A]）'
            }), 400

        # 提取数据
        conditions_data = []
        for index, row in df.iterrows():
            time_val = row[time_col]
            current_val = row[current_col]

            if pd.notna(time_val) and pd.notna(current_val):
                try:
                    conditions_data.append({
                        'time': float(time_val),
                        'current': float(current_val)
                    })
                except (ValueError, TypeError):
                    continue

        if not conditions_data:
            return jsonify({
                'status': 'error',
                'message': '文件中没有找到有效的时间-电流数据'
            }), 400

        # 数据验证
        validation_errors = validate_conditions_data(conditions_data)
        if validation_errors:
            return jsonify({
                'status': 'error',
                'message': '数据验证失败: ' + '; '.join(validation_errors)
            }), 400

        # 获取用户模型并保存数据
        user_id = session.get('user_id')
        model = model_manager.get_user_model(user_id)

        # 生成唯一的profile_jobid
        profile_jobid = str(uuid.uuid4())

        # 将数据赋值给Model对象的profile_jobid成员
        model.calculation_profile = conditions_data
        model.profile_info['profile_jobid'] = profile_jobid
        model.profile_info['data_points'] = len(conditions_data)
        model.profile_info['time_range'] = [conditions_data[0]['time'], conditions_data[-1]['time']]
        model.profile_info['current_range'] = [
            min(item['current'] for item in conditions_data),
            max(item['current'] for item in conditions_data)
        ]

        # 保存模型
        model_manager.save_user_model(user_id, model)

        return jsonify({
            'status': 'success',
            'message': f'成功导入{len(conditions_data)}个数据点',
            'profile_jobid': profile_jobid,
            'data_points': len(conditions_data),
            'time_range': model.profile_info['time_range'],
            'current_range': model.profile_info['current_range'],
            'conditions_data': conditions_data[:100]  # 只返回前100个点用于预览
        })

    except Exception as e:
        return jsonify({'status': 'error', 'message': f'导入失败: {str(e)}'}), 500


@conditions_bp.route('/get_chart_data')
@require_login
def get_chart_data():
    """获取绘图数据"""
    try:
        user_id = session.get('user_id')
        model = model_manager.get_user_model(user_id)

        if not model.calculation_profile:
            return jsonify({
                'status': 'error',
                'message': '没有可用的计算工况数据'
            }), 400

        # 准备绘图数据
        chart_data = {
            'time': [item['time'] for item in model.calculation_profile],
            'current': [item['current'] for item in model.calculation_profile],
            'profile_info': model.profile_info,
            'data_points': len(model.calculation_profile)
        }

        return jsonify({
            'status': 'success',
            'chart_data': chart_data
        })

    except Exception as e:
        return jsonify({'status': 'error', 'message': f'获取数据失败: {str(e)}'}), 500


@conditions_bp.route('/get_profile_info', methods=['GET'])
@require_login
def get_profile_info():
    """获取profile_info数据"""
    user_id = session.get('user_id')
    model = model_manager.get_user_model(user_id)

    return jsonify({
        'status': 'success',
        'profile_info': model.profile_info if hasattr(model, 'profile_info') and model.profile_info else {}
    })

@conditions_bp.route('/clear_data', methods=['POST'])
@require_login
def clear_data():
    """清除计算工况数据"""
    try:
        user_id = session.get('user_id')
        model = model_manager.get_user_model(user_id)

        # 清除数据
        model.calculation_profile = []
        model.profile_info.pop('profile_jobid', None)
        model.profile_info.pop('data_points', None)
        model.profile_info.pop('time_range', None)
        model.profile_info.pop('current_range', None)

        # 保存模型
        model_manager.save_user_model(user_id, model)

        return jsonify({
            'status': 'success',
            'message': '数据已清除'
        })

    except Exception as e:
        return jsonify({'status': 'error', 'message': f'清除数据失败: {str(e)}'}), 500


@conditions_bp.route('/export_excel', methods=['POST'])
@require_login
def export_conditions_excel():
    """导出计算工况Excel文件"""
    try:
        data = request.json
        conditions_data = data.get('conditions_data', [])

        if not conditions_data:
            return jsonify({'status': 'error', 'message': '没有数据可导出'}), 400

        # 创建DataFrame
        df = pd.DataFrame(conditions_data)
        df.columns = ['时间[s]', '电流[A]']

        # 创建Excel文件
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='计算工况', index=False)

        output.seek(0)

        # 创建响应
        response = make_response(output.getvalue())
        response.headers['Content-Type'] = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        response.headers['Content-Disposition'] = 'attachment; filename=working_conditions.xlsx'

        return response

    except Exception as e:
        return jsonify({'status': 'error', 'message': f'导出失败: {str(e)}'}), 500


@conditions_bp.route('/start_calculation', methods=['POST'])
@require_login
def start_calculation():
    """开始计算 - 按照流程图实现"""
    try:
        user_id = session.get('user_id')
        model = model_manager.get_user_model(user_id)

        data = request.get_json()

        # 更新初始条件到model
        if data.get('initialSOC') is not None:
            model.profile_info = model.profile_info or {}
            model.profile_info['initialSOC'] = data.get('initialSOC')
        if data.get('initialTemp') is not None:
            model.profile_info = model.profile_info or {}
            model.profile_info['initialTemp'] = data.get('initialTemp')
        if data.get('upperVoltage') is not None:
            model.profile_info = model.profile_info or {}
            model.profile_info['upperVoltage'] = data.get('upperVoltage')
        if data.get('lowerVoltage') is not None:
            model.profile_info = model.profile_info or {}
            model.profile_info['lowerVoltage'] = data.get('lowerVoltage')

        # 验证参数完整性 - 对应流程图"序列化过程中 - 没有值为null的成员"
        validation_result = model.validate_calculation_parameters()

        if not validation_result['valid']:
            return jsonify({
                'status': 'error',
                'message': '参数验证失败: ' + '; '.join(validation_result['errors'])
            }), 400

        # 创建计算任务 - 对应流程图"在指定目录下创建随机名称文件夹"
        job_id = model.create_calculation_job()
        model_manager.save_user_model(user_id, model)

        # 获取任务目录
        job_dir = None
        for job in model.jobs:
            if job['id'] == job_id:
                job_dir = job['directory']
                break

        if not job_dir:
            return jsonify({
                'status': 'error',
                'message': '任务目录创建失败'
            }), 500

        # 启动计算内核调用（异步）
        from ..services.calculation_service import CalculationService
        calc_service = CalculationService()

        # 在后台启动计算
        def run_calculation_async():
            try:
                print(f"🚀 启动异步计算任务: {job_id}")
                result = calc_service.run_calculation_with_kernel(job_dir)

                # 更新任务状态
                for job in model.jobs:
                    if job['id'] == job_id:
                        job['status'] = result['status']
                        job['result'] = result
                        break

                model_manager.save_user_model(user_id, model)
                print(f"✅ 计算任务完成: {job_id}")

            except Exception as e:
                print(f"❌ 计算任务失败: {job_id}, 错误: {e}")
                # 更新任务状态为失败
                for job in model.jobs:
                    if job['id'] == job_id:
                        job['status'] = 'failed'
                        job['error'] = str(e)
                        break
                model_manager.save_user_model(user_id, model)

        # 启动后台线程
        import threading
        calc_thread = threading.Thread(target=run_calculation_async)
        calc_thread.daemon = True
        calc_thread.start()

        return jsonify({
            'status': 'success',
            'message': '计算任务已创建并启动',
            'job_id': job_id,
            'redirect_url': f'/results/?job_id={job_id}'
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'计算启动失败: {str(e)}'
        }), 500


def validate_conditions_data(conditions_data):
    """验证工况数据"""
    errors = []

    if len(conditions_data) < 2:
        errors.append('至少需要2个数据点')
        return errors

    # 检查时间序列
    times = [item['time'] for item in conditions_data]
    if not all(times[i] <= times[i+1] for i in range(len(times)-1)):
        errors.append('时间序列必须是非递减的')

    # 检查数据范围
    for i, item in enumerate(conditions_data):
        time_val = item['time']
        current_val = item['current']

        if time_val < 0:
            errors.append(f'第{i+1}行: 时间不能为负数')

        if abs(current_val) > 1000:  # 假设电流不超过1000A
            errors.append(f'第{i+1}行: 电流值{current_val}A超出合理范围')

    return errors