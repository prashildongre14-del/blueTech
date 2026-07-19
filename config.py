import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    # Security Keys
    SECRET_KEY = os.environ.get('SECRET_KEY', 'bluetech-secret-key-2026-very-secure-hash')
    
    # ── Database Configuration ────────────────────────────────────────────────
    # Priority 1: DATABASE_URL env var (Render/Railway PostgreSQL)
    # Priority 2: MySQL env vars (self-hosted MySQL)
    # Priority 3: Local SQLite fallback (development)
    
    _database_url = os.environ.get('DATABASE_URL')
    
    if _database_url:
        # Render provides postgres:// but SQLAlchemy needs postgresql://
        if _database_url.startswith('postgres://'):
            _database_url = _database_url.replace('postgres://', 'postgresql+psycopg2://', 1)
        elif _database_url.startswith('postgresql://') and '+psycopg2' not in _database_url:
            _database_url = _database_url.replace('postgresql://', 'postgresql+psycopg2://', 1)
        SQLALCHEMY_DATABASE_URI = _database_url
    else:
        mysql_user = os.environ.get('MYSQL_USER')
        mysql_password = os.environ.get('MYSQL_PASSWORD')
        mysql_host = os.environ.get('MYSQL_HOST', 'localhost')
        mysql_port = os.environ.get('MYSQL_PORT', '3306')
        mysql_db = os.environ.get('MYSQL_DB', 'bluetech_db')
        
        if mysql_user and mysql_password:
            SQLALCHEMY_DATABASE_URI = f"mysql+pymysql://{mysql_user}:{mysql_password}@{mysql_host}:{mysql_port}/{mysql_db}"
        else:
            SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(basedir, 'bluetech.db')}"
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload Directories
    UPLOAD_FOLDER = os.path.join(basedir, 'static', 'uploads')
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024  # 10 MB max upload limit
    
    # Flask-Mail configuration (configure with actual SMTP credentials)
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'True').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'notifications@technotium.com')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', '')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', ('BlueTech Engineer', 'notifications@technotium.com'))

    # WhatsApp Notifications (Simulated API hook)
    WHATSAPP_API_URL = os.environ.get('WHATSAPP_API_URL', 'https://api.chat-api.com/instance/status')
    WHATSAPP_TOKEN = os.environ.get('WHATSAPP_TOKEN', '')
    COMPANY_WHATSAPP = os.environ.get('COMPANY_WHATSAPP', '+1234567890')
