from flask import Blueprint, request, jsonify
from database import get_connection

visiteurs_bp = Blueprint('visiteurs', __name__)

@visiteurs_bp.route('/', methods=['GET'])
def get_all_visitors():
    """GET /api/visiteurs/ — Liste tous les visiteurs"""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM visiteurs ORDER BY date_creation DESC")  # corrigé
    visiteurs = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(visiteurs), 200


@visiteurs_bp.route('/<int:visiteur_id>', methods=['GET'])
def get_visitor(visiteur_id):
    """GET /api/visiteurs/:id — Profil d'un visiteur"""
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM visiteurs WHERE id = %s", (visiteur_id,))
    visiteur = cursor.fetchone()
    cursor.close()
    conn.close()
    if not visiteur:
        return jsonify({"error": "Visiteur introuvable"}), 404
    return jsonify(visiteur), 200


@visiteurs_bp.route('/search', methods=['GET'])
def find_visitor():
    """GET /api/visiteurs/search?nom=&prenom= — Recherche par nom/prénom"""
    nom    = request.args.get('nom', '')
    prenom = request.args.get('prenom', '')
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM visiteurs WHERE nom LIKE %s AND prenom LIKE %s",
        (f"%{nom}%", f"%{prenom}%")
    )
    visiteurs = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(visiteurs), 200


@visiteurs_bp.route('/', methods=['POST'])
def register_visitor():
    """
    POST /api/visiteurs/
    Crée un nouveau visiteur ou retourne le profil existant (même nom+prénom).
    Corps : { nom, prenom, telephone?, email? }
    """
    data = request.get_json()

    if not data.get('nom') or not data.get('prenom'):
        return jsonify({"error": "nom et prenom requis"}), 400

    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Vérifier si le visiteur existe déjà
    cursor.execute(
        "SELECT * FROM visiteurs WHERE nom = %s AND prenom = %s",
        (data['nom'], data['prenom'])
    )
    existant = cursor.fetchone()

    if existant:
        cursor.close()
        conn.close()
        return jsonify({"message": "Visiteur existant retrouvé", "visiteur": existant}), 200

    # Créer le nouveau visiteur
    cursor.execute(
        """INSERT INTO visiteurs (nom, prenom, telephone, email, date_creation)
           VALUES (%s, %s, %s, %s, NOW())""",  # corrigé : date_creation
        (data['nom'], data['prenom'], data.get('telephone'), data.get('email'))
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"message": "Visiteur créé", "id": new_id}), 201
