from flask import Blueprint, request, jsonify
from database import get_connection

presence_bp = Blueprint('presence', __name__)

@presence_bp.route('/', methods=['GET'])
def get_presences():
    """
    GET /api/presences/
    Params optionnels : employe_id, zone_id, date_debut, date_fin
    """
    employe_id = request.args.get('employe_id')
    zone_id    = request.args.get('zone_id')
    date_debut = request.args.get('date_debut')
    date_fin   = request.args.get('date_fin')

    query  = "SELECT * FROM presences WHERE 1=1"
    params = []

    if employe_id:
        query += " AND employe_id = %s"
        params.append(employe_id)
    if zone_id:
        query += " AND zone_id = %s"
        params.append(zone_id)
    if date_debut:
        query += " AND timestamp >= %s"
        params.append(date_debut)
    if date_fin:
        query += " AND timestamp <= %s"
        params.append(date_fin)

    query += " ORDER BY timestamp DESC LIMIT 200"

    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(query, params)
    logs   = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(logs), 200


@presence_bp.route('/summary/<int:employe_id>', methods=['GET'])
def get_presence_summary(employe_id):
    """
    GET /api/presences/summary/:id?date_debut=&date_fin=
    Résumé présence/absence/inconnu d'un employé sur une période
    """
    date_debut = request.args.get('date_debut')
    date_fin   = request.args.get('date_fin')

    if not date_debut or not date_fin:
        return jsonify({"error": "date_debut et date_fin requis"}), 400

    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT
             COUNT(*)                        AS total_captures,
             SUM(resultat = 'PRESENT')       AS present,
             SUM(resultat = 'ABSENT')        AS absent,
             SUM(resultat = 'INCONNU')       AS inconnu
           FROM presences
           WHERE employe_id = %s
             AND timestamp BETWEEN %s AND %s""",
        (employe_id, date_debut, date_fin)
    )
    summary = cursor.fetchone()
    cursor.close()
    conn.close()
    return jsonify(summary), 200


@presence_bp.route('/', methods=['POST'])
def log_presence():
    """
    POST /api/presences/
    Enregistre un résultat de détection de présence.
    Corps : { employe_id?, zone_id, type_capture, image_path?, resultat }
    """
    data = request.get_json()

    if not data.get('zone_id') or not data.get('resultat'):
        return jsonify({"error": "zone_id et resultat requis"}), 400

    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO presences (employe_id, zone_id, timestamp, type_capture, image_path, resultat)
           VALUES (%s, %s, NOW(), %s, %s, %s)""",
        (
            data.get('employe_id'),
            data['zone_id'],
            data.get('type_capture', 'FIXE'),
            data.get('image_path'),
            data['resultat']
        )
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"message": "Log de présence enregistré", "id": new_id}), 201
