import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

from app import create_app, db  # Import the app factory and db
from scripts.recommendation_system import generate_product_recommendations
from app.models.product import Product
from app.models.user import User  # Import the User model

# Initialize the Flask app
app = create_app()

# Configurations
app.secret_key = 'your_secret_key'  # Replace with a strong key in production

# Function to check allowed file extensions (no longer needed)
def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}

@app.route('/')
def home():
    products = Product.query.all()  # Fetch all products from the database
    recommended_products = []
    if 'user_id' in session:  # Generate recommendations only if the user is logged in
        recommended_products = generate_product_recommendations(user_id=session['user_id'])
    return render_template('home.html', products=products, recommendations=recommended_products)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/recent_activity')
def recent_activity():
    return render_template('recent_activity.html')

@app.route('/announcement')
def announcement():
    return render_template('announcement.html')

@app.route('/add_product', methods=['GET', 'POST'])
def add_product():
    if request.method == 'POST':
        # Get form data
        name = request.form.get('name')
        category = request.form.get('category')
        price = request.form.get('price')
        description = request.form.get('description')

        # Validate data
        if not (name and category and price and description):
            flash('All fields are required!', 'danger')
            return redirect(url_for('add_product'))

        # Save the product in the database without image
        try:
            new_product = Product(
                name=name,
                category=category,
                price=float(price),
                description=description,
            )
            db.session.add(new_product)
            db.session.commit()
            flash('Product added successfully!', 'success')
            return redirect(url_for('manage_product'))
        except Exception as e:
            db.session.rollback()
            flash(f"Error adding product: {e}", 'danger')

    return render_template('add_product.html', product={})

@app.route('/manage_product')
def manage_product():
    products = Product.query.all()
    return render_template('manage.html', products=products)

# Edit Product Route (without image handling)
@app.route('/edit_product/<int:product_id>', methods=['GET', 'POST'])
def edit_product(product_id):
    product = Product.query.get_or_404(product_id)
    if request.method == 'POST':
        # Update product details
        product.name = request.form.get('name')
        product.category = request.form.get('category')
        product.price = request.form.get('price')
        product.description = request.form.get('description')

        try:
            db.session.commit()
            flash('Product updated successfully!', 'success')
            return redirect(url_for('manage_product'))
        except Exception as e:
            db.session.rollback()
            flash(f"Error updating product: {e}", 'danger')

    return render_template('edit_product.html', product=product)


# Delete Product Route
@app.route('/delete_product/<int:product_id>', methods=['POST'])
def delete_product(product_id):
    product = Product.query.get_or_404(product_id)
    try:
        db.session.delete(product)
        db.session.commit()
        flash('Product deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting product: {e}", 'danger')

    return redirect(url_for('manage_product'))


@app.route('/products', methods=['GET'])
def list_products():
    """
    Route to list all products.
    """
    products = Product.query.all()
    return render_template('product_list.html', products=products)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        user_data = {
            "email": request.form.get('email'),
            "password": request.form.get('password'),
            "name": request.form.get('name'),
            "age": request.form.get('age'),
            "gender": request.form.get('gender'),
            "number": request.form.get('number'),
            "user_type": request.form.get('user_type')
        }
        try:
            User.register_user(user_data)
            flash('Registration successful!', "success")
            return redirect(url_for('login'))
        except ValueError as e:
            flash(str(e), "danger")
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.get_user_by_email(email)
        if user and check_password_hash(user['password_hash'], password):
            session['user_id'] = user['id']
            session['user_type'] = user['user_type']
            flash("Login successful!", "success")
            return redirect(url_for('dashboard'))
        flash('Invalid email or password', "danger")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Logged out successfully.', "success")
    return redirect(url_for('login'))

@app.route('/dashboard', methods=['GET'])
def dashboard():
    user_id = session.get('user_id')  # Get user ID from session
    if not user_id:
        return redirect(url_for('login'))  # Redirect to login if not logged in

    user = User.get_user_by_id(user_id)  # Fetch user by ID
    if not user:
        return "User not found", 404

    return render_template('dashboard.html', user=user)

@app.route('/admin-dashboard')
def admin_dashboard():
    return render_template('admin_dashboard.html')

@app.route('/recommended_product')
def recommended_product():
    try:
        user_id = session.get('user_id')
        if not user_id:
            flash("You need to log in to see recommendations.", "danger")
            return redirect(url_for('login'))

        recommended_products = generate_product_recommendations(user_id)
        if not recommended_products:
            flash("No recommendations available.", "info")

        return render_template('recommended_product.html', recommendations=recommended_products)
    except Exception as e:
        flash(f"Error loading recommendations: {e}", "danger")
        return redirect(url_for('dashboard'))

# Database initialization
with app.app_context():
    try:
        db.create_all()  # Ensure all models are reflected in the database
        print("Database tables created successfully.")
    except Exception as e:
        print(f"Error creating database tables: {e}")

if __name__ == "__main__":
    app.run(debug=True)
