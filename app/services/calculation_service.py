import os
import uuid
import json
import time
import pandas as pd
import numpy as np
import subprocess
import threading
from datetime import datetime
from io import BytesIO
from flask import send_file
from typing import Dict, Any, Tuple
from pathlib import Path
from ..models.battery import BatteryModel
from ..config import Config


class CalculationService:
    """计算服务类 - 调用外部计算内核"""

    def __init__(self, jobs_dir: str = 'jobs'):
        self.jobs_dir = jobs_dir
        os.makedirs(jobs_dir, exist_ok=True)

        # 从配置文件读取参数
        try:
            from ..config import Config
            self.calculation_timeout = Config.CALCULATION_TIMEOUT
            self.monitor_interval = Config.MONITOR_INTERVAL
            self.kernel_executable = Config.CALCULATION_KERNEL_PATH
            self.result_patterns = Config.RESULT_FILE_PATTERNS
        except ImportError:
            # 回退到默认配置
            self.calculation_timeout = 300  # 5分钟超时
            self.monitor_interval = 1.0     # 1秒监听间隔
            self.kernel_executable = "calculation_kernel.exe"  # 计算内核可执行文件
            self.result_patterns = {
                'voltage': 'results_Ecell_job*.txt',
                'heat': 'results_Qh_job*.txt'
            }

    def run_calculation_with_kernel(self, job_dir: str) -> Dict[str, Any]:
        """调用计算内核并监听结果文件生成 - 按照流程图实现"""
        print(f"📍 流程图步骤: 开始")

        job_path = Path(job_dir)
        if not job_path.exists():
            raise FileNotFoundError(f"任务目录不存在: {job_dir}")

        print(f"📍 流程图步骤: 点击计算后监听结果自动")

        # 启动计算内核
        success = self._start_calculation_kernel(job_path)
        if not success:
            return {
                'status': 'error',
                'message': '计算内核启动失败',
                'results': None
            }

        # 监听结果文件生成
        results = self._monitor_result_files(job_path)

        return results

    def run_calculation(self, model: BatteryModel) -> Tuple[str, Dict[str, Any]]:
        """运行计算并返回结果 - 兼容原有接口"""
        job_id = str(uuid.uuid4())[:8]  # 使用短ID

        # 如果有真实的计算任务目录，使用内核计算
        user_jobs = list(Path(self.jobs_dir).glob(f"*/{model.user_id}/*"))
        if user_jobs:
            latest_job = max(user_jobs, key=lambda p: p.stat().st_mtime)
            try:
                kernel_results = self.run_calculation_with_kernel(str(latest_job))
                if kernel_results['status'] == 'success':
                    return job_id, kernel_results['results']
            except Exception as e:
                print(f"内核计算失败，使用模拟计算: {e}")

        # 回退到模拟计算
        results = self._simulate_battery_calculation(model)
        return job_id, results

    def _start_calculation_kernel(self, job_path: Path) -> bool:
        """启动计算内核"""
        try:
            # 检查计算内核是否存在
            kernel_path = Path(self.kernel_executable)
            if not kernel_path.exists():
                print(f"⚠️  计算内核不存在: {kernel_path}")
                print("   使用模拟计算内核...")
                return self._simulate_kernel_execution(job_path)

            # 调用真实的计算内核
            print(f"🚀 启动计算内核: {kernel_path}")
            print(f"   工作目录: {job_path}")

            # 使用subprocess调用计算内核
            process = subprocess.Popen(
                [str(kernel_path), str(job_path)],
                cwd=str(job_path),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )

            print(f"   进程ID: {process.pid}")
            return True

        except Exception as e:
            print(f"❌ 启动计算内核失败: {e}")
            return False

    def _simulate_kernel_execution(self, job_path: Path) -> bool:
        """模拟计算内核执行 - 生成示例结果文件"""
        try:
            print("🔧 模拟计算内核执行...")

            # 模拟计算延迟
            def generate_results():
                time.sleep(2)  # 模拟计算时间

                # 生成电压结果文件
                ecell_file = job_path / "results_Ecell_job001.txt"
                with open(ecell_file, 'w', encoding='utf-8') as f:
                    f.write("Time[s]\tCurrent[A]\tVoltage[V]\tSOC[%]\tPower[W]\n")
                    for i in range(100):
                        time_val = i * 10
                        current = 50.0 if i % 20 < 10 else -50.0 if i % 20 < 15 else 0.0
                        voltage = 4.2 - (i % 20) * 0.01
                        soc = 50.0 + (i % 20) * 0.5
                        power = voltage * current
                        f.write(f"{time_val}\t{current}\t{voltage:.3f}\t{soc:.1f}\t{power:.1f}\n")

                # 生成产热结果文件
                qh_file = job_path / "results_Qh_job001.txt"
                with open(qh_file, 'w', encoding='utf-8') as f:
                    f.write("Time[s]\tCurrent[A]\tHeat_Generation[W]\tTemperature[C]\tSOC[%]\n")
                    for i in range(100):
                        time_val = i * 10
                        current = 50.0 if i % 20 < 10 else -50.0 if i % 20 < 15 else 0.0
                        heat = abs(current) * 0.25
                        temp = 25.0 + heat * 0.1
                        soc = 50.0 + (i % 20) * 0.5
                        f.write(f"{time_val}\t{current}\t{heat:.1f}\t{temp:.1f}\t{soc:.1f}\n")

                print("✅ 模拟结果文件生成完成")

            # 在后台线程中生成结果
            thread = threading.Thread(target=generate_results)
            thread.daemon = True
            thread.start()

            return True

        except Exception as e:
            print(f"❌ 模拟计算内核执行失败: {e}")
            return False

    def _monitor_result_files(self, job_path: Path) -> Dict[str, Any]:
        """监听结果文件生成 - 按照流程图实现"""
        print(f"📍 流程图步骤: 监听结果文件生成")

        # 结果文件路径
        ecell_file = job_path / "results_Ecell_job001.txt"
        qh_file = job_path / "results_Qh_job001.txt"

        start_time = time.time()
        timeout = self.calculation_timeout

        print(f"   监听超时时间: {timeout}秒")
        print(f"   监听间隔: {self.monitor_interval}秒")

        while time.time() - start_time < timeout:
            print(f"📍 流程图步骤: 检查结果文件是否生成")

            # 检查两个结果文件是否都存在且不为空
            ecell_exists = ecell_file.exists() and ecell_file.stat().st_size > 0
            qh_exists = qh_file.exists() and qh_file.stat().st_size > 0

            if ecell_exists and qh_exists:
                print("📍 流程图步骤: 是 - 读取结果文件")
                return self._load_result_files(ecell_file, qh_file)

            # 检查是否超时
            elapsed = time.time() - start_time
            if elapsed >= timeout:
                print("📍 流程图步骤: 否 - 监听总时长<阈值")
                print("📍 流程图步骤: 否 - 弹窗：计算失败或结果文件未生成")
                return {
                    'status': 'timeout',
                    'message': f'计算超时({timeout}秒)，结果文件未生成',
                    'results': None
                }

            print(f"📍 流程图步骤: 是 - 等待1000ms")
            time.sleep(self.monitor_interval)

        # 超时处理
        print("📍 流程图步骤: 弹窗：计算失败或结果文件未生成")
        return {
            'status': 'timeout',
            'message': f'计算超时({timeout}秒)，结果文件未生成',
            'results': None
        }

    def _load_result_files(self, ecell_file: Path, qh_file: Path) -> Dict[str, Any]:
        """加载结果文件到内存 - 按照流程图实现"""
        try:
            print("📍 流程图步骤: 结果是否以传统格式(文件名-数据)通信结果数据对象")

            # 读取电压结果文件
            print(f"   读取电压结果文件: {ecell_file}")
            ecell_data = pd.read_csv(ecell_file, sep='\t')

            # 读取产热结果文件
            print(f"   读取产热结果文件: {qh_file}")
            qh_data = pd.read_csv(qh_file, sep='\t')

            # 验证数据完整性
            if ecell_data.empty or qh_data.empty:
                return {
                    'status': 'error',
                    'message': '结果文件为空或格式错误',
                    'results': None
                }

            # 提取时间序列数据
            time_points = ecell_data['Time[s]'].values
            voltage = ecell_data['Voltage[V]'].values
            current = ecell_data['Current[A]'].values
            soc = ecell_data['SOC[%]'].values
            power = ecell_data['Power[W]'].values

            # 提取热数据
            heat_generation = qh_data['Heat_Generation[W]'].values
            temperature = qh_data['Temperature[C]'].values

            # 计算关键指标
            metrics = {
                'max_voltage': float(np.max(voltage)),
                'min_voltage': float(np.min(voltage)),
                'avg_voltage': float(np.mean(voltage)),
                'max_current': float(np.max(current)),
                'min_current': float(np.min(current)),
                'max_temperature': float(np.max(temperature)),
                'min_temperature': float(np.min(temperature)),
                'avg_temperature': float(np.mean(temperature)),
                'max_heat_generation': float(np.max(heat_generation)),
                'total_energy': float(np.trapz(np.abs(power), time_points) / 3600),  # Wh
                'max_soc': float(np.max(soc)),
                'min_soc': float(np.min(soc))
            }

            # 构建结果对象
            results = {
                'time_series': {
                    'time': time_points.tolist(),
                    'voltage': voltage.tolist(),
                    'current': current.tolist(),
                    'soc': soc.tolist(),
                    'power': power.tolist(),
                    'temperature': temperature.tolist(),
                    'heat_generation': heat_generation.tolist()
                },
                'metrics': metrics,
                'summary': {
                    'total_capacity': float(np.max(soc) - np.min(soc)),
                    'average_voltage': float(np.mean(voltage)),
                    'energy_density': metrics['total_energy'],
                    'efficiency': 0.95,  # 示例值
                    'cycle_life': 1000,  # 示例值
                    'max_temperature': metrics['max_temperature'],
                    'thermal_stability': 100 - abs(metrics['max_temperature'] - metrics['min_temperature']) * 2
                },
                'file_info': {
                    'ecell_file': str(ecell_file),
                    'qh_file': str(qh_file),
                    'data_points': len(time_points),
                    'time_range': [float(np.min(time_points)), float(np.max(time_points))]
                }
            }

            print("✅ 结果文件加载完成")
            print(f"   数据点数: {len(time_points)}")
            print(f"   时间范围: {results['file_info']['time_range']}秒")
            print(f"   电压范围: {metrics['min_voltage']:.3f} - {metrics['max_voltage']:.3f}V")
            print(f"   温度范围: {metrics['min_temperature']:.1f} - {metrics['max_temperature']:.1f}°C")

            return {
                'status': 'success',
                'message': '计算完成，结果文件加载成功',
                'results': results
            }

        except Exception as e:
            print(f"❌ 加载结果文件失败: {e}")
            return {
                'status': 'error',
                'message': f'结果文件加载失败: {str(e)}',
                'results': None
            }

    def _simulate_battery_calculation(self, model: BatteryModel) -> Dict[str, Any]:
        """模拟电池计算"""
        # 获取基本参数
        design_params = model.design_parameters
        materials = model.selected_materials
        profile = model.calculation_profile
        profile_info = model.profile_info

        # 模拟时间序列数据
        time_points = np.linspace(0, 3600, 100)  # 1小时，100个点

        # 模拟电压曲线
        voltage = self._simulate_voltage_curve(time_points, profile_info)

        # 模拟电流曲线
        current = self._simulate_current_curve(time_points, profile)

        # 模拟容量曲线
        capacity = self._simulate_capacity_curve(time_points, current)

        # 模拟温度曲线
        temperature = self._simulate_temperature_curve(time_points, profile_info)

        # 计算关键指标
        metrics = self._calculate_metrics(voltage, current, capacity, temperature)

        return {
            'time_series': {
                'time': time_points.tolist(),
                'voltage': voltage.tolist(),
                'current': current.tolist(),
                'capacity': capacity.tolist(),
                'temperature': temperature.tolist()
            },
            'metrics': metrics,
            'summary': {
                'total_capacity': float(np.max(capacity)),
                'average_voltage': float(np.mean(voltage)),
                'energy_density': float(np.max(capacity) * np.mean(voltage)),
                'efficiency': 0.95,
                'cycle_life': 1000
            }
        }

    def _simulate_voltage_curve(self, time_points: np.ndarray, profile_info: Dict) -> np.ndarray:
        """模拟电压曲线"""
        v_max = profile_info.get('v_max', 4.2)
        v_min = profile_info.get('v_min', 2.8)

        # 简单的正弦波模拟充放电
        voltage = v_min + (v_max - v_min) * (0.5 + 0.4 * np.sin(time_points / 1800 * np.pi))

        # 添加一些噪声
        noise = np.random.normal(0, 0.01, len(time_points))
        voltage += noise

        return np.clip(voltage, v_min, v_max)

    def _simulate_current_curve(self, time_points: np.ndarray, profile: list) -> np.ndarray:
        """模拟电流曲线"""
        if not profile:
            # 默认1C充放电
            return np.ones_like(time_points) * 1.0

        current = np.zeros_like(time_points)

        # 根据profile生成电流
        for i, step in enumerate(profile):
            step_type = step.get('type', 'rest')
            parameters = step.get('parameters', {})

            start_idx = int(i * len(time_points) / len(profile))
            end_idx = int((i + 1) * len(time_points) / len(profile))

            if step_type in ['charge', 'cv_charge']:
                c_rate = parameters.get('c_rate', 1.0)
                current[start_idx:end_idx] = c_rate
            elif step_type in ['discharge', 'cc_discharge']:
                c_rate = parameters.get('c_rate', 1.0)
                current[start_idx:end_idx] = -c_rate
            else:  # rest
                current[start_idx:end_idx] = 0

        return current

    def _simulate_capacity_curve(self, time_points: np.ndarray, current: np.ndarray) -> np.ndarray:
        """模拟容量曲线"""
        # 积分电流得到容量
        dt = time_points[1] - time_points[0] if len(time_points) > 1 else 1
        capacity = np.cumsum(current) * dt / 3600  # 转换为Ah

        return np.abs(capacity)

    def _simulate_temperature_curve(self, time_points: np.ndarray, profile_info: Dict) -> np.ndarray:
        """模拟温度曲线"""
        initial_temp = profile_info.get('initial_temp', 25.0)

        # 简单的温度变化模拟
        temp_variation = 5 * np.sin(time_points / 1800 * np.pi) + np.random.normal(0, 1, len(time_points))
        temperature = initial_temp + temp_variation

        return temperature

    def _calculate_metrics(self, voltage: np.ndarray, current: np.ndarray,
                          capacity: np.ndarray, temperature: np.ndarray) -> Dict[str, float]:
        """计算关键指标"""
        return {
            'max_voltage': float(np.max(voltage)),
            'min_voltage': float(np.min(voltage)),
            'avg_voltage': float(np.mean(voltage)),
            'max_current': float(np.max(current)),
            'min_current': float(np.min(current)),
            'total_capacity': float(np.max(capacity)),
            'energy': float(np.trapz(voltage * np.abs(current)) / 3600),  # Wh
            'max_temperature': float(np.max(temperature)),
            'min_temperature': float(np.min(temperature)),
            'avg_temperature': float(np.mean(temperature))
        }

    def get_current_timestamp(self) -> float:
        """获取当前时间戳"""
        return time.time()

    def get_results_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """获取结果摘要"""
        summary = results.get('summary', {})
        metrics = results.get('metrics', {})

        return {
            'capacity': summary.get('total_capacity', 0),
            'energy_density': summary.get('energy_density', 0),
            'efficiency': summary.get('efficiency', 0),
            'cycle_life': summary.get('cycle_life', 0),
            'voltage_range': f"{metrics.get('min_voltage', 0):.2f} - {metrics.get('max_voltage', 0):.2f} V",
            'temperature_range': f"{metrics.get('min_temperature', 0):.1f} - {metrics.get('max_temperature', 0):.1f} °C"
        }

    def get_chart_data(self, results: Dict[str, Any], chart_type: str) -> Dict[str, Any]:
        """获取图表数据"""
        time_series = results.get('time_series', {})

        if chart_type == 'voltage_time':
            return {
                'x': time_series.get('time', []),
                'y': time_series.get('voltage', []),
                'title': 'Voltage vs Time',
                'x_label': 'Time (s)',
                'y_label': 'Voltage (V)'
            }
        elif chart_type == 'current_time':
            return {
                'x': time_series.get('time', []),
                'y': time_series.get('current', []),
                'title': 'Current vs Time',
                'x_label': 'Time (s)',
                'y_label': 'Current (A)'
            }
        elif chart_type == 'capacity_time':
            return {
                'x': time_series.get('time', []),
                'y': time_series.get('capacity', []),
                'title': 'Capacity vs Time',
                'x_label': 'Time (s)',
                'y_label': 'Capacity (Ah)'
            }
        elif chart_type == 'temperature_time':
            return {
                'x': time_series.get('time', []),
                'y': time_series.get('temperature', []),
                'title': 'Temperature vs Time',
                'x_label': 'Time (s)',
                'y_label': 'Temperature (°C)'
            }
        elif chart_type == 'voltage_capacity':
            return {
                'x': time_series.get('capacity', []),
                'y': time_series.get('voltage', []),
                'title': 'Voltage vs Capacity',
                'x_label': 'Capacity (Ah)',
                'y_label': 'Voltage (V)'
            }
        else:
            raise ValueError(f"Unknown chart type: {chart_type}")

    def export_results(self, job: Dict[str, Any]) -> Any:
        """导出计算结果"""
        results = job.get('results', {})
        job_id = job.get('id', 'unknown')

        # 创建Excel文件
        output = BytesIO()

        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            # 时间序列数据
            time_series = results.get('time_series', {})
            if time_series:
                df_time_series = pd.DataFrame(time_series)
                df_time_series.to_excel(writer, sheet_name='Time Series', index=False)

            # 指标数据
            metrics = results.get('metrics', {})
            if metrics:
                df_metrics = pd.DataFrame(list(metrics.items()), columns=['Metric', 'Value'])
                df_metrics.to_excel(writer, sheet_name='Metrics', index=False)

            # 摘要数据
            summary = results.get('summary', {})
            if summary:
                df_summary = pd.DataFrame(list(summary.items()), columns=['Parameter', 'Value'])
                df_summary.to_excel(writer, sheet_name='Summary', index=False)

        output.seek(0)

        return send_file(
            output,
            as_attachment=True,
            download_name=f'battery_results_{job_id}.xlsx',
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

    def compare_results(self, results_list: list) -> Dict[str, Any]:
        """比较多个计算结果"""
        if len(results_list) < 2:
            raise ValueError("At least 2 results required for comparison")

        comparison = {
            'summary_comparison': {},
            'metrics_comparison': {}
        }

        # 比较摘要数据
        for i, results in enumerate(results_list):
            summary = results.get('summary', {})
            for key, value in summary.items():
                if key not in comparison['summary_comparison']:
                    comparison['summary_comparison'][key] = []
                comparison['summary_comparison'][key].append({
                    'job_index': i,
                    'value': value
                })

        # 比较指标数据
        for i, results in enumerate(results_list):
            metrics = results.get('metrics', {})
            for key, value in metrics.items():
                if key not in comparison['metrics_comparison']:
                    comparison['metrics_comparison'][key] = []
                comparison['metrics_comparison'][key].append({
                    'job_index': i,
                    'value': value
                })

        return comparison

    def get_detailed_analysis(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """获取详细分析"""
        time_series = results.get('time_series', {})
        metrics = results.get('metrics', {})
        summary = results.get('summary', {})

        analysis = {
            'performance_analysis': {
                'energy_efficiency': summary.get('efficiency', 0) * 100,
                'power_density': metrics.get('energy', 0) / (metrics.get('max_voltage', 1) * metrics.get('max_current', 1)),
                'thermal_stability': 100 - abs(metrics.get('max_temperature', 25) - metrics.get('min_temperature', 25)) * 2
            },
            'safety_analysis': {
                'voltage_stability': 100 - (metrics.get('max_voltage', 0) - metrics.get('min_voltage', 0)) * 20,
                'temperature_control': 100 - abs(metrics.get('avg_temperature', 25) - 25) * 2,
                'current_stability': 100 - abs(metrics.get('max_current', 0) - metrics.get('min_current', 0)) * 10
            },
            'recommendations': []
        }

        # 生成建议
        if analysis['performance_analysis']['energy_efficiency'] < 90:
            analysis['recommendations'].append("Consider optimizing charge/discharge profile for better efficiency")

        if analysis['safety_analysis']['temperature_control'] < 80:
            analysis['recommendations'].append("Improve thermal management system")

        if metrics.get('max_voltage', 0) > 4.3:
            analysis['recommendations'].append("Reduce maximum voltage to improve safety and cycle life")

        return analysis
