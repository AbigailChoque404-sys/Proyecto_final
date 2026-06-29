from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    
    # Configuraciones principales
    app.config['SECRET_KEY'] = 'clave_secreta_centro_estudiantes_2026'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sistema_inscripciones.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Inicializar componentes
    db.init_app(app)
    login_manager.init_app(app)
    
    # Seguridad de sesiones
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor, inicia sesión para acceder a esta página.'
    login_manager.login_message_category = 'warning'

    # Registro de módulos (Blueprints)
    from app.routes.auth import auth_bp
    from app.routes.eventos import eventos_bp
    from app.routes.inscripciones import inscripciones_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(eventos_bp)
    app.register_blueprint(inscripciones_bp)

    # Cargador de usuarios para Flask-Login
    from app.models import Usuario
    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))

    return app