from flask import Blueprint, request, jsonify
from database.db_connection import db
import jwt
from config import Config
from functools import wraps

admin_bp = Blueprint("admin", __name__)

# -------------------------
# ADMIN AUTH DECORATOR
# -------------------------
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({"error": "No token provided"}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token.split(' ')[1]
            
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=["HS256"])
            
            if payload.get('role') != 'admin':
                return jsonify({"error": "Admin privileges required"}), 403
            
            request.user_id = payload.get('user_id')
            request.user_role = payload.get('role')
            
        except jwt.ExpiredSignatureError:
            return jsonify({"error": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"error": "Invalid token"}), 401
        
        return f(*args, **kwargs)
    
    return decorated_function

# -------------------------
# GET ALL USERS
# -------------------------
@admin_bp.route("/users", methods=["GET"])
@admin_required
def get_all_users():
    try:
        query = """
            SELECT id, email, full_name, role, created_at 
            FROM users 
            ORDER BY created_at DESC
        """
        users = db.fetch_all(query)
        
        return jsonify(users), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------------
# GET ALL PATIENTS
# -------------------------
@admin_bp.route("/patients", methods=["GET"])
@admin_required
def get_all_patients():
    try:
        query = """
            SELECT 
                p.patient_id,
                u.full_name,
                u.email,
                p.date_of_birth,
                p.gender,
                p.blood_group,
                p.phone,
                p.address
            FROM patients p
            JOIN users u ON p.user_id = u.id
            ORDER BY p.patient_id DESC
        """
        patients = db.fetch_all(query)
        
        return jsonify(patients), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------------
# GET ALL DOCTORS
# -------------------------
@admin_bp.route("/doctors", methods=["GET"])
@admin_required
def get_all_doctors():
    try:
        query = """
            SELECT 
                d.doctor_id,
                u.full_name,
                u.email,
                d.specialization,
                d.experience_years,
                d.consultation_fee,
                d.qualification,
                d.phone
            FROM doctors d
            JOIN users u ON d.user_id = u.id
            ORDER BY d.doctor_id DESC
        """
        doctors = db.fetch_all(query)
        
        return jsonify(doctors), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------------
# SEARCH PATIENTS
# -------------------------
@admin_bp.route("/patient/search", methods=["GET"])
@admin_required
def search_patients():
    try:
        search_name = request.args.get('name', '').strip()
        
        if not search_name:
            return jsonify({"error": "Search term required"}), 400
        
        query = """
            SELECT 
                p.patient_id,
                u.full_name,
                u.email,
                p.blood_group,
                p.phone,
                p.address
            FROM patients p
            JOIN users u ON p.user_id = u.id
            WHERE u.full_name LIKE %s
            ORDER BY u.full_name
        """
        
        results = db.fetch_all(query, (f"%{search_name}%",))
        
        return jsonify(results), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------------
# GET SYSTEM STATISTICS
# -------------------------
@admin_bp.route("/statistics", methods=["GET"])
@admin_required
def get_statistics():
    try:
        stats = {}
        
        # Total users
        users_count = db.fetch_one("SELECT COUNT(*) as count FROM users")
        stats['total_users'] = users_count['count'] if users_count else 0
        
        # Total patients
        patients_count = db.fetch_one("SELECT COUNT(*) as count FROM patients")
        stats['total_patients'] = patients_count['count'] if patients_count else 0
        
        # Total doctors
        doctors_count = db.fetch_one("SELECT COUNT(*) as count FROM doctors")
        stats['total_doctors'] = doctors_count['count'] if doctors_count else 0
        
        # Total appointments
        appointments_count = db.fetch_one("SELECT COUNT(*) as count FROM appointments")
        stats['total_appointments'] = appointments_count['count'] if appointments_count else 0
        
        return jsonify(stats), 200
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500