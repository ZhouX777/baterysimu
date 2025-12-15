from flask import Blueprint, request, session, render_template, jsonify, redirect, url_for, flash, send_file
from ..models.battery import BatteryModel
from ..models.model_manager import model_manager
from ..services.calculation_service import CalculationService
from ..utils.decorators import require_login
import json
import numpy as np
import pandas as pd
import io
from datetime import datetime

results_bp = Blueprint('results', __name__, url_prefix='/results')
calculation_service = CalculationService()


@results_bp.route('/')
@require_login
def results_view():
    """结果展示页面"""
    return render_template('results/view.html')


@results_bp.route('/job_status/<job_id>')
@require_login
def get_job_status(job_id):
    """获取计算任务状态"""
    try:
        user_id = session.get('user_id')
        model = model_manager.get_user_model(user_id)

        # 查找任务
        job = None
        for j in model.jobs:
            if j['id'] == job_id:
                job = j
                break

        if not job:
            return jsonify({
                'status': 'not_found',
                'message': f'任务不存在: {job_id}'
            }), 404

        # 返回任务状态
        response_data = {
            'job_id': job_id,
            'status': job.get('status', 'unknown'),
            'created_at': job.get('created_at'),
            'directory': job.get('directory')
        }

        # 如果有结果，添加结果摘要
        if 'result' in job and job['result']:
            result = job['result']
            if result.get('status') == 'success' and result.get('results'):
                response_data['results_summary'] = calculation_service.get_results_summary(result['results'])

        # 如果有错误，添加错误信息
        if 'error' in job:
            response_data['error'] = job['error']

        return jsonify(response_data)

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'获取任务状态失败: {str(e)}'
        }), 500


@results_bp.route('/run_calculation', methods=['POST'])
@require_login
def run_calculation():
    """运行计算"""
    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    # 验证模型是否完整
    validation_errors = []

    if not model.design_parameters:
        validation_errors.append("No design parameters defined")

    if not model.selected_materials:
        validation_errors.append("No materials selected")

    if not model.calculation_profile:
        validation_errors.append("No calculation profile defined")

    if validation_errors:
        return jsonify({
            'status': 'error',
            'message': 'Model validation failed',
            'errors': validation_errors
        }), 400

    try:
        # 运行计算
        job_id, results = calculation_service.run_calculation(model)

        # 保存计算任务到模型
        job = {
            'id': job_id,
            'status': 'completed',
            'timestamp': calculation_service.get_current_timestamp(),
            'results': results
        }

        model.jobs.append(job)
        session['model'] = model.to_dict()
        session.modified = True

        return jsonify({
            'status': 'success',
            'message': 'Calculation completed successfully',
            'job_id': job_id,
            'results_summary': calculation_service.get_results_summary(results)
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Calculation failed: {str(e)}'
        }), 500


@results_bp.route('/get_results/<job_id>')
@require_login
def get_results(job_id):
    """获取计算结果"""
    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    # 查找指定的计算任务
    job = None
    for j in model.jobs:
        if j.get('id') == job_id:
            job = j
            break

    if not job:
        return jsonify({'status': 'error', 'message': 'Job not found'}), 404

    if job.get('status') != 'completed':
        return jsonify({'status': 'error', 'message': 'Job not completed'}), 400

    results = job.get('results', {})

    return jsonify({
        'status': 'success',
        'job_id': job_id,
        'results': results,
        'summary': calculation_service.get_results_summary(results)
    })


@results_bp.route('/get_chart_data/<job_id>/<chart_type>')
@require_login
def get_chart_data(job_id, chart_type):
    """获取图表数据"""
    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    # 查找指定的计算任务
    job = None
    for j in model.jobs:
        if j.get('id') == job_id:
            job = j
            break

    if not job or job.get('status') != 'completed':
        return jsonify({'status': 'error', 'message': 'Job not found or not completed'}), 404

    results = job.get('results', {})

    try:
        chart_data = calculation_service.get_chart_data(results, chart_type)
        return jsonify({
            'status': 'success',
            'chart_type': chart_type,
            'data': chart_data
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Failed to generate chart data: {str(e)}'
        }), 500


@results_bp.route('/export_results/<job_id>')
@require_login
def export_results(job_id):
    """导出计算结果"""
    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    # 查找指定的计算任务
    job = None
    for j in model.jobs:
        if j.get('id') == job_id:
            job = j
            break

    if not job or job.get('status') != 'completed':
        flash('Job not found or not completed', 'error')
        return redirect(url_for('results.results_view'))

    try:
        return calculation_service.export_results(job)
    except Exception as e:
        flash(f'Export failed: {str(e)}', 'error')
        return redirect(url_for('results.results_view'))


@results_bp.route('/compare_jobs', methods=['POST'])
@require_login
def compare_jobs():
    """比较多个计算任务"""
    data = request.json
    job_ids = data.get('job_ids', [])

    if len(job_ids) < 2:
        return jsonify({'status': 'error', 'message': 'At least 2 jobs required for comparison'}), 400

    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    # 获取指定的计算任务
    jobs = []
    for job_id in job_ids:
        for j in model.jobs:
            if j.get('id') == job_id and j.get('status') == 'completed':
                jobs.append(j)
                break

    if len(jobs) < 2:
        return jsonify({'status': 'error', 'message': 'Not enough completed jobs found'}), 400

    try:
        comparison_data = calculation_service.compare_results([job.get('results', {}) for job in jobs])
        return jsonify({
            'status': 'success',
            'comparison': comparison_data,
            'job_ids': job_ids
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': f'Comparison failed: {str(e)}'
        }), 500


@results_bp.route('/delete_job/<job_id>', methods=['POST'])
@require_login
def delete_job(job_id):
    """删除计算任务"""
    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    # 查找并删除指定的计算任务
    original_count = len(model.jobs)
    model.jobs = [job for job in model.jobs if job.get('id') != job_id]

    if len(model.jobs) == original_count:
        return jsonify({'status': 'error', 'message': 'Job not found'}), 404

    session['model'] = model.to_dict()
    session.modified = True

    return jsonify({'status': 'success', 'message': 'Job deleted successfully'})


@results_bp.route('/job_history')
@require_login
def job_history():
    """计算任务历史"""
    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    # 按时间戳排序任务
    jobs = sorted(model.jobs, key=lambda x: x.get('timestamp', 0), reverse=True)

    return render_template('results/history.html', jobs=jobs)


@results_bp.route('/analysis/<job_id>')
@require_login
def detailed_analysis(job_id):
    """详细分析页面"""
    model = BatteryModel()
    model.from_dict(session.get('model', {}))

    # 查找指定的计算任务
    job = None
    for j in model.jobs:
        if j.get('id') == job_id:
            job = j
            break

    if not job or job.get('status') != 'completed':
        flash('Job not found or not completed', 'error')
        return redirect(url_for('results.results_view'))

    results = job.get('results', {})
    analysis_data = calculation_service.get_detailed_analysis(results)

    return render_template('results/analysis.html',
                         job=job,
                         results=results,
                         analysis=analysis_data)


@results_bp.route('/reset_results', methods=['POST'])
@require_login
def reset_results():
    """重置结果列表"""
    try:
        # 清除session中的结果数据
        if 'result_files' in session:
            del session['result_files']
        if 'calculation_results' in session:
            del session['calculation_results']

        session.modified = True

        return jsonify({'status': 'success', 'message': '结果列表已重置'})

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})


@results_bp.route('/export_excel', methods=['POST'])
@require_login
def export_results_excel():
    """导出结果为Excel文件"""
    try:
        data = request.get_json()
        filename = data.get('filename', 'results.xlsx')
        columns = data.get('columns', [])
        rows = data.get('data', [])

        if not columns or not rows:
            return jsonify({'status': 'error', 'message': '数据为空'})

        # 创建DataFrame
        df = pd.DataFrame(rows, columns=columns)

        # 创建Excel文件
        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Results', index=False)

        output.seek(0)

        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)})


