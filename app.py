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
if not os.path.exists(UPLOAD_FOLDER): os.makedirs(UPLOAD_FOLDER)

db = SQLAlchemy(app)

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

FACULTIES = [
    {
        "id": 1,
        "name": "Faculty of Sciences",
        "location": "South Campus - Boumerdes",
        "logo": "logo2.jpg",
        "bg_image": "background_science.jpg",
        "departments": [
            {"name": "Mathematics", "description": "Algebra, analysis, Apllayed math."},
            {"name": "Physics", "description": "Mechanics, electromagnetism, thermodynamics and modern physics."},
            {"name": "Chemistry", "description": "Organic, inorganic and analytical chemistry with lab practice."},
            {"name": "Computer Science", "description": "Programming, algorithms, databases and software engineering."},
            {"name": "Biology", "description": "Cell biology, genetics, ecology and living systems."},
        ],
    },
    {
        "id": 2,
        "name": "Faculty of Technology",
        "location": "West Campus - Boumerdes",
        "logo": "technology_faculty.jpg",
        "bg_image": "backroung_of_tecknology.jpg",
        "departments": [
            {"name": "Industrial Process Engineering",
             "description": "Design and control of industrial production processes."},
            {"name": "Food Technology", "description": "Food processing, preservation, safety and quality control."},
            {"name": "Environmental Engineering",
             "description": "Pollution control, water treatment and sustainable systems."},
            {"name": "Mechanical Engineering", "description": "Machines, energy systems, design and manufacturing."},
        ],
    },
    {
        "id": 3,
        "name": "Faculty of Hydrocarbons and Chemistry",
        "location": "North Campus - Boumerdes",
        "logo": "hydroponic_faculty.png",
        "bg_image": "background_of_hydroponic.png", # Fixed typo here
        "departments": [
            {"name": "Earthquake, Geophysics and Random Phenomena Engineering",
             "description": "Seismology, geophysics and risk assessment of natural hazards."},
            {"name": "Mining and Petroleum Deposits",
             "description": "Exploration, extraction and management of mineral and oil resources."},
            {"name": "Transport and Hydrocarbon Equipment",
             "description": "Pipeline, transport and equipment engineering for hydrocarbons."},
            {"name": "Chemical and Pharmaceutical Process Engineering",
             "description": "Chemical processes applied to pharmaceutical production."},
        ],
    },
]


# --- ROUTES ---
@app.route('/')
def home():
    recent_announcements = Announcement.query.order_by(Announcement.created_at.desc()).limit(3).all()
    return render_template('index.html', faculties=FACULTIES, recent_announcements=recent_announcements)

@app.route('/faculties')
def faculties_page():
    return render_template('faculties.html', faculties=FACULTIES)

@app.route('/faculty/<int:faculty_id>')
def faculty_detail(faculty_id):
    faculty = next((f for f in FACULTIES if f['id'] == faculty_id), None)
    if not faculty:
        return "Faculty not found", 404
    return render_template('faculty_detail.html', faculty=faculty)

@app.route('/announcements')
def announcements_page():
    announcements = Announcement.query.order_by(Announcement.created_at.desc()).all()
    return render_template('announcements.html', announcements=announcements)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        admin = AdminUser.query.filter_by(username=username).first()
        if admin and check_password_hash(admin.password_hash, password):
            session['admin_logged_in'] = True
            flash('Logged in successfully.', 'success')
            return redirect(url_for('admin_page'))
        flash('Invalid username or password.', 'danger')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('home'))

@app.route('/admin')
def admin_page():
    if not session.get('admin_logged_in'): return redirect(url_for('login'))
    announcements = Announcement.query.order_by(Announcement.created_at.desc()).all()
    edit_ann = None
    edit_id = request.args.get('edit_ann')
    if edit_id:
        edit_ann = Announcement.query.get(edit_id)
    return render_template('admin.html', announcements=announcements, edit_ann=edit_ann)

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
    return redirect(url_for('admin_page'))

@app.route('/admin/update_announcement/<int:id>', methods=['POST'])
def update_announcement(id):
    if not session.get('admin_logged_in'): return redirect(url_for('login'))
    ann = Announcement.query.get_or_404(id)
    ann.title = request.form.get('title')
    ann.content = request.form.get('content')
    file = request.files.get('image')
    if file and file.filename != '':
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
        ann.image_url = filename
    db.session.commit()
    flash('Announcement updated!', 'success')
    return redirect(url_for('admin_page'))

@app.route('/admin/delete_announcement/<int:id>', methods=['POST'])
def delete_announcement(id):
    if not session.get('admin_logged_in'): return redirect(url_for('login'))
    ann = Announcement.query.get_or_404(id)
    db.session.delete(ann)
    db.session.commit()
    flash('Announcement deleted!', 'info')
    return redirect(url_for('admin_page'))

with app.app_context():
    db.create_all()
    if not AdminUser.query.filter_by(username='admin').first():
        db.session.add(AdminUser(username='admin', password_hash=generate_password_hash('admin123')))
        db.session.commit()

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')