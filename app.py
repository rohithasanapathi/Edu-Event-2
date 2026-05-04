from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"


# ---------- DATABASE ----------
def get_db():
    return sqlite3.connect("database.db")


# ---------- LOGIN ----------
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = cur.fetchone()
        conn.close()

        if user:
            session['username'] = user[1]
            session['role'] = user[3]
            return redirect('/dashboard')
        else:
            return "Invalid Credentials"

    return render_template("login.html")


# ---------- SIGNUP ----------
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db()
        cur = conn.cursor()

        try:
            cur.execute("INSERT INTO users (username,password,role) VALUES (?,?,?)",
                        (username, password, 'student'))
            conn.commit()
        except:
            return "Username already exists!"

        conn.close()
        return redirect('/login')

    return render_template("signup.html")


# ---------- DASHBOARD ----------
@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect('/login')

    return render_template("dashboard.html",
                           user=session['username'],
                           role=session['role'])


# ---------- EVENTS ----------
@app.route('/events')
def events():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM events")
    events = cur.fetchall()
    conn.close()

    return render_template("events.html", events=events)


# ---------- CREATE EVENT ----------
@app.route('/create_event', methods=['GET', 'POST'])
def create_event():
    if request.method == 'POST':
        name = request.form['name']
        date = request.form['date']
        venue = request.form['venue']

        conn = get_db()
        cur = conn.cursor()
        cur.execute("INSERT INTO events (name,date,venue,created_by) VALUES (?,?,?,?)",
                    (name, date, venue, session['username']))
        conn.commit()
        conn.close()

        return redirect('/events')

    return render_template("create_event.html")


# ---------- REGISTER ----------
@app.route('/register/<int:event_id>')
def register(event_id):
    username = session['username']

    conn = get_db()
    cur = conn.cursor()

    # Prevent duplicate registration
    cur.execute("SELECT * FROM registrations WHERE username=? AND event_id=?",
                (username, event_id))

    if cur.fetchone():
        conn.close()
        return "⚠️ Already registered!"

    cur.execute("INSERT INTO registrations (username,event_id) VALUES (?,?)",
                (username, event_id))

    conn.commit()
    conn.close()

    return redirect('/events')


# ---------- MY REGISTRATIONS ----------
@app.route('/my_registrations')
def my_registrations():
    username = session['username']

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT events.name, registrations.status
        FROM registrations
        JOIN events ON registrations.event_id = events.id
        WHERE registrations.username=?
    """, (username,))

    data = cur.fetchall()
    conn.close()

    return render_template("my_registrations.html", data=data)


# ---------- APPROVE REQUESTS ----------
@app.route('/approve_requests')
def approve_requests():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT registrations.id, registrations.username, events.name
        FROM registrations
        JOIN events ON registrations.event_id = events.id
        WHERE registrations.status='pending'
    """)

    data = cur.fetchall()
    conn.close()

    return render_template("approve_requests.html", data=data)


@app.route('/approve/<int:id>')
def approve(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE registrations SET status='approved' WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/approve_requests')


@app.route('/reject/<int:id>')
def reject(id):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE registrations SET status='rejected' WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect('/approve_requests')


# ---------- APPROVED EVENTS ----------
@app.route('/approved_events')
def approved_events():
    username = session['username']

    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT events.name, registrations.status
        FROM registrations
        JOIN events ON registrations.event_id = events.id
        WHERE registrations.username=?
    """, (username,))

    data = cur.fetchall()
    conn.close()

    return render_template("approved_events.html", data=data)


# ---------- ATTENDANCE DASHBOARD ----------
@app.route('/attendance_dashboard')
def attendance_dashboard():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT r.id, r.username, e.name
        FROM registrations r
        JOIN events e ON r.event_id = e.id
        WHERE r.status='approved'
        AND NOT EXISTS (
            SELECT 1 FROM attendance a
            WHERE a.username = r.username
            AND a.event_id = r.event_id
        )
    """)

    data = cur.fetchall()
    conn.close()

    return render_template("mark_attendance.html", data=data)


# ---------- MARK ATTENDANCE ----------
@app.route('/mark/<int:id>/<status>')
def mark(id, status):
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO attendance (username, event_id, status)
        SELECT username, event_id, ?
        FROM registrations
        WHERE id=?
    """, (status, id))

    conn.commit()
    conn.close()

    return redirect('/attendance_dashboard')


# ---------- STUDENT-WISE ATTENDANCE ----------
@app.route('/attendance')
def attendance():
    conn = get_db()
    cur = conn.cursor()

    cur.execute("""
        SELECT a.username, e.name, a.status
        FROM attendance a
        JOIN events e ON a.event_id = e.id
        ORDER BY a.username
    """)

    rows = cur.fetchall()
    conn.close()

    students = {}

    for username, event, status in rows:
        if username not in students:
            students[username] = {
                "events": [],
                "present": 0,
                "absent": 0
            }

        students[username]["events"].append((event, status))

        if status == "present":
            students[username]["present"] += 1
        else:
            students[username]["absent"] += 1

    return render_template("attendance.html", students=students)


# ---------- LOGOUT ----------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


# ---------- RUN ----------
if __name__ == '__main__':
    app.run(debug=True)