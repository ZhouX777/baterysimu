from flask import Blueprint, request, session, render_template, redirect, url_for, flash, jsonify
from ..models.user import UserManager
import re

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
user_manager = UserManager()


def validate_email(email: str) -> bool:
    """验证邮箱格式"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_password(password: str):
    """验证密码强度"""
    if len(password) < 6:
        return False, "Password must be at least 6 characters long"
    if not re.search(r'[A-Za-z]', password):
        return False, "Password must contain at least one letter"
    if not re.search(r'[0-9]', password):
        return False, "Password must contain at least one number"
    return True, ""


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')

        if not username or not password:
            flash('Please enter both username and password', 'error')
            return render_template('auth/login.html')

        try:
            user = user_manager.authenticate_user(username, password)
            if user:
                session['user_id'] = user.user_id
                session['username'] = user.username
                session.permanent = True
                flash(f'Welcome back, {user.username}!', 'success')

                # 重定向到原来要访问的页面或首页
                next_page = request.args.get('next')
                return redirect(next_page) if next_page else redirect(url_for('design.design_input'))
            else:
                flash('Invalid username or password', 'error')
        except Exception as e:
            flash('Login failed. Please try again.', 'error')

    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        # 基本验证
        if not all([username, email, password, confirm_password]):
            flash('All fields are required', 'error')
            return render_template('auth/register.html')

        if len(username) < 3:
            flash('Username must be at least 3 characters long', 'error')
            return render_template('auth/register.html')

        if not validate_email(email):
            flash('Please enter a valid email address', 'error')
            return render_template('auth/register.html')

        is_valid_password, password_error = validate_password(password)
        if not is_valid_password:
            flash(password_error, 'error')
            return render_template('auth/register.html')

        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return render_template('auth/register.html')

        try:
            user = user_manager.create_user(username, email, password)
            if user:
                flash('Registration successful! Please log in.', 'success')
                return redirect(url_for('auth.login'))
        except ValueError as e:
            flash(str(e), 'error')
        except Exception as e:
            flash('Registration failed. Please try again.', 'error')

    return render_template('auth/register.html')


@auth_bp.route('/logout')
def logout():
    username = session.get('username', 'User')
    session.clear()
    flash(f'Goodbye, {username}!', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile')
def profile():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

    user = user_manager.get_user_by_id(session['user_id'])
    if not user:
        session.clear()
        flash('User not found. Please log in again.', 'error')
        return redirect(url_for('auth.login'))

    return render_template('auth/profile.html', user=user)


@auth_bp.route('/check_username', methods=['POST'])
def check_username():
    """AJAX检查用户名是否可用"""
    username = request.json.get('username', '').strip()
    if len(username) < 3:
        return jsonify({'available': False, 'message': 'Username too short'})

    user = user_manager.get_user_by_username(username)
    if user:
        return jsonify({'available': False, 'message': 'Username already taken'})

    return jsonify({'available': True, 'message': 'Username available'})