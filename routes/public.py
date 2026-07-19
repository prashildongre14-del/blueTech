from flask import Blueprint, render_template, request, flash, redirect, url_for
from models import db, SolarBrand, Product, Gallery, ContactMessage, WebsiteSetting

public_bp = Blueprint('public', __name__)

@public_bp.route('/')
def home():
    brands = SolarBrand.query.all()
    gallery_items = Gallery.query.order_by(Gallery.created_at.desc()).limit(9).all()
    settings = WebsiteSetting.query.first()
    return render_template('public/home.html', brands=brands, gallery_items=gallery_items, settings=settings)

@public_bp.route('/products')
def products():
    brand_id = request.args.get('brand_id', type=int)
    brands = SolarBrand.query.all()
    if brand_id:
        products = Product.query.filter_by(brand_id=brand_id).all()
    else:
        products = Product.query.all()
    return render_template('public/products.html', products=products, brands=brands, selected_brand=brand_id)

@public_bp.route('/gallery')
def gallery():
    category = request.args.get('category', '')
    if category:
        items = Gallery.query.filter_by(category=category).order_by(Gallery.created_at.desc()).all()
    else:
        items = Gallery.query.order_by(Gallery.created_at.desc()).all()
    categories = db.session.query(Gallery.category).distinct().all()
    categories = [c[0] for c in categories]
    return render_template('public/gallery.html', items=items, categories=categories, selected=category)

@public_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        msg = ContactMessage(
            name=request.form.get('name', '').strip(),
            email=request.form.get('email', '').strip(),
            subject=request.form.get('subject', '').strip(),
            message=request.form.get('message', '').strip()
        )
        db.session.add(msg)
        db.session.commit()
        flash('Your message has been sent! We will get back to you soon.', 'success')
        return redirect(url_for('public.contact'))
    return render_template('public/contact.html')

@public_bp.route('/about')
def about():
    return render_template('public/about.html')

# Error handlers
from flask import Blueprint
@public_bp.app_errorhandler(403)
def forbidden(e):
    return render_template('errors/403.html'), 403

@public_bp.app_errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404
