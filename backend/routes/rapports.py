from flask import Blueprint, jsonify, request
from database import get_connection

rapports_bp = Blueprint('rapports', __name__)

@rapports_bp.route('/dashboard', methods=['GET'])
def get_dashboard_summary():
    """
    GET /api/rapports/dashboard
    Données temps réel pour le tableau de bord principal.
    Réponse : { total_employes, presents_aujourdhui, absents_aujourdhui,
                visiteurs_actifs, dernieres_alertes }
    """
    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Nombre total d'employés actifs
    cursor.execute("SELECT COUNT(*) AS total FROM employes WHERE actif = 1")
    total_employes = cursor.fetchone()['total']

    # Employés détectés présents aujourd'hui (au moins une détection PRESENT)
    cursor.execute(
        """SELECT COUNT(DISTINCT employe_id) AS presents
           FROM presences
           WHERE resultat = 'PRESENT' AND DATE(timestamp) = CURDATE()"""
    )
    presents = cursor.fetchone()['presents']

    # Visiteurs actuellement en cours
    cursor.execute("SELECT COUNT(*) AS visiteurs FROM visites WHERE statut = 'EN_COURS'")
    visiteurs_actifs = cursor.fetchone()['visiteurs']

    # Derniers accès refusés (alertes sécurité) — corrigé : ENUM string
    cursor.execute(
        """SELECT a.*, e.nom, e.prenom
           FROM acces_logs a
           LEFT JOIN employes e ON a.employe_id = e.id
           WHERE a.resultat = 'REFUSE'
           ORDER BY a.timestamp DESC
           LIMIT 5"""
    )
    alertes = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify({
        "total_employes":      total_employes,
        "presents_aujourdhui": presents,
        "absents_aujourdhui":  total_employes - presents,
        "visiteurs_actifs":    visiteurs_actifs,
        "dernieres_alertes":   alertes
    }), 200


@rapports_bp.route('/employe/<int:employe_id>', methods=['GET'])
def get_employee_stats(employe_id):
    """
    GET /api/rapports/employe/:id?mois=YYYY-MM
    Statistiques personnelles d'un employé pour un mois donné.
    """
    mois = request.args.get('mois')  # format : YYYY-MM

    if not mois:
        return jsonify({"error": "Paramètre mois requis (format YYYY-MM)"}), 400

    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    # Stats de présence du mois
    cursor.execute(
        """SELECT
             COUNT(*)                    AS total_captures,
             SUM(resultat = 'PRESENT')   AS jours_presents,
             SUM(resultat = 'ABSENT')    AS jours_absents
           FROM presences
           WHERE employe_id = %s
             AND DATE_FORMAT(timestamp, '%%Y-%%m') = %s""",
        (employe_id, mois)
    )
    stats = cursor.fetchone()

    # Congés du mois (début ou fin dans le mois)
    cursor.execute(
        """SELECT * FROM conges
           WHERE employe_id = %s
             AND (DATE_FORMAT(date_debut, '%%Y-%%m') = %s
               OR DATE_FORMAT(date_fin,   '%%Y-%%m') = %s)
           ORDER BY date_debut""",
        (employe_id, mois, mois)
    )
    conges = cursor.fetchall()

    cursor.close()
    conn.close()

    return jsonify({
        "employe_id":  employe_id,
        "mois":        mois,
        "statistiques": stats,
        "conges":      conges
    }), 200


@rapports_bp.route('/attendance', methods=['GET'])
def generate_attendance_report():
    """
    GET /api/rapports/attendance?service=&date_debut=&date_fin=
    Rapport de présence par service et période.
    """
    service    = request.args.get('service')
    date_debut = request.args.get('date_debut')
    date_fin   = request.args.get('date_fin')

    if not date_debut or not date_fin:
        return jsonify({"error": "date_debut et date_fin requis"}), 400

    conn   = get_connection()
    cursor = conn.cursor(dictionary=True)

    query = """
        SELECT e.nom, e.prenom, e.service,
               SUM(p.resultat = 'PRESENT') AS jours_presents,
               SUM(p.resultat = 'ABSENT')  AS jours_absents,
               COUNT(p.id)                 AS total_captures
        FROM employes e
        LEFT JOIN presences p ON p.employe_id = e.id
            AND p.timestamp BETWEEN %s AND %s
        WHERE e.actif = 1
    """
    params = [date_debut, date_fin]

    if service:
        query += " AND e.service = %s"
        params.append(service)

    query += " GROUP BY e.id ORDER BY e.service, e.nom"

    cursor.execute(query, params)
    rapport = cursor.fetchall()
    cursor.close()
    conn.close()

    return jsonify({
        "periode": {"debut": date_debut, "fin": date_fin},
        "service": service or "Tous",
        "donnees": rapport
    }), 200
