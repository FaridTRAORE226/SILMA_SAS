from flask import Blueprint, request, jsonify
from database import get_connection

cartes_bp = Blueprint('cartes', __name__)

@cartes_bp.route('/', methods=['GET'])
def get_all_cards():
    """GET /api/cartes/ — Liste toutes les cartes RFID"""
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM cartes_rfid ORDER BY id")
    cartes = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(cartes), 200


@cartes_bp.route('/disponibles', methods=['GET'])
def get_available_cards():
    """GET /api/cartes/disponibles — Cartes libres uniquement"""
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT id, uid FROM cartes_rfid WHERE statut = 'DISPONIBLE'")
    cartes = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(cartes), 200


@cartes_bp.route('/<int:carte_id>', methods=['GET'])
def get_card(carte_id):
    """GET /api/cartes/:id — Détail d'une carte"""
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM cartes_rfid WHERE id = %s", (carte_id,))
    carte  = cursor.fetchone()
    cursor.close()
    conn.close()
    if not carte:
        return jsonify({"error": "Carte introuvable"}), 404
    return jsonify(carte), 200


@cartes_bp.route('/', methods=['POST'])
def add_card():
    """POST /api/cartes/ — Ajouter une nouvelle carte RFID"""
    data = request.get_json()
    if not data.get('uid'):
        return jsonify({"error": "uid requis"}), 400

    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO cartes_rfid (uid, statut) VALUES (%s, 'DISPONIBLE')",
        (data['uid'],)
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"message": "Carte ajoutée", "id": new_id}), 201


@cartes_bp.route('/<int:carte_id>/deactivate', methods=['PATCH'])
def deactivate_card(carte_id):
    """PATCH /api/cartes/:id/deactivate — Désactiver une carte"""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE cartes_rfid SET statut = 'DESACTIVEE', session_id = NULL WHERE id = %s",
        (carte_id,)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Carte désactivée"}), 200


@cartes_bp.route('/<int:carte_id>', methods=['DELETE'])
def delete_card(carte_id):
    """DELETE /api/cartes/:id — Supprimer une carte"""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM cartes_rfid WHERE id = %s", (carte_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Carte supprimée"}), 200
@cartes_bp.route('/<int:carte_id>/activate', methods=['PATCH'])
def activate_card(carte_id):
    """PATCH /api/cartes/:id/activate — Réactiver une carte"""
    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE cartes_rfid SET statut = 'DISPONIBLE', actif = 1 WHERE id = %s",
        (carte_id,)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Carte réactivée"}), 200
