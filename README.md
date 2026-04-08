# 🛣️ RoadWatch — Citizen Feedback on Road Maintenance

A beginner-friendly full-stack web application built with **Python Flask**, allowing
citizens to report road issues and administrators to manage complaints.

---

## 📁 Project Structure

```
road_app/
│
├── app.py                   ← Main Flask application (backend logic)
├── requirements.txt         ← Python dependencies
├── README.md
│
├── templates/               ← HTML pages (Jinja2 templates)
│   ├── index.html           ← Citizen complaint form
│   ├── admin_login.html     ← Admin login page
│   └── admin_dashboard.html ← Admin complaints dashboard
│
└── static/
    ├── css/
    │   └── style.css        ← All styles
    ├── js/
    │   ├── user.js          ← Geolocation + image preview
    │   └── admin.js         ← Maps + AJAX status update
    └── uploads/             ← Uploaded images saved here
```

The SQLite database file `complaints.db` is created automatically when you first run the app.

---

## ⚙️ Step-by-Step Setup & Run Instructions

### Step 1 — Make sure Python is installed

```bash
python --version
# Should show Python 3.8 or higher
```

If not installed, download from https://www.python.org/downloads/

---

### Step 2 — Create a virtual environment (recommended)

A virtual environment keeps your project's packages separate from your system Python.

```bash
# Navigate into the project folder
cd road_app

# Create a virtual environment named "venv"
python -m venv venv

# Activate it:
# On Windows:
venv\Scripts\activate

# On Mac/Linux:
source venv/bin/activate
```

You'll see `(venv)` in your terminal — that means it's active.

---

### Step 3 — Install dependencies

```bash
pip install -r requirements.txt
```

This installs Flask, Flask-SQLAlchemy, and Werkzeug.

---

### Step 4 — Run the application

```bash
python app.py
```

You should see output like:
```
✅ Database tables created.
🚀 Starting Road Maintenance App...
   User page  → http://127.0.0.1:5000/
   Admin page → http://127.0.0.1:5000/admin
 * Running on http://127.0.0.1:5000
```

---

### Step 5 — Open in your browser

| Page              | URL                              |
|-------------------|----------------------------------|
| Citizen Form      | http://127.0.0.1:5000/           |
| Admin Login       | http://127.0.0.1:5000/admin      |
| Admin Dashboard   | http://127.0.0.1:5000/admin/dashboard |

**Admin credentials:**
- Username: `admin`
- Password: `admin123`

---

## 🌟 Features

### Citizen Side
- Submit road complaints with name, description, and photo
- Auto-detect GPS location via browser
- View location on a Leaflet.js mini-map
- See success message after submission

### Admin Side
- Secure login with session management
- Dashboard showing all complaints with stats
- View uploaded photos (click to enlarge)
- See reported location on map per complaint
- Update status: Pending → In Progress → Resolved (via AJAX, no page reload)

---

## 🔧 Tech Stack

| Layer     | Technology              |
|-----------|------------------------|
| Backend   | Python Flask           |
| Database  | SQLite + SQLAlchemy ORM |
| Frontend  | HTML, CSS, JavaScript   |
| Maps      | Leaflet.js + OpenStreetMap |
| Fonts     | Google Fonts (Syne + DM Sans) |

---

## 📌 Notes for Beginners

- The database file (`complaints.db`) is created automatically — no SQL needed!
- Uploaded images are stored in `static/uploads/`
- Admin credentials are hardcoded in `app.py` for simplicity (see `ADMIN_USERNAME` / `ADMIN_PASSWORD`)
- `debug=True` in `app.py` means the server auto-reloads when you edit code
- To reset the database, simply delete `complaints.db` and restart the app
