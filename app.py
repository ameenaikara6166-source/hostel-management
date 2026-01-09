from flask import Flask, render_template, request, redirect, session
import sqlite3, datetime

app = Flask(__name__)
app.secret_key = 'hostel123'

def get_db():
    return sqlite3.connect("hostel.db")

def init_db():
    db = get_db()
    c = db.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT,
        role TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS rooms(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        room_no TEXT,
        block TEXT,
        status TEXT,
        time TEXT
    )
    """)
    db.commit()
    db.close()

init_db()

@app.route('/')
def home():
    return render_template('login.html')

@app.route('/signup')
def signup():
    return render_template('signup.html')

@app.route('/signup_action', methods=['POST'])
def signup_action():
    db = get_db()
    c = db.cursor()
    c.execute("INSERT INTO users VALUES(NULL,?,?,?)",
              (request.form['username'], request.form['password'], 'student'))
    db.commit()
    db.close()
    return redirect('/')

@app.route('/login', methods=['POST'])
def login():
    db = get_db()
    c = db.cursor()
    c.execute("SELECT * FROM users WHERE username=? AND password=?",
              (request.form['username'], request.form['password']))
    user = c.fetchone()
    db.close()
    if user:
        session['user'] = user[1]
        session['role'] = user[3]
        return redirect('/dashboard')
    return "Invalid Login"

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/')
    db = get_db()
    c = db.cursor()
    if session['role'] == 'admin':
        c.execute("SELECT * FROM rooms")
    else:
        c.execute("SELECT * FROM rooms WHERE username=?", (session['user'],))
    data = c.fetchall()
    db.close()
    return render_template('dashboard.html', user=session['user'], role=session['role'], rooms=data)

@app.route('/add_room', methods=['POST'])
def add_room():
    if 'user' not in session: return redirect('/')
    t = datetime.datetime.now().strftime("%d-%m-%Y %H:%M")
    db = get_db()
    c = db.cursor()
    c.execute("INSERT INTO rooms VALUES(NULL,?,?,?,?,?)",
              (session['user'], request.form['room_no'], request.form['block'], 'Pending', t))
    db.commit()
    db.close()
    return redirect('/dashboard')

@app.route('/approve/<int:id>')
def approve(id):
    db = get_db()
    c = db.cursor()
    c.execute("UPDATE rooms SET status='Approved' WHERE id=?", (id,))
    db.commit()
    db.close()
    return redirect('/dashboard')

@app.route('/reject/<int:id>')
def reject(id):
    db = get_db()
    c = db.cursor()
    c.execute("UPDATE rooms SET status='Rejected' WHERE id=?", (id,))
    db.commit()
    db.close()
    return redirect('/dashboard')

@app.route('/edit_page/<int:id>')
def edit_page(id):
    db = get_db()
    c = db.cursor()
    c.execute("SELECT * FROM rooms WHERE id=?", (id,))
    data = c.fetchone()
    db.close()
    return render_template('edit.html', r=data)

@app.route('/edit/<int:id>', methods=['POST'])
def edit(id):
    newname = request.form['newname']
    db = get_db()
    c = db.cursor()
    c.execute("UPDATE rooms SET username=? WHERE id=?", (newname,id))
    db.commit()
    db.close()
    return redirect('/dashboard')

@app.route('/delete/<int:id>')
def delete(id):
    db = get_db()
    c = db.cursor()
    c.execute("DELETE FROM rooms WHERE id=?", (id,))
    db.commit()
    db.close()
    return redirect('/dashboard')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

if __name__ == '__main__':
    app.run(debug=True)