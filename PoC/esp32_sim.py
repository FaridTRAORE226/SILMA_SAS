#!/usr/bin/env python3
"""
esp32_sim.py — Simulation logicielle du dispositif IoT SILMA (ESP32 + AS608 + RC522)

Ce script reproduit les appels HTTP que le firmware ESP32 effectuerait normalement
via son module Wi-Fi intégré, en l'absence du matériel physique sur site
(déploiement conditionné au déblocage des fonds par les bailleurs de SILMA SAS ;
le maître de stage a confirmé une intervention d'installation ultérieure).

Pré-requis avant exécution :
    1. Backend Flask lancé en local :   python app.py   (port 5000)
    2. Base MySQL "silma" peuplée avec seed_poc.sql :  mysql -u root -p silma < seed_poc.sql
    3. Bibliothèque requests installée :  pip install requests
    4. Vérifier ZONE_ID_TEST ci-dessous == zone_id affiché par seed_poc.sql

Usage :
    python esp32_sim.py
"""

import requests
import json
from datetime import datetime

# --- Configuration ---
BASE_URL = "http://127.0.0.1:5000/api/acces"
ZONE_ID_TEST = 7  # /!\ à adapter si seed_poc.sql affiche un zone_id différent

# --- Couleurs terminal (lisibilité pour capture vidéo) ---
VERT, ROUGE, JAUNE, RESET = "\033[92m", "\033[91m", "\033[93m", "\033[0m"


def log_resultat(titre, reponse, attendu_accorde):
    try:
        corps = reponse.json()
    except ValueError:
        corps = {"erreur": "reponse non-JSON"}

    accorde_recu = corps.get("accorde")
    ok = (accorde_recu == attendu_accorde)
    couleur = VERT if ok else ROUGE

    print(f"\n{'='*62}")
    print(titre)
    print('='*62)
    print(f"  Code HTTP        : {reponse.status_code}")
    print(f"  Reponse brute    : {json.dumps(corps, ensure_ascii=False)}")
    print(f"  Accorde attendu  : {attendu_accorde}")
    print(f"  Accorde recu     : {accorde_recu}")
    print(f"  {couleur}>>> {'CONFORME' if ok else 'ECART'}{RESET}")


def appeler(endpoint, payload, titre, attendu):
    try:
        r = requests.post(f"{BASE_URL}/{endpoint}", json=payload, timeout=5)
        log_resultat(titre, r, attendu)
    except requests.exceptions.ConnectionError:
        print(f"{ROUGE}[ERREUR] Impossible de joindre {BASE_URL}. "
              f"Verifie que 'python app.py' tourne bien sur le port 5000.{RESET}")


if __name__ == "__main__":
    print(f"{JAUNE}=== SIMULATION ESP32 - Proof of Concept SILMA ==={RESET}")
    print(f"Demarre le {datetime.now().strftime('%d/%m/%Y a %H:%M:%S')}")
    print(f"Cible : {BASE_URL}")

    # Scenario 1 - Empreinte connue, employe actif -> accorde attendu
    appeler("verify/fingerprint", {"fp_id": 1, "zone_id": ZONE_ID_TEST},
            "[TEST 1] Empreinte fp_id=1 (employe actif)", True)

    # Scenario 2 - Empreinte inconnue -> refus attendu
    appeler("verify/fingerprint", {"fp_id": 99, "zone_id": ZONE_ID_TEST},
            "[TEST 2] Empreinte fp_id=99 (inconnue)", False)

    # Scenario 3 - Carte RFID valide -> accorde attendu
    appeler("verify/rfid", {"uid": "A1B2C3D4", "zone_id": ZONE_ID_TEST},
            "[TEST 3] Carte RFID uid=A1B2C3D4 (active)", True)

    # Scenario 4 - Carte RFID inconnue -> refus attendu
    appeler("verify/rfid", {"uid": "DEADBEEF", "zone_id": ZONE_ID_TEST},
            "[TEST 4] Carte RFID uid=DEADBEEF (inconnue)", False)

    print(f"\n{JAUNE}=== FIN DE LA SIMULATION ==={RESET}")
    print("Note : seuls les tests 1 et 3 (correspondance trouvee) generent")
    print("une ligne dans acces_logs. Les tentatives non reconnues (2 et 4)")
    print("ne sont pas journalisees -- comportement actuel du backend.")
    print("Verification en base : SELECT * FROM acces_logs ORDER BY id DESC LIMIT 5;")
