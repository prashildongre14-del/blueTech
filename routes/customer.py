from flask import Blueprint, render_template, redirect, url_for, request, flash, abort
from flask_login import login_required, current_user
from models import db, Customer, Order, SolarBrand, ProjectReport
from functools import wraps

customer_bp = Blueprint('customer', __name__)

def customer_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'customer':
            abort(403)
        return f(*args, **kwargs)
    return login_required(decorated)

@customer_bp.route('/dashboard')
@customer_required
def dashboard():
    customer = current_user.customer_profile
    if not customer:
        flash('Customer profile not found.', 'danger')
        return redirect(url_for('auth.logout'))
    orders = Order.query.filter_by(customer_id=customer.id).order_by(Order.created_at.desc()).all()
    return render_template('customer/dashboard.html', customer=customer, orders=orders)

@customer_bp.route('/orders/new', methods=['GET', 'POST'])
@customer_required
def new_order():
    customer = current_user.customer_profile
    brands = SolarBrand.query.all()
    if request.method == 'POST':
        order = Order(
            customer_id=customer.id,
            brand_id=request.form.get('brand_id') or None,
            roof_type=request.form.get('roof_type', customer.roof_type),
            capacity_required=float(request.form.get('capacity_required', customer.solar_capacity_required)),
            status='Pending',
            quote_amount=0.0
        )
        db.session.add(order)
        db.session.commit()
        flash('Order placed successfully! Our team will contact you shortly.', 'success')
        return redirect(url_for('customer.dashboard'))
    return render_template('customer/new_order.html', customer=customer, brands=brands)

@customer_bp.route('/orders/<int:oid>')
@customer_required
def order_detail(oid):
    customer = current_user.customer_profile
    order = Order.query.filter_by(id=oid, customer_id=customer.id).first_or_404()
    return render_template('customer/order_detail.html', order=order)

@customer_bp.route('/profile', methods=['GET', 'POST'])
@customer_required
def profile():
    customer = current_user.customer_profile
    if request.method == 'POST':
        customer.name = request.form.get('name', customer.name)
        customer.mobile_number = request.form.get('mobile_number', customer.mobile_number)
        customer.address = request.form.get('address', customer.address)
        customer.city = request.form.get('city', customer.city)
        customer.state = request.form.get('state', customer.state)
        db.session.commit()
        flash('Profile updated.', 'success')
        return redirect(url_for('customer.profile'))
    return render_template('customer/profile.html', customer=customer)
