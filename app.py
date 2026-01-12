from flask import Flask, render_template, redirect, url_for, request, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config
from datetime import datetime

app = Flask(__name__)
app.config.from_object(Config)
db = SQLAlchemy(app)

class User(db.Model):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(200))
    email = db.Column(db.String(200))
    role = db.Column(db.String(20), default='student')
    enrollments = db.relationship('Enrollment', back_populates='user', cascade='all, delete-orphan')

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Course(db.Model):
    __tablename__ = 'courses'
    course_id = db.Column(db.Integer, primary_key=True)
    course_code = db.Column(db.String(20), unique=True, nullable=False)
    course_name = db.Column(db.String(200), nullable=False)
    instructor = db.Column(db.String(200))
    capacity = db.Column(db.Integer, default=0)
    credits = db.Column(db.Integer, default=3)
    enrollments = db.relationship('Enrollment', back_populates='course', cascade='all, delete-orphan')

class Enrollment(db.Model):
    __tablename__ = 'enrollments'
    enrollment_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    course_id = db.Column(db.Integer, db.ForeignKey('courses.course_id'))
    enrolled_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', back_populates='enrollments')
    course = db.relationship('Course', back_populates='enrollments')

@app.before_first_request
def create_demo_data():
    db.create_all()
    # create demo users if not exist
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', password_hash=generate_password_hash('adminpass'), full_name='Admin User', email='admin@example.com', role='admin')
        db.session.add(admin)
    if not User.query.filter_by(username='student1').first():
        s1 = User(username='student1', password_hash=generate_password_hash('studentpass'), full_name='Student One', email='s1@example.com', role='student')
        db.session.add(s1)
    # create sample courses if not exist
    if not Course.query.filter_by(course_code='CENG101').first():
        c1 = Course(course_code='CENG101', course_name='Intro to Computer Engineering', instructor='Dr. A', capacity=50, credits=3)
        db.session.add(c1)
    if not Course.query.filter_by(course_code='DB202').first():
        c2 = Course(course_code='DB202', course_name='Database Systems', instructor='Dr. B', capacity=40, credits=4)
        db.session.add(c2)
    db.session.commit()

@app.route('/')
def home():
    return redirect(url_for('student_login'))

@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, role='student').first()
        if user and user.check_password(password):
            session['user_id'] = user.user_id
            session['role'] = user.role
            return redirect(url_for('student_dashboard'))
        flash('Invalid credentials', 'danger')
    return render_template('student_login.html')

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username, role='admin').first()
        if user and user.check_password(password):
            session['user_id'] = user.user_id
            session['role'] = user.role
            return redirect(url_for('admin_dashboard'))
        flash('Invalid admin credentials', 'danger')
    return render_template('admin_login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('student_login'))

@app.route('/student')
def student_dashboard():
    if session.get('role') != 'student':
        return redirect(url_for('student_login'))
    user = User.query.get(session['user_id'])
    enrolled_course_ids = [e.course_id for e in user.enrollments]
    courses = Course.query.all()
    return render_template('student_dashboard.html', user=user, courses=courses, enrolled_course_ids=enrolled_course_ids)

@app.route('/enroll/<int:course_id>', methods=['POST'])
def enroll(course_id):
    if session.get('role') != 'student':
        return redirect(url_for('student_login'))
    user = User.query.get(session['user_id'])
    course = Course.query.get_or_404(course_id)
    exists = Enrollment.query.filter_by(user_id=user.user_id, course_id=course.course_id).first()
    if exists:
        flash('Already enrolled', 'warning')
    else:
        # optional capacity check
        if course.capacity and len(course.enrollments) >= course.capacity:
            flash('Course is full', 'danger')
        else:
            enrollment = Enrollment(user=user, course=course)
            db.session.add(enrollment)
            db.session.commit()
            flash('Enrolled successfully', 'success')
    return redirect(url_for('student_dashboard'))

@app.route('/drop/<int:course_id>', methods=['POST'])
def drop(course_id):
    if session.get('role') != 'student':
        return redirect(url_for('student_login'))
    user = User.query.get(session['user_id'])
    enrollment = Enrollment.query.filter_by(user_id=user.user_id, course_id=course_id).first()
    if enrollment:
        db.session.delete(enrollment)
        db.session.commit()
        flash('Dropped successfully', 'success')
    return redirect(url_for('student_dashboard'))

@app.route('/admin')
def admin_dashboard():
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    courses = Course.query.all()
    users = User.query.all()
    return render_template('admin_dashboard.html', courses=courses, users=users)

@app.route('/admin/course/new', methods=['GET', 'POST'])
def course_new():
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    if request.method == 'POST':
        code = request.form['course_code']
        name = request.form['course_name']
        instr = request.form['instructor']
        capacity = int(request.form.get('capacity', 0))
        credits = int(request.form.get('credits', 3))
        course = Course(course_code=code, course_name=name, instructor=instr, capacity=capacity, credits=credits)
        db.session.add(course)
        db.session.commit()
        flash('Course added', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('course_form.html')

@app.route('/admin/course/edit/<int:course_id>', methods=['GET', 'POST'])
def course_edit(course_id):
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    course = Course.query.get_or_404(course_id)
    if request.method == 'POST':
        course.course_code = request.form['course_code']
        course.course_name = request.form['course_name']
        course.instructor = request.form['instructor']
        course.capacity = int(request.form.get('capacity', 0))
        course.credits = int(request.form.get('credits', 3))
        db.session.commit()
        flash('Course updated', 'success')
        return redirect(url_for('admin_dashboard'))
    return render_template('course_form.html', course=course)

@app.route('/admin/course/delete/<int:course_id>', methods=['POST'])
def course_delete(course_id):
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    course = Course.query.get_or_404(course_id)
    db.session.delete(course)
    db.session.commit()
    flash('Course deleted', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/report')
def admin_report():
    if session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    courses = Course.query.all()
    course_students = []
    for c in courses:
        students = [e.user for e in c.enrollments]
        course_students.append((c, students))
    return render_template('report.html', course_students=course_students)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        fullname = request.form['full_name']
        email = request.form['email']
        if User.query.filter_by(username=username).first():
            flash('Username exists', 'danger')
        else:
            u = User(username=username, password_hash=generate_password_hash(password), full_name=fullname, email=email, role='student')
            db.session.add(u)
            db.session.commit()
            flash('Registered. Please login.', 'success')
            return redirect(url_for('student_login'))
    return render_template('register.html')

if __name__ == '__main__':
    app.run(debug=True)
