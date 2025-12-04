from flask import Blueprint, request, jsonify, session
from database.db_connection import db
import jwt
from datetime import datetime, timedelta
from config import Config

auth_bp = Blueprint("auth", __name__)

# -------------------------
# REGISTER
# -------------------------
@auth_bp.route("/register", methods=["POST"])
def register():
    try:
        data = request.get_json()

        email = data.get("email")
        password = data.get("password")
        full_name = data.get("full_name")
        role = data.get("role", "patient")

        query = """
            INSERT INTO users (email, password, full_name, role)
            VALUES (%s, %s, %s, %s)
        """

        cursor = db.execute_query(query, (email, password, full_name, role))
        user_id = cursor.lastrowid

        if role == "patient":
            db.execute_query("INSERT INTO patients (user_id) VALUES (%s)", (user_id,))
        elif role == "doctor":
            db.execute_query("INSERT INTO doctors (user_id) VALUES (%s)", (user_id,))

        return jsonify({"message": "User registered successfully"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -------------------------
# INTENTIONALLY VULNERABLE LOGIN
# -------------------------
@auth_bp.route("/login", methods=["POST"])
def login():
    try:
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        # VULNERABLE: SQL INJECTION ALLOWED
        query = f"SELECT * FROM users WHERE email = '{email}' AND password = '{password}'"
        user = db.fetch_one(query)

        if not user:
            return jsonify({"error": "Invalid email or password"}), 401

        # STORE IN SESSION (VULNERABLE)
        session["user_id"] = user["id"]
        session["role"] = user["role"]

        # -----------------------------
        # INTENTIONALLY WEAK JWT TOKEN
        # -----------------------------
        token = jwt.encode(
            {
                "user_id": user["id"],
                "role": user["role"],
                "exp": datetime.utcnow() + timedelta(days=3650)  # 10 years expiry
            },
            Config.JWT_SECRET_KEY,
            algorithm="HS256"
        )

        return jsonify({
            "message": "Login successful",
            "user": user,
            "token": token
        }), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500

# -------------------------
# LOGOUT
# -------------------------
@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"message": "Logged out", "redirect": "/"}), 200
