from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from models import db, User, Customer, AdminUser
import os

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('public.home'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash('Welcome back!', 'success')
            next_page = request.args.get('next')
            if user.role == 'admin':
                return redirect(next_page or url_for('admin.dashboard'))
            else:
                return redirect(next_page or url_for('customer.dashboard'))
        flash('Invalid email or password.', 'danger')
    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('public.home'))
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')
        name = request.form.get('name', '').strip()
        mobile = request.form.get('mobile_number', '').strip()
        address = request.form.get('address', '').strip()
        city = request.form.get('city', '').strip()
        state = request.form.get('state', '').strip()
        roof_type = request.form.get('roof_type', '').strip()
        solar_capacity = request.form.get('solar_capacity_required', '0').strip()

        if password != confirm:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return render_template('auth/register.html')

        user = User(email=email, role='customer')
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        # Handle electricity bill upload
        bill_path = None
        bill_file = request.files.get('electricity_bill')
        if bill_file and bill_file.filename:
            from werkzeug.utils import secure_filename
            from flask import current_app
            filename = secure_filename(bill_file.filename)
            upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], 'bills')
            os.makedirs(upload_dir, exist_ok=True)
            bill_path = os.path.join('uploads', 'bills', filename)
            bill_file.save(os.path.join(current_app.static_folder, bill_path))

        customer = Customer(
            user_id=user.id,
            name=name,
            mobile_number=mobile,
            address=address,
            city=city,
            state=state,
            roof_type=roof_type,
            solar_capacity_required=float(solar_capacity) if solar_capacity else 0.0,
            electricity_bill_path=bill_path
        )
        db.session.add(customer)
        try:
            db.session.commit()
            flash('Account created! Please log in.', 'success')
            return redirect(url_for('auth.login'))
        except Exception:
            db.session.rollback()
            flash('An error occurred while creating your account. Please try again.', 'danger')
    return render_template('auth/register.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('public.home'))
