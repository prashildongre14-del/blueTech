from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='customer')  # 'admin' or 'customer'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    admin_profile = db.relationship('AdminUser', backref='user', uselist=False, cascade="all, delete-orphan")
    customer_profile = db.relationship('Customer', backref='user', uselist=False, cascade="all, delete-orphan")

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class AdminUser(db.Model):
    __tablename__ = 'admin_users'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    full_name = db.Column(db.String(100), nullable=False)

class Customer(db.Model):
    __tablename__ = 'customers'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    mobile_number = db.Column(db.String(20), nullable=False)
    address = db.Column(db.Text, nullable=False)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=False)
    electricity_bill_path = db.Column(db.String(255), nullable=True)
    roof_type = db.Column(db.String(50), nullable=False)
    solar_capacity_required = db.Column(db.Numeric(10, 2), nullable=False)
    
    # Relationships
    orders = db.relationship('Order', backref='customer', lazy=True, cascade="all, delete-orphan")

class SolarBrand(db.Model):
    __tablename__ = 'solar_brands'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False)
    logo_path = db.Column(db.String(255), nullable=True)
    description = db.Column(db.Text, nullable=True)
    warranty = db.Column(db.String(50), nullable=True)
    efficiency = db.Column(db.String(50), nullable=True)
    pricing_range = db.Column(db.String(100), nullable=True)
    
    # Relationships
    products = db.relationship('Product', backref='brand', lazy=True, cascade="all, delete-orphan")
    orders = db.relationship('Order', backref='brand', lazy=True)

class Product(db.Model):
    __tablename__ = 'products'
    
    id = db.Column(db.Integer, primary_key=True)
    brand_id = db.Column(db.Integer, db.ForeignKey('solar_brands.id', ondelete='CASCADE'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(50), nullable=False)  # 'Panel', 'Inverter', 'Accessory', etc.
    capacity = db.Column(db.String(50), nullable=True)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    description = db.Column(db.Text, nullable=True)

class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id', ondelete='CASCADE'), nullable=False)
    brand_id = db.Column(db.Integer, db.ForeignKey('solar_brands.id', ondelete='SET NULL'), nullable=True)
    roof_type = db.Column(db.String(50), nullable=False)
    capacity_required = db.Column(db.Numeric(10, 2), nullable=False)
    status = db.Column(db.String(50), nullable=False, default='Pending') 
    # 'Pending', 'Approved', 'Survey Scheduled', 'Installation Started', 'Testing', 'Completed'
    quote_amount = db.Column(db.Numeric(10, 2), nullable=False, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    project_reports = db.relationship('ProjectReport', backref='order', lazy=True, cascade="all, delete-orphan")

class ProjectReport(db.Model):
    __tablename__ = 'project_reports'
    
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id', ondelete='CASCADE'), nullable=False)
    progress_percentage = db.Column(db.Integer, nullable=False, default=0)
    update_text = db.Column(db.Text, nullable=False)
    photo_path = db.Column(db.String(255), nullable=True)
    pdf_path = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Gallery(db.Model):
    __tablename__ = 'gallery'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    media_path = db.Column(db.String(255), nullable=False)
    media_type = db.Column(db.String(20), nullable=False, default='image')  # 'image' or 'video'
    category = db.Column(db.String(50), nullable=False)  # 'Residential', 'Commercial', etc.
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ContactMessage(db.Model):
    __tablename__ = 'contact_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='new')  # 'new', 'read', 'replied'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class WebsiteSetting(db.Model):
    __tablename__ = 'website_settings'
    
    id = db.Column(db.Integer, primary_key=True)
    theme_name = db.Column(db.String(50), nullable=False, default='Default')
    primary_color = db.Column(db.String(10), nullable=False, default='#0f172a')  # Slate
    secondary_color = db.Column(db.String(10), nullable=False, default='#0284c7')  # Sky Blue
    accent_color = db.Column(db.String(10), nullable=False, default='#f59e0b')  # Amber Gold
    font_family = db.Column(db.String(50), nullable=False, default='Outfit')
    logo_path = db.Column(db.String(255), nullable=True)
    banner_path = db.Column(db.String(255), nullable=True)
    footer_content = db.Column(db.Text, nullable=False, default='© 2026 Technotium Tech. Managed by BlueTech Engineer.')
    dark_mode_enabled = db.Column(db.Boolean, nullable=False, default=False)
    company_phone = db.Column(db.String(20), nullable=False, default='+1-234-567-8900')
    company_email = db.Column(db.String(100), nullable=False, default='info@bluetech.com')
    company_address = db.Column(db.Text, nullable=False, default='101 Solar Way, Energy Valley, Tech City')
