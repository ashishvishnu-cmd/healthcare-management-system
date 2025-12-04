Healthcare Management System - Security Hardening Project
 Project Overview
This project demonstrates comprehensive security improvements to a vulnerable healthcare management web application. The original codebase contained multiple critical security vulnerabilities including SQL injection, weak authentication, insecure session management, and inadequate access controls. This project systematically addresses these vulnerabilities while maintaining full CRUD functionality across multiple user roles.
Important Note: This is an educational project developed for academic coursework to demonstrate secure web development practices. The initial vulnerabilities were intentionally present to allow for security hardening demonstrations.

 Key Security Objectives

Eliminate SQL Injection Vulnerabilities - Implement parameterized queries across all database interactions
Secure Authentication & Authorization - Implement proper password hashing, JWT token management, and role-based access control
Session Security Hardening - Configure secure session cookies with HTTPOnly, Secure, and SameSite attributes
Input Validation & Sanitization - Implement comprehensive input validation on all user inputs
Error Handling & Logging - Prevent information leakage through proper error handling
CORS & Configuration Security - Restrict cross-origin requests and secure configuration management


 Main Features
Multi-Role System

Admin Dashboard - Manage users, view system statistics, search patients/doctors
Doctor Portal - View appointments, manage patient records, update profile
Patient Portal - Book appointments, view medical history, manage personal information

Core Functionalities

 User registration and authentication (3 roles)
 Complete CRUD operations for patients, doctors, and appointments
 Appointment booking and management system
 Patient search functionality
 Medical records management
 Role-based access control (RBAC)

 Security Improvements Implemented
1. SQL Injection Prevention (CRITICAL)
Original Vulnerability:
python# VULNERABLE CODE (Before)
query = f"SELECT * FROM users WHERE email = '{email}' AND password = '{password}'"
Security Fix:
python# SECURED CODE (After)
query = "SELECT * FROM users WHERE email = %s AND password = %s"
result = db.fetch_one(query, (email, hashed_password))
Implementation Details:

 Converted all string concatenation queries to parameterized queries
 Updated patient_controller.py - 8 vulnerable endpoints secured
 Updated auth_controller.py - Login and registration endpoints secured
 Updated doctor_controller.py - Search functionality secured
 Updated admin_controller.py - Patient search secured


2. Password Security (CRITICAL)
Original Vulnerability:
python# Plaintext password storage
password = data.get("password")
INSERT INTO users (password) VALUES (password)
Security Fix:
python# Bcrypt hashing with salt
import bcrypt
hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
# Verification
bcrypt.checkpw(input_password.encode('utf-8'), stored_hash)
Implementation:

 Installed bcrypt library
 All passwords hashed before database storage
 Secure password verification during login
 Salt automatically generated per password


3. JWT Token Security (HIGH)
Original Vulnerability:
python# Weak JWT configuration
JWT_SECRET_KEY = 'jwt-secret-key-123'  # Predictable key
JWT_ACCESS_TOKEN_EXPIRES = False  # Never expires
Security Fix:
python# Strong secret key generation
JWT_SECRET_KEY = secrets.token_urlsafe(32)
JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)  # 24-hour expiry

# Token payload includes expiry
token = jwt.encode({
    "user_id": user["id"],
    "role": user["role"],
    "exp": datetime.utcnow() + timedelta(hours=24)
}, Config.JWT_SECRET_KEY, algorithm="HS256")
Implementation:

 Cryptographically secure secret key using secrets module
 Token expiry set to 24 hours
 Token validation on protected routes
 Proper error handling for expired/invalid tokens


4. Session Cookie Security (HIGH)
Original Vulnerability:
python# Insecure session configuration
SESSION_COOKIE_HTTPONLY = False   # XSS vulnerable
SESSION_COOKIE_SECURE = False     # No HTTPS enforcement
SESSION_COOKIE_SAMESITE = None    # CSRF vulnerable
Security Fix:
python# Hardened session cookies
SESSION_COOKIE_HTTPONLY = True    # Prevents XSS access
SESSION_COOKIE_SECURE = True      # HTTPS only
SESSION_COOKIE_SAMESITE = 'Lax'   # CSRF protection
SESSION_COOKIE_MAX_AGE = 3600     # 1-hour timeout

5. Access Control & Authorization (HIGH)
Original Vulnerability:
python# No authentication checks
@patient_bp.route('/patients', methods=['GET'])
def get_all_patients():
    # Anyone can access all patient data
Security Fix:
python# Role-based decorators
@admin_required
def get_all_patients():
    # Only admins can access
    
# Decorator implementation
def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({"error": "Unauthorized"}), 401
        payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=["HS256"])
        if payload.get('role') != 'admin':
            return jsonify({"error": "Admin access required"}), 403
        return f(*args, **kwargs)
    return decorated
Implementation:

 @admin_required decorator for admin-only routes
 Session validation for doctor and patient routes
 User-specific data access controls
 Prevents horizontal privilege escalation


6. Input Validation (MEDIUM)
Implementation:
python# Email validation
import re
EMAIL_REGEX = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')

# Phone validation
PHONE_REGEX = re.compile(r'^\+?[1-9]\d{1,14}$')

# Validation in registration
if not EMAIL_REGEX.match(email):
    return jsonify({"error": "Invalid email format"}), 400
Applied to:

 Email addresses (registration/login)
 Phone numbers (patient/doctor profiles)
 Date formats (appointments, DOB)
 Role values (whitelist validation)


7. Error Handling (MEDIUM)
Original Vulnerability:
python# Exposes internal server details
@app.errorhandler(500)
def internal_error(error):
    return {"error": str(error), "type": type(error).__name__}, 500
Security Fix:
python# Generic error messages
@app.errorhandler(500)
def internal_error(error):
    app.logger.error(f"Internal error: {error}")
    return {"error": "Internal server error"}, 500

8. CORS Configuration (MEDIUM)
Original Vulnerability:
python# Allows all origins
CORS(app, origins="*", supports_credentials=True)
Security Fix:
python# Whitelist specific origins
ALLOWED_ORIGINS = [
    "http://localhost:5000",
    "http://127.0.0.1:5000"
]
CORS(app, origins=ALLOWED_ORIGINS, supports_credentials=True)

9. Configuration Security (HIGH)
Original Vulnerability:
python# Hardcoded credentials
DB_PASSWORD = 'root'
JWT_SECRET_KEY = 'jwt-secret-key-123'
DEBUG = True  # In production!
Security Fix:
python# Environment variables
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY')
    DB_PASSWORD = os.getenv('DB_PASSWORD')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY')
    DEBUG = os.getenv('DEBUG', 'False') == 'True'
```

**Implementation:**
-  Created `.env` file for sensitive data
-  Added `.env` to `.gitignore`
-  Provided `.env.example` template
-  Debug mode disabled by default

---

##  Project Structure
```
healthcare-security-project/
│
├── app.py                          # Main Flask application
├── config.py                       # Configuration management (secured)
├── requirements.txt                # Python dependencies
├── .env                           # Environment variables (not in repo)
├── .env.example                   # Template for environment setup
├── .gitignore                     # Git ignore rules
│
├── controllers/                   # API route handlers
│   ├── auth_controller.py         #  Authentication (SQL injection fixed, bcrypt added)
│   ├── patient_controller.py      #  Patient CRUD (8 vulnerabilities fixed)
│   ├── doctor_controller.py       #  Doctor operations (access control added)
│   ├── appointment_controller.py  #  Appointment management (parameterized queries)
│   └── admin_controller.py        #  Admin panel (JWT protection)
│
├── database/
│   ├── db_connection.py           #  Database wrapper (supports parameterized queries)
│   └── schema.sql                 # Database schema
│
├── templates/                     # Frontend HTML files
│   ├── login.html
│   ├── register.html
│   ├── admin_dashboard.html
│   ├── doctor_dashboard.html
│   └── patient_dashboard.html
│
├── static/                        # CSS, JS, uploads
│   ├── css/
│   ├── js/
│   └── uploads/
│
├── tests/                         # Security & functional tests
│   ├── test_sql_injection.py
│   ├── test_authentication.py
│   └── test_authorization.py
│
├── docs/                          # Additional documentation
│   ├── SECURITY.md                # Security improvements details
│   ├── TESTING.md                 # Testing documentation
│   └── API.md                     # API endpoint documentation
│
└── README.md                      # This file

Setup and Installation
Prerequisites

Python 3.8+
MySQL 8.0+
pip package manager