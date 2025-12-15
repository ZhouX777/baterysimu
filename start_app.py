#!/usr/bin/env python3
"""
电池设计应用启动脚本
"""

from flask import Flask, render_template_string

# 创建简化的Flask应用
app = Flask(__name__)
app.secret_key = 'battery_design_secret_key'

# 材料数据库
MATERIALS_DATABASE = {
    'anode': [
        {
            'id': 'graphite_1',
            'name': '石墨材料A',
            'properties': {
                '正极材料反应速率常数': {'value': '1.35e-9', 'unit': 'm/s'},
                '正极材料理论克容量': {'value': '170', 'unit': 'mAh/g'},
                '材料密度': {'value': '2.26', 'unit': 'g/cm³'},
                '导电率': {'value': '1000', 'unit': 'S/m'},
                '扩散系数': {'value': '1e-14', 'unit': 'm²/s'}
            }
        },
        {
            'id': 'silicon_1',
            'name': '硅基材料B',
            'properties': {
                '正极材料反应速率常数': {'value': '2.1e-8', 'unit': 'm/s'},
                '正极材料理论克容量': {'value': '3579', 'unit': 'mAh/g'},
                '材料密度': {'value': '2.33', 'unit': 'g/cm³'},
                '导电率': {'value': '100', 'unit': 'S/m'},
                '扩散系数': {'value': '5e-15', 'unit': 'm²/s'}
            }
        }
    ],
    'cathode': [
        {
            'id': 'nmc_1',
            'name': 'NMC811材料',
            'properties': {
                '正极材料反应速率常数': {'value': '3.2e-9', 'unit': 'm/s'},
                '正极材料理论克容量': {'value': '200', 'unit': 'mAh/g'},
                '材料密度': {'value': '4.7', 'unit': 'g/cm³'},
                '导电率': {'value': '10', 'unit': 'S/m'},
                '扩散系数': {'value': '1e-16', 'unit': 'm²/s'}
            }
        },
        {
            'id': 'lfp_1',
            'name': '磷酸铁锂材料',
            'properties': {
                '正极材料反应速率常数': {'value': '1.8e-9', 'unit': 'm/s'},
                '正极材料理论克容量': {'value': '170', 'unit': 'mAh/g'},
                '材料密度': {'value': '3.6', 'unit': 'g/cm³'},
                '导电率': {'value': '1', 'unit': 'S/m'},
                '扩散系数': {'value': '8e-17', 'unit': 'm²/s'}
            }
        }
    ],
    'electrolyte': [
        {
            'id': 'lipo_1',
            'name': 'LiPF6电解液',
            'properties': {
                '电解质材料反应速率常数': {'value': '1.0e-7', 'unit': 'm/s'},
                '电解质理论克容量': {'value': '0', 'unit': 'mAh/g'},
                '材料密度': {'value': '1.2', 'unit': 'g/cm³'},
                '导电率': {'value': '10', 'unit': 'mS/cm'},
                '扩散系数': {'value': '2e-10', 'unit': 'm²/s'}
            }
        },
        {
            'id': 'solid_1',
            'name': '固态电解质',
            'properties': {
                '电解质材料反应速率常数': {'value': '5.0e-8', 'unit': 'm/s'},
                '电解质理论克容量': {'value': '0', 'unit': 'mAh/g'},
                '材料密度': {'value': '2.8', 'unit': 'g/cm³'},
                '导电率': {'value': '1', 'unit': 'mS/cm'},
                '扩散系数': {'value': '1e-12', 'unit': 'm²/s'}
            }
        }
    ]
}

# 简化的设计输入表页面
DESIGN_INPUT_TEMPLATE = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>电池设计应用 - 设计输入表</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        .parameter-input { border-left: 4px solid #007bff; }
        .parameter-input.error { border-left-color: #dc3545; background-color: #fff5f5; }
        .parameter-input.success { border-left-color: #28a745; background-color: #f8fff9; }
        .sidebar { background-color: #f8f9fa; min-height: 100vh; }
        .table-container { background: white; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
    </style>
</head>
<body>
    <div class="container-fluid">
        <div class="row">
            <!-- 左侧导航栏 -->
            <div class="col-md-2 sidebar p-3">
                <h5 class="text-center mb-4">🔋 电池设计</h5>
                <div class="list-group">
                    <a href="/" class="list-group-item list-group-item-action active">
                        <i class="fas fa-table me-2"></i>设计输入表
                    </a>
                    <a href="/materials" class="list-group-item list-group-item-action">
                        <i class="fas fa-layer-group me-2"></i>选择材料
                    </a>
                    <a href="#" class="list-group-item list-group-item-action">
                        <i class="fas fa-ellipsis-h me-2"></i>...
                    </a>
                </div>
            </div>

            <!-- 主要内容区域 -->
            <div class="col-md-10 p-4">
                <div class="d-flex justify-content-between align-items-center mb-4">
                    <h2><i class="fas fa-table me-2"></i>设计输入表</h2>
                    <div>
                        <button class="btn btn-primary me-2" onclick="importExcel()">
                            <i class="fas fa-upload me-1"></i>导入
                        </button>
                        <button class="btn btn-success me-2" onclick="exportExcel()">
                            <i class="fas fa-download me-1"></i>导出
                        </button>
                        <button class="btn btn-info" onclick="validateAll()">
                            <i class="fas fa-check me-1"></i>确认修改
                        </button>
                    </div>
                </div>

                <!-- 参数表格 -->
                <div class="table-container p-3">
                    <table class="table table-bordered">
                        <thead class="table-primary">
                            <tr>
                                <th width="30%">名称</th>
                                <th width="30%">值</th>
                                <th width="20%">单位</th>
                                <th width="20%">状态</th>
                            </tr>
                        </thead>
                        <tbody id="parametersTable">
                            <tr>
                                <td>负极集流体厚度</td>
                                <td><input type="text" class="form-control parameter-input" value="6" onchange="validateInput(this)"></td>
                                <td>
                                    <select class="form-select">
                                        <option selected>μm</option>
                                        <option>mm</option>
                                    </select>
                                </td>
                                <td><span class="badge bg-success">✓ 有效</span></td>
                            </tr>
                            <tr>
                                <td>电芯宽度</td>
                                <td><input type="text" class="form-control parameter-input" value="200" onchange="validateInput(this)"></td>
                                <td>
                                    <select class="form-select">
                                        <option selected>mm</option>
                                        <option>cm</option>
                                    </select>
                                </td>
                                <td><span class="badge bg-success">✓ 有效</span></td>
                            </tr>
                            <tr>
                                <td>电芯标称容量</td>
                                <td><input type="text" class="form-control parameter-input" value="50" onchange="validateInput(this)"></td>
                                <td>
                                    <select class="form-select">
                                        <option selected>Ah</option>
                                        <option>mAh</option>
                                    </select>
                                </td>
                                <td><span class="badge bg-success">✓ 有效</span></td>
                            </tr>
                            <tr>
                                <td>电芯高度</td>
                                <td><input type="text" class="form-control parameter-input" value="" placeholder="请输入值" onchange="validateInput(this)"></td>
                                <td>
                                    <select class="form-select">
                                        <option selected>mm</option>
                                        <option>cm</option>
                                    </select>
                                </td>
                                <td><span class="badge bg-secondary">未设置</span></td>
                            </tr>
                            <tr>
                                <td>工作温度</td>
                                <td><input type="text" class="form-control parameter-input" value="" placeholder="请输入值" onchange="validateInput(this)"></td>
                                <td>
                                    <select class="form-select">
                                        <option selected>°C</option>
                                        <option>K</option>
                                    </select>
                                </td>
                                <td><span class="badge bg-secondary">未设置</span></td>
                            </tr>
                        </tbody>
                    </table>
                </div>

                <!-- 统计信息 -->
                <div class="row mt-4">
                    <div class="col-md-4">
                        <div class="card text-center">
                            <div class="card-body">
                                <h5 class="card-title text-primary">总参数</h5>
                                <h3 class="text-primary">5</h3>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="card text-center">
                            <div class="card-body">
                                <h5 class="card-title text-success">已设置</h5>
                                <h3 class="text-success" id="validCount">3</h3>
                            </div>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="card text-center">
                            <div class="card-body">
                                <h5 class="card-title text-warning">待设置</h5>
                                <h3 class="text-warning" id="pendingCount">2</h3>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <!-- 文件上传模态框 -->
    <div class="modal fade" id="importModal" tabindex="-1">
        <div class="modal-dialog">
            <div class="modal-content">
                <div class="modal-header">
                    <h5 class="modal-title">导入Excel文件</h5>
                    <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                </div>
                <div class="modal-body">
                    <input type="file" class="form-control" accept=".xlsx,.xls" id="fileInput">
                    <div class="mt-3">
                        <small class="text-muted">支持的格式：Excel (.xlsx, .xls)</small>
                    </div>
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">取消</button>
                    <button type="button" class="btn btn-primary" onclick="processImport()">导入</button>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        function validateInput(input) {
            const value = input.value.trim();
            const row = input.closest('tr');
            const statusCell = row.querySelector('td:last-child');

            if (!value) {
                input.classList.remove('success', 'error');
                statusCell.innerHTML = '<span class="badge bg-secondary">未设置</span>';
            } else if (isNaN(value) || parseFloat(value) <= 0) {
                input.classList.remove('success');
                input.classList.add('error');
                statusCell.innerHTML = '<span class="badge bg-danger">❌ 无效</span>';
            } else {
                input.classList.remove('error');
                input.classList.add('success');
                statusCell.innerHTML = '<span class="badge bg-success">✓ 有效</span>';
            }

            updateCounts();
        }

        function updateCounts() {
            const inputs = document.querySelectorAll('.parameter-input');
            let validCount = 0;
            let pendingCount = 0;

            inputs.forEach(input => {
                if (input.value.trim() && !input.classList.contains('error')) {
                    validCount++;
                } else {
                    pendingCount++;
                }
            });

            document.getElementById('validCount').textContent = validCount;
            document.getElementById('pendingCount').textContent = pendingCount;
        }

        function importExcel() {
            const modal = new bootstrap.Modal(document.getElementById('importModal'));
            modal.show();
        }

        function exportExcel() {
            alert('导出功能：将当前数据导出为Excel文件');
        }

        function validateAll() {
            const inputs = document.querySelectorAll('.parameter-input');
            inputs.forEach(validateInput);
            alert('所有参数已验证完成！');
        }

        function processImport() {
            const fileInput = document.getElementById('fileInput');
            if (fileInput.files.length > 0) {
                alert('文件导入功能：' + fileInput.files[0].name);
                const modal = bootstrap.Modal.getInstance(document.getElementById('importModal'));
                modal.hide();
            } else {
                alert('请选择文件');
            }
        }

        // 初始化计数
        updateCounts();
    </script>
</body>
</html>
'''

# 材料选择页面模板
MATERIALS_TEMPLATE = '''
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>电池设计应用 - 材料选择</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    <style>
        .sidebar { background-color: #f8f9fa; min-height: 100vh; }
        .material-select { margin-bottom: 20px; }
        .properties-table {
            background: white;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            max-height: 400px;
            overflow-y: auto;
        }
        .dropdown-arrow {
            position: absolute;
            right: 10px;
            top: 50%;
            transform: translateY(-50%);
            pointer-events: none;
        }
        .material-dropdown {
            position: relative;
            width: 100%;
        }
    </style>
</head>
<body>
    <div class="container-fluid">
        <div class="row">
            <!-- 左侧导航栏 -->
            <div class="col-md-2 sidebar p-3">
                <h5 class="text-center mb-4">🔋 电池设计</h5>
                <div class="list-group">
                    <a href="/" class="list-group-item list-group-item-action">
                        <i class="fas fa-drafting-compass me-2"></i>导航栏
                    </a>
                    <a href="/materials" class="list-group-item list-group-item-action active">
                        <i class="fas fa-layer-group me-2"></i>选择材料
                    </a>
                    <a href="#" class="list-group-item list-group-item-action">
                        <i class="fas fa-ellipsis-h me-2"></i>...
                    </a>
                </div>
            </div>

            <!-- 主要内容区域 -->
            <div class="col-md-10 p-4">
                <h2 class="mb-4"><i class="fas fa-layer-group me-2"></i>材料选择</h2>

                <!-- 材料选择区域 -->
                <div class="row mb-4">
                    <div class="col-md-4">
                        <div class="material-select">
                            <label class="form-label fw-bold">正极材料</label>
                            <div class="material-dropdown">
                                <select class="form-select" id="cathodeSelect" onchange="showMaterialProperties('cathode', this.value)">
                                    <option value="">请选择正极材料</option>
                                    {% for material in materials.cathode %}
                                    <option value="{{ material.id }}">{{ material.name }}</option>
                                    {% endfor %}
                                </select>
                                <i class="fas fa-chevron-down dropdown-arrow"></i>
                            </div>
                        </div>
                    </div>

                    <div class="col-md-4">
                        <div class="material-select">
                            <label class="form-label fw-bold">电解质材料</label>
                            <div class="material-dropdown">
                                <select class="form-select" id="electrolyteSelect" onchange="showMaterialProperties('electrolyte', this.value)">
                                    <option value="">请选择电解质材料</option>
                                    {% for material in materials.electrolyte %}
                                    <option value="{{ material.id }}">{{ material.name }}</option>
                                    {% endfor %}
                                </select>
                                <i class="fas fa-chevron-down dropdown-arrow"></i>
                            </div>
                        </div>
                    </div>

                    <div class="col-md-4">
                        <div class="material-select">
                            <label class="form-label fw-bold">负极材料</label>
                            <div class="material-dropdown">
                                <select class="form-select" id="anodeSelect" onchange="showMaterialProperties('anode', this.value)">
                                    <option value="">请选择负极材料</option>
                                    {% for material in materials.anode %}
                                    <option value="{{ material.id }}">{{ material.name }}</option>
                                    {% endfor %}
                                </select>
                                <i class="fas fa-chevron-down dropdown-arrow"></i>
                            </div>
                        </div>
                    </div>
                </div>

                <!-- 材料参数显示区域 -->
                <div class="properties-table p-3" id="propertiesDisplay">
                    <div class="text-center text-muted py-5">
                        <i class="fas fa-info-circle fa-3x mb-3"></i>
                        <h5>请选择材料查看参数</h5>
                        <p>点击上方下拉列表选择材料，材料的详细参数将在此处显示</p>
                    </div>
                </div>

                <!-- 选择状态显示 -->
                <div class="row mt-4">
                    <div class="col-12">
                        <div class="card">
                            <div class="card-header bg-primary text-white">
                                <h6 class="mb-0"><i class="fas fa-check-circle me-2"></i>当前选择状态</h6>
                            </div>
                            <div class="card-body">
                                <div class="row">
                                    <div class="col-md-4">
                                        <strong>正极材料：</strong>
                                        <span id="selectedCathode" class="text-muted">未选择</span>
                                    </div>
                                    <div class="col-md-4">
                                        <strong>电解质材料：</strong>
                                        <span id="selectedElectrolyte" class="text-muted">未选择</span>
                                    </div>
                                    <div class="col-md-4">
                                        <strong>负极材料：</strong>
                                        <span id="selectedAnode" class="text-muted">未选择</span>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    <script>
        // 材料数据
        const materialsData = {{ materials_json | safe }};

        function showMaterialProperties(category, materialId) {
            const propertiesDiv = document.getElementById('propertiesDisplay');
            const selectedSpan = document.getElementById('selected' + category.charAt(0).toUpperCase() + category.slice(1));

            if (!materialId) {
                propertiesDiv.innerHTML = `
                    <div class="text-center text-muted py-5">
                        <i class="fas fa-info-circle fa-3x mb-3"></i>
                        <h5>请选择材料查看参数</h5>
                        <p>点击上方下拉列表选择材料，材料的详细参数将在此处显示</p>
                    </div>
                `;
                selectedSpan.textContent = '未选择';
                selectedSpan.className = 'text-muted';
                return;
            }

            // 查找材料
            const material = materialsData[category].find(m => m.id === materialId);
            if (!material) return;

            // 更新选择状态
            selectedSpan.textContent = material.name;
            selectedSpan.className = 'text-success fw-bold';

            // 显示材料参数
            let tableHtml = `
                <div class="mb-3">
                    <h5 class="text-primary">
                        <i class="fas fa-flask me-2"></i>${material.name} - 材料参数
                    </h5>
                </div>
                <table class="table table-bordered table-hover">
                    <thead class="table-primary">
                        <tr>
                            <th width="40%">名称</th>
                            <th width="30%">值</th>
                            <th width="30%">单位</th>
                        </tr>
                    </thead>
                    <tbody>
            `;

            for (const [propName, propData] of Object.entries(material.properties)) {
                tableHtml += `
                    <tr>
                        <td>${propName}</td>
                        <td class="text-end font-monospace">${propData.value}</td>
                        <td class="text-center">${propData.unit}</td>
                    </tr>
                `;
            }

            tableHtml += `
                    </tbody>
                </table>
                <div class="text-muted small mt-2">
                    <i class="fas fa-info-circle me-1"></i>
                    此参数表仅供查看，如需修改请联系管理员
                </div>
            `;

            propertiesDiv.innerHTML = tableHtml;
        }
    </script>
</body>
</html>
'''

@app.route('/')
def design_input():
    return render_template_string(DESIGN_INPUT_TEMPLATE)

@app.route('/materials')
def materials_selection():
    import json
    return render_template_string(MATERIALS_TEMPLATE,
                                materials=MATERIALS_DATABASE,
                                materials_json=json.dumps(MATERIALS_DATABASE))

if __name__ == '__main__':
    print("🔋 电池设计应用启动中...")
    print("=" * 50)
    print("🚀 应用启动信息:")
    print("   访问地址: http://localhost:5000")
    print("   设计输入表界面已就绪")
    print("=" * 50)
    print("📋 测试账号信息:")
    print("   这是演示版本，无需登录")
    print("   直接访问即可使用设计输入表功能")
    print("=" * 50)

    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )
