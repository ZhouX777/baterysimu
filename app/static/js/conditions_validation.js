/**
 * 初始条件验证系统 - 按照流程图实现
 * 
 * 流程图步骤：
 * 1. 开始
 * 2. 用户点击计算
 * 3. 上级初始条件检验 - 数据是否已存在
 * 4. 在指定目录下创建随机名称文件夹
 * 5. 在新建文件夹中，将Model对象的所有成员序列化为txt文件
 * 6. 序列化过程中 - 没有值为null的成员
 * 7. 使用命令行调用计算内核，启动结果文件并显示
 * 8. 结束
 */

// 初始条件验证配置
const VALIDATION_CONFIG = {
    initialSOC: {
        min: 0,
        max: 1,
        name: '初始SOC',
        unit: '',
        errorMessages: {
            empty: '请输入初始SOC数值',
            invalid: '初始SOC必须为有效数字',
            range: '初始SOC必须在0-1范围内'
        }
    },
    initialTemp: {
        min: -25,
        max: 50,
        name: '初始温度',
        unit: '℃',
        errorMessages: {
            empty: '请输入初始温度数值',
            invalid: '初始温度必须为有效数字',
            range: '初始温度必须在-25℃-50℃范围内'
        }
    },
    upperVoltage: {
        min: 2,
        max: 5,
        name: '上限电压',
        unit: 'V',
        errorMessages: {
            empty: '请输入上限电压数值',
            invalid: '上限电压必须为有效数字',
            range: '上限电压必须在2V-5V范围内'
        }
    },
    lowerVoltage: {
        min: 2,
        max: 5,
        name: '下限电压',
        unit: 'V',
        errorMessages: {
            empty: '请输入下限电压数值',
            invalid: '下限电压必须为有效数字',
            range: '下限电压必须在2V-5V范围内'
        }
    }
};

/**
 * 验证单个初始条件字段 - 按照流程图实现
 * @param {string} fieldName 字段名
 * @param {string|number} value 输入值
 * @returns {boolean} 验证是否通过
 */
function validateInitialCondition(fieldName, value) {
    const config = VALIDATION_CONFIG[fieldName];
    if (!config) {
        console.error(`未知的字段: ${fieldName}`);
        return false;
    }
    
    const input = document.getElementById(fieldName);
    const errorDiv = document.getElementById(fieldName + '-error');
    
    if (!input || !errorDiv) {
        console.error(`找不到元素: ${fieldName}`);
        return false;
    }
    
    // 步骤1: 清除之前的错误状态
    input.classList.remove('is-invalid');
    errorDiv.textContent = '';
    errorDiv.style.display = 'none';
    
    // 步骤2: 检查是否为空 - 对应流程图"上级初始条件检验"
    if (value === '' || value === null || value === undefined) {
        // 界面显示空，Model成员值为null
        input.value = '';
        input.classList.add('is-invalid');
        errorDiv.textContent = config.errorMessages.empty;
        errorDiv.style.display = 'block';
        updateModelField(fieldName, null);
        return false;
    }
    
    // 步骤3: 检查是否为有效数字
    const numValue = parseFloat(value);
    if (isNaN(numValue)) {
        // 界面显示空，Model成员值为null
        input.value = '';
        input.classList.add('is-invalid');
        errorDiv.textContent = config.errorMessages.invalid;
        errorDiv.style.display = 'block';
        updateModelField(fieldName, null);
        return false;
    }
    
    // 步骤4: 检查合理范围
    if (numValue < config.min || numValue > config.max) {
        // 界面显示空，Model成员值为null
        input.value = '';
        input.classList.add('is-invalid');
        errorDiv.textContent = config.errorMessages.range;
        errorDiv.style.display = 'block';
        updateModelField(fieldName, null);
        return false;
    }
    
    // 步骤5: 验证通过，更新Model对象
    updateModelField(fieldName, numValue);
    return true;
}

/**
 * 验证电压范围关系
 * @returns {boolean} 验证是否通过
 */
function validateVoltageRange() {
    const upperVoltage = document.getElementById('upperVoltage').value;
    const lowerVoltage = document.getElementById('lowerVoltage').value;
    
    // 先验证单个字段
    const upperValid = validateInitialCondition('upperVoltage', upperVoltage);
    const lowerValid = validateInitialCondition('lowerVoltage', lowerVoltage);
    
    // 如果两个都有效，检查大小关系
    if (upperValid && lowerValid) {
        const upperVal = parseFloat(upperVoltage);
        const lowerVal = parseFloat(lowerVoltage);
        
        if (lowerVal >= upperVal) {
            const lowerInput = document.getElementById('lowerVoltage');
            const lowerError = document.getElementById('lowerVoltage-error');
            
            lowerInput.value = '';  // 界面显示空
            lowerInput.classList.add('is-invalid');
            lowerError.textContent = '下限电压必须小于上限电压';
            lowerError.style.display = 'block';
            updateModelField('lowerVoltage', null);  // Model值为null
            return false;
        }
    }
    
    return upperValid && lowerValid;
}

/**
 * 验证所有初始条件 - 对应流程图"上级初始条件检验"步骤
 * @returns {object} 验证结果
 */
function validateAllInitialConditions() {
    const results = {
        valid: true,
        errors: [],
        warnings: []
    };
    
    // 检查工况数据是否存在
    if (!window.conditionsData || window.conditionsData.length === 0) {
        results.valid = false;
        results.errors.push('工况或初始条件未设置：缺少计算工况数据');
        return results;
    }
    
    // 验证各个初始条件字段
    const fields = ['initialSOC', 'initialTemp', 'upperVoltage', 'lowerVoltage'];
    const fieldValues = {};
    
    for (const field of fields) {
        const input = document.getElementById(field);
        if (!input) {
            results.valid = false;
            results.errors.push(`参数缺失：找不到${field}输入框`);
            continue;
        }
        
        const value = input.value;
        fieldValues[field] = value;
        
        if (!validateInitialCondition(field, value)) {
            results.valid = false;
            const config = VALIDATION_CONFIG[field];
            results.errors.push(`${config.name}验证失败`);
        }
    }
    
    // 验证电压范围关系
    if (fieldValues.upperVoltage && fieldValues.lowerVoltage) {
        if (!validateVoltageRange()) {
            results.valid = false;
            results.errors.push('电压范围关系错误');
        }
    }
    
    return results;
}

/**
 * 更新Model对象字段
 * @param {string} fieldName 字段名
 * @param {*} value 字段值
 */
function updateModelField(fieldName, value) {
    // 发送到后端更新Model对象
    fetch('/conditions/update_profile_info', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            field: fieldName,
            value: value
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.status !== 'success') {
            console.error('更新Model对象失败:', data.message);
        }
    })
    .catch(error => {
        console.error('更新Model对象错误:', error);
    });
}

/**
 * 开始计算 - 对应流程图完整流程
 */
function startCalculationWithValidation() {
    console.log('📍 流程图步骤1: 开始');
    console.log('📍 流程图步骤2: 用户点击计算');
    
    // 步骤3: 上级初始条件检验
    console.log('📍 流程图步骤3: 上级初始条件检验 - 数据是否已存在');
    
    const validationResult = validateAllInitialConditions();
    
    if (!validationResult.valid) {
        // 流程图分支: 否 → 弹窗提示
        console.log('📍 流程图分支: 否 → 弹窗提示');
        
        let errorMessage = '参数验证失败:\n';
        validationResult.errors.forEach(error => {
            errorMessage += `• ${error}\n`;
        });
        
        // 根据错误类型显示不同的提示
        if (validationResult.errors.some(e => e.includes('参数缺失'))) {
            showToast('参数缺失，请检查所有输入项', 'error');
        } else if (validationResult.errors.some(e => e.includes('工况'))) {
            showToast('工况或初始条件未设置', 'error');
        } else {
            showToast(errorMessage.trim(), 'error');
        }
        
        return false;
    }
    
    // 流程图分支: 是 → 继续计算流程
    console.log('📍 流程图分支: 是 → 在指定目录下创建随机名称文件夹');
    
    // 收集所有参数
    const calculationData = {
        initialSOC: parseFloat(document.getElementById('initialSOC').value),
        initialTemp: parseFloat(document.getElementById('initialTemp').value),
        upperVoltage: parseFloat(document.getElementById('upperVoltage').value),
        lowerVoltage: parseFloat(document.getElementById('lowerVoltage').value)
    };
    
    // 显示计算状态
    const calculateBtn = document.getElementById('calculateBtn');
    const statusDiv = document.getElementById('calculationStatus');
    
    if (calculateBtn) {
        calculateBtn.disabled = true;
        calculateBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>计算中...';
    }
    
    if (statusDiv) {
        statusDiv.innerHTML = '<span class="text-info"><i class="fas fa-clock me-1"></i>正在进行计算...</span>';
    }
    
    console.log('📍 流程图步骤4: 在新建文件夹中，将Model对象的所有成员序列化为txt文件');
    console.log('📍 流程图步骤5: 序列化过程中 - 检查没有值为null的成员');
    
    // 发送计算请求
    fetch('/conditions/start_calculation', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(calculationData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.status === 'success') {
            console.log('📍 流程图步骤6: 使用命令行调用计算内核，启动结果文件并显示');
            
            if (statusDiv) {
                statusDiv.innerHTML = '<span class="text-success"><i class="fas fa-check me-1"></i>计算完成</span>';
            }
            showToast('计算完成！', 'success');
            
            // 跳转到结果页面
            if (data.redirect_url) {
                setTimeout(() => {
                    window.location.href = data.redirect_url;
                }, 1500);
            }
            
            console.log('📍 流程图步骤7: 结束');
        } else {
            if (statusDiv) {
                statusDiv.innerHTML = '<span class="text-danger"><i class="fas fa-exclamation-triangle me-1"></i>计算失败</span>';
            }
            showToast('计算失败: ' + data.message, 'error');
        }
    })
    .catch(error => {
        if (statusDiv) {
            statusDiv.innerHTML = '<span class="text-danger"><i class="fas fa-exclamation-triangle me-1"></i>计算错误</span>';
        }
        showToast('计算错误: ' + error.message, 'error');
    })
    .finally(() => {
        if (calculateBtn) {
            calculateBtn.disabled = false;
            calculateBtn.innerHTML = '<i class="fas fa-calculator me-2"></i>开始计算';
        }
    });
    
    return true;
}
