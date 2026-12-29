import os, uuid
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from models.database import db, User, Analysis
from modules.code_quality import analyze_code
from modules.security_scanner import scan_code
from modules.failure_prediction import predict_failure
from modules.risk_assessment import calculate_risk

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
ALLOWED_EXTENSIONS = {"py"}

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-development-secret")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "database.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
db.init_app(app)

with app.app_context():
    db.create_all()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to continue.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def home():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not username or not email or len(password) < 6:
            flash("Enter all details. Password must contain at least 6 characters.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("An account with this email already exists.", "danger")
        else:
            user = User(username=username, email=email, password_hash=generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            session.clear()
            session["user_id"] = user.id
            session["username"] = user.username
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    analyses = Analysis.query.filter_by(user_id=session["user_id"]).order_by(Analysis.created_at.desc()).limit(8).all()
    total = Analysis.query.filter_by(user_id=session["user_id"]).count()
    return render_template("dashboard.html", analyses=analyses, total=total)

@app.route("/analyze", methods=["POST"])
@login_required
def analyze():
    uploaded = request.files.get("source_file")
    if not uploaded or not uploaded.filename:
        flash("Choose a Python (.py) file first.", "danger")
        return redirect(url_for("dashboard"))
    if not allowed_file(uploaded.filename):
        flash("Only Python (.py) files are accepted in this demo.", "danger")
        return redirect(url_for("dashboard"))
    filename = secure_filename(uploaded.filename)
    unique_name = f"{uuid.uuid4().hex}_{filename}"
    path = os.path.join(app.config["UPLOAD_FOLDER"], unique_name)
    uploaded.save(path)
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            source = f.read()
        quality = analyze_code(source)
        security = scan_code(source)
        prediction = predict_failure(quality, security, source)
        risk = calculate_risk(quality, security, prediction)
        decision = "BLOCKED" if risk["risk_score"] >= 60 or security["critical"] > 0 else "APPROVED"
        record = Analysis(
            user_id=session["user_id"], filename=filename,
            quality_score=quality["score"], security_findings=security["total"],
            failure_probability=prediction["probability"], risk_score=risk["risk_score"],
            decision=decision, result_json=json.dumps({"quality":quality,"security":security,"prediction":prediction,"risk":risk})
        )
        db.session.add(record)
        db.session.commit()
        return render_template("result.html", record=record, result={"quality":quality,"security":security,"prediction":prediction,"risk":risk})
    except Exception as exc:
        app.logger.exception("Analysis failed")
        flash(f"Could not analyse file: {exc}", "danger")
        return redirect(url_for("dashboard"))

@app.route("/analysis/<int:analysis_id>")
@login_required
def analysis_detail(analysis_id):
    record = Analysis.query.filter_by(id=analysis_id, user_id=session["user_id"]).first_or_404()
    result = json.loads(record.result_json)
    return render_template("result.html", record=record, result=result)

@app.route("/health")
def health():
    return {"status": "ok", "service": "AI DevSecOps Platform"}

if __name__ == "__main__":
    app.run(debug=True)
