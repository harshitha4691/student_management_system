import os
from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from flask import flash
from flask import Flask, render_template, request, redirect, session, url_for, flash
import sqlite3
app = Flask(__name__)
app.secret_key = "supersecretkey"
app.secret_key = "adminsecret123"
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "1234"



# Database configuration
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'students.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Student Model
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    roll_number = db.Column(db.String(50), nullable=False, unique=True)
    class_name = db.Column(db.String(50), nullable=False)
    email = db.Column(db.String(100))
    phone = db.Column(db.String(20))

    def __repr__(self):
        return f'<Student {self.name}>'

# Home route
@app.route('/')
def index():
    if not session.get('admin_logged_in'):
     return redirect(url_for('login'))

    page = request.args.get('page', 1, type=int)
    per_page = 5
    offset = (page - 1) * per_page

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("SELECT * FROM students LIMIT ? OFFSET ?", (per_page, offset))
    students = cursor.fetchall()

    conn.close()

    total_pages = (total_students + per_page - 1) // per_page

    return render_template(
        'index.html',
        students=students,
        page=page,
        total_pages=total_pages
    )



@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if not session.get('admin_logged_in'):
     return redirect(url_for('login'))

    if request.method == 'POST':
        name = request.form['name']
        roll = request.form['roll']
        student_class = request.form['student_class']
        email = request.form.get('email')
        phone = request.form.get('phone')

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE roll=?", (roll,))
        if cursor.fetchone():
         flash("Roll number already exists!", "error")
         conn.close()
         return redirect('/add')
        cursor.execute("""
            INSERT INTO students (name, roll,student_class, email, phone)
            VALUES (?, ?, ?, ?, ?)
        """, (name, roll, student_class, email, phone))
        conn.commit()
        conn.close()
        flash("Student added successfully!", "success")
        flash("Roll number already exists!", "error")
        return redirect('/add')
        return redirect('/')

    return render_template('add_student.html')
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        roll TEXT NOT NULL,
        student_class TEXT NOT NULL,
        email TEXT,
        phone TEXT
    )
    """)

    conn.commit()
    conn.close()


@app.route('/delete/<int:id>')
def delete_student(id):
    if not session.get('admin_logged_in'):
     return redirect(url_for('login'))

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("Student deleted successfully!", "success")
    return redirect('/')

@app.route('/edit/<int:id>')
def edit_student(id):
    if not session.get('admin_logged_in'):
     return redirect(url_for('login'))

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students WHERE id = ?", (id,))
    student = cursor.fetchone()
    conn.close()
    return render_template('edit_student.html', student=student)

@app.route('/update/<int:id>', methods=['POST'])
def update_student(id):
    if not session.get('admin_logged_in'):
     return redirect(url_for('login'))

    name = request.form['name']
    roll = request.form['roll']
    student_class = request.form['student_class']
    email = request.form['email']
    phone = request.form['phone']

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE students
        SET name=?, roll=?, student_class=?, email=?, phone=?
        WHERE id=?
    """, (name, roll, student_class, email, phone, id))

    conn.commit()
    conn.close()

    return redirect('/')
@app.route('/search')
def search_student():
    if not session.get('admin_logged_in'):
     return redirect(url_for('login'))

    query = request.args.get('q')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("""
        SELECT * FROM students 
        WHERE name LIKE ? OR roll LIKE ?
    """, (f'%{query}%', f'%{query}%'))

    students = cursor.fetchall()
    conn.close()

    return render_template('index.html', students=students)
@app.route('/login', methods=['GET', 'POST'])
def login():
    if not session.get('admin_logged_in'):
     return redirect(url_for('login'))

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash("Login successful!", "success")
            return redirect(url_for('index'))
        else:
            flash("Invalid credentials!", "danger")

    return render_template('login.html')
@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    flash("Logged out successfully", "success")
    return redirect(url_for('login'))


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        init_db()   # creates database tables
    app.run(debug=True)
    

