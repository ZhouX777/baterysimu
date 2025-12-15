from flask import Blueprint, request, session, render_template, jsonify, redirect, url_for, flash, make_response
from ..models.model_manager import model_manager
from ..services.validation_service import ValidationService
from ..services.file_service import FileService
from ..utils.decorators import require_login
import pandas as pd
import io

design_bp = Blueprint('design', __name__, url_prefix='/design')
validation_service = ValidationService()
file_service = FileService()


@design_bp.route('/', methods=['GET', 'POST'])
@require_login
def design_input():
    user_id = session.get('user_id')
    model = model_manager.get_user_model(user_id)

    if request.method == 'POST':
        if 'upload' in request.files:
            file = request.files['upload']
            success, message = file_service.import_design_excel(file, model)
            if success:
                model_manager.save_user_model(user_id, model)
                # 重新获取更新后的数据并渲染页面
                model = model_manager.get_user_model(user_id)
                flash(f'Excel导入成功！{message}', 'success')
            else:
                flash(f'Excel导入失败：{message}', 'error')

        elif 'export' in request.form:
            return file_service.export_design_excel(model)

    return render_template('design/input.html',
                           design_data=model.design_parameters,
                           validation_rules=validation_service.rules)


@design_bp.route('/update', methods=['POST'])
@require_login
def update_parameter():
    data = request.json
    param = data.get('param')
    value = data.get('value', '')
    unit = data.get('unit', '')

    # 验证参数
    is_valid, error_msg = validation_service.validate_parameter(param, value, unit)

    if is_valid:
        user_id = session.get('user_id')
        model = model_manager.get_user_model(user_id)
        model.update_design_parameter(param, value, unit)
        model_manager.save_user_model(user_id, model)
        return jsonify({'status': 'success'})
    else:
        return jsonify({'status': 'error', 'message': error_msg}), 400


@design_bp.route('/update_parameter', methods=['POST'])
@require_login
def update_parameter_new():
    """更新设计参数"""
    data = request.json
    parameter = data.get('parameter')
    value = data.get('value')
    unit = data.get('unit')

    if not parameter:
        return jsonify({'status': 'error', 'message': 'Missing parameter name'}), 400

    # 获取用户的Model对象
    user_id = session.get('user_id')
    model = model_manager.get_user_model(user_id)

    model.update_design_parameter(parameter, value, unit)

    # 保存Model对象
    model_manager.save_user_model(user_id, model)

    return jsonify({
        'status': 'success',
        'message': f'Parameter {parameter} updated'
    })


@design_bp.route('/export_excel', methods=['POST'])
@require_login
def export_excel():
    """导出Excel文件 - 新格式（名称|表达式|描述）"""
    try:
        # 获取用户的Model对象
        user_id = session.get('user_id')
        model = model_manager.get_user_model(user_id)

        # 使用FileService的导出方法
        return file_service.export_design_excel(model)

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500



