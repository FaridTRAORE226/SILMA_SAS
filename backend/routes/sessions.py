from flask import Blueprint, request, jsonify
from database import get_connection
import json

visites_bp = Blueprint('visites', __name__)

@visites_bp.route('/active', methods=['GET'])
def get_active_visits():
    """GET /api/visites/active — Toutes les visites en cours"""
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT s.*, v.nom, v.prenom, v.telephone,
                  c.uid AS carte_uid
           FROM visites s
           JOIN visiteurs v  ON s.visiteur_id  = v.id
           LEFT JOIN cartes_rfid c ON s.carte_rfid_id = c.id
           WHERE s.statut = 'EN_COURS'
           ORDER BY s.date_entree DESC"""
    )
    visites = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(visites), 200


@visites_bp.route('/visiteur/<int:visiteur_id>', methods=['GET'])
def get_visitor_sessions(visiteur_id):
    """GET /api/visites/visiteur/:id — Historique des visites d'un visiteur"""
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM visites WHERE visiteur_id = %s ORDER BY date_entree DESC",
        (visiteur_id,)
    )
    visites = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(visites), 200


@visites_bp.route('/', methods=['POST'])
def create_visit_session():
    """
    POST /api/visites/
    Crée une visite, assigne automatiquement une carte RFID disponible.
    Corps : { visiteur_id, personne_visitee, motif, zones_autorisees[], date_sortie_prevue? }
    Réponse : { message, session_id, carte_uid }
    """
    data = request.get_json()

    required = ['visiteur_id', 'personne_visitee', 'motif']
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"Champ requis : {field}"}), 400

    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Chercher une carte RFID disponible
    cursor.execute("SELECT * FROM cartes_rfid WHERE statut = 'DISPONIBLE' LIMIT 1")
    carte = cursor.fetchone()

    if not carte:
        cursor.close()
        conn.close()
        return jsonify({"error": "Aucune carte RFID disponible"}), 400

    zones_json = json.dumps(data.get('zones_autorisees', []))

    # Créer la visite
    cursor.execute(
        """INSERT INTO visites
           (visiteur_id, carte_rfid_id, personne_visitee, motif,
            zones_autorisees, date_entree, date_sortie_prevue, statut)
           VALUES (%s, %s, %s, %s, %s, NOW(), %s, 'EN_COURS')""",
        (data['visiteur_id'], carte['id'], data['personne_visitee'],
         data['motif'], zones_json, data.get('date_sortie_prevue'))
    )
    session_id = cursor.lastrowid

    # Activer la carte et la lier à cette visite
    cursor.execute(
        """UPDATE cartes_rfid
           SET statut = 'ACTIVE', session_id = %s, date_activation = NOW()
           WHERE id = %s""",
        (session_id, carte['id'])
    )
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({
        "message":    "Visite créée",
        "session_id": session_id,
        "carte_uid":  carte['uid']
    }), 201


@visites_bp.route('/<int:session_id>/close', methods=['PATCH'])
def close_visit_session(session_id):
    """PATCH /api/visites/:id/close — Clôturer une visite et libérer la carte RFID"""
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT carte_rfid_id FROM visites WHERE id = %s", (session_id,))
    session = cursor.fetchone()

    if not session:
        cursor.close()
        conn.close()
        return jsonify({"error": "Visite introuvable"}), 404

    # Clôturer la visite
    cursor.execute(
        "UPDATE visites SET statut = 'TERMINEE', date_sortie_reelle = NOW() WHERE id = %s",
        (session_id,)
    )
    # Libérer la carte RFID
    cursor.execute(
        "UPDATE cartes_rfid SET statut = 'DISPONIBLE', session_id = NULL WHERE id = %s",
        (session['carte_rfid_id'],)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Visite clôturée"}), 200


@visites_bp.route('/expire', methods=['PATCH'])
def expire_sessions():
    """
    PATCH /api/visites/expire
    Expire automatiquement les visites dont date_sortie_prevue est dépassée.
    À appeler via un cron job (ex: toutes les 15 minutes).
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute(
        """SELECT id, carte_rfid_id FROM visites
           WHERE statut = 'EN_COURS' AND date_sortie_prevue < NOW()"""
    )
    visites = cursor.fetchall()
    count   = 0

    for v in visites:
        cursor.execute(
            "UPDATE visites SET statut = 'EXPIREE', date_sortie_reelle = NOW() WHERE id = %s",
            (v['id'],)
        )
        cursor.execute(
            "UPDATE cartes_rfid SET statut = 'DISPONIBLE', session_id = NULL WHERE id = %s",
            (v['carte_rfid_id'],)
        )
        count += 1

    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": f"{count} visite(s) expirée(s)"}), 200
