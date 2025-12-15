// Battery Design App JavaScript

// Global variables
let loadingOverlay = null;

// Initialize app when DOM is ready
$(document).ready(function() {
    initializeApp();
});

function initializeApp() {
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize file upload areas
    initializeFileUpload();
    
    // Initialize form validation
    initializeFormValidation();
    
    // Initialize auto-save
    initializeAutoSave();
    
    // Add fade-in animation to cards
    $('.card').addClass('fade-in');
    
    console.log('Battery Design App initialized');
}

// Tooltip initialization
function initializeTooltips() {
    $('[data-bs-toggle="tooltip"]').tooltip();
}

// File upload drag and drop
function initializeFileUpload() {
    $('.file-upload-area').on('dragover', function(e) {
        e.preventDefault();
        $(this).addClass('dragover');
    });
    
    $('.file-upload-area').on('dragleave', function(e) {
        e.preventDefault();
        $(this).removeClass('dragover');
    });
    
    $('.file-upload-area').on('drop', function(e) {
        e.preventDefault();
        $(this).removeClass('dragover');
        
        const files = e.originalEvent.dataTransfer.files;
        if (files.length > 0) {
            const fileInput = $(this).find('input[type="file"]')[0];
            if (fileInput) {
                fileInput.files = files;
                $(fileInput).trigger('change');
            }
        }
    });
}

// Form validation
function initializeFormValidation() {
    // Real-time validation for parameter inputs
    $('.parameter-input').on('input', function() {
        validateParameter($(this));
    });
    
    // Email validation
    $('input[type="email"]').on('blur', function() {
        validateEmail($(this));
    });
    
    // Password strength validation
    $('input[name="password"]').on('input', function() {
        validatePasswordStrength($(this));
    });
}

// Auto-save functionality
function initializeAutoSave() {
    let autoSaveTimer;
    
    $('.parameter-input, .unit-select').on('input change', function() {
        clearTimeout(autoSaveTimer);
        autoSaveTimer = setTimeout(() => {
            autoSaveData();
        }, 2000); // Auto-save after 2 seconds of inactivity
    });
}

// Parameter validation
function validateParameter(input) {
    const value = input.val().trim();
    const param = input.data('param');
    
    if (!value) {
        updateParameterStatus(input, 'empty', 'Not set');
        return;
    }
    
    // Check if it's a valid number
    if (isNaN(value)) {
        updateParameterStatus(input, 'error', 'Must be a number');
        return;
    }
    
    // Additional validation can be added here
    updateParameterStatus(input, 'validating', 'Validating...');
    
    // Simulate server validation (replace with actual AJAX call)
    setTimeout(() => {
        updateParameterStatus(input, 'success', 'Valid');
    }, 500);
}

function updateParameterStatus(input, status, message) {
    const card = input.closest('.parameter-card');
    const statusElement = card.find('.parameter-status');
    
    // Remove existing status classes
    card.removeClass('has-value has-error');
    
    let icon, color;
    switch(status) {
        case 'success':
            icon = 'fa-check-circle';
            color = 'text-success';
            card.addClass('has-value');
            break;
        case 'error':
            icon = 'fa-exclamation-circle';
            color = 'text-danger';
            card.addClass('has-error');
            break;
        case 'validating':
            icon = 'fa-spinner fa-spin';
            color = 'text-info';
            break;
        default:
            icon = 'fa-circle';
            color = 'text-secondary';
    }
    
    statusElement.html(`<small class="${color}"><i class="fas ${icon} me-1"></i>${message}</small>`);
}

// Email validation
function validateEmail(input) {
    const email = input.val().trim();
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    
    if (email && !emailRegex.test(email)) {
        input.addClass('is-invalid');
        showFieldError(input, 'Please enter a valid email address');
    } else {
        input.removeClass('is-invalid');
        hideFieldError(input);
    }
}

// Password strength validation
function validatePasswordStrength(input) {
    const password = input.val();
    const strengthIndicator = input.siblings('.password-strength');
    
    if (!strengthIndicator.length) return;
    
    let strength = 0;
    let feedback = [];
    
    if (password.length >= 8) strength++;
    else feedback.push('At least 8 characters');
    
    if (/[a-z]/.test(password)) strength++;
    else feedback.push('Lowercase letter');
    
    if (/[A-Z]/.test(password)) strength++;
    else feedback.push('Uppercase letter');
    
    if (/[0-9]/.test(password)) strength++;
    else feedback.push('Number');
    
    if (/[^A-Za-z0-9]/.test(password)) strength++;
    else feedback.push('Special character');
    
    const strengthLevels = ['Very Weak', 'Weak', 'Fair', 'Good', 'Strong'];
    const strengthColors = ['danger', 'warning', 'info', 'success', 'success'];
    
    const level = Math.min(strength, 4);
    strengthIndicator.html(`
        <div class="progress mt-2" style="height: 5px;">
            <div class="progress-bar bg-${strengthColors[level]}" 
                 style="width: ${(level + 1) * 20}%"></div>
        </div>
        <small class="text-${strengthColors[level]}">${strengthLevels[level]}</small>
    `);
}

// Auto-save data
function autoSaveData() {
    const data = {};
    $('.parameter-input').each(function() {
        const param = $(this).data('param');
        const value = $(this).val().trim();
        const unit = $(`.unit-select[data-param="${param}"]`).val();
        
        if (value) {
            data[param] = { value: value, unit: unit };
        }
    });
    
    // Save to localStorage as backup
    localStorage.setItem('batteryDesignData', JSON.stringify(data));
    
    // Show auto-save indicator
    showAutoSaveIndicator();
}

function showAutoSaveIndicator() {
    const indicator = $('<div class="auto-save-indicator">Auto-saved</div>');
    indicator.css({
        position: 'fixed',
        top: '20px',
        right: '20px',
        background: '#28a745',
        color: 'white',
        padding: '0.5rem 1rem',
        borderRadius: '0.25rem',
        fontSize: '0.875rem',
        zIndex: 9999,
        opacity: 0
    });
    
    $('body').append(indicator);
    indicator.animate({ opacity: 1 }, 300);
    
    setTimeout(() => {
        indicator.animate({ opacity: 0 }, 300, function() {
            $(this).remove();
        });
    }, 2000);
}

// Loading overlay
function showLoading(message = 'Loading...') {
    if (loadingOverlay) {
        hideLoading();
    }
    
    loadingOverlay = $(`
        <div class="spinner-overlay">
            <div class="text-center text-white">
                <div class="spinner-border spinner-border-custom text-light mb-3" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <div>${message}</div>
            </div>
        </div>
    `);
    
    $('body').append(loadingOverlay);
}

function hideLoading() {
    if (loadingOverlay) {
        loadingOverlay.remove();
        loadingOverlay = null;
    }
}

// Toast notifications
function showToast(type, message, duration = 5000) {
    const alertClass = {
        'success': 'alert-success',
        'error': 'alert-danger',
        'warning': 'alert-warning',
        'info': 'alert-info'
    }[type] || 'alert-info';
    
    const icon = {
        'success': 'fa-check-circle',
        'error': 'fa-exclamation-circle',
        'warning': 'fa-exclamation-triangle',
        'info': 'fa-info-circle'
    }[type] || 'fa-info-circle';
    
    const toast = $(`
        <div class="alert ${alertClass} alert-dismissible fade show position-fixed" 
             style="top: 20px; right: 20px; z-index: 9999; min-width: 300px;">
            <i class="fas ${icon} me-2"></i>${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `);
    
    $('body').append(toast);
    
    if (duration > 0) {
        setTimeout(() => {
            toast.alert('close');
        }, duration);
    }
}

// Field error handling
function showFieldError(input, message) {
    hideFieldError(input);
    
    const errorDiv = $(`<div class="invalid-feedback">${message}</div>`);
    input.after(errorDiv);
    input.addClass('is-invalid');
}

function hideFieldError(input) {
    input.removeClass('is-invalid');
    input.siblings('.invalid-feedback').remove();
}

// Utility functions
function formatNumber(num, decimals = 2) {
    return parseFloat(num).toFixed(decimals);
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Export functions for global use
window.BatteryDesignApp = {
    showLoading,
    hideLoading,
    showToast,
    validateParameter,
    updateParameterStatus,
    formatNumber,
    formatFileSize,
    debounce
};

// Handle AJAX errors globally
$(document).ajaxError(function(event, xhr, settings, thrownError) {
    console.error('AJAX Error:', thrownError);
    
    if (xhr.status === 401) {
        showToast('error', 'Session expired. Please log in again.');
        setTimeout(() => {
            window.location.href = '/auth/login';
        }, 2000);
    } else if (xhr.status >= 500) {
        showToast('error', 'Server error. Please try again later.');
    }
});

// Handle form submissions with loading indicators
$(document).on('submit', 'form', function() {
    const submitBtn = $(this).find('button[type="submit"]');
    const originalText = submitBtn.html();
    
    submitBtn.prop('disabled', true);
    submitBtn.html('<i class="fas fa-spinner fa-spin me-2"></i>Processing...');
    
    // Re-enable button after 10 seconds as fallback
    setTimeout(() => {
        submitBtn.prop('disabled', false);
        submitBtn.html(originalText);
    }, 10000);
});
