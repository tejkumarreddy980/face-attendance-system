import os
import cv2
import time
import json
import sqlite3
import pandas as pd
from datetime import datetime
from flask import Flask, Response, jsonify, request, send_from_directory, render_template
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash
from face_api import FaceRecognizer

app = Flask(__name__, static_folder='../frontend', template_folder='../frontend')
CORS(app)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'attendance.db')
FACES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'faces')
SNAPSHOTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'snapshots')
EXPORTS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'exports')

# Make sure all directories exist
for folder in [FACES_DIR, SNAPSHOTS_DIR, EXPORTS_DIR]:
    if not os.path.exists(folder):
        os.makedirs(folder)

# Initialize deepface recognizer
recognizer = FaceRecognizer()

# Global variables
camera = None

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def generate_frames():
    """Video stream generator with real-time recognition."""
    global camera
    if camera is None:
        camera = cv2.VideoCapture(0)
    
    frame_count = 0
    recent_recognitions = []
    
    while True:
        if camera is None or not camera.isOpened():
            # Error frame generator
            error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(error_frame, "CAMERA UNAVAILABLE", (120, 240), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
            ret, buffer = cv2.imencode('.jpg', error_frame)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            time.sleep(1)
            continue

        success, frame = camera.read()
        if not success:
            # Re-attempt camera start or show error
            camera.release()
            camera = None
            continue
        
        frame_count += 1
        
        # Run recognition every 30 frames (approx 1 sec) or when triggered
        if frame_count % 30 == 0:
            recognitions = recognizer.recognize(frame)
            recent_recognitions = recognitions
            
            # Mark attendance for recognized users
            conn = get_db_connection()
            for rec in recognitions:
                user_id = rec['user_id']
                confidence = rec['confidence']
                
                # Check if already marked today
                today = datetime.now().strftime('%Y-%m-%d')
                existing = conn.execute('SELECT * FROM attendance WHERE user_id = ? AND date = ?', (user_id, today)).fetchone()
                
                if not existing and confidence > 50:
                    user = conn.execute('SELECT full_name, department FROM users WHERE user_id = ?', (user_id,)).fetchone()
                    if user:
                        now = datetime.now()
                        conn.execute('''
                            INSERT INTO attendance (user_id, full_name, department, date, time, confidence, status)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        ''', (user_id, user['full_name'], user['department'], today, now.strftime('%H:%M:%S'), confidence, 'Present'))
                        conn.commit()
                        print(f"Marked attendance for {user['full_name']}")
            
            # Alert for unknown faces if no match and confidence is low
            if not recognitions:
                # Optionally capture unknown face snapshot
                snapshot_name = f"unknown_{int(time.time())}.jpg"
                snapshot_path = os.path.join(SNAPSHOTS_DIR, snapshot_name)
                cv2.imwrite(snapshot_path, frame)
                
                try:
                    # Log to alerts table
                    conn = get_db_connection()
                    conn.execute('INSERT INTO alerts (type, message, snapshot_path) VALUES (?, ?, ?)', 
                                 ('unknown', 'Unknown face detected', snapshot_path))
                    conn.commit()
                    conn.close()
                except:
                    pass

        # Draw UI boxes on frame
        for rec in recent_recognitions:
            box = rec['box']
            cv2.rectangle(frame, (box['x'], box['y']), (box['x']+box['w'], box['y']+box['h']), (255, 111, 92), 2)
            label = f"{rec['user_id']} ({rec['confidence']}%)"
            cv2.putText(frame, label, (box['x'], box['y']-10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 111, 92), 2)
            
        # Add 'Agent Live Monitoring' overlay
        cv2.putText(frame, "AGENT LIVE MONITORING", (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)

        ret, buffer = cv2.imencode('.jpg', frame)
        frame_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')

# API Endpoints
@app.route('/')
def index():
    # If not logged in, should redirect to login.html (handled via JS for now)
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/login')
def login_page():
    return send_from_directory(app.static_folder, 'login.html')

@app.route('/api/login', methods=['POST'])
def api_login():
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    conn = get_db_connection()
    admin = conn.execute('SELECT * FROM admins WHERE username = ?', (username,)).fetchone()
    conn.close()
    
    if admin and check_password_hash(admin['password_hash'], password):
        return jsonify({"success": True, "token": "dummy-jwt-token-for-demo"})
    return jsonify({"success": False, "message": "Invalid credentials"}), 401

@app.route('/api/dashboard/stats', methods=['GET'])
def get_stats():
    conn = get_db_connection()
    today = datetime.now().strftime('%Y-%m-%d')
    total_users = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    present_today = conn.execute('SELECT COUNT(DISTINCT user_id) FROM attendance WHERE date = ?', (today,)).fetchone()[0]
    absent_today = max(0, total_users - present_today)
    unknown_alerts = conn.execute('SELECT COUNT(*) FROM alerts WHERE type = "unknown"').fetchone()[0]
    
    # Get last 10 attendance records
    recent_logs = conn.execute('''
        SELECT attendance.*, users.full_name, users.department 
        FROM attendance 
        LEFT JOIN users ON attendance.user_id = users.user_id 
        ORDER BY attendance.timestamp DESC LIMIT 10
    ''').fetchall()
    
    conn.close()
    
    return jsonify({
        "stats": {
            "total_users": total_users,
            "present_today": present_today,
            "absent_today": absent_today,
            "unknown_alerts": unknown_alerts,
            "accuracy": 98.2,
            "total_scans": 125,
        },
        "recent_logs": [dict(row) for row in recent_logs]
    })

@app.route('/api/attendance/logs', methods=['GET'])
def get_attendance_logs():
    conn = get_db_connection()
    logs = conn.execute('''
        SELECT attendance.*, users.full_name, users.department 
        FROM attendance 
        LEFT JOIN users ON attendance.user_id = users.user_id 
        ORDER BY attendance.timestamp DESC
    ''').fetchall()
    conn.close()
    return jsonify([dict(row) for row in logs])

@app.route('/api/users/register', methods=['POST'])
def register_user():
    # Use request.form for fields and request.files for the image
    user_id = request.form.get('user_id')
    full_name = request.form.get('full_name')
    department = request.form.get('department')
    email = request.form.get('email')
    phone = request.form.get('phone')
    image = request.files.get('image')

    if not user_id or not full_name:
        return jsonify({"success": False, "message": "User ID and Full Name are required"}), 400

    if not image:
        return jsonify({"success": False, "message": "Face image is required"}), 400

    # Save face image
    face_path = os.path.join(FACES_DIR, f"{user_id}_{int(time.time())}.jpg")
    image.save(face_path)

    conn = get_db_connection()
    try:
        conn.execute('''
            INSERT INTO users (user_id, full_name, department, email, phone, face_image_path)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, full_name, department, email, phone, face_path))
        conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({"success": False, "message": "User ID already exists"}), 400
    finally:
        conn.close()

    return jsonify({"success": True, "message": "User registered successfully"})

@app.route('/api/users', methods=['GET'])
def get_users():
    conn = get_db_connection()
    users = conn.execute('SELECT * FROM users').fetchall()
    conn.close()
    return jsonify([dict(row) for row in users])

@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/api/camera/status')
def camera_status():
    global camera
    status = "connected" if camera and camera.isOpened() else "disconnected"
    return jsonify({"status": status})

# Catch-all for serving frontend pages (optional utility)
@app.route('/<path:path>')
def serve_page(path):
    return send_from_directory(app.static_folder, path)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
