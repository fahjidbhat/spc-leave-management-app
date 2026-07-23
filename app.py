from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

DB = "database.db"
UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ---------------- DATABASE ----------------
def init_db():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT,
            name TEXT
        )
    ''')

    c.execute('''
        CREATE TABLE IF NOT EXISTS leaves (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student TEXT,
            type TEXT,
            teacher TEXT,
            from_date TEXT,
            to_date TEXT,
            reason TEXT,
            status TEXT,
            comment TEXT,
            document TEXT,
            submitted TEXT
        )
    ''')

    # users
    c.execute("INSERT OR IGNORE INTO users VALUES (1,'fahjid','230751','student','Fahjid Bhat')")
    c.execute("INSERT OR IGNORE INTO users VALUES (2,'hanan','231013','student','Abdul Hanan')")
    c.execute("INSERT OR IGNORE INTO users VALUES (3,'murtaza','230068','student','Murtaza Ayoub')")
    c.execute("INSERT OR IGNORE INTO users VALUES (4,'amaan','230456','student','Amaan Javaid')")
    c.execute("INSERT OR IGNORE INTO users VALUES (5,'zeeshan','230805','student','Zeeshan Ali')")
    c.execute("INSERT OR IGNORE INTO users VALUES (6,'noman','230806','student','Nomaan Latief')")
    c.execute("INSERT OR IGNORE INTO users VALUES (7,'amreen','230808','student','Amreen Qadir')")
    c.execute("INSERT OR IGNORE INTO users VALUES (8,'abrahim','230809','student','Abrahim Iqbal')")
    c.execute("INSERT OR IGNORE INTO users VALUES (9,'payinda','230810','student','Payinda Andrabi')")
    c.execute("INSERT OR IGNORE INTO users VALUES (10,'azra','230812','student','Azra Rashid')")
    c.execute("INSERT OR IGNORE INTO users VALUES (11,'ehsan','230816','student','Ehsan Kirmani')")
    c.execute("INSERT OR IGNORE INTO users VALUES (12,'tufeeq','230817','student','Tufeeq Mushtaq')")
    c.execute("INSERT OR IGNORE INTO users VALUES (13,'saira','230824','student','Saira Pampori')")
    c.execute("INSERT OR IGNORE INTO users VALUES (14,'manaan','230837','student','Manaan Majeed')")
    c.execute("INSERT OR IGNORE INTO users VALUES (15,'danish','230837','student','Danish')")
    c.execute("INSERT OR IGNORE INTO users VALUES (16,'munazim','230841','student','Munazim Ashraf')")
    c.execute("INSERT OR IGNORE INTO users VALUES (17,'iraj','230842','student','Iraj Fatima')")
    c.execute("INSERT OR IGNORE INTO users VALUES (18,'arif','230846','student','Arif Nisar')")
    c.execute("INSERT OR IGNORE INTO users VALUES (19,'rizwan','230853','student','Rizwan Quyoom')")
    c.execute("INSERT OR IGNORE INTO users VALUES (20,'fazila','231149','student','Fazila Jan')")
    c.execute("INSERT OR IGNORE INTO users VALUES (21,'usman','231196','student','Usman Quyoom')")
    c.execute("INSERT OR IGNORE INTO users VALUES (22,'waseem','waseem123','teacher','Dr. Waseem Zargar')")
    c.execute("INSERT OR IGNORE INTO users VALUES (23,'moin','moin123','teacher','Moin Manzoor')")
    c.execute("INSERT OR IGNORE INTO users VALUES (24,'owais','owais123','teacher','Owais Ali')")
    c.execute("INSERT OR IGNORE INTO users VALUES (25,'mehwish','mehwish123','teacher','Mehwish')")

    conn.commit()
    conn.close()


init_db()


# ---------------- LOGIN ----------------
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("SELECT username, role, name FROM users WHERE username=? AND password=?", (username, password))
    user = c.fetchone()

    conn.close()

    if user:
        return jsonify({
            "success": True,
            "user": {
                "username": user[0],
                "role": user[1],
                "name": user[2]
            }
        })
    else:
        return jsonify({"success": False}), 401


# ---------------- SUBMIT LEAVE ----------------
@app.route('/leave', methods=['POST'])
def submit_leave():
    student = request.form.get('student')
    leave_type = request.form.get('type')
    teacher = request.form.get('teacher')
    from_date = request.form.get('from')
    to_date = request.form.get('to')
    reason = request.form.get('reason')

    file = request.files.get('file')
    filename = None

    if file:
        filename = f"{datetime.now().timestamp()}_{file.filename}"
        file.save(os.path.join(UPLOAD_FOLDER, filename))

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute('''
        INSERT INTO leaves 
        (student, type, teacher, from_date, to_date, reason, status, comment, document, submitted)
        VALUES (?, ?, ?, ?, ?, ?, 'Pending', '', ?, ?)
    ''', (student, leave_type, teacher, from_date, to_date, reason, filename, datetime.now().date()))

    conn.commit()
    conn.close()

    return jsonify({"success": True})


# ---------------- GET LEAVES ----------------
@app.route('/leaves', methods=['GET'])
def get_leaves():
    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("SELECT * FROM leaves")
    rows = c.fetchall()

    conn.close()

    result = []
    for r in rows:
        result.append({
            "id": r[0],
            "student": r[1],
            "type": r[2],
            "teacher": r[3],
            "from": r[4],
            "to": r[5],
            "reason": r[6],
            "status": r[7],
            "comment": r[8],
            "doc": r[9],
            "submitted": r[10]
        })

    return jsonify(result)


# ---------------- UPDATE LEAVE ----------------
@app.route('/leave/<int:id>', methods=['PUT'])
def update_leave(id):
    data = request.json
    status = data.get("status")
    comment = data.get("comment", "")

    conn = sqlite3.connect(DB)
    c = conn.cursor()

    c.execute("UPDATE leaves SET status=?, comment=? WHERE id=?", (status, comment, id))

    conn.commit()
    conn.close()

    return jsonify({"success": True})


# ---------------- UPLOAD FILE ----------------
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)


# ---------------- RUN ----------------
if __name__ == "__main__":
    app.run(debug=True)