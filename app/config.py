import os
from datetime import timedelta


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'super_secret_key_for_battery_design_app'
    JOBS_DIR = os.environ.get('JOBS_DIR') or 'jobs'
    DATA_DIR = os.environ.get('DATA_DIR') or 'data'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

    # Session配置
    SESSION_TYPE = 'filesystem'
    SESSION_PERMANENT = False
    SESSION_USE_SIGNER = True
    SESSION_KEY_PREFIX = 'battery_design:'
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)

    # 文件上传配置
    UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
    ALLOWED_EXTENSIONS = {'xlsx', 'xls', 'csv', 'json'}

    # 材料数据文件路径
    MATERIALS_DATA_FILE = os.path.join(DATA_DIR, 'materials.json')
    VALIDATION_RULES_FILE = os.path.join(DATA_DIR, 'rules.json')

    # 计算内核配置
    CALCULATION_KERNEL_PATH = os.environ.get('CALCULATION_KERNEL_PATH') or 'calculation_kernel.exe'
    # 示例其他路径配置:
    # CALCULATION_KERNEL_PATH = r'C:\BatterySimulation\kernel.exe'
    # CALCULATION_KERNEL_PATH = r'D:\Tools\battery_calc.exe'
    CALCULATION_TIMEOUT = int(os.environ.get('CALCULATION_TIMEOUT') or '300')  # 5分钟
    MONITOR_INTERVAL = float(os.environ.get('MONITOR_INTERVAL') or '1.0')      # 1秒

    # 结果文件配置
    RESULT_FILE_PATTERNS = {
        'voltage': 'results_Ecell_job*.txt',
        'heat': 'results_Qh_job*.txt'
    }


class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False


class ProductionConfig(Config):
    DEBUG = False
    TESTING = False


class TestingConfig(Config):
    DEBUG = True
    TESTING = True
    WTF_CSRF_ENABLED = False
