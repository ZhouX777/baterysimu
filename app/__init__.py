from flask import Flask
from .config import Config


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # 使用内置session，暂时不用flask_session
    # Session(app)

    # 注册蓝图
    from .views.auth import auth_bp
    from .views.design import design_bp
    from .views.materials import materials_bp
    from .views.conditions import conditions_bp
    from .views.results import results_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(design_bp)
    app.register_blueprint(materials_bp)
    app.register_blueprint(conditions_bp)
    app.register_blueprint(results_bp)

    # 添加首页路由
    @app.route('/')
    def index():
        from flask import redirect, url_for
        return redirect(url_for('auth.login'))

    return app
