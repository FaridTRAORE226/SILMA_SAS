from flask import Blueprint, request, jsonify
from database import get_connection

zones_bp = Blueprint('zones', __name__)

@zones_bp.route('/', methods=['GET'])
def get_all_zones():
    """GET /api/zones/ — Liste toutes les zones actives"""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM zones WHERE actif = 1 ORDER BY nom")
    zones = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(zones), 200


@zones_bp.route('/<int:zone_id>', methods=['GET'])
def get_zone(zone_id):
    """GET /api/zones/:id — Détail d'une zone"""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM zones WHERE id = %s", (zone_id,))
    zone = cursor.fetchone()
    cursor.close()
    conn.close()
    if not zone:
        return jsonify({"error": "Zone introuvable"}), 404
    return jsonify(zone), 200


@zones_bp.route('/', methods=['POST'])
def create_zone():
    """POST /api/zones/ — Créer une nouvelle zone"""
    data = request.get_json()
    if not data.get('nom'):
        return jsonify({"error": "Le nom de la zone est requis"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO zones (nom, description, niveau_requis, actif) VALUES (%s, %s, %s, 1)",
        (data['nom'], data.get('description', ''), data.get('niveau_requis', 1))
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"message": "Zone créée", "id": new_id}), 201


@zones_bp.route('/<int:zone_id>', methods=['PUT'])
def update_zone(zone_id):
    """PUT /api/zones/:id — Modifier une zone"""
    data = request.get_json()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE zones SET nom=%s, description=%s, niveau_requis=%s WHERE id=%s",
        (data['nom'], data.get('description', ''), data.get('niveau_requis', 1), zone_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Zone mise à jour"}), 200


@zones_bp.route('/<int:zone_id>/deactivate', methods=['PATCH'])
def deactivate_zone(zone_id):
    """PATCH /api/zones/:id/deactivate — Désactiver une zone"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE zones SET actif = 0 WHERE id = %s", (zone_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Zone désactivée"}), 200
