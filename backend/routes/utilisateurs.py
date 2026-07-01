from flask import Blueprint, request, jsonify
from database import get_connection
import bcrypt

utilisateurs_bp = Blueprint('utilisateurs', __name__)

@utilisateurs_bp.route('/', methods=['POST'])
def create_user():
    data     = request.get_json()
    emp_id   = data.get('employe_id')
    username = data.get('username', '').strip()
    password = data.get('password', 'silma2026')
    role     = data.get('role', 'EMPLOYE')

    if not username:
        return jsonify({'error': 'username requis'}), 400

    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt(12)).decode('utf-8')

    conn   = get_connection()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """INSERT INTO utilisateurs (employe_id, username, password_hash, role, actif)
               VALUES (%s, %s, %s, %s, 1)""",
            (emp_id, username, hashed, role)
        )
        conn.commit()
        new_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return jsonify({'message': 'Compte créé', 'id': new_id}), 201
    except Exception as e:
        cursor.close()
        conn.close()
        if 'Duplicate' in str(e):
            return jsonify({'error': 'Ce nom d utilisateur existe déjà'}), 409
        return jsonify({'error': str(e)}), 500