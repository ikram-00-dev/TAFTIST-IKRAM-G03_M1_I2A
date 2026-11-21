# ==========================================
# IMPORTS: Bring in the tools we need
# ==========================================
import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from dotenv import load_dotenv
from datetime import datetime

# Load the secret variables from the .env file
load_dotenv()

# ==========================================
# APP CONFIGURATION
# ==========================================
app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "fallback_secret_key")

# Tell Flask how to connect to PostgreSQL
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DATABASE_URL")
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)


# ==========================================
# DATABASE MODELS (Tables)
# ==========================================
# Each class below becomes a table in PostgreSQL

class Department(db.Model):
    __tablename__ = 'department'
    department_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)


class Announcement(db.Model):
    __tablename__ = 'announcement'
    announcement_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class AdminUser(db.Model):
    __tablename__ = 'admin_user'
    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

with app.app_context():
    try:
        db.session.execute(db.text("SELECT 1"))
        print("Database connected successfully!")

    except Exception as e:
        print("Database connection failed:", e)
# ==========================================
# PUBLIC ROUTES (Anyone can see these)
# ==========================================

@app.route('/')
def home():
    # Fetch all departments
    departments = Department.query.all()
    # Fetch the 3 most recent announcements for the Home page
    recent_announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(3).all()
    return render_template('index.html', departments=departments, recent_announcements=recent_announcements)


@app.route('/departments')
def departments_page():
    departments = Department.query.all()
    return render_template('departments.html', departments=departments)


@app.route('/announcements')
def announcements_page():
    # Order by newest first
    announcements = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return render_template('announcements.html', announcements=announcements)


# ==========================================
# AUTHENTICATION ROUTES (Login / Logout)
# ==========================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Look for the admin in the database
        admin = AdminUser.query.filter_by(username=username).first()

        # Check if the password matches the hashed password
        if admin and check_password_hash(admin.password_hash, password):
            session['admin_logged_in'] = True  # Remember the user is logged in
            flash('Logged in successfully.', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)  # Forget the user
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))


# ==========================================
# ADMIN ROUTES (Protected)
# ==========================================


@app.route('/admin')
def admin_dashboard():
    # Security check: If not logged in, kick them to the login page
    if not session.get('admin_logged_in'):
        flash('Please log in to access this page.', 'warning')
        return redirect(url_for('login'))

    announcements = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return render_template('admin.html', announcements=announcements)


# CREATE: Add a new announcement
@app.route('/admin/add', methods=['POST'])
def add_announcement():
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))

    title = request.form.get('title')
    content = request.form.get('content')

    if title and content:
        new_announcement = Announcement(title=title, content=content)
        db.session.add(new_announcement)
        db.session.commit()
        flash('Announcement added successfully!', 'success')
    else:
        flash('Title and content are required.', 'danger')

    return redirect(url_for('admin_dashboard'))


# UPDATE: Edit an existing announcement
@app.route('/admin/edit/<int:id>', methods=['GET', 'POST'])
def edit_announcement(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))

    announcement = Announcement.query.get_or_404(id)

    if request.method == 'POST':
        announcement.title = request.form.get('title')
        announcement.content = request.form.get('content')
        db.session.commit()
        flash('Announcement updated!', 'success')
        return redirect(url_for('admin_dashboard'))

    return render_template('edit.html', announcement=announcement)


# DELETE: Remove an announcement
@app.route('/admin/delete/<int:id>', methods=['POST'])
def delete_announcement(id):
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))

    announcement = Announcement.query.get_or_404(id)
    db.session.delete(announcement)
    db.session.commit()
    flash('Announcement deleted!', 'info')
    return redirect(url_for('admin_dashboard'))



with app.app_context():

    db.create_all()# Creates tables if they don't exist

    # Check if the admin already exists
    existing_admin = AdminUser.query.filter_by(username="admin").first()

    if existing_admin is None:

        password = "admin123"

        hashed_password = generate_password_hash(password)

        new_admin = AdminUser(
            username="admin",
            password_hash=hashed_password
        )

        db.session.add(new_admin)
        db.session.commit()

        print("Admin created successfully!")

    else:
        print("Admin already exists!")



# Run the app
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')