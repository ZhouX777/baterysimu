from functools import wraps
from flask import session, redirect, url_for

def require_login(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if 'user_id' not in session or not session['user_id']:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return wrapper
