from flask import Blueprint, render_template, redirect, url_for, request, flash, current_app, abort
from flask_login import login_required, current_user
from functools import wraps
from models import db, User, AdminUser, Customer, SolarBrand, Product, Order, ProjectReport, Gallery, ContactMessage, WebsiteSetting
from werkzeug.utils import secure_filename
import os

admin_bp = Blueprint('admin', __name__)

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return login_required(decorated)

def save_file(file_obj, subfolder):
    if file_obj and file_obj.filename:
        filename = secure_filename(file_obj.filename)
        upload_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], subfolder)
        os.makedirs(upload_dir, exist_ok=True)
        rel_path = os.path.join('uploads', subfolder, filename).replace('\\', '/')
        file_obj.save(os.path.join(current_app.static_folder, rel_path))
        return rel_path
    return None

# ── Dashboard ──────────────────────────────────────────────────────────────────
@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    stats = {
        'customers': Customer.query.count(),
        'orders': Order.query.count(),
        'brands': SolarBrand.query.count(),
        'pending': Order.query.filter_by(status='Pending').count(),
        'completed': Order.query.filter_by(status='Completed').count(),
        'messages': ContactMessage.query.filter_by(status='new').count(),
    }
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(8).all()
    return render_template('admin/dashboard.html', stats=stats, recent_orders=recent_orders)

# ── Customers ─────────────────────────────────────────────────────────────────
@admin_bp.route('/customers')
@admin_required
def customers():
    customers = Customer.query.all()
    return render_template('admin/customers.html', customers=customers)

@admin_bp.route('/customers/<int:cid>')
@admin_required
def customer_detail(cid):
    customer = db.get_or_404(Customer, cid)
    return render_template('admin/customer_detail.html', customer=customer)

# ── Brands ────────────────────────────────────────────────────────────────────
@admin_bp.route('/brands')
@admin_required
def brands():
    brands = SolarBrand.query.all()
    return render_template('admin/brands.html', brands=brands)

@admin_bp.route('/brands/add', methods=['GET', 'POST'])
@admin_required
def add_brand():
    if request.method == 'POST':
        logo_path = save_file(request.files.get('logo'), 'logos')
        brand = SolarBrand(
            name=request.form['name'],
            description=request.form.get('description'),
            warranty=request.form.get('warranty'),
            efficiency=request.form.get('efficiency'),
            pricing_range=request.form.get('pricing_range'),
            logo_path=logo_path
        )
        db.session.add(brand)
        try:
            db.session.commit()
            flash('Brand added successfully.', 'success')
            return redirect(url_for('admin.brands'))
        except Exception:
            db.session.rollback()
            flash('A brand with that name already exists.', 'danger')
    return render_template('admin/brand_form.html', brand=None)

@admin_bp.route('/brands/edit/<int:bid>', methods=['GET', 'POST'])
@admin_required
def edit_brand(bid):
    brand = db.get_or_404(SolarBrand, bid)
    if request.method == 'POST':
        new_logo = save_file(request.files.get('logo'), 'logos')
        brand.name = request.form['name']
        brand.description = request.form.get('description')
        brand.warranty = request.form.get('warranty')
        brand.efficiency = request.form.get('efficiency')
        brand.pricing_range = request.form.get('pricing_range')
        if new_logo:
            brand.logo_path = new_logo
        db.session.commit()
        flash('Brand updated.', 'success')
        return redirect(url_for('admin.brands'))
    return render_template('admin/brand_form.html', brand=brand)

@admin_bp.route('/brands/delete/<int:bid>', methods=['POST'])
@admin_required
def delete_brand(bid):
    brand = db.get_or_404(SolarBrand, bid)
    db.session.delete(brand)
    db.session.commit()
    flash('Brand deleted.', 'info')
    return redirect(url_for('admin.brands'))

# ── Products ──────────────────────────────────────────────────────────────────
@admin_bp.route('/products')
@admin_required
def products():
    products = Product.query.all()
    brands = SolarBrand.query.all()
    return render_template('admin/products.html', products=products, brands=brands)

@admin_bp.route('/products/add', methods=['GET', 'POST'])
@admin_required
def add_product():
    if request.method == 'POST':
        product = Product(
            brand_id=request.form['brand_id'],
            name=request.form['name'],
            type=request.form['type'],
            capacity=request.form.get('capacity'),
            price=float(request.form['price']),
            description=request.form.get('description')
        )
        db.session.add(product)
        db.session.commit()
        flash('Product added.', 'success')
        return redirect(url_for('admin.products'))
    brands = SolarBrand.query.all()
    return render_template('admin/product_form.html', product=None, brands=brands)

@admin_bp.route('/products/edit/<int:pid>', methods=['GET', 'POST'])
@admin_required
def edit_product(pid):
    product = db.get_or_404(Product, pid)
    if request.method == 'POST':
        product.brand_id = request.form['brand_id']
        product.name = request.form['name']
        product.type = request.form['type']
        product.capacity = request.form.get('capacity')
        product.price = float(request.form['price'])
        product.description = request.form.get('description')
        db.session.commit()
        flash('Product updated.', 'success')
        return redirect(url_for('admin.products'))
    brands = SolarBrand.query.all()
    return render_template('admin/product_form.html', product=product, brands=brands)

@admin_bp.route('/products/delete/<int:pid>', methods=['POST'])
@admin_required
def delete_product(pid):
    product = db.get_or_404(Product, pid)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted.', 'info')
    return redirect(url_for('admin.products'))

# ── Orders ────────────────────────────────────────────────────────────────────
@admin_bp.route('/orders')
@admin_required
def orders():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    return render_template('admin/orders.html', orders=orders)

@admin_bp.route('/orders/<int:oid>')
@admin_required
def order_detail(oid):
    order = db.get_or_404(Order, oid)
    brands = SolarBrand.query.all()
    return render_template('admin/order_detail.html', order=order, brands=brands)

@admin_bp.route('/orders/<int:oid>/update', methods=['POST'])
@admin_required
def update_order(oid):
    order = db.get_or_404(Order, oid)
    order.status = request.form.get('status', order.status)
    order.brand_id = request.form.get('brand_id') or order.brand_id
    order.quote_amount = float(request.form.get('quote_amount', order.quote_amount))
    db.session.commit()
    flash('Order updated.', 'success')
    return redirect(url_for('admin.order_detail', oid=oid))

@admin_bp.route('/orders/<int:oid>/report', methods=['POST'])
@admin_required
def add_report(oid):
    order = db.get_or_404(Order, oid)
    photo_path = save_file(request.files.get('photo'), 'reports')
    pdf_path = save_file(request.files.get('pdf'), 'pdfs')
    report = ProjectReport(
        order_id=order.id,
        progress_percentage=int(request.form.get('progress_percentage', 0)),
        update_text=request.form.get('update_text', ''),
        photo_path=photo_path,
        pdf_path=pdf_path
    )
    db.session.add(report)
    db.session.commit()
    flash('Project report added.', 'success')
    return redirect(url_for('admin.order_detail', oid=oid))

# ── Gallery ───────────────────────────────────────────────────────────────────
@admin_bp.route('/gallery')
@admin_required
def gallery():
    items = Gallery.query.order_by(Gallery.created_at.desc()).all()
    return render_template('admin/gallery.html', items=items)

@admin_bp.route('/gallery/add', methods=['POST'])
@admin_required
def add_gallery():
    media_path = save_file(request.files.get('media'), 'gallery')
    if media_path:
        item = Gallery(
            title=request.form.get('title', 'Untitled'),
            media_path=media_path,
            media_type=request.form.get('media_type', 'image'),
            category=request.form.get('category', 'Residential')
        )
        db.session.add(item)
        db.session.commit()
        flash('Gallery item added.', 'success')
    return redirect(url_for('admin.gallery'))

@admin_bp.route('/gallery/delete/<int:gid>', methods=['POST'])
@admin_required
def delete_gallery(gid):
    item = db.get_or_404(Gallery, gid)
    db.session.delete(item)
    db.session.commit()
    flash('Gallery item deleted.', 'info')
    return redirect(url_for('admin.gallery'))

# ── Messages ──────────────────────────────────────────────────────────────────
@admin_bp.route('/messages')
@admin_required
def messages():
    msgs = ContactMessage.query.order_by(ContactMessage.created_at.desc()).all()
    return render_template('admin/messages.html', messages=msgs)

@admin_bp.route('/messages/<int:mid>/read', methods=['POST'])
@admin_required
def mark_read(mid):
    msg = db.get_or_404(ContactMessage, mid)
    msg.status = 'read'
    db.session.commit()
    return redirect(url_for('admin.messages'))

# ── Settings ──────────────────────────────────────────────────────────────────
@admin_bp.route('/settings', methods=['GET', 'POST'])
@admin_required
def settings():
    s = WebsiteSetting.query.first()
    if request.method == 'POST':
        s.primary_color = request.form.get('primary_color', s.primary_color)
        s.secondary_color = request.form.get('secondary_color', s.secondary_color)
        s.accent_color = request.form.get('accent_color', s.accent_color)
        s.font_family = request.form.get('font_family', s.font_family)
        s.footer_content = request.form.get('footer_content', s.footer_content)
        s.company_phone = request.form.get('company_phone', s.company_phone)
        s.company_email = request.form.get('company_email', s.company_email)
        s.company_address = request.form.get('company_address', s.company_address)
        s.dark_mode_enabled = request.form.get('dark_mode_enabled') == 'on'
        logo_path = save_file(request.files.get('logo'), 'brand')
        banner_path = save_file(request.files.get('banner'), 'brand')
        if logo_path:
            s.logo_path = logo_path
        if banner_path:
            s.banner_path = banner_path
        db.session.commit()
        flash('Settings saved.', 'success')
        return redirect(url_for('admin.settings'))
    return render_template('admin/settings.html', settings=s)
