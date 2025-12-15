#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
材料选择视图
"""

from flask import Blueprint, request, session, render_template, jsonify, redirect, url_for, flash
from ..models.model_manager import model_manager
from ..models.material_database import material_database
from ..utils.decorators import require_login

materials_bp = Blueprint('materials', __name__, url_prefix='/materials')


@materials_bp.route('/', methods=['GET'])
@require_login
def materials_selection():
    """材料选择主页面"""
    user_id = session.get('user_id')
    model = model_manager.get_user_model(user_id)

    # 获取材料库结构
    material_structure = material_database.get_material_structure()

    # 获取当前选中的材料
    current_materials = {
        'pos_material': getattr(model, 'pos_material', None),
        'sep_material': getattr(model, 'sep_material', None),
        'neg_material': getattr(model, 'neg_material', None)
    }

    return render_template('materials/selection.html',
                         material_structure=material_structure,
                         current_materials=current_materials)


@materials_bp.route('/api/categories/<material_type>', methods=['GET'])
@require_login
def get_categories(material_type):
    """获取指定材料类型的分类列表"""
    try:
        categories = material_database.get_categories(material_type)
        return jsonify({
            'status': 'success',
            'categories': categories
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@materials_bp.route('/api/material/<material_type>/<category>', methods=['GET'])
@require_login
def get_material_info(material_type, category):
    """获取材料详细信息"""
    try:
        material_info = material_database.get_material_info(material_type, category)
        if not material_info:
            return jsonify({
                'status': 'error',
                'message': 'Material not found'
            }), 404

        return jsonify({
            'status': 'success',
            'material': material_info
        })
    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@materials_bp.route('/api/select', methods=['POST'])
@require_login
def select_material():
    """选择材料"""
    try:
        data = request.get_json()
        material_type = data.get('material_type')
        category = data.get('category')

        if not material_type or not category:
            return jsonify({
                'status': 'error',
                'message': 'Missing material_type or category'
            }), 400

        # 加载材料对象
        material = material_database.load_material(material_type, category)
        if not material:
            return jsonify({
                'status': 'error',
                'message': 'Failed to load material'
            }), 404

        # 获取用户模型
        user_id = session.get('user_id')
        model = model_manager.get_user_model(user_id)

        # 将材料赋值给模型对象的对应字段
        if material_type == 'pos_material':
            model.pos_material = material
        elif material_type == 'sep_material':
            model.sep_material = material
        elif material_type == 'neg_material':
            model.neg_material = material
        else:
            return jsonify({
                'status': 'error',
                'message': 'Invalid material type'
            }), 400

        # 保存模型
        model_manager.save_user_model(user_id, model)

        # 返回材料信息
        material_info = material_database.get_material_info(material_type, category)

        return jsonify({
            'status': 'success',
            'message': f'Material {category} selected for {material_type}',
            'material': material_info
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@materials_bp.route('/api/search', methods=['GET'])
@require_login
def search_materials():
    """搜索材料"""
    try:
        keyword = request.args.get('keyword', '').strip()
        if not keyword:
            return jsonify({
                'status': 'error',
                'message': 'Keyword is required'
            }), 400

        results = material_database.search_materials(keyword)

        return jsonify({
            'status': 'success',
            'results': results
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500


@materials_bp.route('/api/refresh', methods=['POST'])
@require_login
def refresh_database():
    """刷新材料数据库"""
    try:
        material_database.refresh_structure()
        material_structure = material_database.get_material_structure()

        return jsonify({
            'status': 'success',
            'message': 'Material database refreshed',
            'structure': material_structure
        })

    except Exception as e:
        return jsonify({
            'status': 'error',
            'message': str(e)
        }), 500