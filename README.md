# 电池设计仿真应用 (Battery Design Simulation App)

一个基于Flask的电池设计与性能仿真Web应用，支持电池参数设计、材料选择、工况设置和性能计算。

## 📋 目录

- [功能特性](#功能特性)
- [系统架构](#系统架构)
- [安装部署](#安装部署)
- [使用流程](#使用流程)
- [计算内核配置](#计算内核配置)
- [文件结构](#文件结构)
- [API接口](#api接口)
- [注意事项](#注意事项)
- [故障排除](#故障排除)

## 🚀 功能特性

### 核心功能模块

1. **用户认证系统**
   - 用户登录/注册
   - 会话管理
   - 权限控制

2. **电池设计参数输入**
   - 16个固定设计参数配置
   - Excel文件导入/导出
   - 参数验证和范围检查
   - 中英文双语支持

3. **材料数据库管理**
   - 分层材料数据库（正极/负极/隔膜）
   - 材料参数查看和选择
   - 文件系统存储
   - 动态材料加载

4. **计算工况设置**
   - 时间-电流工况数据导入
   - 初始条件配置（SOC、温度、电压阈值）
   - 数据可视化图表
   - 自定义坐标轴范围
   - 实时参数验证

5. **计算内核调用**
   - 外部计算程序接口
   - 模拟计算内核回退
   - 异步计算执行
   - 结果文件监听
   - 计算进度跟踪

6. **结果展示分析**
   - 电压-时间曲线
   - 产热-时间曲线
   - 关键性能指标
   - 结果数据导出

## 🏗️ 系统架构

```
电池设计应用
├── 前端界面 (Bootstrap 5 + jQuery + Chart.js)
├── Flask Web框架
├── 业务逻辑层
│   ├── 用户管理
│   ├── 模型管理
│   ├── 材料服务
│   ├── 验证服务
│   └── 计算服务
├── 数据存储层
│   ├── 用户数据 (JSON)
│   ├── 材料数据库 (文件系统)
│   └── 计算任务 (文件系统)
└── 计算内核接口
    ├── 外部计算程序
    └── 模拟计算内核
```

## 📦 安装部署

### 环境要求

- Python 3.8+
- Flask 2.0+
- pandas, numpy, openpyxl
- 其他依赖见 `requirements.txt`

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd battery_design_app
```

2. **创建虚拟环境**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **初始化数据**
```bash
# 系统会自动创建必要的目录和默认数据
python run.py
```

5. **启动应用**
```bash
python run.py
```

访问 `http://localhost:5000` 开始使用

### 默认账户

- **用户名**: `admin`
- **密码**: `admin123`

## 📖 使用流程

### 1. 登录系统

1. 访问应用首页
2. 使用默认账户登录
3. 系统自动创建用户专属的Model对象

### 2. 设计参数输入

1. 进入"设计输入"页面
2. 手动输入16个设计参数，或
3. 导入Excel模板文件
4. 系统自动验证参数范围
5. 导出设计参数到Excel

**支持的Excel格式**：
- 三列格式：参数名称 | 数值 | 描述
- 支持中英文列名
- 自动识别数值和单位

### 3. 材料选择

1. 进入"材料选择"页面
2. 分别选择正极、负极、隔膜材料
3. 查看材料详细参数
4. 系统自动保存选择结果

**材料数据库结构**：
```
data/materials/
├── pos_material/    # 正极材料
├── neg_material/    # 负极材料
└── sep_material/    # 隔膜材料
```

### 4. 工况条件设置

1. 进入"计算工况"页面
2. 导入时间-电流Excel文件
3. 设置初始条件：
   - 初始SOC (0-1)
   - 初始温度 (-25℃-50℃)
   - 上限电压 (2V-5V)
   - 下限电压 (2V-5V，必须小于上限)
4. 查看工况数据图表
5. 自定义图表坐标轴范围

**工况文件格式**：
- Excel文件(.xlsx/.xls)
- 两列数据：时间(s) | 电流(A)
- 支持任意时间长度和电流变化

### 5. 启动计算

1. 确保所有参数设置完成
2. 点击"开始计算"按钮
3. 系统执行参数验证
4. 创建计算任务目录
5. 序列化所有参数到txt文件
6. 调用计算内核
7. 监听结果文件生成
8. 自动跳转到结果页面

### 6. 查看结果

1. 查看计算进度和状态
2. 分析电压-时间曲线
3. 分析产热-温度曲线
4. 查看关键性能指标
5. 导出结果数据

## ⚙️ 计算内核配置

### 🔍 当前状态：模拟计算

**重要说明**：当前系统使用**模拟计算内核**，生成示例性的计算结果用于系统测试和演示。

#### 模拟计算特点：
- ✅ **快速响应**：2秒内完成计算
- ✅ **稳定可靠**：不依赖外部程序
- ✅ **标准格式**：生成标准结果文件
- ❌ **非真实物理模型**：使用简化数学公式
- ❌ **忽略材料特性**：不考虑实际材料参数
- ❌ **固定计算模式**：不根据真实工况计算

#### 模拟计算公式：
```python
# 电压计算
voltage = 4.2 - (time_step % 20) * 0.01

# SOC计算
soc = 50.0 + (time_step % 20) * 0.5

# 产热计算
heat_generation = abs(current) * 0.25

# 温度计算
temperature = 25.0 + heat_generation * 0.1
```

### 🔧 配置真实计算内核

要使用真实的电池仿真计算，需要配置外部计算程序：

#### 方法1：直接放置可执行文件

1. 将计算内核程序命名为 `calculation_kernel.exe`
2. 放置在项目根目录：
```
battery_design_app/
├── calculation_kernel.exe  ← 放在这里
├── app/
├── run.py
└── ...
```

#### 方法2：修改配置文件

编辑 `app/config.py`：
```python
# 计算内核配置
CALCULATION_KERNEL_PATH = r'C:\YourPath\your_battery_simulator.exe'
```

#### 方法3：环境变量配置

设置环境变量：
```bash
export CALCULATION_KERNEL_PATH=/path/to/your/kernel.exe
export CALCULATION_TIMEOUT=600  # 10分钟超时
export MONITOR_INTERVAL=2.0     # 2秒监听间隔
```

### 📋 计算内核接口要求

外部计算程序需要满足以下接口规范：

#### 输入要求：
1. **命令行调用**：`calculation_kernel.exe <job_directory>`
2. **读取输入文件**：从任务目录读取所有txt参数文件
3. **文件格式**：标准的键值对或表格格式

#### 输出要求：
1. **电压结果文件**：`results_Ecell_job001.txt`
```
Time[s]	Current[A]	Voltage[V]	SOC[%]	Power[W]
0	50.0	4.200	50.0	210.0
10	50.0	4.195	48.5	209.8
...
```

2. **产热结果文件**：`results_Qh_job001.txt`
```
Time[s]	Current[A]	Heat_Generation[W]	Temperature[C]	SOC[%]
0	50.0	12.5	25.0	50.0
10	50.0	12.3	25.2	48.5
...
```

#### 输入文件说明：

**设计参数** (`design_info.txt`)：
- 电芯尺寸、容量、层数等16个参数

**材料参数** (多个txt文件)：
- `pos_material.txt`：正极材料参数
- `neg_material.txt`：负极材料参数
- `sep_material.txt`：隔膜材料参数
- `Eeq_pos.txt`：正极平衡电位
- `K_pos.txt`：正极反应速率常数
- 等等...

**工况数据** (`profile_1.txt`)：
- 时间-电流数据对

**初始条件** (`profileinfo.txt`)：
- 初始SOC、温度、电压阈值

### 🔄 计算流程

1. **参数验证** → 检查所有输入参数完整性
2. **任务创建** → 创建唯一的计算任务目录
3. **数据序列化** → 将所有参数写入txt文件
4. **内核调用** → 启动外部计算程序
5. **结果监听** → 监听结果文件生成（可配置超时）
6. **数据加载** → 读取结果文件到内存
7. **结果展示** → 可视化分析和数据导出

## 📁 文件结构

```
battery_design_app/
├── app/                          # 应用核心代码
│   ├── __init__.py              # Flask应用初始化
│   ├── config.py                # 配置文件
│   ├── models/                  # 数据模型
│   │   ├── battery.py          # 电池模型类
│   │   ├── user.py             # 用户模型
│   │   └── model_manager.py    # 模型管理器
│   ├── views/                   # 视图控制器
│   │   ├── auth.py             # 认证相关
│   │   ├── design.py           # 设计参数
│   │   ├── materials.py        # 材料选择
│   │   ├── conditions.py       # 计算工况
│   │   └── results.py          # 结果展示
│   ├── services/                # 业务服务
│   │   ├── calculation_service.py  # 计算服务
│   │   ├── validation_service.py   # 验证服务
│   │   └── file_service.py         # 文件服务
│   ├── templates/               # HTML模板
│   │   ├── base.html           # 基础模板
│   │   ├── auth/               # 认证页面
│   │   ├── design/             # 设计页面
│   │   ├── materials/          # 材料页面
│   │   ├── conditions/         # 工况页面
│   │   └── results/            # 结果页面
│   ├── static/                  # 静态资源
│   │   ├── css/                # 样式文件
│   │   ├── js/                 # JavaScript文件
│   │   └── templates/          # Excel模板
│   └── utils/                   # 工具函数
├── data/                        # 数据存储
│   ├── materials/              # 材料数据库
│   ├── users.json              # 用户数据
│   └── models/                 # 用户模型数据
├── jobs/                        # 计算任务目录
├── templates/                   # Excel模板文件
├── tests/                       # 测试文件
├── requirements.txt             # Python依赖
├── run.py                      # 应用启动文件
└── README.md                   # 项目说明
```

## 🔌 API接口

### 认证接口
- `POST /auth/login` - 用户登录
- `POST /auth/logout` - 用户登出

### 设计参数接口
- `GET /design/` - 设计参数页面
- `POST /design/update_parameter` - 更新参数
- `POST /design/import_excel` - 导入Excel
- `GET /design/export_excel` - 导出Excel

### 材料选择接口
- `GET /materials/` - 材料选择页面
- `GET /materials/api/categories` - 获取材料分类
- `GET /materials/api/material/<category>/<material_id>` - 获取材料详情
- `POST /materials/select_material` - 选择材料

### 计算工况接口
- `GET /conditions/` - 工况设置页面
- `POST /conditions/import_excel` - 导入工况数据
- `POST /conditions/update_profile_info` - 更新初始条件
- `POST /conditions/start_calculation` - 启动计算
- `GET /conditions/get_chart_data` - 获取图表数据

### 结果展示接口
- `GET /results/` - 结果展示页面
- `GET /results/job_status/<job_id>` - 获取任务状态
- `POST /results/run_calculation` - 运行计算
- `GET /results/export_results` - 导出结果

## ⚠️ 注意事项

### 系统要求
- 确保Python环境正确安装
- 检查所有依赖包版本兼容性
- 预留足够的磁盘空间存储计算任务

### 数据安全
- 定期备份用户数据和材料数据库
- 注意计算任务目录的磁盘空间管理
- 敏感数据请使用HTTPS部署

### 性能优化
- 大文件导入时注意内存使用
- 长时间计算任务建议增加超时时间
- 并发用户较多时考虑数据库升级

### 计算相关
- **当前使用模拟计算**，结果仅供参考
- 真实计算需要配置专业的仿真内核
- 计算超时时间可根据实际需要调整
- 结果文件格式必须严格按照规范

## 🔧 故障排除

### 常见问题

**Q: 登录失败怎么办？**
A: 检查用户名密码，确认 `data/users.json` 文件存在

**Q: Excel导入失败？**
A: 检查文件格式，确保列名正确，数据类型匹配

**Q: 材料数据显示异常？**
A: 检查 `data/materials/` 目录结构和文件权限

**Q: 计算一直显示进行中？**
A: 检查计算内核配置，查看任务目录是否有结果文件生成

**Q: 图表不显示？**
A: 检查浏览器控制台错误，确认Chart.js库加载正常

### 日志查看

应用运行时会在控制台输出详细日志：
- 计算内核调用状态
- 文件读写操作
- 错误信息和异常堆栈

### 重置系统

如需重置系统到初始状态：
```bash
# 删除用户数据
rm -rf data/models/
rm data/users.json

# 删除计算任务
rm -rf jobs/

# 重启应用
python run.py
```

## 📞 技术支持

如遇到技术问题，请提供以下信息：
- 操作系统和Python版本
- 错误信息和日志
- 操作步骤重现
- 相关文件和数据

---

**版本**: v1.0.0
**更新时间**: 2025-09-30
**开发框架**: Flask 2.0 + Bootstrap 5 + Chart.js