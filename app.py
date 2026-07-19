import os
from flask import Flask
from flask_login import LoginManager
from config import Config
from models import db, User

login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'warning'

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(User, int(user_id))

    # Register blueprints
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.customer import customer_bp
    from routes.public import public_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(customer_bp, url_prefix='/customer')

    # Create all tables
    with app.app_context():
        db.create_all()
        _seed_defaults()

    return app

def _seed_defaults():
    """Seed default admin and website settings on first run."""
    from models import User, AdminUser, WebsiteSetting
    from werkzeug.security import generate_password_hash

    # Default website settings
    if not WebsiteSetting.query.first():
        settings = WebsiteSetting()
        db.session.add(settings)
        db.session.commit()

    # Default admin account
    if not User.query.filter_by(role='admin').first():
        admin_user = User(email='admin@bluetech.com', role='admin')
        admin_user.set_password('Admin@1234')
        db.session.add(admin_user)
        db.session.flush()
        admin_profile = AdminUser(user_id=admin_user.id, full_name='Super Admin')
        db.session.add(admin_profile)
        db.session.commit()

# Gunicorn / Render entry point: gunicorn "app:create_app()"
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
