"""
Citizen Feedback on Road Maintenance
=====================================
Full-stack Flask app with:
  - Citizen Register / Login / Logout
  - Admin Login / Dashboard
  - Complaint submission (linked to logged-in citizen)
  - My Complaints page (citizen sees only their own)
"""

import os
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

# ──────────────────────────────────────────────
# App Configuration
# ──────────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "road_maintenance_secret_key_2024"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///complaints.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = os.path.join("static", "uploads")

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"

db = SQLAlchemy(app)


# ──────────────────────────────────────────────
# Database Models
# ──────────────────────────────────────────────

class Citizen(db.Model):
    """Stores registered citizen accounts."""
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(100), nullable=False)
    email         = db.Column(db.String(150), unique=True, nullable=False)
    password      = db.Column(db.String(256), nullable=False)   # Hashed!
    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    complaints    = db.relationship("Complaint", backref="citizen", lazy=True)

    def __repr__(self):
        return f"<Citizen {self.email}>"


class Complaint(db.Model):
    """Stores each road complaint linked to a citizen."""
    id           = db.Column(db.Integer, primary_key=True)
    citizen_id   = db.Column(db.Integer, db.ForeignKey("citizen.id"), nullable=False)
    description  = db.Column(db.Text, nullable=False)
    image_file   = db.Column(db.String(200), nullable=True)
    latitude     = db.Column(db.Float, nullable=True)
    longitude    = db.Column(db.Float, nullable=True)
    status       = db.Column(db.String(50), default="Pending")
    submitted_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Complaint #{self.id} — {self.status}>"


# ──────────────────────────────────────────────
# Helper Functions
# ──────────────────────────────────────────────

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def get_logged_in_citizen():
    citizen_id = session.get("citizen_id")
    if citizen_id:
        return Citizen.query.get(citizen_id)
    return None


# ──────────────────────────────────────────────
# Citizen: Register
# ──────────────────────────────────────────────

@app.route("/register", methods=["GET", "POST"])
def register():
    if session.get("citizen_id"):
        return redirect(url_for("index"))

    if request.method == "POST":
        name     = request.form.get("name", "").strip()
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm  = request.form.get("confirm_password", "")

        if not name or not email or not password:
            flash("All fields are required.", "error")
            return render_template("register.html")

        if password != confirm:
            flash("Passwords do not match.", "error")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters.", "error")
            return render_template("register.html")

        if Citizen.query.filter_by(email=email).first():
            flash("That email is already registered. Please log in.", "error")
            return render_template("register.html")

        hashed_pw = generate_password_hash(password)
        citizen   = Citizen(name=name, email=email, password=hashed_pw)
        db.session.add(citizen)
        db.session.commit()

        flash("Account created! Please log in.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


# ──────────────────────────────────────────────
# Citizen: Login / Logout
# ──────────────────────────────────────────────

@app.route("/login", methods=["GET", "POST"])
def login():
    if session.get("citizen_id"):
        return redirect(url_for("index"))

    if request.method == "POST":
        email    = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        citizen  = Citizen.query.filter_by(email=email).first()

        if citizen and check_password_hash(citizen.password, password):
            session["citizen_id"]   = citizen.id
            session["citizen_name"] = citizen.name
            flash(f"Welcome back, {citizen.name}! 👋", "success")
            return redirect(url_for("index"))
        else:
            flash("Invalid email or password.", "error")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("citizen_id", None)
    session.pop("citizen_name", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


# ──────────────────────────────────────────────
# Citizen: Home & Submit
# ──────────────────────────────────────────────

@app.route("/")
def index():
    citizen = get_logged_in_citizen()
    if not citizen:
        return redirect(url_for("login"))
    return render_template("index.html", citizen=citizen)


@app.route("/submit", methods=["POST"])
def submit_complaint():
    citizen = get_logged_in_citizen()
    if not citizen:
        return redirect(url_for("login"))

    description = request.form.get("description", "").strip()
    latitude    = request.form.get("latitude")
    longitude   = request.form.get("longitude")

    if not description:
        flash("Please describe the issue.", "error")
        return redirect(url_for("index"))

    image_filename = None
    if "image" in request.files:
        file = request.files["image"]
        if file and file.filename != "" and allowed_file(file.filename):
            filename        = secure_filename(file.filename)
            unique_filename = f"{int(datetime.utcnow().timestamp())}_{filename}"
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], unique_filename))
            image_filename  = unique_filename

    try:
        lat = float(latitude) if latitude else None
        lon = float(longitude) if longitude else None
    except ValueError:
        lat, lon = None, None

    complaint = Complaint(
        citizen_id  = citizen.id,
        description = description,
        image_file  = image_filename,
        latitude    = lat,
        longitude   = lon,
        status      = "Pending"
    )
    db.session.add(complaint)
    db.session.commit()

    flash("Complaint submitted successfully! ✅", "success")
    return redirect(url_for("my_complaints"))


# ──────────────────────────────────────────────
# Citizen: My Complaints
# ──────────────────────────────────────────────

@app.route("/my-complaints")
def my_complaints():
    citizen = get_logged_in_citizen()
    if not citizen:
        return redirect(url_for("login"))

    complaints = Complaint.query.filter_by(citizen_id=citizen.id)\
                                .order_by(Complaint.submitted_at.desc()).all()
    return render_template("my_complaints.html", citizen=citizen, complaints=complaints)


# ──────────────────────────────────────────────
# Admin
# ──────────────────────────────────────────────

@app.route("/admin", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if request.form.get("username") == ADMIN_USERNAME and \
           request.form.get("password") == ADMIN_PASSWORD:
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))
        flash("Invalid username or password.", "error")
    return render_template("admin_login.html")


@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin_logged_in"):
        flash("Please log in to access the admin panel.", "error")
        return redirect(url_for("admin_login"))
    complaints = Complaint.query.order_by(Complaint.submitted_at.desc()).all()
    return render_template("admin_dashboard.html", complaints=complaints)


@app.route("/admin/update_status/<int:complaint_id>", methods=["POST"])
def update_status(complaint_id):
    if not session.get("admin_logged_in"):
        return jsonify({"error": "Unauthorized"}), 403
    complaint  = Complaint.query.get_or_404(complaint_id)
    new_status = request.form.get("status")
    if new_status in ["Pending", "In Progress", "Resolved"]:
        complaint.status = new_status
        db.session.commit()
        return jsonify({"success": True, "status": new_status})
    return jsonify({"error": "Invalid status"}), 400


@app.route("/admin/logout")
def admin_logout():
    session.pop("admin_logged_in", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("admin_login"))


# ──────────────────────────────────────────────
# Entry Point
# ──────────────────────────────────────────────
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        print("✅ Database tables created.")
    print("🚀 Starting RoadWatch...")
    print("   Register → http://127.0.0.1:5000/register")
    print("   Login    → http://127.0.0.1:5000/login")
    print("   Admin    → http://127.0.0.1:5000/admin")
    app.run(debug=True)
