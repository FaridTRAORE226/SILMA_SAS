from flask import Blueprint, request, jsonify
from database import get_connection

employes_bp = Blueprint('employes', __name__)


@employes_bp.route('/', methods=['GET'])
def get_all_employees():
    include_inactive = request.args.get('include_inactive', '0')
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    query = """
        SELECT e.*, 
               CASE WHEN u.id IS NOT NULL THEN 1 ELSE 0 END AS has_account
        FROM employes e
        LEFT JOIN utilisateurs u ON u.employe_id = e.id
        {}
        ORDER BY e.nom, e.prenom
    """.format("" if include_inactive == '1' else "WHERE e.actif = 1")
    cursor.execute(query)
    employes = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(employes), 200


@employes_bp.route('/', methods=['POST'])
def create_employee():
    """POST /api/employes/ — Créer un nouvel employé"""
    data = request.get_json()
    required = ['nom', 'prenom', 'poste', 'service']
    for field in required:
        if not data.get(field):
            return jsonify({"error": f"Champ requis manquant : {field}"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """INSERT INTO employes (nom, prenom, poste, service, niveau_acces, actif, date_creation)
           VALUES (%s, %s, %s, %s, %s, 1, NOW())""",
        (data['nom'], data['prenom'], data['poste'], data['service'], data.get('niveau_acces', 1))
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return jsonify({"message": "Employé créé", "id": new_id}), 201


@employes_bp.route('/<int:employee_id>', methods=['PUT'])
def update_employee(employee_id):
    """PUT /api/employes/:id — Modifier un employé"""
    data = request.get_json()
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        """UPDATE employes
           SET nom=%s, prenom=%s, poste=%s, service=%s, niveau_acces=%s
           WHERE id=%s""",
        (data['nom'], data['prenom'], data['poste'], data['service'],
         data.get('niveau_acces', 1), employee_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Employé mis à jour"}), 200


@employes_bp.route('/<int:employee_id>/deactivate', methods=['PATCH'])
def deactivate_employee(employee_id):
    """PATCH /api/employes/:id/deactivate — Désactiver un employé"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE employes SET actif = 0 WHERE id = %s", (employee_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Employé désactivé"}), 200


@employes_bp.route('/<int:employee_id>/fingerprint', methods=['PATCH'])
def assign_fingerprint(employee_id):
    """PATCH /api/employes/:id/fingerprint — Associer une empreinte AS608"""
    data = request.get_json()
    fp_id = data.get('empreinte_id')
    if fp_id is None:
        return jsonify({"error": "empreinte_id requis"}), 400

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE employes SET empreinte_id = %s WHERE id = %s",
        (fp_id, employee_id)
    )
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Empreinte associée"}), 200
@employes_bp.route('/<int:employee_id>/activate', methods=['PATCH'])
def activate_employee(employee_id):
    """PATCH /api/employes/:id/activate — Réactiver un employé"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE employes SET actif = 1 WHERE id = %s", (employee_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return jsonify({"message": "Employé réactivé"}), 200
