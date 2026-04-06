from flask import Flask, request, jsonify, session, send_from_directory
from functools import wraps
import uuid
import mysql.connector

app = Flask(__name__)
app.secret_key = "eventhub_secure_key"

# =========================================================
# FRONTEND FOLDER
# =========================================================

FRONTEND_FOLDER = r"c:\Users\SAK\Desktop\Final Project1\Event Hub Frontend"


@app.route('/')
def home():
    return send_from_directory(FRONTEND_FOLDER, 'Home Page.html')


@app.route('/admin')
def admin():
    return send_from_directory(FRONTEND_FOLDER, 'Admin Login.html')


@app.route('/user')
def user():
    return send_from_directory(FRONTEND_FOLDER, 'Login Page .html')


@app.route('/admin-home')
def admin_home():
    return send_from_directory(FRONTEND_FOLDER, 'Admin Home.html')


@app.route('/admin-page')
def admin_page():
    return send_from_directory(FRONTEND_FOLDER, 'Admin Page.html')


@app.route('/user-page')
def user_page():
    return send_from_directory(FRONTEND_FOLDER, 'User Page.html')


@app.route('/app.js')
def serve_js():
    return send_from_directory(FRONTEND_FOLDER, 'app.js')


@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory(FRONTEND_FOLDER, filename)


# =========================================================
# DATABASE CONNECTION
# =========================================================

def get_db_connection():

    return mysql.connector.connect(
        host="localhost",
        user="syed_zaibuddin",
        password="zaibuddin@2210",
        database="eventhub_connect"
    )


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

def init_database():

    db = mysql.connector.connect(
        host="localhost",
        user="syed_zaibuddin",
        password="zaibuddin@2210"
    )

    cursor = db.cursor()

    cursor.execute("CREATE DATABASE IF NOT EXISTS eventhub_connect")
    cursor.execute("USE eventhub_connect")

    # USERS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id VARCHAR(100) PRIMARY KEY,
        username VARCHAR(100) UNIQUE,
        email VARCHAR(100) UNIQUE,
        password VARCHAR(100),
        role ENUM('admin','user'),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    # EVENTS TABLE
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS events(
        id VARCHAR(100) PRIMARY KEY,
        title VARCHAR(200),
        description TEXT,
        category VARCHAR(100),
        date_time DATETIME,
        location VARCHAR(255),
        max_attendees INT,
        price DECIMAL(10,2),
        status ENUM('upcoming','ongoing','completed','cancelled'),
        created_by VARCHAR(100),
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)

    db.commit()

    cursor.close()
    db.close()


# =========================================================
# UTILITY FUNCTIONS
# =========================================================

def generate_id():
    return str(uuid.uuid4())


def require_login(role=None):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            if "user_id" not in session:
                return jsonify({"error": "login required"}), 401

            if role and session["role"] != role:
                return jsonify({"error": "unauthorized"}), 403

            return func(*args, **kwargs)

        return wrapper

    return decorator


# =========================================================
# ADMIN LOGIN
# =========================================================

@app.route("/api/admin/login", methods=["POST"])
def admin_login():

    data = request.json

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM users WHERE username=%s AND role='admin'",
        (data["username"],)
    )

    admin = cursor.fetchone()

    cursor.close()
    db.close()

    if not admin or admin["password"] != data["password"]:
        return jsonify({"status": "error"}), 401

    session["user_id"] = admin["id"]
    session["role"] = "admin"

    return jsonify({"status": "success"})


# =========================================================
# USER LOGIN
# =========================================================

@app.route("/api/user/login", methods=["POST"])
def user_login():

    data = request.json

    db = get_db_connection()
    cursor = db.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM users WHERE username=%s AND role='user'",
        (data["username"],)
    )

    user = cursor.fetchone()

    cursor.close()
    db.close()

    if not user or user["password"] != data["password"]:
        return jsonify({"status": "error"}), 401

    session["user_id"] = user["id"]
    session["role"] = "user"

    return jsonify({"status": "success"})


# =========================================================
# REGISTER USER
# =========================================================

@app.route("/api/user/register", methods=["POST"])
def register():

    data = request.json

    user_id = generate_id()

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute("""
    INSERT INTO users(id,username,email,password,role)
    VALUES(%s,%s,%s,%s,'user')
    """, (user_id, data["username"], data["email"], data["password"]))

    db.commit()

    cursor.close()
    db.close()

    return jsonify({"status": "registered"})


# =========================================================
# GET ALL EVENTS
# =========================================================

@app.route("/api/events")
def get_events():
    
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM events ORDER BY created_at DESC")
    events = cursor.fetchall()
    
    cursor.close()
    db.close()
    
    return jsonify({"status": "success", "events": events})


# =========================================================
# GET SINGLE EVENT
# =========================================================

@app.route("/api/events/<event_id>")
def get_event(event_id):
    
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM events WHERE id=%s", (event_id,))
    event = cursor.fetchone()
    
    cursor.close()
    db.close()
    
    if not event:
        return jsonify({"status": "error", "message": "event not found"}), 404
    
    return jsonify({"status": "success", "event": event})


# =========================================================
# CREATE EVENT
# =========================================================

@app.route("/api/events", methods=["POST"])
@require_login("admin")
def create_event():

    data = request.json

    event_id = generate_id()

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute("""
    INSERT INTO events
    (id,title,description,category,date_time,location,max_attendees,price,created_by,status)
    VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,'upcoming')
    """, (
        event_id,
        data["title"],
        data["description"],
        data["category"],
        data["date_time"],
        data["location"],
        data["max_attendees"],
        data["price"],
        session["user_id"]
    ))

    db.commit()

    cursor.close()
    db.close()

    return jsonify({"status": "success", "message": "event created"})


# =========================================================
# LOGOUT
# =========================================================

@app.route("/api/logout", methods=["POST"])
def logout():

    session.clear()

    return jsonify({"status": "success", "message": "logout success"})


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__": 
    print("Starting EventHub Server...") 
    app.run(host="0.0.0.0", port=5000, debug=True)