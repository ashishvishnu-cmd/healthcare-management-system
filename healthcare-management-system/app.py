from flask import Flask, render_template, session, request, jsonify
from flask_cors import CORS
from config import Config

# Import Blueprints
from controllers.auth_controller import auth_bp
from controllers.patient_controller import patient_bp
from controllers.doctor_controller import doctor_bp
from controllers.appointment_controller import appointment_bp
from controllers.admin_controller import admin_bp  # NEW

# ---------------------------------------------
# INITIALISE APP
# ---------------------------------------------
app = Flask(__name__)
app.config.from_object(Config)

# ---------------------------------------------
# VULNERABLE CORS (Allows all origins)
# ---------------------------------------------
CORS(app, origins="*", supports_credentials=True)

# ---------------------------------------------
# REGISTER BLUEPRINTS
# ---------------------------------------------
app.register_blueprint(auth_bp, url_prefix="/api/auth")
app.register_blueprint(patient_bp, url_prefix="/api")
app.register_blueprint(doctor_bp, url_prefix="/api")
app.register_blueprint(appointment_bp, url_prefix="/api")
app.register_blueprint(admin_bp, url_prefix="/api")  # NEW

# ---------------------------------------------
# SESSION CONFIG (INTENTIONALLY WEAK)
# ---------------------------------------------
app.secret_key = Config.SECRET_KEY
app.config["SESSION_COOKIE_HTTPONLY"] = False   # VULNERABLE: XSS exposure
app.config["SESSION_COOKIE_SECURE"] = False     # VULNERABLE: No HTTPS required
app.config["SESSION_COOKIE_SAMESITE"] = None    # VULNERABLE: CSRF possible

# ---------------------------------------------
# ROUTES (VULNERABLE)
# ---------------------------------------------
@app.route("/")
def index():
    return render_template("login.html")

@app.route("/register")
def register_page():
    return render_template("register.html")

@app.route("/dashboard")
def dashboard():
    """
    VULNERABLE: No authentication or token verification.
    Anyone can access dashboards by setting session variables manually.
    """
    if 'user_id' in session:
        role = session.get("role")

        if role == "admin":
            return render_template("admin_dashboard.html")
        elif role == "doctor":
            return render_template("doctor_dashboard.html")
        elif role == "patient":
            return render_template("patient_dashboard.html")

    return render_template("login.html")

# ---------------------------------------------
# LOGOUT ENDPOINT (VULNERABLE)
# ---------------------------------------------
@app.route("/api/auth/logout", methods=["POST"])
def logout():
    """
    VULNERABLE: Only server-side session cleared.
    JWT tokens stored in client browser remain valid.
    No token blacklist implemented.
    """
    try:
        session.clear()
        return jsonify({"message": "Logged out successfully", "redirect": "/"}), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ---------------------------------------------
# ERROR HANDLERS (VULNERABLE: LEAKS SENSITIVE INFO)
# ---------------------------------------------
@app.errorhandler(404)
def not_found(error):
    return {
        "error": str(error),        # Leaks details
        "path": request.path
    }, 404

@app.errorhandler(500)
def internal_error(error):
    return {
        "error": str(error),        # Leaks server internals
        "type": type(error).__name__
    }, 500

# ---------------------------------------------
# RUN SERVER (VULNERABLE: DEBUG MODE ENABLED)
# ---------------------------------------------
if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)