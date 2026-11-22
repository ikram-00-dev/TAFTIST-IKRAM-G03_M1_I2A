import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "fallback_secret_key")
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv("DATABASE_URL")
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

UPLOAD_FOLDER = os.path.join('static', 'uploads')
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

db = SQLAlchemy(app)


# --- DATABASE MODELS ---
class Faculty(db.Model):
    __tablename__ = 'faculty'
    faculty_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    logo_url = db.Column(db.String(255))  # NEW: Faculty Logo
    departments = db.relationship('Department', backref='faculty', cascade="all, delete-orphan")


class Department(db.Model):
    __tablename__ = 'department'
    department_id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    faculty_id = db.Column(db.Integer, db.ForeignKey('faculty.faculty_id'))


class Announcement(db.Model):
    __tablename__ = 'announcement'
    announcement_id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    image_url = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class AdminUser(db.Model):
    __tablename__ = 'admin_user'
    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)


# --- PUBLIC ROUTES ---
@app.route('/')
def home():
    faculties = Faculty.query.all()
    recent_announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(3).all()
    return render_template('index.html', faculties=faculties, recent_announcements=recent_announcements)


@app.route('/faculties')
def faculties_page():
    faculties = Faculty.query.all()
    return render_template('faculties.html', faculties=faculties)


@app.route('/faculty/<int:faculty_id>')
def faculty_detail(faculty_id):
    faculty = Faculty.query.get_or_404(faculty_id)
    return render_template('faculty_detail.html', faculty=faculty)


@app.route('/announcements')
def announcements_page():
    announcements = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return render_template('announcements.html', announcements=announcements)


# --- AUTH ROUTES ---
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        admin = AdminUser.query.filter_by(username=username).first()
        if admin and check_password_hash(admin.password_hash, password):
            session['admin_logged_in'] = True
            flash('Logged in successfully.', 'success')
            return redirect(url_for('admin_dashboard'))
        flash('Invalid username or password.', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))


# --- ADMIN DASHBOARD & CRUD ---
@app.route('/admin')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))
    announcements = Announcement.query.order_by(Announcement.created_at.desc()).all()
    faculties = Faculty.query.all()
    departments = Department.query.all()
    return render_template('admin.html', announcements=announcements, faculties=faculties, departments=departments)


@app.route('/admin/add_announcement', methods=['POST'])
def add_announcement():
    if not session.get('admin_logged_in'): return redirect(url_for('login'))
    title = request.form.get('title')
    content = request.form.get('content')
    file = request.files.get('image')
    image_url = None
    if file and file.filename != '':
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        image_url = filename
    if title and content:
        db.session.add(Announcement(title=title, content=content, image_url=image_url))
        db.session.commit()
        flash('Announcement added!', 'success')
    return redirect(url_for('admin_dashboard'))


# --- NEW: EDIT ANNOUNCEMENT ROUTES ---
@app.route('/admin/edit_announcement/<int:id>', methods=['GET', 'POST'])
def edit_announcement(id):
    if not session.get('admin_logged_in'): return redirect(url_for('login'))
    ann = Announcement.query.get_or_404(id)

    if request.method == 'POST':
        ann.title = request.form.get('title')
        ann.content = request.form.get('content')
        file = request.files.get('image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            ann.image_url = filename
        db.session.commit()
        flash('Announcement updated!', 'success')
        return redirect(url_for('admin_dashboard'))

    return render_template('edit.html', announcement=ann)


@app.route('/admin/delete_announcement/<int:id>', methods=['POST'])
def delete_announcement(id):
    if not session.get('admin_logged_in'): return redirect(url_for('login'))
    ann = Announcement.query.get_or_404(id)
    db.session.delete(ann)
    db.session.commit()
    flash('Announcement deleted!', 'info')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/add_faculty', methods=['POST'])
def add_faculty():
    if not session.get('admin_logged_in'): return redirect(url_for('login'))
    name = request.form.get('name')
    desc = request.form.get('description')
    file = request.files.get('logo')

    logo_url = None
    if file and file.filename != '':
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        logo_url = filename

    if name:
        db.session.add(Faculty(name=name, description=desc, logo_url=logo_url))
        db.session.commit()
        flash('Faculty added!', 'success')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/add_department', methods=['POST'])
def add_department():
    if not session.get('admin_logged_in'): return redirect(url_for('login'))
    name = request.form.get('name')
    desc = request.form.get('description')
    faculty_id = request.form.get('faculty_id')
    if name and faculty_id:
        db.session.add(Department(name=name, description=desc, faculty_id=faculty_id))
        db.session.commit()
        flash('Department added!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_faculty/<int:id>', methods=['POST'])
def delete_faculty(id):
    if not session.get('admin_logged_in'): return redirect(url_for('login'))
    fac = Faculty.query.get_or_404(id)
    db.session.delete(fac) # This also deletes its departments due to cascade
    db.session.commit()
    flash('Faculty and its departments deleted!', 'info')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete_department/<int:id>', methods=['POST'])
def delete_department(id):
    if not session.get('admin_logged_in'): return redirect(url_for('login'))
    dept = Department.query.get_or_404(id)
    db.session.delete(dept)
    db.session.commit()
    flash('Department deleted!', 'info')
    return redirect(url_for('admin_dashboard'))

# Initialize DB and Default Admin
with app.app_context():
    db.create_all()
    if not AdminUser.query.filter_by(username='admin').first():
        db.session.add(AdminUser(username='admin', password_hash=generate_password_hash('admin123')))
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')