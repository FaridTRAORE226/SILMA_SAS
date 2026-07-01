from flask import Blueprint, request, jsonify
from database import get_connection
import json

acces_bp = Blueprint('acces', __name__)

@acces_bp.route('/', methods=['GET'])
def get_access_logs():
    """
    GET /api/acces/
    Params optionnels : zone_id, employe_id, date_debut, date_fin
    Retourne les 200 derniers logs filtrés
    """
    zone_id    = request.args.get('zone_id')
    employe_id = request.args.get('employe_id')
    date_debut = request.args.get('date_debut')
    date_fin   = request.args.get('date_fin')

    query  = "SELECT * FROM acces_logs WHERE 1=1"
    params = []

    if zone_id:
        query += " AND zone_id = %s"
        params.append(zone_id)
    if employe_id:
        query += " AND employe_id = %s"
        params.append(employe_id)
    if date_debut:
        query += " AND timestamp >= %s"
        params.append(date_debut)
    if date_fin:
        query += " AND timestamp <= %s"
        params.append(date_fin)

    query += " ORDER BY timestamp DESC LIMIT 200"

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(query, params)
    logs = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(logs), 200


@acces_bp.route('/', methods=['POST'])
def log_access():
    """
    POST /api/acces/
    Enregistre un passage manuel.
    Corps : { employe_id?, visiteur_id?, zone_id, accorde, methode }
    """
    data = request.get_json()

    if not data.get('zone_id'):
        return jsonify({"error": "zone_id requis"}), 400
    if data.get('accorde') is None:
        return jsonify({"error": "accorde requis (true/false)"}), 400

    resultat = 'AUTORISE' if data['accorde'] else 'REFUSE'
    methode  = data.get('methode', 'RFID')

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO acces_logs (employe_id, visiteur_id, zone_id, methode, resultat)
           VALUES (%s, %s, %s, %s, %s)""",
        (data.get('employe_id'), data.get('visiteur_id'),
         data['zone_id'], methode, resultat)
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"message": "Log enregistré", "id": new_id}), 201


@acces_bp.route('/verify/fingerprint', methods=['POST'])
def verify_fingerprint():
    """
    POST /api/acces/verify/fingerprint
    Corps : { fp_id, zone_id }
    """
    data    = request.get_json()
    fp_id   = data.get('fp_id')
    zone_id = data.get('zone_id')

    if fp_id is None or zone_id is None:
        return jsonify({"error": "fp_id et zone_id requis"}), 400

    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        "SELECT * FROM employes WHERE empreinte_id = %s AND actif = 1",
        (fp_id,)
    )
    employe = cursor.fetchone()

    if not employe:
        cursor.close()
        conn.close()
        return jsonify({"accorde": False, "message": "Empreinte non reconnue"}), 200

    cursor.execute("SELECT niveau_requis FROM zones WHERE id = %s AND actif = 1", (zone_id,))
    zone = cursor.fetchone()

    if not zone:
        cursor.close()
        conn.close()
        return jsonify({"accorde": False, "message": "Zone introuvable ou inactive"}), 200

    accorde  = employe['niveau_acces'] >= zone['niveau_requis']
    resultat = 'AUTORISE' if accorde else 'REFUSE'

    cursor.execute(
        """INSERT INTO acces_logs (employe_id, zone_id, methode, resultat)
           VALUES (%s, %s, 'EMPREINTE', %s)""",
        (employe['id'], zone_id, resultat)
    )
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({
        "accorde": accorde,
        "employe": employe['nom'] + ' ' + employe['prenom']
    }), 200


@acces_bp.route('/verify/rfid', methods=['POST'])
def verify_rfid():
    """
    POST /api/acces/verify/rfid
    Corps : { uid, zone_id }
    """
    data    = request.get_json()
    uid     = data.get('uid')
    zone_id = data.get('zone_id')

    if not uid or zone_id is None:
        return jsonify({"error": "uid et zone_id requis"}), 400

    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """SELECT c.*, s.zones_autorisees, s.visiteur_id
           FROM cartes_rfid c
           LEFT JOIN visites s ON c.session_id = s.id
           WHERE c.uid = %s AND c.statut = 'ACTIVE'""",
        (uid,)
    )
    carte = cursor.fetchone()

    if not carte:
        cursor.close()
        conn.close()
        return jsonify({"accorde": False, "message": "Carte non reconnue ou inactive"}), 200

    # Debug
    print(f"DEBUG carte trouvee: uid={uid}")
    print(f"DEBUG zones_autorisees brut: {carte['zones_autorisees']} type={type(carte['zones_autorisees'])}")
    print(f"DEBUG zone_id recu: {zone_id} type={type(zone_id)}")

    raw = carte['zones_autorisees']
    if isinstance(raw, str):
        zones_autorisees = json.loads(raw)
    elif isinstance(raw, (list, tuple)):
        zones_autorisees = list(raw)
    elif raw is None:
        zones_autorisees = []
    else:
        zones_autorisees = json.loads(str(raw))

    print(f"DEBUG zones_autorisees parsees: {zones_autorisees}")

    accorde  = int(zone_id) in [int(z) for z in zones_autorisees]
    resultat = 'AUTORISE' if accorde else 'REFUSE'

    print(f"DEBUG accorde={accorde}")

    cursor.execute(
        """INSERT INTO acces_logs (visiteur_id, zone_id, methode, resultat)
           VALUES (%s, %s, 'RFID', %s)""",
        (carte.get('visiteur_id'), zone_id, resultat)
    )
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"accorde": accorde}), 200