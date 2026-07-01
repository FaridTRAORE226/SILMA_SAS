from flask import Blueprint, request, jsonify
from database import get_connection

conges_bp = Blueprint('conges', __name__)

@conges_bp.route('/pending', methods=['GET'])
def get_pending_requests():
    """GET /api/conges/pending — Toutes les demandes EN_ATTENTE (pour RH)"""
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        """SELECT c.*, e.nom, e.prenom, e.service
           FROM conges c
           JOIN employes e ON c.employe_id = e.id
           WHERE c.statut = 'EN_ATTENTE'
           ORDER BY c.date_demande ASC"""
    )
    demandes = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(demandes), 200

@conges_bp.route('/', methods=['GET'])
def get_all_conges():
    """GET /api/conges/ — Toutes les demandes avec filtre optionnel"""
    statut = request.args.get('statut', None)
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    if statut:
        cursor.execute(
            """SELECT c.*, e.nom, e.prenom, e.service
               FROM conges c JOIN employes e ON c.employe_id = e.id
               WHERE c.statut = %s ORDER BY c.date_demande DESC""",
            (statut,)
        )
    else:
        cursor.execute(
            """SELECT c.*, e.nom, e.prenom, e.service
               FROM conges c JOIN employes e ON c.employe_id = e.id
               ORDER BY c.date_demande DESC"""
        )
    conges = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(conges), 200

@conges_bp.route('/employe/<int:employe_id>', methods=['GET'])
def get_employee_leaves(employe_id):
    """GET /api/conges/employe/:id — Historique des congés d'un employé"""
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM conges WHERE employe_id = %s ORDER BY date_demande DESC",
        (employe_id,)
    )
    conges = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(conges), 200


@conges_bp.route('/', methods=['POST'])
def submit_leave_request():
    """
    POST /api/conges/
    Soumet une demande de congé. Détecte les conflits dans le même service.
    Corps : { employe_id, type_conge, date_debut, date_fin, motif? }
    Réponse : { message, id, conflits_detectes }
    """
    data = request.get_json()

    required = ['employe_id', 'type_conge', 'date_debut', 'date_fin']
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"Champ requis : {field}"}), 400

    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Détection des conflits : congés approuvés dans le même service sur la même période
    cursor.execute(
        """SELECT c.id FROM conges c
           JOIN employes e  ON c.employe_id = e.id
           JOIN employes e2 ON e2.service   = e.service
           WHERE e2.id = %s
             AND c.statut = 'APPROUVEE'
             AND NOT (c.date_fin < %s OR c.date_debut > %s)""",
        (data['employe_id'], data['date_debut'], data['date_fin'])
    )
    conflits = cursor.fetchall()

    # Créer la demande (statut EN_ATTENTE par défaut)
    cursor.execute(
        """INSERT INTO conges
           (employe_id, type_conge, date_debut, date_fin, motif, statut, date_demande)
           VALUES (%s, %s, %s, %s, %s, 'EN_ATTENTE', NOW())""",
        (data['employe_id'], data['type_conge'],
         data['date_debut'], data['date_fin'], data.get('motif', ''))
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()

    return jsonify({
        "message":          "Demande soumise",
        "id":               new_id,
        "conflits_detectes": len(conflits)
    }), 201


@conges_bp.route('/<int:conge_id>/process', methods=['PATCH'])
def process_leave_request(conge_id):
    """
    PATCH /api/conges/:id/process
    Approuve ou refuse une demande de congé.
    Corps : { decision: 'APPROUVEE'|'REFUSEE', commentaire? }
    """
    data      = request.get_json()
    decision  = data.get('decision')
    commentaire = data.get('commentaire', '')

    if decision not in ['APPROUVEE', 'REFUSEE']:
        return jsonify({"error": "Decision invalide — valeurs : APPROUVEE ou REFUSEE"}), 400

    conn   = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE conges
           SET statut = %s, commentaire_rh = %s, date_traitement = NOW()
           WHERE id = %s""",
        (decision, commentaire, conge_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": f"Demande {decision.lower()}"}), 200
