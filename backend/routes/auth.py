from flask import Blueprint, request, jsonify
from database import get_connection
import bcrypt
import jwt
import os
from datetime import datetime, timedelta, timezone
from dotenv import load_dotenv

load_dotenv()

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['POST'])
def login():
    """
    POST /api/auth/login
    Corps : { username, password }
    Réponse : { token, user: { id, role, username } }
    """
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Username et password requis"}), 400

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM utilisateurs WHERE username = %s AND actif = 1",
        (username,)
    )
    user = cursor.fetchone()

    # Mise à jour de la dernière connexion si succès
    if user and bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        cursor.execute(
            "UPDATE utilisateurs SET derniere_connexion = NOW() WHERE id = %s",
            (user['id'],)
        )
        conn.commit()

    cursor.close()
    conn.close()

    if not user or not bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
        return jsonify({"error": "Identifiants incorrects"}), 401

    token = jwt.encode(
        {
            "user_id": user['id'],
            "role":    user['role'],
            "exp":     datetime.now(timezone.utc) + timedelta(hours=8)
        },
        os.getenv("JWT_SECRET_KEY"),
        algorithm="HS256"
    )

    return jsonify({
        "token": token,
        "user": {
            "id":       user['id'],
            "role":     user['role'],
            "username": user['username']
        }
    }), 200
