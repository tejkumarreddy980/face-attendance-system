# Agent | AI-Powered Face Recognition Attendance System

Agent is a premium, world-class SaaS-style attendance management system. It leverages **Deep Learning** (OpenCV + DeepFace) to automate attendance tracking via real-time webcam monitoring.

## 🚀 Key Features

- **Real-Time Recognition:** Intelligent scanning and automatic attendance marking.
- **Glassmorphic UI:** Modern dark dashboard with seamless animations and responsiveness.
- **User Management:** Easy registration with face capture or photo upload.
- **Advanced Analytics:** Data trends and success rate charts using Chart.js.
- **Admin Control:** Secure login, system threshold tuning, and database management.
- **Export Ready:** Generate CSV/PDF attendance reports (Backend hooks ready).

## 🛠️ Tech Stack

- **Frontend:** HTML5, CSS3 (Vanilla), JavaScript (ES6+)
- **Backend:** Python Flask, SQLite
- **AI Engine:** OpenCV, DeepFace (VGG-Face model)
- **Charts:** Chart.js
- **Icons:** Font Awesome

## 📂 Project Structure

```text
face-attendance-system/
├── backend/
│   ├── app.py             # Main Flask server
│   ├── face_api.py        # Recognition logic
│   ├── database.py        # DB schema & init
│   └── (utils/models...)
├── frontend/
│   ├── css/style.css      # Core theme
│   ├── js/script.js       # App logic
│   └── *.html             # Dashboard pages
├── faces/                 # Registered user faces
├── snapshots/             # Alert captures
├── attendance.db          # SQLite DB
└── requirements.txt
```

## ⚙️ Installation & Setup

1. **Clone the project & Navigate:**
   ```bash
   cd face-attendance-system
   ```

2. **Install Dependencies:**
   ```bash
   pip install -r backend/requirements.txt
   ```

3. **Initialize Database:**
   ```bash
   python backend/database.py
   ```

4. **Run the Application:**
   ```bash
   python backend/app.py
   ```
   *The system will be available at:* `http://localhost:5000`

---

## ⚠️ Important Note on AI Models

On the first run, **DeepFace** will download the required pre-trained models (VGG-Face, etc.). Ensure you have a stable internet connection. If the model loading is slow, you can adjust the `recognition` frequency in `app.py` (currently set to every 30 frames).

---

## 🏆 Future Roadmap

- [ ] Liveness Detection (Anti-spoofing).
- [ ] Multiple Camera Node support.
- [ ] Mobile App integration.
- [ ] Email/Telegram Alerts for unknown faces.

Created with ❤️ by **Antigravity**.
